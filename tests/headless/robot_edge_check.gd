extends Node
## Scrapyard's robots never leave the world (docs/decisions/2026-12-07-scrapyard-mode.md, "Smarter
## robots"), whatever the small map has at its edge: walking, jumping aside and falling outwards all
## round, they stay inside the border players are held by; a robot without a route yet climbs
## nothing; and one that is below the floor all the same is put back on the routes, and counted.
##   tests/tools/run_headless.sh robot_edge_check
## Exits 0 on a pass.

const SMALL_ARENA: String = "res://maps/arena_small_01.tscn"
const DT: float = 1.0 / 60.0
const WAYS: int = 48

var _failed: int = 0
var _nav: ScrapyardNav


func _ready() -> void:
	get_tree().create_timer(120.0).timeout.connect(func() -> void:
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


func _robot(at: Vector3, to: Vector3) -> Robot:
	var r: Robot = Robot.create(RobotSwarm.KINDS[&"runner"], _nav)
	add_child(r)
	r.global_position = at
	r.target = to
	return r


func _run() -> void:
	var arena: Arena = (load(SMALL_ARENA) as PackedScene).instantiate() as Arena
	add_child(arena)
	for i: int in 4:
		await get_tree().physics_frame
	_nav = ScrapyardNav.new()
	add_child(_nav)
	_nav.bake(arena, ScrapyardNav.WORLD_MASK, false)
	var edge: float = ArenaBorder.for_world(arena.get_world_3d()).radius
	var mid: Vector3 = arena.global_position

	# Straight at a target far outside, jumping aside outwards, and falling outwards from high up.
	for how: String in ["walking", "jumping aside", "falling"]:
		var robots: Array[Robot] = []
		for i: int in WAYS:
			var out: Vector3 = Vector3.FORWARD.rotated(Vector3.UP, TAU * i / WAYS)
			var at: Vector3 = mid + out * (edge - 1.5) + Vector3.UP * (6.0 if how == "falling" else 0.3)
			var r: Robot = _robot(at, mid + out * (edge + 30.0))
			r._repath_t = 60.0  # straight on
			robots.append(r)
		var lowest: float = INF
		var furthest: float = 0.0
		for f: int in 180:
			await get_tree().physics_frame
			for i: int in robots.size():
				var r: Robot = robots[i]
				if how == "jumping aside" and f % 30 == 0:
					r.dodge.dir = Vector3.FORWARD.rotated(Vector3.UP, TAU * i / WAYS)
					r.dodge._t = r.tactics.dodge_s
				r.tick(DT)
				lowest = minf(lowest, r.global_position.y)
				furthest = maxf(furthest, Vector2(r.global_position.x - mid.x, r.global_position.z - mid.z).length())
		_check(furthest < edge, "%s outwards: they stay inside the border (%.1f of %.1f m)" % [how, furthest, edge])
		_check(lowest > -2.0, "%s outwards: none falls out of the world (lowest %.1f m)" % [how, lowest])
		for r: Robot in robots:
			r.free()

	# Waiting for its first route, a robot walks into a wall: it stays on the ground.
	_nav.routes_per_frame = 0
	var top: float = 0.0
	for b: Node in arena.get_node(^"Buildings").get_children():
		var r: Robot = _robot(_nav.closest((b as Node3D).global_position + (mid - (b as Node3D).global_position).normalized() * 12.0) + Vector3.UP * 0.1, (b as Node3D).global_position + Vector3.UP * 12.0)
		var from: float = r.global_position.y
		for f: int in 180:
			await get_tree().physics_frame
			r.tick(DT)
			top = maxf(top, r.global_position.y - from)
		r.free()
	_check(top < 1.5, "without a route yet they climb nothing (%.1f m up)" % top)

	_nav.routes_per_frame = 3

	# Below the floor, however it got there.
	var was: int = Robot.rescued
	var lost: Robot = _robot(mid + Vector3(3.0, -25.0, 3.0), _nav.closest(mid + Vector3(10.0, 0.0, 10.0)))
	for f: int in 180:
		await get_tree().physics_frame
		lost.tick(DT)
	_check(lost.global_position.y > -2.0, "one below the floor is put back on the routes (%.1v)" % lost.global_position)
	_check(Robot.rescued == was + 1, "...once, and counted (%d)" % (Robot.rescued - was))
	lost.free()
