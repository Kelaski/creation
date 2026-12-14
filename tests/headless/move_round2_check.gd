extends MoveTestBase
## Movement round 2 (decision 2026-12-09-grippy-ground, "Round 2"): each change sits behind its own
## switch, and switched off the old behavior returns. Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/move_round2_check.tscn
##   cap_after_move     the speed cap also holds after the move (fast landings on slopes)
##   slide_steer        slides turn harder toward your keys, at the same speed
##   fall_gravity_mult  you fall faster than you rise: same apex, shorter air time
##   land_dip_min       every landing past 2 m/s dips the view at least this much

const SLOPE_DEG: float = 35.0


func _ready() -> void:
	await _setup()
	var t: MoveTuning = _p.motor.tuning
	_add_slope()
	_add_belt()
	await get_tree().physics_frame

	# 1. Speed cap after the move. Something after the move can push you past the cap for a tick:
	# here a moving floor you run off (the engine adds its speed when you leave it).
	t.cap_after_move = false
	var off_max: float = await _belt_run_off_max()
	_check(off_max > t.speed_cap + 0.5, "cap off: running off a moving floor reaches %.2f m/s (the old overshoot, > %.0f)" % [off_max, t.speed_cap])
	t.cap_after_move = true
	var on_max: float = await _belt_run_off_max()
	_check(on_max <= t.speed_cap + 0.001, "cap on: running off a moving floor peaks at %.2f m/s (<= %.0f)" % [on_max, t.speed_cap])
	var slope_max: float = await _slope_landing_max()
	_check(slope_max <= t.speed_cap + 0.001, "cap on: fast fall onto a slope at 21 m/s peaks at %.2f m/s (<= %.0f)" % [slope_max, t.speed_cap])

	# 2. Slide steering.
	t.slide_steer = 1.0
	var old_turn: Vector2 = await _slide_turn()
	t.slide_steer = 3.0
	var new_turn: Vector2 = await _slide_turn()
	_check(old_turn.x > 1.0 and new_turn.x >= 2.5 * old_turn.x, "slide steer: %.1f deg in 0.3 s at 3.0, %.1f at 1.0" % [new_turn.x, old_turn.x])
	_check(absf(new_turn.y - old_turn.y) <= 0.05, "slide steer: same speed (%.2f vs %.2f m/s)" % [new_turn.y, old_turn.y])

	# 3. Fall gravity.
	t.fall_gravity_mult = 1.0
	var old_jump: Vector2 = await _flat_jump()
	t.fall_gravity_mult = 1.25
	var new_jump: Vector2 = await _flat_jump()
	_check(absf(new_jump.x - old_jump.x) <= 0.01, "fall gravity: apex %.3f m (was %.3f)" % [new_jump.x, old_jump.x])
	var ratio: float = new_jump.y / old_jump.y
	_check(ratio >= 0.93 and ratio <= 0.97, "fall gravity: air time %.3f s (was %.3f, %.1f%% shorter)" % [new_jump.y, old_jump.y, (1.0 - ratio) * 100.0])

	# 4. Landing camera dip.
	var head: PlayerCamera = _p.head
	head.set("_local", true)
	head.land_dip_min = 0.04
	for fall: float in [2.5, 6.4, 20.0]:
		head.set("_dip", 0.0)
		head.on_landed(fall)
		var dip: float = head.get("_dip") as float
		var want: float = clampf(maxf(fall * head.land_dip_per_speed, head.land_dip_min), 0.0, head.land_dip_max)
		_check(absf(dip - want) <= 0.0001 and dip >= head.land_dip_min, "land dip at %.1f m/s: %.3f m" % [fall, dip])
	head.set("_dip", 0.0)
	head.on_landed(1.0)
	_check(absf((head.get("_dip") as float) - head.land_dip_per_speed) <= 0.0001, "land dip at 1 m/s: by fall speed only")
	head.land_dip_min = 0.0
	head.set("_dip", 0.0)
	head.on_landed(2.5)
	_check(absf((head.get("_dip") as float) - 2.5 * head.land_dip_per_speed) <= 0.0001, "land dip min 0: old dip")
	_finish()


