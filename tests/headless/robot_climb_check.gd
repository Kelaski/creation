extends Node
## Scrapyard's robots on walls (docs/decisions/2026-12-07-scrapyard-mode.md, "Smarter robots", "Wall
## climbing"), on the small arena: a robot takes the stairs where they are shorter and the wall where
## that is, every kind climbs (the heavy slowest), a group sent at one roof comes over several of its
## sides, and a robot on a roof drops onto a player below. Every climb found ends on the mesh.
##   tests/tools/run_headless.sh robot_climb_check
## Exits 0 on a pass.

const SMALL_ARENA: String = "res://maps/arena_small_01.tscn"
const DT: float = 1.0 / 60.0
const GROUP: int = 12

var _failed: int = 0
var _nav: ScrapyardNav
var _doors: DoorSystem


func _ready() -> void:
	get_tree().create_timer(200.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	seed(1)
	await _run()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _robot(kind: StringName, at: Vector3, to: Vector3, id: int = 0) -> Robot:
	var r: Robot = Robot.create(RobotSwarm.KINDS[kind], _nav)
	r.id = id
	r.doors = _doors
	add_child(r)
	r.global_position = at + Vector3.UP * 0.1
	r.target = to
	return r


func _near(r: Robot) -> bool:
	var d: Vector3 = r.target - r.global_position
	return Vector2(d.x, d.z).length() <= r.kind.reach and d.y + ScrapyardMatch.PLAYER_HEIGHT > 0.0 and d.y < r.kind.height


## Runs `robots` until all are in reach of their targets or `s` seconds are up. Per robot: [seconds
## (-1: never), seconds climbing, meters fallen at most at a stretch, the walls climbed].
func _go(robots: Array[Robot], s: float) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for r: Robot in robots:
		out.append({"took": -1.0, "climbing": 0.0, "fell": 0.0, "walls": [], "top": r.global_position.y, "end": Robot.Move.WALK})
	var t: float = 0.0
	while t < s and out.any(func(o: Dictionary) -> bool: return o["took"] < 0.0):
		await get_tree().physics_frame
		t += DT
		for i: int in robots.size():
			var r: Robot = robots[i]
			var o: Dictionary = out[i]
			if o["took"] >= 0.0:
				continue
			r.tick(DT)
			if r.move_state == Robot.Move.CLIMB:
				o["climbing"] += DT
				var side: Vector3i = Vector3i(r.wall_normal().round())
				if not side in o["walls"]:
					(o["walls"] as Array).append(side)
			if r.move_state != Robot.Move.FALL:
				o["top"] = r.global_position.y
			o["fell"] = maxf(o["fell"], float(o["top"]) - r.global_position.y)
			if _near(r):
				o["took"] = t
				o["end"] = r.move_state
		_doors._rollback_tick(DT, 0, true)
	for r: Robot in robots:
		r.queue_free()
	return out


func _run() -> void:
	var arena: Arena = (load(SMALL_ARENA) as PackedScene).instantiate() as Arena
	add_child(arena)
	for i: int in 4:
		await get_tree().physics_frame
	# However slow the computer, the first wave waits for the climbs: here the break is over long
	# before they are all found.
	var m: ScrapyardMatch = ScrapyardMatch.new()
	m.arena = arena
	m.first_break_seconds = 0.2
	m.players = func() -> Dictionary: return {1: Vector3(0, 0, -17)}
	add_child(m)
	_nav = m.nav
	_nav.climb_work_ms = 1.0  # as on a much slower computer
	var longest: float = 0.0
	var began: int = Time.get_ticks_usec()
	m.start()
	var bake_ms: float = (Time.get_ticks_usec() - began) / 1000.0
	_nav.set_physics_process(false)  # stepped here, to time it
	var frames: int = 0
	var early: int = 0
	while not _nav.climbs_ready():
		await get_tree().physics_frame
		OS.delay_msec(1)  # headless frames fly by while the engine works
		frames += 1
		early += int(m.phase == ScrapyardMatch.Phase.WAVE and not _nav.climbs_ready())
		began = Time.get_ticks_usec()
		_nav._physics_process(DT)
		longest = maxf(longest, (Time.get_ticks_usec() - began) / 1000.0)
	_check(frames * DT > m.first_break_seconds, "the search outlasts this break (%d steps; the bake %.0f ms)" % [frames, bake_ms])
	_check(longest < bake_ms * 0.5, "no step of it holds the game up (the longest %.1f ms)" % longest)
	_check(early == 0, "the first wave never starts before the climbs are found (%d steps early)" % early)
	for i: int in 30:
		await get_tree().physics_frame
	_check(m.phase == ScrapyardMatch.Phase.WAVE and m.wave == 1, "...and starts once they are")
	m.set_physics_process(false)
	m.swarm.clear()
	_check(_nav.climb_count() > 1500, "all the climbs that start where robots get to are kept (%d)" % _nav.climb_count())
	_doors = DoorSystem.find(get_tree())
	var gates: Array[Vector3] = ScrapyardNav.gate_points(arena, ScrapyardMatch.GATE_INSET)
	var school: Building = arena.get_node(^"Buildings/School") as Building
	var arcade: Building = arena.get_node(^"Buildings/Arcade") as Building
	var arcade_roof: Vector3 = Vector3(32.0, arcade.roof_height(), 11.0)

	# The school's roof has stairs: from inside by the stairs they are the short way; from the street
	# at the far side the wall is.
	var stairs: PackedVector3Array = school.stair_route()
	var up: ScrapyardNav.Route = _nav.route(stairs[0], school.roof_exit())
	_check(up.climbs.is_empty(), "at the foot of the school's stairs: it takes the stairs (%d climbs)" % up.climbs.size())
	var shorter: int = 0
	var longer: int = 0
	for g: Vector3 in gates:
		for roof: Vector3 in [school.roof_exit() + Vector3(8, 0, 4), school.roof_exit(), Vector3(8, 8, -28)]:
			var best: ScrapyardNav.Route = _nav.route(g, roof)
			var foot: PackedVector3Array = _nav.path(g, roof)
			if foot.is_empty() or foot[-1].distance_to(roof) > 1.5 or best.climbs.is_empty():
				continue
			var walk: float = 0.0
			for i: int in foot.size() - 1:
				walk += foot[i].distance_to(foot[i + 1])
			shorter += int(best.cost <= walk + 0.5)
			longer += int(best.cost > walk + 0.5)
	_check(shorter > 0 and longer == 0, "from the gates: it climbs only where that is shorter than the stairs (%d, %d longer)" % [shorter, longer])

	# Every kind climbs, the heavy slowest.
	var took: Dictionary = {}
	for kind: StringName in RobotSwarm.KINDS:
		var one: Array[Robot] = [_robot(kind, gates[3], arcade_roof)]
		var o: Dictionary = (await _go(one, 40.0))[0]
		_check(o["took"] > 0.0 and o["climbing"] > 1.0, "%s: up the arcade's wall (%.1f s, %.1f s of it climbing)" % [kind, o["took"], o["climbing"]])
		took[kind] = o["climbing"]
	_check(took[&"heavy"] > took[&"standard"] and took[&"standard"] > took[&"runner"], "the heavy climbs slowest, the runner fastest (%s)" % took)

	# A group from one gate at one roof: over several sides.
	var group: Array[Robot] = []
	for i: int in GROUP:
		group.append(_robot(&"standard", gates[3] + Vector3(0, 0, (i - GROUP * 0.5) * 0.4), arcade_roof, i + 1))
	var sides: Dictionary = {}
	var arrived: int = 0
	for o: Dictionary in await _go(group, 40.0):
		arrived += int(o["took"] > 0.0)
		for w: Vector3i in o["walls"]:
			sides[w] = int(sides.get(w, 0)) + 1
	_check(arrived == GROUP, "a group of %d sent at the arcade's roof: all get there (%d)" % [GROUP, arrived])
	_check(sides.size() >= 2, "...up walls facing %d ways (%s)" % [sides.size(), sides])

	# On a roof with the player below: it drops on them instead of going round.
	for below: Vector3 in [Vector3(36.5, 0.05, 10.0), Vector3(29.5, 0.05, 14.5)]:
		var r: Robot = _robot(&"standard", arcade_roof, below)
		var o: Dictionary = (await _go([r] as Array[Robot], 15.0))[0]
		_check(o["took"] > 0.0 and o["took"] < 5.0, "a player below the roof at %.1v: on them in %.1f s" % [below, o["took"]])
		_check(o["fell"] > 4.0, "...by dropping %.1f m" % o["fell"])

	# Over a heap of rubble to a player on the ground: it finishes the climb it began.
	var over: Robot = _robot(&"standard", Vector3(1.71, 0.0, 32.85), Vector3(18, 0, 30))
	var oo: Dictionary = (await _go([over] as Array[Robot], 12.0))[0]
	_check(oo["took"] > 0.0, "from beside the rubble to a player on the ground: there in %.1f s" % oo["took"])

	# A player who comes down while it climbs after them: it lets go.
	var up_there: Robot = _robot(&"standard", gates[3], arcade_roof)
	var t: float = 0.0
	while t < 20.0 and (not up_there.on_climb() or up_there.global_position.y < 3.0):
		await get_tree().physics_frame
		t += DT
		up_there.tick(DT)
	up_there.target = Vector3(36.5, 0.05, 0.0)
	up_there.tick(DT)
	_check(t < 20.0 and not up_there.on_climb(), "its player jumps down while it climbs: it lets go")
	up_there.queue_free()
