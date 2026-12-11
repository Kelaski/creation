extends Node
## Scrapyard's sneaking runners (docs/decisions/2026-12-07-scrapyard-mode.md, "Smarter robots"), on
## the small arena: from wave 3 a third of a wave are runners and every one of them sneaks; before
## that none do, and no other kind ever does. One sneaks up slowly, gets behind the player, stands
## still to rev up (with its sound, on every game), then sprints in. Being shot or taking too long
## makes it rev up where it is.
##   tests/tools/run_headless.sh robot_flank_check
## Exits 0 on a pass.

const Places := preload("res://tests/headless/robot_places.gd")
const SMALL_ARENA: String = "res://maps/arena_small_01.tscn"
const DT: float = 1.0 / 60.0
const NEAR: float = 15.0  ## being seen this close (m) is what spoils a sneak

var _failed: int = 0
var _nav: ScrapyardNav
var _doors: DoorSystem
var _tactics: RobotTactics = RobotTactics.new()


func _ready() -> void:
	get_tree().create_timer(200.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	seed(1)
	_waves()
	_match_step()
	await _run()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _waves() -> void:
	var w: ScrapyardWaves = ScrapyardWaves.new()
	for n: int in [3, 5, 9]:
		for p: int in [1, 4]:
			var mix: Array[StringName] = w.mix(n, p, 7)
			var share: float = float(mix.count(&"runner")) / mix.size()
			_check(absf(share - 1.0 / 3.0) < 0.06, "wave %d for %d: about a third are runners (%.2f)" % [n, p, share])
	_check(w.mix(1, 4, 7).count(&"runner") == 0, "wave 1: no runners")


## The match lets the runners of wave 3 on sneak, and nobody else.
func _match_step() -> void:
	for n: int in [1, 2, 3, 6]:
		var m: ScrapyardMatch = ScrapyardMatch.new()
		m.players = func() -> Dictionary: return {1: Vector3.ZERO}
		m.looks = func() -> Dictionary: return {1: Vector3.RIGHT}
		add_child(m)
		m.set_physics_process(false)
		m.swarm.set_physics_process(false)
		m._gates = [Vector3(20, 0, 0)]
		m.start_wave(n)
		for i: int in 40:
			m._spawn_step(1.0)
		var sneaking: Dictionary = {}
		var looks_ok: bool = true
		for r: Robot in m.swarm.robots():
			if r.flank.act == Robot.Act.SNEAK:
				sneaking[r.kind.id] = int(sneaking.get(r.kind.id, 0)) + 1
				looks_ok = looks_ok and r.flank.look.is_equal_approx(Vector3.RIGHT)
		var runners: int = m.swarm.robots().filter(func(r: Robot) -> bool: return r.kind.id == &"runner").size()
		if n < 3:
			_check(sneaking.is_empty(), "wave %d: nobody sneaks (%d runners)" % [n, runners])
		else:
			_check(sneaking.size() == 1 and sneaking.get(&"runner", 0) == runners and runners > 0, "wave %d: every runner sneaks, nobody else (%s of %d)" % [n, sneaking, runners])
			_check(looks_ok, "...knowing which way its player looks")
		m.free()


func _runner(at: Vector3, to: Vector3, look: Vector3, id: int) -> Robot:
	var r: Robot = Robot.create(RobotSwarm.KINDS[&"runner"], _nav)
	r.id = id
	r.doors = _doors
	r.tactics = _tactics
	add_child(r)
	r.global_position = at + Vector3.UP * 0.1
	r.target = to
	r.flank.begin()
	r.flank.look = look
	return r


## Degrees between the way the player looks and the way to the robot.
static func _off(r: Robot) -> float:
	var d: Vector3 = r.global_position - r.target
	return rad_to_deg(Vector2(d.x, d.z).angle_to(Vector2(r.flank.look.x, r.flank.look.z)))


static func _flat(r: Robot) -> float:
	return Vector2(r.target.x - r.global_position.x, r.target.z - r.global_position.z).length()


func _run() -> void:
	var arena: Arena = (load(SMALL_ARENA) as PackedScene).instantiate() as Arena
	add_child(arena)
	for i: int in 4:
		await get_tree().physics_frame
	_nav = ScrapyardNav.new()
	_nav.routes_per_frame = 12  # more sneak at once here than in a match
	add_child(_nav)
	_nav.bake(arena)
	while not _nav.climbs_ready():
		await get_tree().physics_frame
		OS.delay_msec(1)  # headless frames fly by while the engine works
	_doors = DoorSystem.find(get_tree())
	var gates: Array[Vector3] = ScrapyardNav.gate_points(arena, ScrapyardMatch.GATE_INSET)

	# Players standing in the streets, each looking straight at the gate its runner comes from.
	var robots: Array[Robot] = []
	var log: Array[Dictionary] = []
	var ats: Array[Vector3] = Places.new(arena, _nav).streets(6)
	_check(ats.size() == 6, "the map has streets to stand in (%d)" % ats.size())
	if ats.size() < 6:
		return
	for at: Vector3 in ats:
		for g: int in gates.size():
			if gates[g].distance_to(at) < 20.0:
				continue
			var feet: Vector3 = _nav.closest(at)
			var look: Vector3 = (gates[g] - feet) * Vector3(1, 0, 1)
			robots.append(_runner(gates[g], feet, look.normalized(), robots.size() + 1))
			log.append({"rev": -1.0, "hit": -1.0, "off": 0.0, "dist": 0.0, "near": 0, "seen": 0, "top": 0.0, "sprint": 0.0, "still": 0.0})
	var t: float = 0.0
	while t < _tactics.sneak_max_s + 10.0 and log.any(func(o: Dictionary) -> bool: return o["hit"] < 0.0):
		await get_tree().physics_frame
		t += DT
		for i: int in robots.size():
			var r: Robot = robots[i]
			var o: Dictionary = log[i]
			if o["hit"] >= 0.0:
				continue
			var before: Vector3 = r.global_position
			var was: Robot.Act = r.flank.act
			r.tick(DT)
			var moved: Vector3 = r.global_position - before
			var pace: float = Vector2(moved.x, moved.z).length() / DT
			match r.flank.act:
				Robot.Act.SNEAK:
					if r.move_state == Robot.Move.WALK:  # (how fast it walks: not a jolt off a corner)
						o["top"] = maxf(o["top"], Vector2(r.velocity.x, r.velocity.z).length())
					if _flat(r) < NEAR:
						o["near"] += 1
						o["seen"] += int(r.flank.seen(r))
				Robot.Act.REV:
					if was == Robot.Act.SNEAK:
						o["rev"] = t
						o["off"] = absf(_off(r))
						o["dist"] = _flat(r)
					else:
						o["still"] = maxf(o["still"], pace)
				_:
					o["sprint"] = maxf(o["sprint"], pace)
			if _flat(r) <= r.kind.reach and absf(r.target.y - r.global_position.y) < 1.5:
				o["hit"] = t
		_doors._rollback_tick(DT, 0, true)
	var n: int = robots.size()
	var behind: int = 0
	var told: int = 0
	var near: int = 0
	var seen: int = 0
	for i: int in n:
		var o: Dictionary = log[i]
		var what: String = "runner %d at %.0v" % [i, robots[i].target]
		if OS.has_environment("CHECK_VERBOSE"):
			print("PASS info %s: rev at %.1f s, %.1f m, %.0f deg off the look; there at %.1f s; seen %d of %d steps near" % [what, o["rev"], o["dist"], o["off"], o["hit"], o["seen"], o["near"]])
		_check(o["rev"] > 0.0 and o["hit"] > o["rev"], "%s: it revs up, then gets there (%.1f, %.1f s)" % [what, o["rev"], o["hit"]])
		told += int(o["hit"] - o["rev"] >= _tactics.rev_s + 0.2 and o["still"] < 0.5)
		behind += int(o["off"] > _tactics.view_half_deg and o["dist"] < _tactics.rev_range + 0.5 and o["dist"] > 3.5)
		near += o["near"]
		seen += o["seen"]
		_check(o["top"] < _tactics.sneak_speed + 0.5, "%s: slow on the way (%.1f m/s)" % [what, o["top"]])
		_check(o["sprint"] > robots[i].kind.speed * 1.1, "%s: a sprint at the end (%.1f m/s)" % [what, o["sprint"]])
		robots[i].queue_free()
	_check(told == n, "every one stands still to rev up, a second or more before it can hit (%d of %d)" % [told, n])
	_check(behind >= n * 0.9, "they rev up out of view, from about 8 m (%d of %d)" % [behind, n])
	# (Straight on from the gate it looks at, they would be seen nearly all the time.)
	_check(seen < near * 0.4, "near the player they mostly keep out of view (%.0f%% of the time seen)" % (100.0 * seen / maxf(near, 1.0)))

	# Shot while sneaking: no more sneaking.
	var shot: Robot = _runner(gates[0], ats[1], Vector3.FORWARD, 60)
	for i: int in 60:
		await get_tree().physics_frame
		shot.tick(DT)
	_check(shot.flank.act == Robot.Act.SNEAK, "a second in, it sneaks")
	shot.chase.hurt(1)
	shot.flank.hurt()
	shot.tick(DT)
	_check(shot.flank.act == Robot.Act.REV, "shot: it revs up at once")
	shot.free()

	# A player who keeps turning to face it and walking away can't hold it off for good.
	var run: Robot = _runner(gates[0], ats[0], Vector3.FORWARD, 61)
	t = 0.0
	while t < _tactics.sneak_max_s + 5.0 and run.flank.act in [Robot.Act.SNEAK]:
		await get_tree().physics_frame
		t += DT
		run.flank.look = ((run.global_position - run.target) * Vector3(1, 0, 1)).normalized()
		run.tick(DT)
	_check(run.flank.act == Robot.Act.REV and t <= _tactics.sneak_max_s + 0.1, "watched all the way: it revs up anyway by %.0f s (%.1f)" % [_tactics.sneak_max_s, t])
	run.free()

	# The sound, on every game: a view shown revving up tells the effects.
	var swarm: RobotSwarm = RobotSwarm.new()
	add_child(swarm)
	swarm.set_physics_process(false)
	swarm.set_process(false)
	var heard: Array = []
	swarm.robot_acted.connect(func(id: int, act: int, _at: Vector3) -> void: heard.append([id, act]))
	swarm._add_view(9, &"runner", Vector3.ZERO)
	for i: int in 8:
		var act: int = Robot.Act.SNEAK if i < 3 else (Robot.Act.REV if i < 6 else Robot.Act.SPRINT)
		swarm.view(9).push(i * 0.05, Vector3.ZERO, 0.0, Robot.Move.WALK | act << Robot.ACT_SHIFT, Vector4.ZERO)
		swarm.view(9).show_at(i * 0.05)
	_check(heard.count([9, Robot.Act.REV]) == 1, "a player's game is told of the rev-up, once (%s)" % [heard])
	_check("robot_rev" in ScrapyardFx.SOUNDS_USED and Sfx.streams.has("robot_rev"), "...and has a sound for it")
	swarm.free()
