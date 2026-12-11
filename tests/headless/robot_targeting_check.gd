extends Node
## Which player each Scrapyard robot chases (docs/decisions/2026-12-07-scrapyard-mode.md, "Smarter
## robots"): robots spread evenly over 2 to 4 players and keep their player, until that player is
## gone (dead or cloaked), stays out of reach, another player hurts the robot, or another comes much
## closer; never flip-flopping. ScrapyardMatch on flat ground with stand-in players.
##   tests/tools/run_headless.sh robot_targeting_check
## Exits 0 on a pass.

const FAR: float = 30.0

var _failed: int = 0
var _m: ScrapyardMatch
var _at: Dictionary = {}  ## stand-in players: peer id -> feet


func _ready() -> void:
	get_tree().create_timer(120.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	var ground: StaticBody3D = StaticBody3D.new()
	ground.collision_layer = Motor.L_SOLID
	var shape: CollisionShape3D = CollisionShape3D.new()
	shape.shape = WorldBoundaryShape3D.new()
	ground.add_child(shape)
	add_child(ground)
	_spread()
	_gone()
	_hurt()
	_closer()
	_no_flip_flop()
	_out_of_reach()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


## A fresh match with these players; its robots stay where they are put.
func _fresh(at: Dictionary) -> void:
	if _m != null:
		_m.free()
	_at = at
	_m = ScrapyardMatch.new()
	_m.players = func() -> Dictionary: return _at
	add_child(_m)
	_m.set_physics_process(false)
	_m.swarm.set_physics_process(false)


## `s` seconds of target choice.
func _run(s: float) -> void:
	for i: int in roundi(s / ScrapyardMatch.RETARGET_S):
		_m.retarget(ScrapyardMatch.RETARGET_S)


func _robot(at: Vector3) -> Robot:
	var r: Robot = _m.swarm.spawn(&"standard", at)
	_m.retarget(0.0)
	return r


func _loads() -> Dictionary:
	var out: Dictionary = {}
	for id: int in _at:
		out[id] = 0
	for r: Robot in _m.swarm.robots():
		out[r.chase.id] = int(out.get(r.chase.id, 0)) + 1
	return out


func _spread() -> void:
	for n: int in [2, 3, 4]:
		var at: Dictionary = {}
		for i: int in n:
			at[11 + i] = Vector3(FAR + 3.0 * i, 0, 0)  # the first is nearest to every robot
		_fresh(at)
		for i: int in 12:
			_robot(Vector3(0, 0, i * 0.5))
		_run(5.0)
		var loads: Dictionary = _loads()
		_check(loads.values().all(func(c: int) -> bool: return c == 12 / n), "%d players: 12 robots split evenly (%s)" % [n, loads])
		var right: bool = _m.swarm.robots().all(func(r: Robot) -> bool: return r.target == _at[r.chase.id])
		_check(right, "%d players: each robot heads for its own player" % n)


func _gone() -> void:
	_fresh({11: Vector3(FAR, 0, 0), 12: Vector3(-FAR, 0, 0)})
	for i: int in 6:
		_robot(Vector3(0, 0, i * 0.5))
	_at = {12: _at[12]}  # dead and cloaked players both leave the list
	_run(ScrapyardMatch.RETARGET_S)
	_check(_loads().get(12, 0) == 6, "a player dies or cloaks: its robots turn to the other at once (%s)" % _loads())


func _hurt() -> void:
	_fresh({11: Vector3(FAR, 0, 0), 12: Vector3(-FAR, 0, 0)})
	var r: Robot = _robot(Vector3.ZERO)
	_run(5.0)
	var first: int = r.chase.id
	var other: int = 23 - first
	_m.robot_hit(r.id, first, 1.0)
	_run(1.0)
	_check(r.chase.id == first, "hit by the player it chases: it keeps going")
	_m.robot_hit(r.id, other, 1.0)
	_run(0.5)
	_check(r.chase.id == other, "hit by another player: it turns on them (%d)" % r.chase.id)
	_run(10.0)
	_check(r.chase.id == other, "...and stays on them")


func _closer() -> void:
	_fresh({11: Vector3(FAR, 0, 0), 12: Vector3(0, 0, FAR * 2.0)})
	var r: Robot = _robot(Vector3.ZERO)
	_check(r.chase.id == 11, "the first robot takes the nearest player (%d)" % r.chase.id)
	_run(5.0)
	_at[12] = Vector3(0, 0, FAR * 0.8)
	_run(5.0)
	_check(r.chase.id == 11, "another player a little closer: it keeps its own")
	_at[12] = Vector3(0, 0, 5.0)
	_run(0.5)
	_check(r.chase.id == 12, "another player much closer: it switches (%d)" % r.chase.id)


func _no_flip_flop() -> void:
	# Both shoot it in turn, and run past it in turn, every half second for 20 s.
	_fresh({11: Vector3(FAR, 0, 0), 12: Vector3(-FAR, 0, 0)})
	var r: Robot = _robot(Vector3.ZERO)
	r.hp = 10000.0
	var switches: int = 0
	var last: int = r.chase.id
	for i: int in 40:
		var near: int = 11 + i % 2
		_at = {11: Vector3(FAR, 0, 0), 12: Vector3(-FAR, 0, 0)}
		_at[near] = Vector3(0, 0, 3.0)
		_m.robot_hit(r.id, near, 1.0)
		_run(0.5)
		switches += int(r.chase.id != last)
		last = r.chase.id
	var most: int = ceili(20.0 / _m.tactics.hold_s)
	_check(switches >= 1 and switches <= most, "two players pulling at it for 20 s: at most %d switches (%d)" % [most, switches])


func _out_of_reach() -> void:
	_fresh({11: Vector3(10, 0, 0), 12: Vector3(-FAR, 0, 0)})
	var r: Robot = _robot(Vector3.ZERO)  # it doesn't move: it never gets any nearer
	_check(r.chase.id == 11, "it goes for the nearer player")
	_run(_m.tactics.give_up_s - 1.0)
	_check(r.chase.id == 11, "...and keeps trying a while")
	_run(2.0)
	_check(r.chase.id == 12, "no nearer after %.0f s: that player is out of reach, it takes the other (%d)" % [_m.tactics.give_up_s, r.chase.id])
	_run(3.0)
	_check(r.chase.id == 12, "...without turning straight back")
	# A robot that is getting there doesn't give up, nor does one with nobody else to chase.
	_fresh({11: Vector3(200, 0, 0), 12: Vector3(-400, 0, 0)})
	r = _robot(Vector3.ZERO)
	for i: int in 30:
		r.global_position.x += 5.0
		_run(1.0)
	_check(r.chase.id == 11, "a long way but getting nearer: it keeps its player")
	_fresh({11: Vector3(10, 0, 0)})
	r = _robot(Vector3.ZERO)
	_run(30.0)
	_check(r.chase.id == 11, "nobody else to chase: it never gives up")
