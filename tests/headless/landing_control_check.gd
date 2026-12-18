extends MoveTestBase
## Grippy ground movement (MoveTuning.grippy_ground, decision 2026-12-09-grippy-ground): after a
## landing, and on the ground above run speed, you can cut sideways or back at once, while hops,
## straight-line speed and landing slides keep working. With the flag off, the old movement is
## unchanged. Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/landing_control_check.tscn


func _ready() -> void:
	await _setup()
	var t: MoveTuning = _p.motor.tuning
	t.grippy_ground = true
	# Stopping 13 m/s at ground acceleration (60 m/s2) takes 1.4 m at best; the old way took 3.7.
	for spd: float in [7.4, 13.0]:
		var lim: float = 0.6 + spd * spd / (2.0 * t.accel)
		var r: float = await _land_carry(spd, Vector2(1, 0))
		_check(r <= lim, "grip: landing at %.1f m/s, then right: %.2f m on forward" % [spd, r])
		var b: float = await _land_carry(spd, Vector2(0, 1))
		_check(b <= lim, "grip: landing at %.1f m/s, then back: %.2f m on forward" % [spd, b])
		for side: float in [-1.0, 1.0]:  # the key already held in the air, no jump: the hop window is for hops
			var s: float = await _land_carry(spd, Vector2(side, 0), Vector2(side, 0))
			_check(s <= lim, "grip: landing at %.1f m/s with %s held since the air: %.2f m on forward" % [spd, "A" if side < 0.0 else "D", s])
	var g: float = await _ground_carry(Vector2(1, 0))
	_check(g <= 0.7, "grip: sprint, then right: %.2f m on forward" % g)
	var straight: float = await _land_speed_after(13.0, 0.3)
	# land_grace (0.12 s) with no friction, then 8 m/s2: 13 - 8 * 0.18 = 11.56.
	_check(absf(straight - 11.56) <= 0.15, "grip: straight on after a 13 m/s landing, 0.3 s later %.2f m/s (as before)" % straight)
	await _bhop_keeps_speed("grip")
	await _crouch_landing_slides("grip")

	t.grippy_ground = false  # the old movement, as it was (1.98 and 1.21 m until 2026-12-11, when right alone became a sprint)
	var old_r: float = await _land_carry(7.4, Vector2(1, 0))
	_check(absf(old_r - 2.12) <= 0.05, "old: landing at 7.4 m/s, then right: %.2f m on forward (was 2.12)" % old_r)
	var old_g: float = await _ground_carry(Vector2(1, 0))
	_check(absf(old_g - 0.59) <= 0.05, "old: sprint, then right: %.2f m on forward (was 0.59)" % old_g)
	await _bhop_keeps_speed("old")
	t.grippy_ground = true
	_finish()


## Falls from 1.2 m moving -z at spd, holding `air` (forward) in the air and `move` from the landing tick
## on. Returns how far past the landing spot you carried on along -z.
func _land_carry(spd: float, move: Vector2, air: Vector2 = Vector2(0, -1)) -> float:
	await _place(Vector3(0, 1.2, 70), Vector3(0, 0, -spd))
	var landed_z: float = INF
	var carry: float = 0.0
	for i: int in 120:
		_set_input(move if _p.motor.contact_floor else air, 0.0)
		await _step()
		if landed_z == INF and _p.motor.contact_floor:
			landed_z = _p.global_position.z
		if landed_z != INF:
			carry = maxf(carry, landed_z - _p.global_position.z)
	return carry


## Speed `secs` after landing at spd while holding forward all along.
func _land_speed_after(spd: float, secs: float) -> float:
	await _place(Vector3(0, 1.2, 70), Vector3(0, 0, -spd))
	var after: int = -1
	for i: int in 120:
		_set_input(Vector2(0, -1), 0.0)
		await _step()
		if after < 0 and _p.motor.contact_floor:
			after = roundi(secs / DT)
		elif after > 0:
			after -= 1
			if after == 0:
				return _hspeed()
	return -1.0


## Sprints for a second, then holds `move`: how far you carry on forward.
func _ground_carry(move: Vector2) -> float:
	await _place(Vector3(0, 0.05, 70))
	for i: int in 60:
		_set_input(Vector2(0, -1), 0.0)
		await _step()
	var z0: float = _p.global_position.z
	var carry: float = 0.0
	for i: int in 60:
		_set_input(move, 0.0)
		await _step()
		carry = maxf(carry, z0 - _p.global_position.z)
	return carry


func _bhop_keeps_speed(tag: String) -> void:
	await _place(Vector3(0, 0.05, 70), Vector3(0, 0, -12))
	var hops_start: int = _p.motor.jump_count
	for i: int in 240:
		_set_input(Vector2(0, -1), 0.0, true, true)
		await _step()
	_check(_p.motor.jump_count - hops_start >= 5, "%s: bhop hops" % tag)
	_check(_hspeed() >= 11.5, "%s: bhop keeps speed (%.2f)" % [tag, _hspeed()])


## Crouch held through a fast landing still slides on, past run speed.
func _crouch_landing_slides(tag: String) -> void:
	await _place(Vector3(0, 1.2, 70), Vector3(0, 0, -10))
	var slid: bool = false
	for i: int in 60:
		_set_input(Vector2(0, -1), 0.0, false, false, true, i == 0)
		await _step()
		slid = slid or (_p.motor.contact_floor and _p.motor.sliding)
	_check(slid and _hspeed() > 7.4, "%s: crouch landing slides (%.2f m/s)" % [tag, _hspeed()])