## A 35-degree slope (world floor layer) out in the open, falling away toward -z.
func _add_slope() -> void:
	var body: StaticBody3D = StaticBody3D.new()
	body.collision_layer = 16
	var shape: CollisionShape3D = CollisionShape3D.new()
	var box: BoxShape3D = BoxShape3D.new()
	box.size = Vector3(12.0, 1.0, 60.0)
	shape.shape = box
	body.add_child(shape)
	add_child(body)
	body.global_transform = Transform3D(Basis(Vector3.RIGHT, deg_to_rad(-SLOPE_DEG)), Vector3(70.0, 12.0, 0.0))


## A 1 m high floor moving +x at 8 m/s (a conveyor: the engine carries you and adds its speed
## when you leave it), its +x edge at x = 75.
func _add_belt() -> void:
	var body: StaticBody3D = StaticBody3D.new()
	body.collision_layer = 16
	body.constant_linear_velocity = Vector3(8.0, 0.0, 0.0)
	var shape: CollisionShape3D = CollisionShape3D.new()
	var box: BoxShape3D = BoxShape3D.new()
	box.size = Vector3(10.0, 1.0, 10.0)
	shape.shape = box
	body.add_child(shape)
	add_child(body)
	body.global_position = Vector3(70.0, 0.5, 40.0)


## Runs off the moving floor's edge at 21 m/s: the fastest horizontal speed on any tick in 0.3 s.
func _belt_run_off_max() -> float:
	await _place(Vector3(73.0, 1.02, 40.0), Vector3(21.0, 0.0, 0.0))
	var best: float = 0.0
	for i: int in 18:
		_set_input(Vector2.ZERO, 0.0)
		await _step()
		best = maxf(best, _hspeed())
	return best


## Height of the slope's top face above (x, z) = (70, z).
func _slope_top(z: float) -> float:
	var n: Vector3 = Basis(Vector3.RIGHT, deg_to_rad(-SLOPE_DEG)) * Vector3.UP
	var c: Vector3 = Vector3(70.0, 12.0, 0.0) + n * 0.5
	# Plane through c with normal n: n.y * (y - c.y) + n.z * (z - c.z) = 0.
	return c.y - n.z * (z - c.z) / n.y


## Drops onto the slope moving 21 m/s downhill and falling 20 m/s, holding forward: the fastest
## horizontal speed on any tick until 0.5 s after touching down.
func _slope_landing_max() -> float:
	var z0: float = 10.0
	await _place(Vector3(70.0, _slope_top(z0) + 1.0, z0), Vector3(0.0, -20.0, -21.0))
	var best: float = 0.0
	var after: int = -1
	for i: int in 90:
		_set_input(Vector2(0, -1), 0.0)
		await _step()
		best = maxf(best, _hspeed())
		if after < 0 and _p.motor.contact_floor:
			after = 30
		elif after > 0:
			after -= 1
			if after == 0:
				break
	return best


## Starts a 12 m/s slide on flat ground, then holds right for 0.3 s: (degrees turned, speed).
func _slide_turn() -> Vector2:
	await _place(Vector3(0, 0.05, 70), Vector3(0, 0, -12))
	for i: int in 8:  # until the slide starts (its boost lifts you past 12 m/s)
		_set_input(Vector2(0, -1), 0.0, false, false, true, i == 0)
		await _step()
		if _p.motor.sliding and _hspeed() > 12.5:
			break
	if not _p.motor.sliding:
		return Vector2(-1.0, -1.0)
	var d0: Vector2 = Vector2(_p.velocity.x, _p.velocity.z).normalized()
	for i: int in 18:
		_set_input(Vector2(1, 0), 0.0, false, false, true)
		await _step()
	var d1: Vector2 = Vector2(_p.velocity.x, _p.velocity.z).normalized()
	return Vector2(rad_to_deg(absf(d0.angle_to(d1))), _hspeed())


## A standing jump on flat ground: (apex height, seconds in the air).
func _flat_jump() -> Vector2:
	await _place(Vector3(0, 0.05, 70))
	for i: int in 10:
		_set_input(Vector2.ZERO, 0.0)
		await _step()
	var y0: float = _p.global_position.y
	var apex: float = 0.0
	var air: int = 0
	var left: bool = false
	for i: int in 180:
		_set_input(Vector2.ZERO, 0.0, i == 0, i < 60)
		await _step()
		apex = maxf(apex, _p.global_position.y - y0)
		if not _p.motor.contact_floor:
			left = true
			air += 1
		elif left:
			break
	return Vector2(apex, air * DT)
