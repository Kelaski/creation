extends Node
## Robot movement on the server (docs/decisions/2026-12-07-scrapyard-mode.md, "How robots find
## their way" and "Stacking"): a stand-in robot spawned at an edge gate walks the baked routes to a
## ground target across the map, to a room upstairs in the school, to the school's roof, and climbs
## the arcade's wall to its roof (no stairs go there), then back down to the street; a heavy and a
## runner take the school's stairs and the arcade's wall too.
##   tests/tools/run_headless.sh robot_move_check
## Exits 0 on a pass.

const SMALL_ARENA: String = "res://maps/arena_small_01.tscn"
const STANDARD: RobotKind = preload("res://modes/scrapyard/standard.tres")
## A target counts as reached within this horizontal distance and height difference (m).
const REACH_XZ: float = 1.5
const REACH_Y: float = 1.0
const RUN_S: float = 30.0
const HEAVY: RobotKind = preload("res://modes/scrapyard/heavy.tres")
const RUNNER: RobotKind = preload("res://modes/scrapyard/runner.tres")

var _failed: int = 0
var _arena: Arena
var _nav: ScrapyardNav


func _ready() -> void:
	get_tree().create_timer(300.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	await _run()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _run() -> void:
	_arena = (load(SMALL_ARENA) as PackedScene).instantiate() as Arena
	add_child(_arena)
	for i: int in 4:
		await get_tree().physics_frame
	_nav = ScrapyardNav.new()
	add_child(_nav)
	_nav.bake(_arena)
	while not _nav.is_ready():
		await get_tree().physics_frame
	var gates: Array[Vector3] = ScrapyardNav.gate_points(_arena, 3.0)
	var school: Building = _arena.get_node(^"Buildings/School") as Building
	var arcade: Building = _arena.get_node(^"Buildings/Arcade") as Building
	var route: PackedVector3Array = school.stair_route()
	await _walk("ground", gates[0], gates[2])
	await _walk("indoor", gates[0], route[2])
	await _walk("school roof", gates[0], school.roof_exit())
	# A solid stretch of the arcade's roof (its middle is a skylight void), world point.
	var arcade_roof: Vector3 = Vector3(32.0, arcade.roof_height(), 11.0)
	await _walk("arcade roof (climb)", gates[0], arcade_roof)
	await _walk("off the roof to the street", arcade_roof + Vector3(0, 0.1, 0), gates[1])
	await _walk("heavy: school roof", gates[0], school.roof_exit(), HEAVY)
	await _walk("runner: arcade roof (climb)", gates[3], arcade_roof, RUNNER)


## Spawns a robot at `from`, sends it at `to` and runs the physics until it gets there.
func _walk(what: String, from: Vector3, to: Vector3, kind: RobotKind = STANDARD) -> void:
	var r: Robot = Robot.create(kind, _nav)
	add_child(r)
	r.global_position = from + Vector3(0, 0.1, 0)
	r.target = to
	var t: float = 0.0
	var dt: float = 1.0 / 60.0
	var climbed: bool = false
	var reached: bool = false
	while t < RUN_S:
		await get_tree().physics_frame
		r.tick(dt)
		climbed = climbed or r.move_state == Robot.Move.CLIMB
		t += dt
		if OS.has_environment("ROBOT_TRACE") and fmod(t, 1.0) < dt:
			var pp: PackedVector3Array = r.get("_path")
			var pi: int = r.get("_path_i")
			var cols: Array[Vector3] = []
			for ci: int in r.get_slide_collision_count():
				cols.append(r.get_slide_collision(ci).get_normal())
			print("TRACE %s t=%.0f at %s %s path=%d/%d short=%s next=%s cols=%s" % [what, t, r.global_position, Robot.Move.keys()[r.move_state], pi, pp.size(), r.get("_path_short"), pp[pi] if pi < pp.size() else Vector3.INF, cols])
		var d: Vector3 = r.global_position - to
		if Vector2(d.x, d.z).length() < REACH_XZ and absf(d.y) < REACH_Y:
			reached = true
			break
	_check(reached, "%s: from %s reaches %s in %.1f s (at %s, %s)" % [what, from, to, t, r.global_position, Robot.Move.keys()[r.move_state]])
	if what.contains("climb"):
		_check(climbed, "%s: it climbed a wall" % what)
	r.queue_free()
	await get_tree().physics_frame
