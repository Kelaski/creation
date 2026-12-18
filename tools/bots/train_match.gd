extends Node
## One self-play training match (docs/decisions/2026-12-10-lobby-bots.md): a bot-only free-for-all
## where half the bots play by candidate tactics and half by baseline tactics, in mirrored pairs
## (the same weapon, abilities and level on each side). Writes who got the kills as JSON and quits.
## Run by tools/bots/train_tactics.py, headless, after `--`:
##   --port=<n> --seconds=<live seconds> --map=small|medium|large --seed=<n> --swap=0|1
##   --candidate=<json> --baseline=<json>   files of {tactic name: value} (missing: the defaults)
##   --out=<json>
##   --focus=<weapon>   three of the five pairs carry it, and the score counts only their hits and kills
## Human limits (BotSkill) are never touched: only BotTactics values, each inside its bounds.

const MAP_SCENE: PackedScene = preload("res://maps/net_test.tscn")
const LOBBY_SCRIPT: GDScript = preload("res://net/lobby.gd")
const WEAPONS: Array[String] = ["ar", "shotgun", "sniper", "gl", "bat"]
const ACTIVES: Array[String] = ["bubble", "grapple", "hider", "phantom", "rocket_jump", "uav", "warp"]
const LEVELS: Array[String] = ["hard", "medium"]
const PAIRS: int = 5

var _port: int = 28100
var _seconds: float = 90.0
var _size: String = "small"
var _seed: int = 1
var _focus: String = ""
var _focus_hits: Array[int] = [0, 0]
var _focus_speed: Array[float] = [0.0, 0.0]  ## summed speed (m/s) of the focus weapon's bots at their hits
var _focus_deaths: Array[int] = [0, 0]
var _score: Array[int] = [0, 0]  ## what the trainer compares: kills, or with a focus its hits + 2 a kill
var _swap: int = 0  ## 1: the candidate takes the odd seats (cancels any edge a seat has)
var _out: String = ""
var _sides: Array[BotTactics] = [null, null]  ## candidate, baseline
var _kills: Array[int] = [0, 0]
var _deaths: Array[int] = [0, 0]
var _weapon_kills: Dictionary[String, Array] = {}
var _weapon_of: Dictionary[int, String] = {}
var _map: NetTestMap


func _ready() -> void:
	var files: Array[String] = ["", ""]
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--port="):
			_port = arg.substr(7).to_int()
		elif arg.begins_with("--seconds="):
			_seconds = arg.substr(10).to_float()
		elif arg.begins_with("--map="):
			_size = arg.substr(6)
		elif arg.begins_with("--seed="):
			_seed = arg.substr(7).to_int()
		elif arg.begins_with("--swap="):
			_swap = arg.substr(7).to_int() % 2
		elif arg.begins_with("--focus="):
			_focus = arg.substr(8)
		elif arg.begins_with("--candidate="):
			files[0] = arg.substr(12)
		elif arg.begins_with("--baseline="):
			files[1] = arg.substr(11)
		elif arg.begins_with("--out="):
			_out = arg.substr(6)
	for side: int in 2:
		_sides[side] = BotTactics.new().with_values(_read(files[side]))
	get_tree().create_timer(_seconds + 90.0).timeout.connect(func() -> void: _finish(false))
	await _run()


func _read(path: String) -> Dictionary:
	if path == "" or not FileAccess.file_exists(path):
		return {}
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	return parsed if parsed is Dictionary else {}


## 0 for a candidate bot, 1 for a baseline bot (the two of a pair sit next to each other).
func _side(id: int) -> int:
	return (id - Bots.FIRST_ID + _swap) % 2


