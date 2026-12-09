extends MoveTestBase
## Movement rounds 3 and 4 (decision 2026-12-09-grippy-ground): hopping with Crouch / Slide held.
## With slide_hop_reslide on, each landing of a slide-hop chain starts a slide again. Round 4: only
## the first slide gets the boost; every re-slide costs slide_hop_loss of your speed on its landing
## tick, so a straight chain always fades and strafing only slows the fade. Off: the old movement
## (the jump ends the slide and the landings don't slide). Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/slide_hop_check.tscn

const FLOOR_X: float = -400.0  ## a long flat floor out of the way of the test arena
const HOP_TICKS: int = 240  ## 4 s


func _ready() -> void:
	await _setup()
	var t: MoveTuning = _p.motor.tuning
	_add_floor()
	await get_tree().physics_frame

	# Straight slide-hops from 12 m/s: forward + Crouch / Slide held + jump every tick.
	t.slide_hop_reslide = false
	var off: Dictionary = await _slide_hop(false)
	t.slide_hop_reslide = true
	var loss: float = t.slide_hop_loss
	t.slide_hop_loss = 0.0
	var no_loss: Dictionary = await _slide_hop(false)
	t.slide_hop_loss = loss
	var on: Dictionary = await _slide_hop(false)
	print("INFO slide-hop 4 s straight: off %s, on %s, on with no loss %s" % [off, on, no_loss])
	var off_v: PackedFloat32Array = off["at_s"]
	var on_v: PackedFloat32Array = on["at_s"]
	var nl_v: PackedFloat32Array = no_loss["at_s"]
	_check(off["reslides"] == 0, "off: landings don't slide (%d re-slides)" % off["reslides"])
	_check(absf(off_v[4] - off_v[1]) <= 0.3, "off: speed flat after the first slide (%.2f at 1 s, %.2f at 4 s)" % [off_v[1], off_v[4]])
	_check(on["reslides"] >= on["landings"] - 1 and on["landings"] >= 5, "on: %d of %d landings start a slide" % [on["reslides"], on["landings"]])
	_check(on["boosts"] == 1 and no_loss["boosts"] == 1, "on: only the first slide boosts (%d boosts in 4 s, %d with no loss)" % [on["boosts"], no_loss["boosts"]])
	_check(on_v[2] < on_v[1] and on_v[3] < on_v[2] and on_v[4] < on_v[3], "on: speed only falls after the first boost (%.2f, %.2f, %.2f, %.2f)" % [on_v[1], on_v[2], on_v[3], on_v[4]])
	_check(on["loss_min"] >= 1.0 - loss - 0.02 and on["loss_max"] <= 1.0 - loss + 0.005, "on: each re-slide landing keeps about %.0f%% of your speed (%.3f..%.3f)" % [(1.0 - loss) * 100.0, on["loss_min"], on["loss_max"]])
	_check(nl_v[4] > on_v[4] + 1.0 and nl_v[4] >= nl_v[1] - 1.0, "loss 0: re-slides cost nothing (%.2f at 4 s vs %.2f with the loss)" % [nl_v[4], on_v[4]])

	# Strafing slide-hops: A / D with the view turning, crouch held. Air strafing tops out near
	# 17 m/s, so the chain still fades, only more slowly than straight.
	var strafe: Dictionary = await _slide_hop(true)
	var strafe_v: PackedFloat32Array = strafe["at_s"]
	print("INFO slide-hop 4 s strafing: %s" % [strafe])
	_check(strafe["boosts"] == 1, "strafing: only the first slide boosts (%d)" % strafe["boosts"])
	_check(strafe_v[4] > on_v[4] + 0.5, "strafing fades more slowly than straight (%.2f vs %.2f at 4 s)" % [strafe_v[4], on_v[4]])
	_check(strafe_v[4] < strafe_v[1], "strafing chain still fades (%.2f at 1 s, %.2f at 4 s)" % [strafe_v[1], strafe_v[4]])
	_check(strafe["peak"] <= t.speed_cap + 0.001, "strafing slide-hop stays under the cap (%.2f)" % strafe["peak"])
	# Holding crouch in the air doesn't cost air strafing: the same strafe in the air, held vs not.
	var air_held: float = await _air_strafe(true)
	var air_free: float = await _air_strafe(false)
	_check(absf(air_held - air_free) <= 0.01, "crouch held in the air: strafing gains the same (%.3f vs %.3f)" % [air_held, air_free])

	# Plain crouch-hops (crouch held but no slide started) don't chain: no re-slide.
	var plain: int = await _crouch_hops_without_slide()
	_check(plain == 0, "crouch-hops that never slid don't start slides (%d)" % plain)
	_finish()


