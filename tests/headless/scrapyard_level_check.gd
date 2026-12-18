extends Node
## Scrapyard's difficulty levels (docs/decisions/2026-12-12-scrapyard-training.md): each level gets
## harder than the one before, none changes the robots' speeds or the rev-up warning, the host sets
## it in the lobby, a match plays by it, and the best wave is kept per level.
##   tests/tools/run_headless.sh scrapyard_level_check
## Exits 0 on a pass.

const LOBBY_SCRIPT: GDScript = preload("res://net/lobby.gd")

var _failed: int = 0


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _ready() -> void:
	get_tree().create_timer(60.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	_levels()
	_match()
	_lobby()
	_best()
	await _room()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func _levels() -> void:
	_check(ScrapyardLevel.IDS == (["easy", "normal", "hard", "nightmare"] as Array[String]), "four levels, easiest first")
	_check(ScrapyardLevel.DEFAULT == "normal" and ScrapyardLevel.of("nope").id == "normal", "Normal is the default, and what an unknown level plays as")
	var plain := RobotTactics.new()
	var was: ScrapyardLevel = null
	for id: String in ScrapyardLevel.IDS:
		var l: ScrapyardLevel = ScrapyardLevel.of(id)
		_check(l.id == id and l.tactics != null, "%s loads" % id)
		for speed: String in ["sneak_speed", "rev_s", "sprint_times", "dodge_speed"]:
			_check(l.tactics.get(speed) == plain.get(speed), "%s: %s as on every level" % [id, speed])
		for key: String in RobotTactics.BOUNDS:
			var v: float = l.tactics.get(key)
			_check(v >= RobotTactics.BOUNDS[key][0] and v <= RobotTactics.BOUNDS[key][1], "%s: %s is in its bounds (%s)" % [id, key, v])
		if was != null:
			_check(l.damage > was.damage and l.health > was.health and l.tricks_from < was.tricks_from, "%s is harder than %s" % [id, was.id])
		was = l
	var normal: ScrapyardLevel = ScrapyardLevel.of("normal")
	_check(normal.damage == 1.0 and normal.health == 1.0 and normal.tricks_from == 3, "Normal: the robots as they were")
	for key: String in RobotTactics.BOUNDS:
		_check(normal.tactics.get(key) == plain.get(key), "Normal: %s as it was" % key)


func _match() -> void:
	for id: String in ScrapyardLevel.IDS:
		var l: ScrapyardLevel = ScrapyardLevel.of(id)
		var m := ScrapyardMatch.new()
		var shared: ScrapyardWaves = m.waves
		m.use_level(id)
		add_child(m)
		m.players = func() -> Dictionary: return {1: Vector3.ZERO}
		m.looks = func() -> Dictionary: return {}
		m._gates = [Vector3(10, 0, 0)]
		m.swarm.nav = null
		m.start_wave(l.tricks_from)
		_check("runner" in _kinds(m), "%s: runners come in wave %d" % [id, l.tricks_from])
		m._queue = [&"runner"]
		m._spawn_t = 0.0
		m._spawn_step(0.1)
		var r: Robot = m.swarm.robots()[0]
		_check(r.tricks and r.tactics == l.tactics, "%s: ...and sneak, by the level's tactics" % id)
		_check(is_equal_approx(r.hp, r.kind.max_hp * m.waves.hp_mult(l.tricks_from) * l.health), "%s: robots have its health (%.0f)" % [id, r.hp])
		if l.tricks_from > 1:
			m.swarm.clear()
			m.start_wave(l.tricks_from - 1)
			m._queue = [&"runner"]
			m._spawn_t = 0.0
			m._spawn_step(0.1)
			_check(not m.swarm.robots()[0].tricks, "%s: no tricks a wave earlier" % id)
		_check(shared.tricks_from == 3, "%s: the shared wave numbers are left alone" % id)
		_check(is_equal_approx(m.melee_damage(r.kind), r.kind.damage * l.damage), "%s: hits do its damage" % id)
		m.queue_free()


func _kinds(m: ScrapyardMatch) -> Array[String]:
	var out: Array[String] = []
	for k: StringName in m._queue:
		out.append(String(k))
	return out


func _lobby() -> void:
	var l: Node = Node.new()
	l.set_script(LOBBY_SCRIPT)
	l.set("config_path", "user://scrapyard_level_check.cfg")
	l.set("bans_path", "")
	add_child(l)
	_check(l.settings["robot_level"] == "normal", "a new lobby is on Normal")
	l.set_robot_level("hard")
	_check(l.settings["robot_level"] == "hard", "the host picks Hard (%s)" % l.settings["robot_level"])
	l.set_robot_level("impossible")
	_check(l.settings["robot_level"] == "hard", "a level that doesn't exist is ignored")
	l.set("phase", 2)
	l.set_robot_level("easy")
	_check(l.settings["robot_level"] == "hard", "it can't change during a match")
	l.queue_free()


func _best() -> void:
	var file: String = "user://scrapyard_level_check_best.cfg"
	var old := ConfigFile.new()
	old.set_value("best", "wave", 7)
	old.save(file)
	_check(ScrapyardBest.best("normal", file) == 7, "the best wave from before levels counts for Normal")
	_check(ScrapyardBest.best("hard", file) == 0, "...and no other")
	_check(ScrapyardBest.record(4, "hard", file) and ScrapyardBest.best("hard", file) == 4, "Hard keeps its own best")
	_check(not ScrapyardBest.record(3, "hard", file), "a lower wave is no record")
	_check(ScrapyardBest.best("normal", file) == 7, "Normal's is untouched")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(file))


func _room() -> void:
	Lobby.settings = Lobby.settings.merged({"mode": "scrapyard", "map": "small", "robot_level": "nightmare"}, true)
	var room := (load("res://ui/main/lobby_room.tscn") as PackedScene).instantiate() as LobbyRoom
	add_child(room)
	await get_tree().process_frame
	room.refresh()
	var pick := room.find_child("RobotLevel", true, false) as OptionButton
	_check(pick != null and pick.text == "Nightmare" and (pick.get_parent() as Control).visible, "the lobby shows the level")
	_check("Scrapyard (Nightmare)" in room.match_summary(), "...and so does the summary (%s)" % room.match_summary())
	Lobby.settings["mode"] = "ffa"
	room.refresh()
	_check(pick != null and not (pick.get_parent() as Control).visible, "free-for-all has no robot level")
	room.queue_free()
	Lobby.reset()
