extends MoveTestBase
## Wall runs only start off a wall at your side, and never off small objects.
## A flat floor, a tall flat wall, and the street props in a row. Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/wallrun_rules_check.tscn
## (a) Side rule: airborne beside the wall, moving along it at wall-run speed with the move keys
##     pointed along the wall, facing in various directions: a run starts with the wall at your side
##     or up to wallrun_side_max_deg off it, never with it in front of or behind you.
## (b) Small objects: the same side-on run past each small street prop never starts a run (the
##     props under 3 m tall or 2 m wide carry the no-wallrun flag); the billboard and welcome sign
##     (tall, wide) still start one.
## (c) Indoors: the same run under a building floor / roof (L_FLOOR) 3 m above never starts;
##     under a 1.2 m eave outside it still does.
## (d) Head-on: a run into a box sticking out of the wall stops dead and drops beside the wall,
##     never turned away from it.
## (e) Gap: a run along a wall that ends at a doorway-wide gap (the wall beside you is gone) carries
##     on parallel to the wall, never drifting into the gap, so the next wall piece's edge never
##     catches you and throws you away from the wall.

const WALL_FACE_X: float = -10.0  ## the wall's face; its normal is +X
const START_SPEED: float = 8.0
const TICKS: int = 40
## [prop, expect a run]
const PROPS: Array[Array] = [
	["planter", false], ["fountain", false], ["car_a", false], ["car_b", false], ["car_c", false], ["car_wreck", false], ["car_wreck_b", false], ["car_wreck_c", false],
	["bus_stop", false], ["street_lamp", false], ["traffic_signal", false], ["bench", false], ["bench_b", false],
	["tree", false], ["tree_b", false], ["tree_c", false], ["rock", false], ["news_box", false],
	["billboard", true], ["welcome_sign", true],
]
const PROP_ROW_X: float = 20.0
const PROP_SPACING: float = 18.0
const GAP_Z: float = 200.0  ## (e): the first wall piece ends here...
const GAP_W: float = 1.2  ## ...and the next starts this far on (a doorway)


