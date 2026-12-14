extends Node
## Robot movement on the server (docs/decisions/2026-12-07-scrapyard-mode.md, "How robots find
## their way" and "Stacking"): a stand-in robot spawned at an edge gate walks the baked routes to a
## ground target across the map, to a room upstairs in the fire station, to the fire station's roof,
## and climbs the diner's wall to its roof (no stairs go there), then back down to the street; a
## heavy and a runner take the fire station's stairs and the diner's wall too.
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
var _doors: DoorSystem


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
	_piles()
	_arena = (load(SMALL_ARENA) as PackedScene).instantiate() as Arena
	add_child(_arena)
	for i: int in 4:
		await get_tree().physics_frame
	_nav = ScrapyardNav.new()
	add_child(_nav)
	_nav.bake(_arena)
	while not _nav.climbs_ready():
		await get_tree().physics_frame
		OS.delay_msec(1)  # headless frames fly by while the engine works
	var gates: Array[Vector3] = ScrapyardNav.gate_points(_arena, 3.0)
	_doors = DoorSystem.find(get_tree())
	_check(_doors != null and _doors.doors.size() > 0, "the arena has working doors (%d)" % (_doors.doors.size() if _doors != null else 0))
	var station: Building = _arena.get_node(^"Buildings/FireStation") as Building
	var diner: Building = _arena.get_node(^"Buildings/Diner") as Building
	var route: PackedVector3Array = station.stair_route()
	await _walk("ground", gates[0], gates[2])
	await _walk("indoor", gates[0], route[2])
	await _walk("fire station roof", gates[0], station.roof_exit())
	# A solid stretch of the diner's roof (its back corner has caved in), world point.
	var diner_roof: Vector3 = Vector3(-23.9, diner.roof_height(), 9.0)
	await _walk("diner roof (climb)", gates[0], diner_roof)
	await _walk("off the roof to the street", diner_roof + Vector3(0, 0.1, 0), gates[1])
	await _walk("heavy: fire station roof", gates[0], station.roof_exit(), HEAVY)
	await _walk("runner: diner roof (climb)", gates[3], diner_roof, RUNNER)
	await _through_a_door()


## Spawns a robot at `from`, sends it at `to` and runs the physics until it gets there.
func _walk(what: String, from: Vector3, to: Vector3, kind: RobotKind = STANDARD) -> void:
	var r: Robot = Robot.create(kind, _nav)
	r.doors = _doors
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
		_doors._rollback_tick(dt, 0, true)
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


## A shut ground-floor door with routes on both sides: a robot sent from one side to the other
## bumps it open (robots don't walk through door leaves) and gets there.
func _through_a_door() -> void:
	var picked: Door = null
	var a: Vector3
	var b: Vector3
	for d: Door in _doors.doors:
		var mid: Vector3 = d.global_position + d.global_basis.x * d.width * 0.5
		var pa: Vector3 = mid + d.global_basis.z * 2.5
		var pb: Vector3 = mid - d.global_basis.z * 2.5
		var ca: Vector3 = _nav.closest(pa)
		var cb: Vector3 = _nav.closest(pb)
		if mid.y < 1.0 and Vector2(ca.x - pa.x, ca.z - pa.z).length() < 0.4 and Vector2(cb.x - pb.x, cb.z - pb.z).length() < 0.4 				and absf(ca.y - cb.y) < 0.3 and _doors.door_target[d.index] == 0:
			picked = d
			a = ca
			b = cb
			break
	_check(picked != null, "door: a shut ground-floor door with routes both sides")
	if picked == null:
		return
	var r: Robot = Robot.create(STANDARD, _nav)
	_check(r.collision_mask & Door.L_DOOR != 0, "door: robots bump into door leaves")
	r.free()
	await _walk("door: through %s" % picked.name, a, b)
	_check(_doors.door_target[picked.index] != 0, "door: the robot opened it (%d)" % _doors.door_target[picked.index])


## Robots climbing the same stretch of wall make a pile: each climbs faster for every robot
## climbing below it there (up to RobotSwarm.PILE_MAX); a climber elsewhere, or a robot walking
## at the wall's foot, adds nothing.
func _piles() -> void:
	var climbers: Array[Robot] = []
	for h: float in [0.4, 1.4, 2.4, 3.4, 4.4, 5.4]:
		var r: Robot = Robot.create(STANDARD, null)
		r.position = Vector3(0.3 * h, h, 0)
		r.move_state = Robot.Move.CLIMB
		r.set("_wall_n", Vector3(0, 0, 1))
		climbers.append(r)
	var lone: Robot = Robot.create(STANDARD, null)
	lone.position = Vector3(20, 3, 0)
	lone.move_state = Robot.Move.CLIMB
	lone.set("_wall_n", Vector3(0, 0, 1))
	var walker: Robot = Robot.create(STANDARD, null)
	walker.position = Vector3(5, 0, 0)  # below the lone one? no: next to nobody
	var all: Array[Robot] = climbers.duplicate()
	all.append(lone)
	all.append(walker)
	RobotSwarm.pile(all)
	var step: float = STANDARD.climb_speed * RobotSwarm.PILE_STEP
	_check(is_zero_approx(climbers[0].climb_bonus), "pile: the bottom climber gets nothing (%.2f)" % climbers[0].climb_bonus)
	_check(is_equal_approx(climbers[1].climb_bonus, step), "pile: one below: +%.2f m/s (%.2f)" % [step, climbers[1].climb_bonus])
	_check(is_equal_approx(climbers[2].climb_bonus, step * 2.0), "pile: two below: twice that (%.2f)" % climbers[2].climb_bonus)
	_check(is_equal_approx(climbers[5].climb_bonus, step * RobotSwarm.PILE_MAX), "pile: capped at %d below (%.2f)" % [RobotSwarm.PILE_MAX, climbers[5].climb_bonus])
	_check(is_zero_approx(lone.climb_bonus) and is_zero_approx(walker.climb_bonus), "pile: a lone climber and a walker get nothing")
	climbers[3].move_state = Robot.Move.WALK
	RobotSwarm.pile(all)
	_check(is_zero_approx(climbers[3].climb_bonus), "pile: a robot that stops climbing loses it")
	for r: Robot in all:
		r.free()
