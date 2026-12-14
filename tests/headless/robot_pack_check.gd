extends Node
## Scrapyard's robots close to a player (docs/decisions/2026-12-07-scrapyard-mode.md, "Smarter
## robots"), on the small arena: a pack coming from one side ends up all round the player and every
## one of it in reach, in the open and against a wall; from wave 3 a runner shot from afar jumps
## aside (not from near, not in wave 2, no other kind, not again at once) and still gets there.
##   tests/tools/run_headless.sh robot_pack_check
## Exits 0 on a pass.

const Places := preload("res://tests/headless/robot_places.gd")
const SMALL_ARENA: String = "res://maps/arena_small_01.tscn"
const DT: float = 1.0 / 60.0

var _failed: int = 0
var _m: ScrapyardMatch
var _at: Dictionary = {}


func _ready() -> void:
	get_tree().create_timer(150.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	seed(1)
	_slots()
	await _run()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _slots() -> void:
	var one: PackedFloat32Array = RobotRing.slots(PackedFloat32Array([0.7]))
	_check(absf(angle_difference(one[0], 0.7)) < 0.01, "ring: one robot comes straight on")
	var from: PackedFloat32Array = PackedFloat32Array([0.1, -0.1, 0.2, 0.0])
	var four: PackedFloat32Array = RobotRing.slots(from)
	_check(_widest_gap(four) < PI / 2.0 + 0.01, "ring: four from one side get a quarter each (%s)" % four)
	_check(angle_difference(four[1], four[3]) > 0.0 and angle_difference(four[3], four[0]) > 0.0, "ring: ...without crossing over")
	var again: PackedFloat32Array = RobotRing.slots(four)
	_check(absf(angle_difference(again[2], four[2])) < 0.01, "ring: ...and stay where they are once there")
	var half: PackedByteArray = PackedByteArray()
	for i: int in RobotRing.SECTORS:
		half.append(int(i < RobotRing.SECTORS / 2.0))  # a wall on one side: bearings 0 to PI are open
	var by_wall: PackedFloat32Array = RobotRing.slots(from, half)
	var inside: bool = true
	for a: float in by_wall:
		inside = inside and a >= -0.01 and a <= PI + 0.01
	_check(inside and _widest_gap(by_wall) < PI * 1.3, "ring: by a wall they share the open side (%s)" % by_wall)


static func _widest_gap(angles: PackedFloat32Array) -> float:
	var a: Array[float] = []
	for x: float in angles:
		a.append(fposmod(x, TAU))
	a.sort()
	var gap: float = a[0] + TAU - a[-1]
	for i: int in a.size() - 1:
		gap = maxf(gap, a[i + 1] - a[i])
	return gap


func _steps(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame
		if i % 15 == 0:
			_m.retarget(0.25)


func _bearings(robots: Array[Robot], at: Vector3) -> PackedFloat32Array:
	var out: PackedFloat32Array = PackedFloat32Array()
	for r: Robot in robots:
		out.append(atan2(r.global_position.x - at.x, r.global_position.z - at.z))
	return out


func _spawn(kind: StringName, at: Vector3, tricks: bool = false) -> Robot:
	var r: Robot = _m.swarm.spawn(kind, at + Vector3.UP * 0.1)
	r.hp = 1000.0
	r.tactics = _m.tactics
	r.tricks = tricks
	return r


func _run() -> void:
	var arena: Arena = (load(SMALL_ARENA) as PackedScene).instantiate() as Arena
	add_child(arena)
	for i: int in 4:
		await get_tree().physics_frame
	_m = ScrapyardMatch.new()
	_m.arena = arena
	_m.players = func() -> Dictionary: return _at
	add_child(_m)
	_m.set_physics_process(false)
	_m.start()
	while not _m.nav.climbs_ready():
		await get_tree().physics_frame
		OS.delay_msec(1)  # headless frames fly by while the engine works

	var places: Places = Places.new(_m.arena, _m.nav)
	var streets: Array[Array] = places.open_streets(3, 4.0, 20.0)
	var wall: Array = places.by_a_wall(12.0)
	_check(streets.size() == 3 and not wall.is_empty(), "the map has open streets and a wall to stand by (%d)" % streets.size())
	if streets.is_empty() or wall.is_empty():
		return
	var spots: Array[Array] = [[wall, "by a wall at %.1v" % wall[0], 230.0]]
	for s: Array in streets:
		spots.append([s, "in the street at %.1v" % s[0], 130.0])
	for spot: Array in spots:
		var at: Vector3 = spot[0][0]
		var way: Vector3 = ((spot[0][1] as Vector3) - at).normalized()
		_at = {1: at}
		var pack: Array[Robot] = []
		for i: int in 8:
			pack.append(_spawn([&"standard", &"heavy", &"runner"][i % 3], _m.nav.closest(at + way * (9.0 + 0.4 * i))))
		var top: float = 0.0
		for i: int in 4 * 8:
			await _steps(15)
			for r: Robot in pack:
				top = maxf(top, r.global_position.y - at.y)
		var close: int = 0
		var facing: int = 0
		var walled: int = 0
		for r: Robot in pack:
			var d: Vector3 = at - r.global_position
			d.y = 0.0
			close += int(d.length() <= r.kind.reach and absf(r.global_position.y - at.y) < 1.0)
			var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(
					at + Vector3.UP, r.global_position + Vector3.UP, Robot.WORLD_MASK)
			walled += int(not r.get_world_3d().direct_space_state.intersect_ray(q).is_empty())
			facing += int((-r.global_basis.z).dot(d.normalized()) > 0.8)
		var gap: float = rad_to_deg(_widest_gap(_bearings(pack, at)))
		_check(close == pack.size(), "%s: all %d are in reach of the player (%d)" % [spot[1], pack.size(), close])
		_check(top < 3.0, "%s: none climbs away over them (%.1f m up at most)" % [spot[1], top])
		_check(gap < float(spot[2]), "%s: they are all round them (widest gap %.0f degrees)" % [spot[1], gap])
		_check(walled == 0, "%s: none has a wall between them (%d)" % [spot[1], walled])
		_check(facing == pack.size(), "%s: each faces them (%d)" % [spot[1], facing])
		_m.swarm.clear()

	# A full pack at one player costs the server little.
	var feet: Vector3 = streets[0][0]
	var far: Vector3 = streets[0][1]
	_at = {1: feet}
	for i: int in ScrapyardMatch.ROBOT_CAP:
		_spawn([&"standard", &"runner"][i % 2], _m.nav.closest(feet.lerp(far, 0.4 + 0.015 * i)), true)
	_m.swarm.set_physics_process(false)
	var spent: PackedInt64Array = PackedInt64Array()
	for i: int in 360:
		await get_tree().physics_frame
		var began: int = Time.get_ticks_usec()
		if i % 15 == 0:
			_m.retarget(0.25)
		_m.swarm._physics_process(DT)
		spent.append(Time.get_ticks_usec() - began)
	_m.swarm.set_physics_process(true)
	spent.sort()
	var usual: float = spent[spent.size() / 2] / 1000.0
	var slow: float = spent[int(spent.size() * 0.98)] / 1000.0
	_check(usual < 8.0, "%d robots on one player: %.1f ms a step (slowest 2%%: %.1f)" % [ScrapyardMatch.ROBOT_CAP, usual, slow])  # generous: checks share the CPU
	_m.swarm.clear()

	# Sidesteps.
	var sides: Dictionary = {}
	for i: int in 8:
		var moved: float = await _shot(&"runner", true, far)
		_check(absf(moved) > 1.5, "a runner shot from 20 m jumps aside (%.1f m)" % moved)
		sides[signf(moved)] = true
	_check(sides.size() == 2, "...to either side")
	_check(absf(await _shot(&"runner", false, far)) < 0.5, "before wave 3 it doesn't")
	_check(absf(await _shot(&"runner", true, _m.nav.closest(feet.lerp(far, 0.35)))) < 0.6, "nor one shot from 7 m")

	var r: Robot = _spawn(&"runner", far, true)
	await _steps(20)
	var acts: Array[int] = []
	for i: int in 60 * 6:
		if i % 10 == 0 and i < 120:
			_m.robot_hit(r.id, 1, 1.0)
		await get_tree().physics_frame
		if i % 15 == 0:
			_m.retarget(0.25)
		if acts.is_empty() or acts[-1] != r.act():
			acts.append(r.act())
	var jumps: int = acts.count(Robot.Act.SIDESTEP)
	_check(jumps >= 1 and jumps <= 2, "shot 12 times in 2 s, it jumps once or twice (%d)" % jumps)
	_check(r.global_position.distance_to(feet) < r.kind.reach + 0.2, "...and gets to the player all the same (%.1f m off)" % r.global_position.distance_to(feet))
	_m.swarm.clear()

	# The match lets wave 3's runners do it.
	for n: int in [2, 3]:
		_m._gates = [far]
		_m.start_wave(n)
		for i: int in 40:
			_m._spawn_step(1.0)
		var can: int = 0
		var others: int = 0
		for x: Robot in _m.swarm.robots():
			can += int(x.tricks and x.kind.id == &"runner")
			others += int(x.tricks and x.kind.id != &"runner")
		_check((can > 0) == (n >= 3) and others == 0, "wave %d: %d runners may sidestep, nobody else (%d)" % [n, can, others])
		_m.swarm.clear()


## How far sideways of its way a robot walking at the player is 0.5 s after a shot (m, signed).
func _shot(kind: StringName, tricks: bool, at: Vector3) -> float:
	var r: Robot = _spawn(kind, at, tricks)
	await _steps(16)
	var from: Vector3 = r.global_position
	var way: Vector3 = ((_at[1] as Vector3) - from) * Vector3(1, 0, 1)
	_m.robot_hit(r.id, 1, 1.0)
	await _steps(30)
	var off: float = (r.global_position - from).dot(way.normalized().cross(Vector3.UP))
	_m.swarm.clear()
	return off
