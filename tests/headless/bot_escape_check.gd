extends Node
## A bot is never trapped where no route leads out (docs/decisions/2026-12-10-lobby-bots.md): the
## small arena has rooms and upper floors that people leave over a rail or through a window, with
## no walkable route (a spawn can put a player there). A bot put in one must be back on the
## streets' routes soon, the way a person gets out.
##   tests/tools/run_headless.sh bot_escape_check

const MAP_SCENE: PackedScene = preload("res://maps/net_test.tscn")
const LOBBY_SCRIPT: GDScript = preload("res://net/lobby.gd")
const PORT: int = 27465
## HouseNorth's upper floor, where a bot was seen wandering for a whole match.
const TRAPS: Array[Vector3] = [Vector3(1.6, 4.1, 25.5)]
## The far end of a long upper floor whose only way out is a window at its other end: always tried,
## counted with the sampled places (getting through the window can take a few goes).
const FAR_ENDS: Array[Vector3] = [Vector3(22.2, 4.4, -10.6), Vector3(23.6, 4.4, -9.0)]
const ESCAPE_SECONDS: float = 30.0
## Other cut-off places are sampled from the routes themselves: this many, each tried.
const SAMPLES: int = 6
## ...inside the small arena's walls (m from the middle): the scenery beyond them has routes too,
## but no player is ever there.
const PLAY_HALF: float = 34.0

var _failed: int = 0


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _ready() -> void:
	get_tree().create_timer(170.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	await _run()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func _run() -> void:
	_check(NetSession.host(PORT) == OK, "hosting")
	var lobby: Node = Node.new()
	lobby.set_script(LOBBY_SCRIPT)
	lobby.set("config_path", "user://bot_escape_check.cfg")
	lobby.set("bans_path", "")
	lobby.set("end_seconds", 100000.0)
	add_child(lobby)
	var roster: Dictionary[int, Dictionary] = lobby.get("roster")
	var id: int = Bots.FIRST_ID
	roster[id] = {"name": Bots.name_of(id), "steam_id": 0, "color": 0, "team": 0, "weapon": "ar", "active": "", "passive": "",
			"in_match": true, "ready": true, "lobby_ready": true, "bot": true, "bot_level": "hard"}
	lobby.set("phase", 2)
	var map := MAP_SCENE.instantiate() as NetTestMap
	map.lobby = lobby
	map.configure({"mode": "ffa", "kill_target": 1000, "time_limit": 0, "privacy": 1, "map": "small"}, roster)
	add_child(map)
	for i: int in 300:
		await get_tree().physics_frame
		if map.bots() != null and map.bots().nav.is_ready():
			break
	var nav: BotNav = map.bots().nav
	_check(nav.is_ready(), "routes baked")
	var bot: Player = map.get_node(^"Players").get_child(0) as Player
	var fm: FfaMatch = map.get_node(^"FfaMatch")
	while fm.state.phase != FfaRound.Phase.LIVE:
		await get_tree().physics_frame
	var places: Array[Vector3] = TRAPS + FAR_ENDS
	var tries: int = 0
	while places.size() < TRAPS.size() + FAR_ENDS.size() + SAMPLES and tries < 4000:
		tries += 1
		var at: Vector3 = nav.random_point()
		if not nav.on_mainland(at) and at.y < 7.0 and maxf(absf(at.x), absf(at.z)) < PLAY_HALF and places.all(func(p: Vector3) -> bool: return p.distance_to(at) > 6.0):
			places.append(at + Vector3(0.0, 0.1, 0.0))
	var out: int = 0
	var tried: int = 0
	for at: Vector3 in places:
		# Inside a tick, as a respawn does it: netfox records the state the tick ends with.
		for attempt: int in 5:  # (a busy machine can run the frame without a tick)
			NetworkRollback.on_process_tick.connect(func(_t: int) -> void: bot.teleport(at), CONNECT_ONE_SHOT)
			for i: int in 4:
				await get_tree().physics_frame
			if bot.global_position.distance_to(at) < 3.0:
				break
		if bot.global_position.distance_to(at) > 3.0 and not nav.on_mainland(bot.global_position):
			continue  # the map put it back (out of bounds): not a place a player can be
		tried += 1
		var start: int = NetworkTime.tick
		var escaped: bool = false
		while NetworkTime.tick - start < int(ESCAPE_SECONDS * NetworkTime.tickrate):
			await get_tree().physics_frame
			if OS.has_environment("BOT_SIM_TRACE") and (NetworkTime.tick - start) % 32 == 0:
				print("TRACE %s floor %s mainland %s closest %s" % [bot.global_position.snappedf(0.01), bot.is_on_floor(), nav.on_mainland(bot.global_position), nav.closest(bot.global_position).snappedf(0.01)], " escape ", map.bots().brain_of(Bots.FIRST_ID).move.escape.snappedf(0.1), " target ", map.bots().brain_of(Bots.FIRST_ID).target != null)
			if bot.is_on_floor() and nav.on_mainland(bot.global_position):
				escaped = true
				break
		var took: float = float(NetworkTime.tick - start) / NetworkTime.tickrate
		if escaped:
			out += 1
		if at in TRAPS or OS.has_environment("BOT_SIM_INFO"):
			var what: String = "out of %s in %.1f s (ends at %s)" % [at.snappedf(0.1), took, bot.global_position.snappedf(0.1)]
			if at in TRAPS:
				_check(escaped, "the bot gets " + what)
			else:
				print("INFO %s %s" % ["PASS" if escaped else "STAYS", what])
	_check(tried >= 3 and out * 4 >= tried * 3, "the bot gets out of most cut-off places (%d of %d)" % [out, tried])