func _run() -> void:
	if NetSession.host(_port) != OK:
		_finish(false)
		return
	var lobby: Node = Node.new()
	lobby.set_script(LOBBY_SCRIPT)
	lobby.set("config_path", "user://bot_train_%d.cfg" % _port)
	lobby.set("bans_path", "")
	lobby.set("end_seconds", 100000.0)
	add_child(lobby)
	var rng := RandomNumberGenerator.new()
	rng.seed = _seed
	var passives: Array[String] = Loadout.passives()
	var roster: Dictionary[int, Dictionary] = lobby.get("roster")
	for pair: int in PAIRS:
		var weapon: String = WEAPONS[(pair + _seed) % WEAPONS.size()]
		if _focus != "":
			var others: Array[String] = WEAPONS.filter(func(w: String) -> bool: return w != _focus)
			weapon = _focus if pair < 3 else others[(pair + _seed) % others.size()]
		var active: String = ACTIVES[rng.randi() % ACTIVES.size()]
		var passive: String = passives[rng.randi() % passives.size()]
		for side: int in 2:
			var id: int = Bots.FIRST_ID + pair * 2 + side
			_weapon_of[id] = weapon
			roster[id] = {"name": Bots.name_of(id), "steam_id": 0, "color": (pair * 2 + side) % 8, "team": side,
					"weapon": weapon, "active": active, "passive": passive, "in_match": true, "ready": true,
					"lobby_ready": true, "bot": true, "bot_level": LEVELS[pair % LEVELS.size()]}
	for w: String in WEAPONS:
		_weapon_kills[w] = [0, 0]
	lobby.set("phase", 2)  # Lobby.Phase.IN_MATCH
	_map = MAP_SCENE.instantiate() as NetTestMap
	_map.lobby = lobby
	_map.configure({"mode": "ffa", "kill_target": 100000, "time_limit": 0, "privacy": 1, "map": _size}, roster)
	add_child(_map)
	for i: int in 600:
		await get_tree().physics_frame
		if _map.bots() != null and _map.bots().nav.is_ready():
			break
	if _map.bots() == null or not _map.bots().nav.is_ready():
		_finish(false)
		return
	for n: Node in _map.get_node(^"Players").get_children():
		var id: int = (n as Player).input.player_id()
		_map.bots().brain_of(id).set_tactics(_sides[_side(id)])
	_map.combat().kill_feed.connect(_on_kill)
	_map.combat().hurt_by.connect(_on_hurt)
	var fm: FfaMatch = _map.get_node(^"FfaMatch")
	while fm.state.phase != FfaRound.Phase.LIVE:
		await get_tree().physics_frame
	var end_tick: int = NetworkTime.tick + int(_seconds * NetworkTime.tickrate)
	while NetworkTime.tick < end_tick:
		await get_tree().physics_frame
	_finish(true)


func _on_hurt(victim: int, attacker: int) -> void:
	if _focus != "" and attacker != victim and Bots.is_bot(attacker) and _weapon_of.get(attacker, "") == _focus:
		_score[_side(attacker)] += 1
		var p: Player = _map.combat().player_of(attacker)
		if p != null:
			_focus_hits[_side(attacker)] += 1
			if OS.has_environment("BOT_TRAIN_TRACE"):
				var v: Player = _map.combat().player_of(victim)
				print("HIT side%d v=%.1f hvel=%.1f floor=%s slide=%s swing_t=%.2f dist=%.1f" % [_side(attacker), p.motor.velocity_now().length(),
						p.motor.hvel.length(), p.motor.on_floor_now(), p.motor.sliding, p.weapon.swing_t, p.global_position.distance_to(v.global_position) if v != null else -1.0])
			_focus_speed[_side(attacker)] += p.motor.velocity_now().length()


func _on_kill(killer: int, victim: int, _weapon: String, _head: bool) -> void:
	if Bots.is_bot(victim):
		_deaths[_side(victim)] += 1
		if _weapon_of.get(victim, "") == _focus:
			_focus_deaths[_side(victim)] += 1
	if Bots.is_bot(killer) and killer != victim:
		_kills[_side(killer)] += 1
		_weapon_kills[_weapon_of[killer]][_side(killer)] += 1
		if _focus == "":
			_score[_side(killer)] += 1
		elif _weapon_of[killer] == _focus:
			_score[_side(killer)] += 2


func _finish(ok: bool) -> void:
	if _out != "":
		var f: FileAccess = FileAccess.open(_out, FileAccess.WRITE)
		if f != null:
			f.store_string(JSON.stringify({"ok": ok, "kills": _kills, "score": _score, "focus_hits": _focus_hits,
					"focus_speed": [_focus_speed[0] / maxf(_focus_hits[0], 1.0), _focus_speed[1] / maxf(_focus_hits[1], 1.0)],
					"focus_deaths": _focus_deaths, "deaths": _deaths, "weapons": _weapon_kills, "seed": _seed, "map": _size}))
			f.close()
	get_tree().quit(0 if ok else 1)
