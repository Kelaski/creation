extends Node
## Two instances: a host and a player joined to it (directly, or through tests/tools/lag_proxy.py).
## The player's game plays a scripted input track; both write a log that
## tests/tools/compare_net.py checks. Run with tests/tools/run_net_check.sh (lan | lag).
##   host:   godot --headless --path . res://tests/headless/net_check.tscn -- --host --port=27205 --log=host.log
##   player: godot --headless --path . res://tests/headless/net_check.tscn -- --join=127.0.0.1 --port=27205 --log=client.log

const TRACK_SECONDS: float = 11.0
const HOST_TIMEOUT: float = 60.0

var _log: FileAccess
var _host_player: Player
var _host_spawn: Vector3 = Vector3.ZERO
var _me: Player
var _start_tick: int = -1
var _yaw: float = 0.0
var _lines: PackedStringArray = []  ## written at the end, so logging doesn't slow the run


func _ready() -> void:
	Engine.max_fps = 120
	var path: String = "net_check.log"
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--log="):
			path = arg.substr(6)
	_log = FileAccess.open(path, FileAccess.WRITE)
	var map: NetTestMap = (load("res://maps/net_test.tscn") as PackedScene).instantiate() as NetTestMap
	map.player_spawned.connect(_on_player_spawned)
	add_child(map)
	if multiplayer.is_server():
		multiplayer.peer_disconnected.connect(func(_id: int) -> void: _finish_host())
		get_tree().create_timer(HOST_TIMEOUT).timeout.connect(_finish_host)


func _on_player_spawned(peer_id: int, p: Player) -> void:
	if peer_id == 1:
		_host_player = p
		_host_spawn = p.global_position
		return
	p.ticked.connect(func(tick: int, is_fresh: bool) -> void: _record(p, tick, is_fresh))
	if peer_id == multiplayer.get_unique_id():
		_me = p
		var ok: bool = p.get_multiplayer_authority() == 1 and p.input.get_multiplayer_authority() == peer_id
		_log.store_line("AUTH %s" % ("ok" if ok else "bad"))
		p.input.set_process(false)  # the track below drives the input instead of the keyboard


## Host: every result for the player's character (the last one per tick wins). Player: its
## prediction, the first time each tick runs.
func _record(p: Player, tick: int, is_fresh: bool) -> void:
	if _log != null and (multiplayer.is_server() or is_fresh):
		var pos: Vector3 = p.global_position
		_lines.append("POS %d %.5f %.5f %.5f" % [tick, pos.x, pos.y, pos.z])
		_lines.append("IN %d %s %s %s %s" % [tick, p.input.move, p.input.jump_pressed, p.input.crouch_held, p.input.ability_pressed])


func _process(delta: float) -> void:
	if _me == null:
		return
	var t: float = float(NetworkTime.tick - _start_tick) / NetworkTime.tickrate
	if t >= TRACK_SECONDS:
		_flush_lines()
		get_tree().quit(0)
		return
	var move := Vector2(0, -1)
	if t >= 8.0:
		_yaw += 1.0 * delta
		move = Vector2(1, -1)
	_me.input.yaw = _yaw
	var jump: bool = _in(t, [1.0, 2.0, 3.0, 3.8, 4.6, 5.4])
	var crouch: bool = t >= 6.0 and t < 7.0
	var ability: bool = _in(t, [7.5])
	_me.input._latch(jump, crouch, false, ability, move)


## True for a moment (one press) at each of the given times.
func _in(t: float, times: Array[float]) -> bool:
	for at: float in times:
		if t >= at and t < at + 0.05:
			return true
	return false


func _finish_host() -> void:
	if _log == null:
		return
	var enet := multiplayer.multiplayer_peer as ENetMultiplayerPeer
	if enet != null and enet.host != null:
		var secs: float = Time.get_ticks_msec() / 1000.0
		print("HOST_UPLOAD bytes=%d secs=%.1f" % [enet.host.pop_statistic(ENetConnection.HOST_TOTAL_SENT_DATA), secs])
	if _host_player != null:
		var p: Vector3 = _host_player.global_position
		_log.store_line("HOSTPOS %.5f %.5f %.5f %.5f %.5f %.5f" % [p.x, p.y, p.z, _host_spawn.x, _host_spawn.y, _host_spawn.z])
	_flush_lines()
	_log.close()
	_log = null
	get_tree().quit(0)


func _flush_lines() -> void:
	for line: String in _lines:
		_log.store_line(line)
	_lines.clear()
	_log.flush()
