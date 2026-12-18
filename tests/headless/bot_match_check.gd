extends Node
## Bots play a real match on the host (docs/decisions/2026-12-10-lobby-bots.md): a lobby match on
## the small arena with only bots in it, every weapon and active ability among them. They must get
## around (routes baked, nobody stuck in place), find each other and fight (kills happen), never
## turn faster than their level allows, and use their abilities.
##   tests/tools/run_headless.sh bot_match_check
## Knobs (environment): BOT_SIM_SECONDS (default 75), BOT_SIM_LEVEL (easy|medium|hard|mixed, default
## mixed), BOT_SIM_MODE (ffa|tag), BOT_SIM_MAP (small|medium|large), BOT_SIM_BOTS (default 6).
## BOT_SIM_INFO=1 prints each bot's numbers.

const MAP_SCENE: PackedScene = preload("res://maps/net_test.tscn")
const LOBBY_SCRIPT: GDScript = preload("res://net/lobby.gd")
const PORT: int = 27461
const WEAPONS: Array[String] = ["ar", "shotgun", "sniper", "gl", "bat"]

var _failed: int = 0
var _map: NetTestMap
var _lobby: Node
var _seconds: float = 75.0
var _level: String = "mixed"
var _mode: String = "ffa"
var _size: String = "small"
var _count: int = 6
var _moved: Dictionary[int, float] = {}
var _last_pos: Dictionary[int, Vector3] = {}
var _last_yaw: Dictionary[int, float] = {}
var _max_turn: Dictionary[int, float] = {}  ## degrees per second, largest seen in a life
var _alive_ticks: Dictionary[int, int] = {}
var _still_ticks: Dictionary[int, int] = {}
var _shots: Dictionary[int, int] = {}
var _uses: Dictionary[int, int] = {}
var _last_uses: Dictionary[int, int] = {}
var _was_alive: Dictionary[int, bool] = {}
var _kills: int = 0
var _hits: Dictionary[int, int] = {}
var _pickups: int = 0
var _fast_ticks: Dictionary[int, int] = {}  ## ticks above 12 m/s (where a bat starts to hurt)
var _top_speed: Dictionary[int, float] = {}


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _env(key: String, fallback: String) -> String:
	return OS.get_environment(key) if OS.has_environment(key) else fallback