func _ready() -> void:
	get_tree().create_timer(120.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	var ground: CSGBox3D = _box("Ground", Vector3(0, -0.5, 0), Vector3(400, 1, 400), Motor.L_SOLID)
	add_child(ground)
	add_child(_box("Wall", Vector3(WALL_FACE_X - 0.5, 15, 0), Vector3(1, 30, 80), Motor.L_WALL))
	add_child(_box("IndoorWall", Vector3(WALL_FACE_X - 0.5, 15, 100), Vector3(1, 30, 80), Motor.L_WALL))
	add_child(_box("IndoorCeiling", Vector3(WALL_FACE_X + 5.0, 6.0, 100), Vector3(10, 0.5, 80), Motor.L_FLOOR))
	add_child(_box("HitWall", Vector3(WALL_FACE_X - 0.5, 15, -100), Vector3(1, 30, 80), Motor.L_WALL))
	add_child(_box("Eave", Vector3(WALL_FACE_X + 0.6, 5.0, -125), Vector3(1.2, 0.3, 30), Motor.L_FLOOR))
	add_child(_box("HitBox", Vector3(WALL_FACE_X + 0.5, 2.5, -90), Vector3(1, 3, 1), Motor.L_WALL))
	add_child(_box("GapWallA", Vector3(WALL_FACE_X - 0.5, 15, GAP_Z - 15.0), Vector3(1, 30, 30), Motor.L_WALL))
	add_child(_box("GapWallB", Vector3(WALL_FACE_X - 0.5, 15, GAP_Z + GAP_W + 15.0), Vector3(1, 30, 30), Motor.L_WALL))
	var props: Array[Node3D] = []
	for i: int in PROPS.size():
		var scene: PackedScene = load("res://props/street/%s.tscn" % PROPS[i][0]) as PackedScene
		var n: Node3D = scene.instantiate() as Node3D
		n.position = Vector3(PROP_ROW_X, 0, -120.0 + float(i) * PROP_SPACING)
		add_child(n)
		props.append(n)
	_p = PLAYER_SCENE.instantiate() as Player
	add_child(_p)
	await get_tree().physics_frame
	await get_tree().physics_frame
	await _side_rule()
	for i: int in PROPS.size():
		await _prop_run(props[i], PROPS[i][0], PROPS[i][1])
	var indoors: bool = await _run_along(Vector3(WALL_FACE_X + 0.6, 2.0, 80.0), Vector3.BACK, Vector3.BACK)
	_check(not indoors, "(c) under a building floor: no run")
	var eave: bool = await _run_along(Vector3(WALL_FACE_X + 0.6, 2.0, -130.0), Vector3.BACK, Vector3.BACK)
	_check(eave, "(c) under a 1.2 m eave outside: run starts")
	var outdoors: bool = await _run_along(Vector3(WALL_FACE_X + 0.6, 2.0, -30.0), Vector3.BACK, Vector3.BACK)
	_check(outdoors, "(c) same run in the open: run starts")
	await _head_on()
	await _gap()
	_finish()


func _box(n: String, pos: Vector3, size: Vector3, layer: int) -> CSGBox3D:
	var b: CSGBox3D = CSGBox3D.new()
	b.name = n
	b.size = size
	b.position = pos
	b.use_collision = true
	b.collision_layer = layer
	return b


# --- (a) side rule -------------------------------------------------------------------------------

func _side_rule() -> void:
	var max_deg: float = _p.motor.tuning.wallrun_side_max_deg
	# Angle of your facing away from "along the wall" (+Z), turned toward the wall (-X) for positive.
	var cases: Array[Array] = [
		["wall at your side (facing along it)", 0.0, true],
		["wall 30 deg off your side, ahead of you", 30.0, true],
		["wall 30 deg off your side, behind you", -30.0, true],
		["wall %.0f deg off your side (just inside)" % (max_deg - 3.0), max_deg - 3.0, true],
		["wall %.0f deg off your side (just outside)" % (max_deg + 3.0), max_deg + 3.0, false],
		["wall 60 deg off your side", 60.0, false],
		["wall straight in front of you", 90.0, false],
		["wall straight behind you", -90.0, false],
		["wall behind you at 120 deg", -120.0, false],
	]
	for c: Array in cases:
		var a: float = deg_to_rad(c[1])
		var facing: Vector3 = Vector3(-sin(a), 0, cos(a))  # +Z turned toward -X by a
		var ran: bool = await _run_along(Vector3(WALL_FACE_X + _p.motor.tuning.radius + 0.22, 2.0, -30.0), Vector3.BACK, facing)
		_check(ran == c[2], "(a) %s: %s" % [c[0], "run starts" if c[2] else "no run"])


# --- (b) small objects ---------------------------------------------------------------------------

func _prop_run(prop: Node3D, prop_name: String, expect: bool) -> void:
	var bodies: Array[Node] = prop.find_children("*", "StaticBody3D", true, false)
	bodies = bodies.filter(func(b: Node) -> bool: return (b as StaticBody3D).collision_layer != Motor.L_SHOT)
	_check(bodies.size() == 1, "(b) %s has one collision body" % prop_name)
	if bodies.is_empty():
		return
	var body: StaticBody3D = bodies[0] as StaticBody3D
	_check(body.has_meta("no_wallrun") != expect, "(b) %s %s the no-wallrun flag" % [prop_name, "lacks" if expect else "carries"])
	var box: AABB = _world_aabb(body)
	# Run along its longer horizontal side, beside the face across its shorter one.
	var along_x: bool = box.size.x >= box.size.z
	var dir: Vector3 = Vector3.RIGHT if along_x else Vector3.BACK
	var start: Vector3
	var mid_h: float = box.position.y + box.size.y * 0.5
	var h: float = clampf(mid_h - 1.0, 0.3, 4.0)
	if along_x:
		start = Vector3(box.position.x - 2.5, h, box.position.z - 0.6)
	else:
		start = Vector3(box.position.x + box.size.x + 0.6, h, box.position.z - 2.5)
	var ran: bool = await _run_along(start, dir, dir)
	_check(ran == expect, "(b) %s (%.1f x %.1f x %.1f m): %s" % [prop_name, box.size.x, box.size.y, box.size.z, "run starts" if expect else "no run"])


func _world_aabb(body: StaticBody3D) -> AABB:
	var out: AABB = AABB()
	var first: bool = true
	for c: Node in body.get_children():
		var cs: CollisionShape3D = c as CollisionShape3D
		if cs == null or cs.shape == null:
			continue
		var bb: AABB = cs.global_transform * cs.shape.get_debug_mesh().get_aabb()
		out = bb if first else out.merge(bb)
		first = false
	return out


# --- (d) head-on ---------------------------------------------------------------------------------

func _head_on() -> void:
	var started: bool = await _run_along(Vector3(WALL_FACE_X + 0.6, 2.0, -97.0), Vector3.BACK, Vector3.BACK)
	_check(started, "(d) run starts before the box")
	var stopped: bool = false
	var away: float = 0.0
	for i: int in 60:
		_set_input(Vector2(0, -1), PI)  # facing and running along +Z
		await _step()
		away = maxf(away, _p.velocity.x)
		if not _p.motor.wallrunning:
			stopped = _hspeed() < 0.01
			break
	_check(stopped, "(d) hitting the box ends the run at zero speed (%.3f m/s)" % _hspeed())
	_check(away < 0.5, "(d) never turned away from the wall (%.3f m/s out)" % away)
	_check(_p.global_position.z < -90.5, "(d) stopped short of the box (z %.2f)" % _p.global_position.z)


# --- (e) gap ------------------------------------------------------------------------------------

func _gap() -> void:
	var started: bool = await _run_along(Vector3(WALL_FACE_X + 0.6, 2.0, GAP_Z - 6.0), Vector3.BACK, Vector3.BACK)
	_check(started, "(e) run starts before the gap")
	var ended_at: float = INF
	var away: float = 0.0
	var nearest: float = INF
	for i: int in 60:
		_set_input(Vector2(0, -1), PI)  # facing and running along +Z
		await _step()
		if _p.motor.wallrunning:
			continue
		if ended_at == INF:
			ended_at = _p.global_position.z
		away = maxf(away, _p.velocity.x)
		nearest = minf(nearest, _p.global_position.x - WALL_FACE_X)
		if _p.global_position.z > GAP_Z + GAP_W + 3.0 or _p.motor.contact_floor:
			break
	_check(ended_at > GAP_Z - 0.5 and ended_at < GAP_Z + GAP_W, "(e) the run ends at the gap (z %.2f)" % ended_at)
	_check(nearest > _p.motor.tuning.radius - 0.02, "(e) never drifted into the gap (%.3f m from the wall's plane)" % nearest)
	_check(away < 0.5, "(e) the next wall piece never throws you off (%.3f m/s out)" % away)


# --- helpers -------------------------------------------------------------------------------------

## Airborne at `start`, moving along `dir` at wall-run speed with the move keys pointed along
## `dir`, facing `facing`. True if a wall run starts within TICKS.
func _run_along(start: Vector3, dir: Vector3, facing: Vector3) -> bool:
	var yaw: float = atan2(-facing.x, -facing.z)
	await _place(start, dir * START_SPEED + Vector3(0, 2, 0), yaw)
	var b: Basis = Basis(Vector3.UP, yaw)
	var move: Vector2 = Vector2(dir.dot(b.x), dir.dot(b.z))
	for i: int in TICKS:
		_set_input(move, yaw)
		await _step()
		if _p.motor.wallrunning:
			return true
	return false
