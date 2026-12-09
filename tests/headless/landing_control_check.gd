extends MoveTestBase
## Landing from air movement: how far you slide on in your old direction after touching down
## while steering somewhere new. Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/landing_control_check.tscn


func _ready() -> void:
	await _setup()
	for spd: float in [7.4, 10.0, 13.0]:
		for name: String in ["right", "back", "fwd_right", "none", "fwd"]:
			await _measure(spd, name)
	await _ground("right")
	await _ground("back")
	_finish()


func _ground(name: String) -> void:
	await _place(Vector3(0, 0.05, 70))
	for i: int in 60:
		_set_input(Vector2(0, -1), 0.0)
		await _step()
	var z0: float = _p.global_position.z
	var carry: float = 0.0
	var t_stop: float = -1.0
	for i: int in 60:
		_set_input(_input_for(name), 0.0)
		await _step()
		carry = maxf(carry, z0 - _p.global_position.z)
		if t_stop < 0.0 and _p.velocity.z > -0.5:
			t_stop = i * DT
	print("PROBE ground sprint in=%s carry=%.2f m stop=%.2f s" % [name, carry, t_stop])


func _input_for(name: String) -> Vector2:
	match name:
		"right": return Vector2(1, 0)
		"back": return Vector2(0, 1)
		"fwd_right": return Vector2(1, -1).normalized()
		"fwd": return Vector2(0, -1)
	return Vector2.ZERO


## Falls from 1.2 m moving -z at spd, holding the input from just before landing. Returns how far
## past the landing spot you carried on along -z, and how long until you stop moving along -z.
func _measure(spd: float, name: String) -> Dictionary:
	await _place(Vector3(0, 1.2, 70), Vector3(0, 0, -spd))
	var landed_z: float = INF
	var t_land: int = -1
	var carry: float = 0.0
	var t_stop: float = -1.0
	for i: int in 150:
		# Forward in the air (as you'd hold it), the new direction from the landing tick on.
		_set_input(_input_for(name) if _p.motor.contact_floor else Vector2(0, -1), 0.0)
		await _step()
		if t_land < 0 and _p.motor.contact_floor:
			t_land = i
			landed_z = _p.global_position.z
		if t_land >= 0:
			carry = maxf(carry, landed_z - _p.global_position.z)
			if t_stop < 0.0 and _p.velocity.z > -0.5:
				t_stop = (i - t_land) * DT
	print("PROBE spd=%.1f in=%s carry=%.2f m stop=%.2f s end_v=(%.2f, %.2f)" % [spd, name, carry, t_stop, _p.velocity.x, _p.velocity.z])
	return {"carry": carry, "stop": t_stop}
