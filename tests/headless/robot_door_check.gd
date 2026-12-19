extends Node
## Robots open doors in a running match (docs/decisions/2026-12-07-scrapyard-mode.md, "Doors"):
## with netfox's tick loop running, as in a real game (the host rewinds and replays the doors'
## state every tick), a robot sent through each shut door of the small arena that has routes on
## both sides bumps it open and gets to the other side. robot_move_check drives the doors by hand,
## so it can't see an opening that the rollback loop throws away.
##   tests/tools/run_headless.sh robot_door_check  (real time: netfox's clock)
## Exits 0 on a pass.

const SMALL_ARENA: String = "res://maps/arena_small_01.tscn"
const REACH_XZ: float = 1.0
const RUN_S: float = 8.0

var _failed: int = 0


func _ready() -> void:
	get_tree().create_timer(120.0).timeout.connect(func() -> void:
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
	var arena: Arena = (load(SMALL_ARENA) as PackedScene).instantiate() as Arena
	add_child(arena)
	NetworkTime.start()
	for i: int in 10:
		await get_tree().physics_frame
	var swarm: RobotSwarm = RobotSwarm.new()
	var nav: ScrapyardNav = ScrapyardNav.new()
	add_child(nav)
	nav.bake(arena)
	while not nav.is_ready():
		await get_tree().physics_frame
	swarm.nav = nav
	add_child(swarm)
	var doors: DoorSystem = DoorSystem.find(get_tree())
	var to: Dictionary[int, Vector3] = {}  # robot id -> the far side of its door
	var door_of: Dictionary[int, Door] = {}
	for d: Door in doors.doors:
		# One robot per door, off one side of it (2.5 m out, or 1.5 where furniture is near).
		var mid: Vector3 = d.global_position + d.global_basis.x * d.width * 0.5
		for out: float in [2.5, 1.5]:
			var a: Vector3 = mid + d.global_basis.z * out
			var b: Vector3 = mid - d.global_basis.z * out
			var ca: Vector3 = nav.closest(a)
			var cb: Vector3 = nav.closest(b)
			if _flat(a, ca) > 0.4 or _flat(b, cb) > 0.4 or absf(ca.y - a.y) > 0.6 or absf(cb.y - b.y) > 0.6:
				continue
			var route: PackedVector3Array = nav.path(ca, cb)
			var length: float = 0.0
			for i: int in range(1, route.size()):
				length += route[i].distance_to(route[i - 1])
			if route.is_empty() or _flat(route[route.size() - 1], cb) > 0.4:
				continue  # no way there at all (a spot sealed in under a stair)
			if length > ca.distance_to(cb) * 1.5:
				continue  # the short way goes round, not through
			var r: Robot = swarm.spawn(&"standard", ca)
			r.target = cb
			to[r.id] = cb
			door_of[r.id] = d
			break
	_check(to.size() >= 12, "robots at %d doors" % to.size())
	var opened: Dictionary[int, bool] = {}
	var reached: Dictionary[int, bool] = {}
	var end: int = Time.get_ticks_msec() + int(RUN_S * 1000.0)
	while Time.get_ticks_msec() < end and reached.size() < to.size():
		await get_tree().physics_frame
		for id: int in to:
			if absf(doors.door_frac[door_of[id].index]) > 0.5:
				opened[id] = true
			if _flat(swarm.robot(id).global_position, to[id]) < REACH_XZ:
				reached[id] = true
	for id: int in to:
		_check(opened.has(id), "%s at %.1v: the robot opened it" % [door_of[id].name, door_of[id].global_position])
		_check(reached.has(id), "%s at %.1v: the robot got through (at %.1v, to %.1v)" % [door_of[id].name, door_of[id].global_position, swarm.robot(id).global_position, to[id]])
	swarm.clear()
	_replay(doors, doors.doors[1])


## A late input makes the host replay a tick from its saved state: a bump that landed on that tick
## lands again, one on another tick doesn't.
func _replay(doors: DoorSystem, d: Door) -> void:
	NetworkTime.stop()
	var shut_target: PackedInt32Array = doors.door_target.duplicate()
	var shut_frac: PackedFloat32Array = doors.door_frac.duplicate()
	shut_target.fill(0)
	shut_frac.fill(0.0)
	var results: Array[int] = []
	var t: int = NetworkTime.tick + 100
	doors.door_target = shut_target
	doors.door_frac = shut_frac
	doors.bump(d, d.global_position + d.global_basis.z)
	for step: Array in [[t, true], [t, false], [t - 1, false], [t + 1, true]]:
		doors.door_target = shut_target
		doors.door_frac = shut_frac
		doors._rollback_tick(1.0 / 60.0, step[0] as int, step[1] as bool)
		results.append(absi(doors.door_target[d.index]))
	_check(results == ([1, 1, 0, 0] as Array[int]), "replay: the bumped tick opens the door again, other ticks don't (%s)" % [results])


func _flat(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()
