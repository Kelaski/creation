extends MoveTestBase
## Movement is the same with or without forward held (decision 2026-12-11-no-forward-needed):
## bunny hops strafed with A / D alone keep and gain speed like W + A / D, and A / D alone runs at
## sprint pace on the ground and in the air. Backward stays at walk pace; no keys still stops you.
## Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/no_forward_check.tscn

const FLOOR_X: float = -400.0  ## a long flat floor out of the way of the test arena
const HOP_TICKS: int = 240  ## 4 s


func _ready() -> void:
	await _setup()
	var t: MoveTuning = _p.motor.tuning
	_add_floor()
	await get_tree().physics_frame

	# 4 s of strafed bunny hops from 12 m/s, jump held, the view turning toward the side key.
	var both: Array[float] = await _hops(true, true)
	var side: Array[float] = await _hops(false, true)
	var fwd: Array[float] = await _hops(true, false)
	var none: Array[float] = await _hops(false, false)
	print("INFO hops at 1..4 s: W+A/D %s, A/D %s, W %s, no keys %s" % [both, side, fwd, none])
	_check(both[3] > 14.0, "W + A / D strafe hops gain speed (%.2f at 4 s)" % both[3])
	_check(absf(side[3] - both[3]) < 0.05 and absf(side[0] - both[0]) < 0.05, "A / D alone hops like W + A / D (%.2f vs %.2f at 4 s)" % [side[3], both[3]])
	_check(absf(fwd[3] - 12.0) < 0.05, "W alone keeps its speed, as before (%.2f)" % fwd[3])
	_check(none[3] < 9.0, "no keys still loses speed on landings (%.2f)" % none[3])

	# Air strafing above run speed, 1 s from 12 m/s.
	var air_both: float = await _air(Vector2(1, -1), 12.0)
	var air_side: float = await _air(Vector2(1, 0), 12.0)
	_check(air_side > 12.5 and absf(air_side - air_both) < 0.01, "air strafe gain is the same with or without W (%.2f vs %.2f)" % [air_side, air_both])

	# Pace: A / D alone sprints, on the ground and in the air; backward walks.
	var g_fwd: float = await _ground(Vector2(0, -1))
	var g_side: float = await _ground(Vector2(1, 0))
	var g_back: float = await _ground(Vector2(0, 1))
	var g_back_side: float = await _ground(Vector2(1, 1))
	_check(absf(g_fwd - t.sprint) < 0.01 and absf(g_side - t.sprint) < 0.01, "ground: A / D alone runs at sprint pace (%.2f, W %.2f)" % [g_side, g_fwd])
	_check(absf(g_back - t.walk) < 0.01 and absf(g_back_side - t.walk) < 0.01, "ground: backward stays at walk pace (S %.2f, S + D %.2f)" % [g_back, g_back_side])
	var a_side: float = await _air(Vector2(1, 0), 2.0, 0.0)
	var a_back: float = await _air(Vector2(0, 1), 2.0, 0.0)
	_check(absf(a_side - t.sprint) < 0.01, "air: A / D alone steers up to sprint pace (%.2f)" % a_side)
	_check(a_back <= t.walk + 0.01, "air: backward steers up to walk pace (%.2f)" % a_back)
	_finish()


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


## Speeds at 1, 2, 3 and 4 s.
func _hops(fwd: bool, strafe: bool) -> Array[float]:
	await _place(Vector3(FLOOR_X, 0.05, 60.0), Vector3(0, 0, -12))
	var m: Motor = _p.motor
	var out: Array[float] = []
	var yaw: float = 0.0
	var side: float = 1.0
	var land0: int = m.land_count
	for i: int in HOP_TICKS:
		if strafe:
			yaw -= side * 2.0 * DT
		_set_input(Vector2(side if strafe else 0.0, -1.0 if fwd else 0.0), yaw, true, true)
		await _step()
		if m.land_count > land0:
			land0 = m.land_count
			side = -side
		if (i + 1) % 60 == 0:
			out.append(snappedf(_hspeed(), 0.01))
	return out


## The speed after 1 s in the air from `speed`, the view turning `turn` rad/s.
func _air(move: Vector2, speed: float, turn: float = 2.0) -> float:
	await _place(Vector3(FLOOR_X, 40.0, 60.0), Vector3(0, 0, -speed))
	var yaw: float = 0.0
	for i: int in 60:
		yaw -= turn * DT
		_set_input(move, yaw)
		await _step()
	return _hspeed()


## The speed after 1 s on the floor from a standstill.
func _ground(move: Vector2) -> float:
	await _place(Vector3(FLOOR_X, 0.05, 60.0))
	for i: int in 60:
		_set_input(move, 0.0)
		await _step()
	return _hspeed()