## A 40 x 1200 m floor (world floor layer), its top at y = 0, running along -z.
func _add_floor() -> void:
	var body: StaticBody3D = StaticBody3D.new()
	body.collision_layer = 16
	var shape: CollisionShape3D = CollisionShape3D.new()
	var box: BoxShape3D = BoxShape3D.new()
	box.size = Vector3(400.0, 1.0, 1200.0)
	shape.shape = box
	body.add_child(shape)
	add_child(body)
	body.global_position = Vector3(FLOOR_X, -0.5, -500.0)


## 4 s of slide-hops from 12 m/s, Crouch / Slide tapped on the first tick and held after it.
## strafe: W + A / D toward the turn (W keeps a bunny hop's landing within grip_grace_deg), the view turning 2 rad/s, switching side each hop.
## Returns speeds at 0..4 s, landings, landings that started a slide, boosts, the peak speed, and
## the least and most of your speed a re-slide landing kept.
func _slide_hop(strafe: bool, crouch: bool = true) -> Dictionary:
	await _place(Vector3(FLOOR_X, 0.05, 60.0), Vector3(0, 0, -12))
	var m: Motor = _p.motor
	var at_s: PackedFloat32Array = [_hspeed()]
	var landings: int = 0
	var reslides: int = 0
	var boosts: int = 0
	var last_boost: int = 0
	var max_gap: float = 0.0
	var peak: float = 0.0
	var loss_min: float = 1.0
	var loss_max: float = 0.0
	var yaw: float = 0.0
	var side: float = 1.0
	var land0: int = m.land_count
	var slides0: int = m.slide_count
	for i: int in HOP_TICKS:
		var move: Vector2 = Vector2(0, -1)
		if strafe:
			yaw -= side * 2.0 * DT
			move = Vector2(side, -1)
		var cd_before: float = m.slide_boost_cooldown
		var speed_before: float = _hspeed()
		_set_input(move, yaw, true, true, crouch, crouch and i == 0)
		await _step()
		if m.land_count > land0:
			land0 = m.land_count
			landings += 1
			if m.slide_count > slides0:
				reslides += 1
				if landings > 1 and m.slide_boost_cooldown <= cd_before:  # a re-slide, not the boosted first slide
					var kept: float = _hspeed() / speed_before
					loss_min = minf(loss_min, kept)
					loss_max = maxf(loss_max, kept)
			if strafe:
				side = -side
		slides0 = m.slide_count
		if m.slide_boost_cooldown > cd_before + 0.5:
			boosts += 1
			if boosts > 1:
				max_gap = maxf(max_gap, (i - last_boost) * DT)
			last_boost = i
		peak = maxf(peak, _hspeed())
		if (i + 1) % 60 == 0:
			at_s.append(_hspeed())
	return {"at_s": at_s, "landings": landings, "reslides": reslides, "boosts": boosts, "max_gap": max_gap, "peak": snappedf(peak, 0.01), "loss_min": snappedf(loss_min, 0.001), "loss_max": snappedf(loss_max, 0.001)}


## 1 s of air strafing from 12 m/s high above the floor, crouch held or not: the end speed.
func _air_strafe(crouch: bool) -> float:
	await _place(Vector3(FLOOR_X, 80.0, 60.0), Vector3(0, 0, -12))
	var yaw: float = 0.0
	for i: int in 60:
		yaw -= 2.0 * DT
		_set_input(Vector2(1, 0), yaw, false, false, crouch)
		await _step()
	return _hspeed()


## Hops at 12 m/s with crouch held from the start but never tapped: slides started.
func _crouch_hops_without_slide() -> int:
	await _place(Vector3(FLOOR_X, 0.05, 60.0), Vector3(0, 0, -12))
	var slides0: int = _p.motor.slide_count
	for i: int in 120:
		_set_input(Vector2(0, -1), 0.0, true, true, true, false)
		await _step()
	return _p.motor.slide_count - slides0
