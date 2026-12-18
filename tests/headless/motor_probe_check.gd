extends MoveTestBase
## MotorProbe's world queries, which run for every player on every tick and every replayed one:
##   godot --headless --path . res://tests/headless/motor_probe_check.tscn
## (a) Each answers right when a hit, a miss and a hit follow each other: the query and result objects
##     are kept between calls, and the engine leaves a result as it was on a miss.
## (b) None of them creates an object (a new query per ray cost more than the ray).

const WALL_X: float = 0.6  ## the wall's face beside the player
const LEDGE_TOP: float = 1.2
const FAR: Vector3 = Vector3(60, 0, 60)  ## open floor, nothing near


func _ready() -> void:
	get_tree().create_timer(60.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	_box(Vector3(0, -0.5, 0), Vector3(200, 1, 200), Motor.L_SOLID)
	_box(Vector3(WALL_X + 0.5, 5, 0), Vector3(1, 10, 10), Motor.L_WALL)
	_box(Vector3(0, LEDGE_TOP * 0.5, 20), Vector3(4, LEDGE_TOP, 2), Motor.L_WALL)
	_box(Vector3(0, LEDGE_TOP * 0.5, -20), Vector3(4, LEDGE_TOP, 2), Motor.L_WALL)
	_box(Vector3(0, LEDGE_TOP + 1.0, -20), Vector3(4, 0.2, 2), Motor.L_WALL)  # no room on this one
	_box(Vector3(-20, 1.5, 0), Vector3(4, 0.2, 4), Motor.L_WALL)  # too low to stand under
	_box(Vector3(-40, 0.1, 0), Vector3(2, 0.2, 2), Motor.L_BOUNCE)
	_box(Vector3(-60 + WALL_X + 0.5, 5, 0), Vector3(1, 10, 10), Motor.L_SOLID).set_meta(MotorProbe.NO_WALLRUN_META, true)
	_p = PLAYER_SCENE.instantiate() as Player
	add_child(_p)
	await get_tree().physics_frame
	await get_tree().physics_frame
	_answers()
	_no_new_objects()
	_finish()


func _answers() -> void:
	var probe: MotorProbe = _p.motor.probe()
	var up1: Vector3 = Vector3(0, 1, 0)
	for round_: int in 2:  # twice: the second round starts from the first one's leftovers
		_p.global_position = Vector3.ZERO
		_check(probe.side_wall(Vector3.RIGHT).is_equal_approx(Vector3.LEFT), "a wall to the right is found, facing you")
		_check(probe.side_wall(Vector3.LEFT).is_equal_approx(Vector3.LEFT), "and the same wall on your left")
		_check(probe.ray_hits(up1, Vector3.RIGHT * 2.0), "a ray into the wall hits")
		_check(probe.ray_normal(up1, Vector3.RIGHT * 2.0).is_equal_approx(Vector3.LEFT), "and gives its normal")
		_check(not probe.ray_hits(up1, Vector3.LEFT * 2.0), "a ray away from it misses")
		_check(probe.ray_normal(up1, Vector3.LEFT * 2.0) == Vector3.ZERO, "and gives no normal")
		_check(probe.wall_runnable(Vector3.LEFT), "a plain wall can be run on")
		_check(not probe.wall_indoors(Vector3.LEFT, 4.0) and not probe.indoors(), "nothing overhead: outdoors")
		_p.global_position = Vector3(-60, 0, 0)
		_check(not probe.wall_runnable(Vector3.LEFT), "a small object's side can't")
		_p.global_position = FAR
		_check(probe.side_wall(Vector3.RIGHT) == Vector3.ZERO, "no wall beside you in the open")
		_check(absf(probe.mantle_height(Vector3.BACK, 2.0)) < 0.01, "in the open only the level floor counts (mantle_min is below your feet)")
		_check(probe.can_stand(), "room to stand in the open")
		_p.global_position = Vector3(0, 0, 19.0 - _p.motor.tuning.radius)
		_check(absf(probe.mantle_height(Vector3.BACK, 2.0) - LEDGE_TOP) < 0.01, "a ledge ahead gives its height")
		_p.global_position = Vector3(0, 0, -21.0 - _p.motor.tuning.radius)
		_check(probe.mantle_height(Vector3.BACK, 2.0) == -1.0, "a ledge without room to stand is none")
		_p.global_position = Vector3(-20, 0, 0)
		_check(not probe.can_stand(), "no standing up under a low roof")
		_p.global_position = Vector3(-40, 0.15, 0)
		_check(probe.bounce_pad_hit(Vector3.DOWN, DT) and absf(_p.global_position.y - 0.2) < 0.01, "landing on a bounce pad lifts you onto it")
		_p.global_position = FAR
		_check(not probe.bounce_pad_hit(Vector3.DOWN, DT), "no bounce pad in the open")


func _no_new_objects() -> void:
	var probe: MotorProbe = _p.motor.probe()
	var up1: Vector3 = Vector3(0, 1, 0)
	var asks: Dictionary[String, Callable] = {
		"side_wall": func() -> void: probe.side_wall(Vector3.RIGHT),
		"wall_runnable": func() -> void: probe.wall_runnable(Vector3.LEFT),
		"wall_indoors": func() -> void: probe.wall_indoors(Vector3.LEFT, 4.0),
		"mantle_height": func() -> void: probe.mantle_height(Vector3.BACK, 2.0),
		"window_vault": func() -> void: probe.window_vault(Vector3.BACK, Vector3.BACK, 45.0, 1.0, 0.3, 1.6, 60.0, 1.0, 2.5),
		"ray_hits": func() -> void: probe.ray_hits(up1, Vector3.RIGHT),
		"ray_normal": func() -> void: probe.ray_normal(up1, Vector3.RIGHT),
		"can_stand": func() -> void: probe.can_stand(),
		"bounce_pad_hit": func() -> void: probe.bounce_pad_hit(Vector3.DOWN, DT),
		"door ahead": func() -> void: _p.motor._door_ahead(),
	}
	_p.motor.hvel = Vector3(0, 0, 5)
	for at: Vector3 in [Vector3.ZERO, Vector3(0, 0, 19.0 - _p.motor.tuning.radius), FAR]:
		for what: String in asks:
			_p.global_position = at
			var before: int = _objects_made()
			asks[what].call()
			var made: int = _objects_made() - before - 1
			_check(made == 0, "%s at %s creates no object (made %d)" % [what, at, made])


func _box(pos: Vector3, size: Vector3, layer: int) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.collision_layer = layer
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	body.position = pos
	add_child(body)
	return body
