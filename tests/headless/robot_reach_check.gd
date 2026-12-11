extends Node
## Robots get to a player who stands still, anywhere on the small map (docs/decisions/2026-12-07-
## scrapyard-mode.md, "Smarter robots", "Wall climbing"): from the gates to every spot players can
## spawn on (streets, rooms, upper floors, every roof), and from every gate to a roof only climbs lead to, a
## robot comes close enough to hit within RUN_S. All of them walk at once (robots don't block each
## other) through the same doors, so leaves stand open in their way too.
##   tests/tools/run_headless.sh robot_reach_check
## Exits 0 on a pass. REACH_SEED picks another run of the robots' side-steps.

const Places := preload("res://tests/headless/robot_places.gd")
const SMALL_ARENA: String = "res://maps/arena_small_01.tscn"
const STANDARD: RobotKind = preload("res://modes/scrapyard/standard.tres")
const RUN_S: float = 40.0
## Robots sent up that building's walls, and how long they get from the gate: a robot that fumbles at the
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
	nav.routes_per_frame = 30  # far more robots than a match has
	nav.bake(arena)
	while not nav.climbs_ready():
		await get_tree().physics_frame
		OS.delay_msec(1)  # headless frames fly by while the engine works
	var doors: DoorSystem = DoorSystem.find(get_tree())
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
	var climbed: Dictionary = Places.new(arena, nav).climb_roof()
	_check(not climbed.is_empty(), "the map has a roof only climbs lead to")
	if climbed.is_empty():
		return
	var roof: Vector3 = climbed["at"]
	for k: int in ROOF_ROBOTS:
		var r: Robot = Robot.create(STANDARD, nav)
		r.id = k
		r.doors = doors
		add_child(r)
		var spread: Vector3 = Vector3(randf_range(-1.0, 1.0), 0.0, randf_range(-1.0, 1.0)) * ScrapyardMatch.GATE_SPREAD
		r.global_position = gates[k % gates.size()] + spread + Vector3.UP * 0.1
		r.target = roof
		walkers.append(r)
		names.append("gate %d to the roof of %s" % [k % gates.size(), (climbed["building"] as Building).name])
		took.append(-1.0)
		within.append(ROOF_S)
	for k: int in field.size():
		var r: Robot = Robot.create(STANDARD, nav)
		r.id = k
		r.doors = doors
		add_child(r)
		r.global_position = gates[k % gates.size()] + Vector3.UP * 0.1
		r.target = field[k]
		walkers.append(r)
		names.append("gate %d to spawn %.1v" % [k % gates.size(), field[k]])
		took.append(-1.0)
		within.append(RUN_S)
	_check(walkers.size() > gates.size() * 4, "robots for every gate and place (%d)" % walkers.size())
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
	var slowest: float = took.max()
	_check(Robot.rescued == 0, "none falls out of the world on the way (%d)" % Robot.rescued)
	_check(left == 0, "all %d get there, the slowest in %.1f s (%d don't)" % [walkers.size(), slowest, left])
	for i: int in walkers.size():
		var r: Robot = walkers[i]
		_check(took[i] >= 0.0 and took[i] <= within[i], "%s: in reach after %.1f s (at %s, %s, route %d of %d, short %s)" % [names[i], took[i], r.global_position, Robot.Move.keys()[r.move_state], r._path_i, r._path.size(), r._path_short])