func _ready() -> void:
	_seconds = _env("BOT_SIM_SECONDS", "75").to_float()
	_level = _env("BOT_SIM_LEVEL", "mixed")
	_mode = _env("BOT_SIM_MODE", "ffa")
	_size = _env("BOT_SIM_MAP", "small")
	_count = clampi(_env("BOT_SIM_BOTS", "6").to_int(), 2, Bots.MAX_BOTS)
	get_tree().create_timer(_seconds + 120.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	await _run()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func _run() -> void:
	_check(NetSession.host(PORT) == OK, "hosting on port %d" % PORT)
	_lobby = Node.new()
	_lobby.set_script(LOBBY_SCRIPT)
	_lobby.name = "TestLobby"
	_lobby.set("config_path", "user://bot_match_check.cfg")
	_lobby.set("bans_path", "")
	_lobby.set("end_seconds", 100000.0)
	add_child(_lobby)
	var actives: Array[String] = Loadout.actives()
	var passives: Array[String] = Loadout.passives()
	var roster: Dictionary[int, Dictionary] = _lobby.get("roster")
	for i: int in _count:
		var id: int = Bots.FIRST_ID + i
		var level: String = Bots.LEVELS[i % Bots.LEVELS.size()] if _level == "mixed" else _level
		var active: String = actives[i % actives.size()]
		if _mode == "ffa" and (active == "magnet" or active == "interlink"):
			active = "warp"
		roster[id] = {"name": Bots.name_of(id), "steam_id": 0, "color": i % 8, "team": i % 2,
				"weapon": _env("BOT_SIM_WEAPON", WEAPONS[i % WEAPONS.size()]) if i % 2 == 0 or not OS.has_environment("BOT_SIM_WEAPON") else "ar", "active": active, "passive": passives[i % passives.size()],
				"in_match": true, "ready": true, "lobby_ready": true, "bot": true, "bot_level": level}
	_lobby.set("phase", 2)  # Lobby.Phase.IN_MATCH
	_map = MAP_SCENE.instantiate() as NetTestMap
	_map.lobby = _lobby
	_map.configure({"mode": _mode, "kill_target": 1000, "time_limit": 0, "privacy": 1, "map": _size}, roster)
	add_child(_map)
	for i: int in 240:
		await get_tree().physics_frame
		if _map.bots() != null and _map.bots().nav.is_ready():
			break
	_check(_map.bots() != null, "the host has a bot runner once bots spawn")
	if _map.bots() == null:
		return
	_check(_map.bots().nav.is_ready(), "the routes are baked (%d polygons)" % _map.bots().nav.polygon_count())
	var players: Node = _map.get_node(^"Players")
	_check(players.get_child_count() == _count, "%d bots spawned (%d)" % [_count, players.get_child_count()])
	for n: Node in players.get_children():
		var p := n as Player
		var id: int = p.input.player_id()
		_check(Bots.is_bot(id) and p.input.get_multiplayer_authority() == 1 and not p.input.is_local(), "bot %d: a player whose input is the host's, never local" % id)
		_check(_map.bots().brain_of(id) != null, "bot %d has a brain" % id)
		p.ticked.connect(_on_ticked.bind(p))
	_map.combat().kill_feed.connect(func(_k: int, _v: int, _w: String, _h: bool) -> void: _kills += 1)
	_map.combat().hit_confirmed.connect(func(_v: int, _a: float, _h: bool, _k: bool) -> void: pass)
	_map.combat().hurt_by.connect(func(_v: int, a: int) -> void: _hits[a] = int(_hits.get(a, 0)) + 1)
	var tag: TagMatch = _map.get_node(^"TagMatch")
	tag.announced.connect(func(kind: TagRound.Announce, _a: int, _b: int) -> void:
		if kind == TagRound.Announce.PICKUP:
			_pickups += 1)
	var rec := PlayRecorder.new()  # the recorder for people's play works on any player: try it on a bot
	add_child(rec)
	rec.start(players.get_child(0) as Player, _map.combat(), "user://bot_match_check_records")
	var end_tick: int = NetworkTime.tick + int(_seconds * NetworkTime.tickrate)
	var next_trace: int = NetworkTime.tick
	while NetworkTime.tick < end_tick:
		await get_tree().physics_frame
		if OS.has_environment("BOT_SIM_TRACE") and NetworkTime.tick >= next_trace:
			next_trace = NetworkTime.tick + 4 * NetworkTime.tickrate
			for n: Node in players.get_children():
				var tp := n as Player
				var tb: BotBrain = _map.bots().brain_of(tp.input.player_id())
				print("TRACE %5.0f %-8s at %-18s goal %-18s left %5.1f target %s gave_up %s floor %s" % [float(NetworkTime.tick) / NetworkTime.tickrate, tp.name, tp.global_position.snappedf(0.1), tb.move.goal.snappedf(0.1) if tb.move.has_goal else "none", tb.move.distance_left(tp.global_position), tb.target != null, tb.move.gave_up, tp.is_on_floor()])
	rec.stop()
	var lines: PackedStringArray = FileAccess.get_file_as_string(rec.path).strip_edges().split("
")
	var cols: int = PlayRecorder.HEADER.split(",").size()
	_check(lines.size() > int(_seconds * NetworkTime.tickrate * 0.9) and lines[0] == PlayRecorder.HEADER and lines[lines.size() - 1].split(",").size() == cols,
			"the play recorder writes a row a tick (%d rows, %d columns)" % [lines.size() - 1, cols])
	DirAccess.remove_absolute(rec.path)
	_report(players)


func _on_ticked(_tick: int, is_fresh: bool, p: Player) -> void:
	if not is_fresh:
		return
	var id: int = p.input.player_id()
	var alive: bool = p.life.alive
	if alive and _was_alive.get(id, false):
		var step: float = Vector2(p.global_position.x - _last_pos[id].x, p.global_position.z - _last_pos[id].z).length()
		if step < 3.0:  # not a respawn or a Warp
			_moved[id] = float(_moved.get(id, 0.0)) + step
		_alive_ticks[id] = int(_alive_ticks.get(id, 0)) + 1
		var flat: float = Vector2(p.velocity.x, p.velocity.z).length()
		_top_speed[id] = maxf(float(_top_speed.get(id, 0.0)), flat)
		if flat > 12.0:
			_fast_ticks[id] = int(_fast_ticks.get(id, 0)) + 1
		if step < 0.002:
			_still_ticks[id] = int(_still_ticks.get(id, 0)) + 1
		var turn: float = absf(rad_to_deg(angle_difference(_last_yaw[id], p.input.yaw))) * NetworkTime.tickrate
		_max_turn[id] = maxf(float(_max_turn.get(id, 0.0)), turn)
	_was_alive[id] = alive
	_last_pos[id] = p.global_position
	_last_yaw[id] = p.input.yaw
	_shots[id] = p.weapon.shot_count if alive else int(_shots.get(id, 0))
	var uses: int = p.slots.active_use_count
	if uses > int(_last_uses.get(id, 0)):
		_uses[id] = int(_uses.get(id, 0)) + uses - int(_last_uses.get(id, 0))
	_last_uses[id] = uses


func _report(players: Node) -> void:
	var info: bool = OS.has_environment("BOT_SIM_INFO")
	var scores: MatchScores = _map.scores()
	var total_moved: float = 0.0
	var users: int = 0
	var with_active: int = 0
	for n: Node in players.get_children():
		var p := n as Player
		var id: int = p.input.player_id()
		var brain: BotBrain = _map.bots().brain_of(id)
		var moved: float = float(_moved.get(id, 0.0))
		var alive_s: float = float(_alive_ticks.get(id, 0)) / NetworkTime.tickrate
		var still: float = float(_still_ticks.get(id, 0)) / maxf(float(_alive_ticks.get(id, 1)), 1.0)
		total_moved += moved
		var active: String = BotAbility.id_of(p)
		if active != "":
			with_active += 1
			if int(_uses.get(id, 0)) > 0:
				users += 1
		if info:
			print("INFO %s %-6s %-7s %-11s kills %2d deaths %2d moved %4.0f m (%.1f m/s) still %2.0f%% maxturn %4.0f hits %3d uses %d at %s fast %2.0f%% top %.1f" % [
					Bots.name_of(id), brain.level, p.weapon.weapon_id, active, scores.kills_of(id), scores.deaths_of(id),
					moved, moved / maxf(alive_s, 0.1), still * 100.0, float(_max_turn.get(id, 0.0)), int(_hits.get(id, 0)), int(_uses.get(id, 0)), p.global_position.round(),
					100.0 * float(_fast_ticks.get(id, 0)) / maxf(float(_alive_ticks.get(id, 1)), 1.0), float(_top_speed.get(id, 0.0))])
		_check(moved > _seconds * 1.5, "%s gets around (%.0f m in %.0f s)" % [Bots.name_of(id), moved, _seconds])
		_check(still < 0.5, "%s is not stuck standing (%.0f%% of its time still)" % [Bots.name_of(id), still * 100.0])
		_check(float(_max_turn.get(id, 0.0)) <= brain.skill.max_turn * 1.02 + 1.0, "%s never turns faster than its level (%0.f of %0.f deg/s)" % [Bots.name_of(id), float(_max_turn.get(id, 0.0)), brain.skill.max_turn])
	if info:
		print("INFO kills %d, tag pickups %d, in %.0f s" % [_kills, _pickups, _seconds])
	_check(_kills >= maxi(2, int(_seconds / 30.0)), "bots find and kill each other (%d kills in %.0f s)" % [_kills, _seconds])
	_check(users * 2 >= with_active, "most bots use their ability (%d of %d)" % [users, with_active])
	if _mode == "tag":
		_check(_pickups >= 1, "tag: a bot picks the tag up (%d pickups)" % _pickups)
