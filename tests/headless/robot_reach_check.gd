extends Node
## Robots get to a player who stands still (docs/decisions/2026-12-07-scrapyard-mode.md, "How robots
## find their way"): from the gates to every spot of the small arena's spawn field that a route
## reaches on foot (streets, rooms, upper floors, the roofs with stairs), and from every gate to the
## arcade's roof (a climb), a robot comes close enough to hit within RUN_S. All of them walk at once
## (robots don't block each other) through the same doors, so leaves stand open in their way too.
## Places only a climb reaches are counted (INFO), not judged.
##   tests/tools/run_headless.sh robot_reach_check
## Exits 0 on a pass. REACH_SEED picks another run of the robots' side-steps.

const SMALL_ARENA: String = "res://maps/arena_small_01.tscn"
const STANDARD: RobotKind = preload("res://modes/scrapyard/standard.tres")
const RUN_S: float = 60.0
## Robots sent up the arcade's wall, and how long they get from the gate: a robot that fumbles at the
## wall's foot takes far longer.
const ROOF_ROBOTS: int = 24
const ROOF_S: float = 25.0

var _failed: int = 0


func _ready() -> void:
	get_tree().create_timer(600.0).timeout.connect(func() -> void:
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
	seed(int(OS.get_environment("REACH_SEED")) if OS.has_environment("REACH_SEED") else 1)
	var arena: Arena = (load(SMALL_ARENA) as PackedScene).instantiate() as Arena
	add_child(arena)
	for i: int in 4:
		await get_tree().physics_frame
	var nav: ScrapyardNav = ScrapyardNav.new()
	add_child(nav)
	nav.bake(arena)
	while not nav.is_ready():
		await get_tree().physics_frame
	var doors: DoorSystem = DoorSystem.find(get_tree())
	var arcade: Building = arena.get_node(^"Buildings/Arcade") as Building
	var marks: Array[Vector3] = []
	for m: Node in arena.get_node(^"Spawns").get_children():
		if m is Marker3D:
			marks.append((m as Marker3D).global_position)
	var field: Array[Vector3] = SpawnField.build(arena.get_world_3d().direct_space_state, arena.global_position, arena.map_radius(), marks)
	var gates: Array[Vector3] = ScrapyardNav.gate_points(arena, ScrapyardMatch.GATE_INSET)
	var walkers: Array[Robot] = []
	var names: Array[String] = []
	var took: Array[float] = []
	var within: Array[float] = []
	var roof: Vector3 = Vector3(32.0, arcade.roof_height(), 11.5)
	for k: int in ROOF_ROBOTS:
		var r: Robot = Robot.create(STANDARD, nav)
		r.doors = doors
		add_child(r)
		var spread: Vector3 = Vector3(randf_range(-1.0, 1.0), 0.0, randf_range(-1.0, 1.0)) * ScrapyardMatch.GATE_SPREAD
		r.global_position = gates[k % gates.size()] + spread + Vector3.UP * 0.1
		r.target = roof
		walkers.append(r)
		names.append("gate %d to the arcade's roof" % (k % gates.size()))
		took.append(-1.0)
		within.append(ROOF_S)
	var climbs: int = 0
	for k: int in field.size():
		var route: PackedVector3Array = nav.path(gates[k % gates.size()], field[k])
		if route.is_empty() or route[-1].distance_to(field[k]) > Robot.REPATH_MOVE:
			climbs += 1
			continue
		var r: Robot = Robot.create(STANDARD, nav)
		r.doors = doors
		add_child(r)
		r.global_position = gates[k % gates.size()] + Vector3.UP * 0.1
		r.target = field[k]
		walkers.append(r)
		names.append("gate %d to spawn %.1v" % [k % gates.size(), field[k]])
		took.append(-1.0)
		within.append(RUN_S)
	_check(walkers.size() > gates.size() * 4, "robots for every gate and place (%d)" % walkers.size())
	print("INFO %d spawn spots on foot, %d only by a climb" % [field.size() - climbs, climbs])
	var dt: float = 1.0 / 60.0
	var t: float = 0.0
	var left: int = walkers.size()
	while t < RUN_S and left > 0:
		await get_tree().physics_frame
		t += dt
		for i: int in walkers.size():
			if took[i] >= 0.0:
				continue
			var r: Robot = walkers[i]
			r.tick(dt)
			var d: Vector3 = r.target - r.global_position
			if Vector2(d.x, d.z).length() <= r.kind.reach and d.y + ScrapyardMatch.PLAYER_HEIGHT > 0.0 and d.y < r.kind.height:
				took[i] = t
				left -= 1
		doors._rollback_tick(dt, 0, true)
	for i: int in walkers.size():
		var r: Robot = walkers[i]
		_check(took[i] >= 0.0 and took[i] <= within[i], "%s: in reach after %.1f s (at %s, %s, route %d of %d, short %s)" % [names[i], took[i], r.global_position, Robot.Move.keys()[r.move_state], r._path_i, r._path.size(), r._path_short])

