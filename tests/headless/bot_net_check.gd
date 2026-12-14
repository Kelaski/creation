extends Node
## Bots over the network (docs/decisions/2026-12-10-lobby-bots.md): the host runs the map with
## --bots=N and a joiner watches. Both log where each bot is and every kill; the joiner's game must
## show the same bots (bot players, never local, named), close to where the host has them, and the
## same kills. Only through tests/tools/run_net_check.sh bots (compare_bots.py reads the logs).
##   BOT <tick> <id> <x> <y> <z> <alive>   both, every LOG_EVERY ticks
##   KILL <tick> <killer> <victim>         both
##   SEEN <id> <name> <is_bot> <local>     joiner, per bot player it spawned

const LOG_EVERY: int = 16
const WATCH_SECONDS: float = 25.0
const HOST_TIMEOUT: float = 70.0

var _log: FileAccess
var _lines: PackedStringArray = PackedStringArray()
var _map: NetTestMap
var _bots: Dictionary[int, Player] = {}
var _since: int = -1


func _ready() -> void:
	Engine.max_fps = 120
	var path: String = "bot_net_check.log"
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--log="):
			path = arg.substr(6)
	_log = FileAccess.open(path, FileAccess.WRITE)
	_map = (load("res://maps/net_test.tscn") as PackedScene).instantiate() as NetTestMap
	_map.player_spawned.connect(_on_player_spawned)
	add_child(_map)
	_map.combat().kill_feed.connect(func(k: int, v: int, _w: String, _h: bool) -> void:
		_lines.append("KILL %d %d %d" % [NetworkTime.tick, k, v]))
	NetworkTime.after_tick.connect(_on_after_tick)
	if multiplayer.is_server():
		multiplayer.peer_disconnected.connect(func(_id: int) -> void: _finish())
		get_tree().create_timer(HOST_TIMEOUT).timeout.connect(_finish)


func _on_player_spawned(id: int, p: Player) -> void:
	if Bots.is_bot(id):
		_bots[id] = p
		if not multiplayer.is_server():
			_lines.append("SEEN %d %s %s %s" % [id, PlayerNames.display_name(id).replace(" ", "_"), p.input.bot_id == id, p.input.is_local()])
	elif id == multiplayer.get_unique_id() and not multiplayer.is_server():
		_since = NetworkTime.tick


func _on_after_tick(_delta: float, tick: int) -> void:
	if tick % LOG_EVERY == 0:
		for id: int in _bots:
			var p: Player = _bots[id]
			if is_instance_valid(p):
				var at: Vector3 = p.global_position
				_lines.append("BOT %d %d %.3f %.3f %.3f %d" % [tick, id, at.x, at.y, at.z, int(p.life.alive)])
	if _since >= 0 and tick - _since > int(WATCH_SECONDS * NetworkTime.tickrate):
		_finish()


func _finish() -> void:
	if _log == null:
		return
	for line: String in _lines:
		_log.store_line(line)
	_log.close()
	_log = null
	get_tree().quit(0)
