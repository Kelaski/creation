extends Node
## Scrapyard's waves (docs/decisions/2026-12-07-scrapyard-mode.md, "Pacing", "Spawns" and the build
## run's "Robots alive at once"): wave sizes (6 in wave 1, more per wave and per extra player),
## the mix of kinds, then ScrapyardMatch on the small arena with stand-in players: robots come in at
## the edge gates, never more than the cap alive (the rest queue), a cleared wave starts the break
## and the next, bigger wave follows it; robots go after the nearest player.
##   tests/tools/run_headless.sh scrapyard_wave_check

const SMALL_ARENA: String = "res://maps/arena_small_01.tscn"

var _failed: int = 0


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _ready() -> void:
	get_tree().create_timer(120.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	_sizes()
	await _match()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func _sizes() -> void:
	var w: ScrapyardWaves = ScrapyardWaves.new()
	_check(w.size(1, 1) == 6, "wave 1 solo: 6 robots (%d)" % w.size(1, 1))
	_check(w.size(2, 1) > w.size(1, 1) and w.size(5, 1) > w.size(2, 1), "waves grow (%d, %d, %d)" % [w.size(1, 1), w.size(2, 1), w.size(5, 1)])
	_check(w.size(1, 2) > w.size(1, 1) and w.size(1, 4) > w.size(1, 2), "more players, more robots (%d, %d, %d)" % [w.size(1, 1), w.size(1, 2), w.size(1, 4)])
	_check(w.hp_mult(1) == 1.0 and w.hp_mult(6) > 1.0, "later robots are tougher (x%.2f at wave 6)" % w.hp_mult(6))
	var m1: Array[StringName] = w.mix(1, 1, 7)
	_check(m1.size() == 6 and m1.count(&"standard") == 6, "wave 1: standard robots only (%s)" % [m1])
	var m6: Array[StringName] = w.mix(6, 2, 7)
	_check(m6.size() == w.size(6, 2), "a mix has the wave's size")
	_check(m6.has(&"runner") and m6.has(&"heavy"), "wave 6: runners and heavies join (%d runners, %d heavies of %d)" % [m6.count(&"runner"), m6.count(&"heavy"), m6.size()])
	_check(w.mix(6, 2, 7) == m6, "a mix is the same for the same seed")


func _match() -> void:
	var arena: Arena = (load(SMALL_ARENA) as PackedScene).instantiate() as Arena
	add_child(arena)
	for i: int in 4:
		await get_tree().physics_frame
	var m: ScrapyardMatch = ScrapyardMatch.new()
	m.name = "ScrapyardMatch"
	m.arena = arena
	m.break_seconds = 0.5
	m.first_break_seconds = 0.2
	var player_at: Array[Vector3] = [Vector3(0, 0.05, 20), Vector3(-10, 0.05, 20)]
	m.players = func() -> Dictionary: return {11: player_at[0], 12: player_at[1]}
	add_child(m)
	var phases: Array[int] = []
	m.phase_changed.connect(func(p: int, _w: int) -> void: phases.append(p))
	var entries: Array[Vector3] = []
	m.swarm.robot_spawned.connect(func(id: int) -> void: entries.append(m.swarm.robot(id).global_position))
	m.start()
	while m.nav.finding_climbs():  # the first wave waits for them (robot_climb_check)
		await get_tree().physics_frame
		OS.delay_msec(1)
	var gates: Array[Vector3] = ScrapyardNav.gate_points(arena, ScrapyardMatch.GATE_INSET)
	_check(await _frames(func() -> bool: return m.wave == 1 and m.phase == ScrapyardMatch.Phase.WAVE, 120), "the first wave starts after a short break")
	var total: int = m.waves.size(1, 2)
	_check(await _frames(func() -> bool: return m.spawned_this_wave == total, 600), "wave 1 for 2 players: all %d robots come in (%d)" % [total, m.spawned_this_wave])
	var at_gates: bool = entries.size() == total
	for e: Vector3 in entries:
		var near: float = INF
		for g: Vector3 in gates:
			near = minf(near, Vector2(e.x - g.x, e.z - g.z).length())
		at_gates = at_gates and near <= ScrapyardMatch.GATE_SPREAD + 0.1
	_check(at_gates, "they come in at the edge gates (%s)" % [entries])
	for i: int in 60:
		await get_tree().physics_frame
	var chasing: int = 0
	for r: Robot in m.swarm.robots():
		chasing += int(r.target.distance_to(player_at[0]) < 0.5 or r.target.distance_to(player_at[1]) < 0.5)
	_check(chasing == m.swarm.alive_count(), "every robot goes after a player (%d of %d)" % [chasing, m.swarm.alive_count()])

	# Clear the wave: the break, then wave 2 with more robots.
	for r: Robot in m.swarm.robots():
		m.robot_hit(r.id, 11, 100000.0)
	_check(m.kills_of(11) == total, "kills count for the player who made them (%d)" % m.kills_of(11))
	_check(await _frames(func() -> bool: return m.phase == ScrapyardMatch.Phase.BREAK, 10), "a cleared wave starts the break")
	_check(await _frames(func() -> bool: return m.wave == 2 and m.phase == ScrapyardMatch.Phase.WAVE, 120), "then wave 2")
	_check(m.wave_total == m.waves.size(2, 2) and m.wave_total > total, "wave 2 is bigger (%d)" % m.wave_total)

	# The cap: a huge wave never has more than ROBOT_CAP alive; the rest queue.
	m.swarm.clear()
	m.start_wave(12)
	var most: int = 0
	for i: int in 600:
		await get_tree().physics_frame
		most = maxi(most, m.swarm.alive_count())
	_check(m.wave_total > ScrapyardMatch.ROBOT_CAP, "wave 12 for 2 players is over the cap (%d)" % m.wave_total)
	_check(most == ScrapyardMatch.ROBOT_CAP, "at most %d alive at once (%d)" % [ScrapyardMatch.ROBOT_CAP, most])
	_check(m.robots_left() == m.wave_total, "robots left counts the queue too (%d)" % m.robots_left())
	_check(phases.has(ScrapyardMatch.Phase.BREAK), "phase changes were announced (%s)" % [phases])
	m.queue_free()
	arena.queue_free()


func _frames(cond: Callable, n: int) -> bool:
	for i: int in n:
		if cond.call():
			return true
		await get_tree().physics_frame
	return cond.call()
