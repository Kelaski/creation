extends CanvasLayer
## Debug statistics in the top-left corner (for playtests, 2026-12-03): this game's frame rate and
## frame times, netfox's cost per frame and how many ticks it re-simulates, the connection (ping,
## jitter, loss where the transport reports it), how far behind other players are drawn and how late
## each player's inputs reach the server, and the server's own numbers. Shown by the General tab
## setting "Show debug stats" (GameSettings.show_debug_stats, off by default); F3 flips that setting.
##
## Main makes one at /root/Main/DebugStats in every game, the server process too: the server
## measures itself the same way and sends its numbers to everyone every SEND_S (_net_server, the
## same node path everywhere). A host that plays (listen server) is its own server.
## Everything here is render-only: nothing is rolled back.

const WINDOW_S: float = 1.0  ## numbers cover the last second
const REFRESH_S: float = 0.25  ## how often the text is rebuilt
const SEND_S: float = 0.5  ## server: how often it sends its numbers
const QUEUE_MAX_US: int = 60_000_000  ## a send queue time above a minute is a sentinel, not a time
const TOGGLE_KEY: Key = KEY_F3
const SERVER_STALE_S: float = 2.0  ## the server's numbers are shown as old after this long

var _label: Label
var _frames: Array[Vector3] = []  ## (time s, frame ms, netfox ms) per frame, last WINDOW_S
var _ticks: Array[Vector2] = []  ## (time s, replayed ticks) per frame, last WINDOW_S
var _loop_start_us: int = -1
var _netfox_us: int = 0  ## this frame's netfox tick loop
var _rb_ticks: int = 0  ## this frame's rollback ticks (every tick runs through them)
var _fwd_ticks: int = 0  ## this frame's new ticks: the rest of the rollback ticks were replays
var _refresh_s: float = 0.0
var _send_s: float = 0.0
var _server: Dictionary = {}  ## the server's latest numbers (see _summary)
var _server_at: float = -1.0
var _server_mode: bool = false  ## no screen: measure and send only


func _init() -> void:
	name = "DebugStats"
	layer = 50  # over the HUD, under nothing that matters


func _ready() -> void:
	process_priority = 1000  # after everything else this frame, so the frame's work is in
	_server_mode = DisplayServer.get_name() == "headless"
	NetworkTime.before_tick_loop.connect(func() -> void: _loop_start_us = Time.get_ticks_usec())
	NetworkTime.after_tick_loop.connect(func() -> void:
		if _loop_start_us >= 0:
			_netfox_us += Time.get_ticks_usec() - _loop_start_us
			_loop_start_us = -1)
	NetworkRollback.after_process_tick.connect(func(_t: int) -> void: _rb_ticks += 1)
	NetworkTime.after_tick.connect(func(_d: float, _t: int) -> void: _fwd_ticks += 1)
	if _server_mode:
		return
	var panel := PanelContainer.new()
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.position = Vector2(12, Minimap.screen_bottom() + 12.0)  # under the minimap (follows its size)
	var bg := StyleBoxFlat.new()
	bg.bg_color = Color(0, 0, 0, 0.55)
	bg.set_content_margin_all(8)
	bg.set_corner_radius_all(4)
	panel.add_theme_stylebox_override("panel", bg)
	_label = Label.new()
	_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_label.add_theme_font_size_override("font_size", 14)
	_label.add_theme_color_override("font_color", Color.WHITE)
	_label.add_theme_color_override("font_outline_color", Color.BLACK)
	_label.add_theme_constant_override("outline_size", 3)
	panel.add_child(_label)
	add_child(panel)


func _unhandled_key_input(event: InputEvent) -> void:
	var k := event as InputEventKey
	if k != null and k.pressed and not k.echo and k.keycode == TOGGLE_KEY:
		GameSettings.show_debug_stats = not GameSettings.show_debug_stats
		visible = GameSettings.show_debug_stats
		if GameSettings.loaded:  # the game's own settings file (never a test's run)
			GameSettings.save()
		get_viewport().set_input_as_handled()


func _process(delta: float) -> void:
	visible = GameSettings.show_debug_stats
	if _label != null:
		(_label.get_parent() as Control).position.y = Minimap.screen_bottom() + 12.0
	var now: float = Time.get_ticks_msec() / 1000.0
	_frames.append(Vector3(now, delta * 1000.0, _netfox_us / 1000.0))
	_ticks.append(Vector2(now, maxi(0, _rb_ticks - _fwd_ticks)))
	_netfox_us = 0
	_rb_ticks = 0
	_fwd_ticks = 0
	while not _frames.is_empty() and now - _frames[0].x > WINDOW_S:
		_frames.pop_front()
	while not _ticks.is_empty() and now - _ticks[0].x > WINDOW_S:
		_ticks.pop_front()
	if _is_server():
		_send_s += delta
		if _send_s >= SEND_S:
			_send_s = 0.0
			_server = _summary()
			_server_at = now
			if multiplayer.get_peers().size() > 0:
				_net_server.rpc(_server)
	if _server_mode or not visible:
		return
	_refresh_s += delta
	if _refresh_s >= REFRESH_S:
		_refresh_s = 0.0
		_label.text = _text(now)


func _is_server() -> bool:
	return multiplayer.has_multiplayer_peer() and not multiplayer.multiplayer_peer is OfflineMultiplayerPeer \
			and multiplayer.is_server()


## This game's numbers over the last WINDOW_S: fps, frame ms (mean, worst), netfox ms per frame
## (mean, worst), replayed ticks per frame (mean), players in the match.
func _summary() -> Dictionary:
	var n: int = maxi(_frames.size(), 1)
	var frame_sum: float = 0.0
	var frame_worst: float = 0.0
	var nf_sum: float = 0.0
	var nf_worst: float = 0.0
	for f: Vector3 in _frames:
		frame_sum += f.y
		frame_worst = maxf(frame_worst, f.y)
		nf_sum += f.z
		nf_worst = maxf(nf_worst, f.z)
	var rb_sum: float = 0.0
	for t: Vector2 in _ticks:
		rb_sum += t.y
	return {
		"fps": _frames.size() / WINDOW_S, "frame": frame_sum / n, "frame_worst": frame_worst,
		"netfox": nf_sum / n, "netfox_worst": nf_worst, "rollback": rb_sum / maxi(_ticks.size(), 1),
		"players": _players().size(),
	}.merged(_steam_server())


## Server with a Steam side: Steam's own numbers over its joiners: upload (KB/s, all of them) and
## the worst send queue (ms; above a few ms, Steam's send rate limit is holding messages back).
## Empty without one.
func _steam_server() -> Dictionary:
	var dual := multiplayer.multiplayer_peer as DualPeer
	var side := dual.remote_side() as SteamMultiplayerPeer if dual != null else null
	if side == null:
		return {}
	var out_bps: float = 0.0
	var worst_ms: float = -1.0  # none valid yet
	for id: int in multiplayer.get_peers():
		if dual.owner_of(id) != side:
			continue
		var st: Dictionary = _steam_status(side, id)
		out_bps += float(st.get("bytes_out_per_second", 0.0))
		worst_ms = maxf(worst_ms, queue_ms(int(st.get("queue_time", -1))))
	return {"steam_out_kbs": out_bps / 1000.0, "steam_queue_ms": worst_ms}


## Steam's real-time status of the connection to `id` through `peer` (GodotSteam's
## getConnectionRealTimeStatus: ping, local_quality, bytes_out_per_second, queue_time, ...). Empty
## if there is none.
func _steam_status(peer: SteamMultiplayerPeer, id: int) -> Dictionary:
	var p: SteamPacketPeer = peer.get_peer(id)
	if p == null:
		return {}
	var r: Dictionary = Steam.getConnectionRealTimeStatus(p.get_connection_handle(), 0)
	var st: Variant = r.get("connection_status", r)
	return st if st is Dictionary else {}


## The server's numbers (see _summary), for everyone. Only the server's word counts.
@rpc("authority", "call_remote", "unreliable_ordered")
func _net_server(stats: Dictionary) -> void:
	if multiplayer.get_remote_sender_id() != 1:
		return
	_server = stats
	_server_at = Time.get_ticks_msec() / 1000.0


func _players() -> Array[Player]:
	var out: Array[Player] = []
	var m: Node = get_parent().get_node_or_null(^"Match")
	if m == null or not m.is_inside_tree():
		return out
	for n: Node in m.get_node(^"Players").get_children():
		if n is Player:
			out.append(n as Player)
	return out


## This game's own player, on a joiner (none on the server or before it spawns).
func _own_player() -> Player:
	if not multiplayer.has_multiplayer_peer() or multiplayer.is_server():
		return null
	for p: Player in _players():
		if p.name.to_int() == multiplayer.get_unique_id():
			return p
	return null


func _text(now: float) -> String:
	var me: Dictionary = _summary()
	var lines: PackedStringArray = []
	lines.append("FPS %d   frame %.1f ms (worst %.1f)" % [roundi(me.fps), me.frame, me.frame_worst])
	lines.append("netfox %.2f ms/frame (worst %.1f)   replayed %.1f ticks/frame" % [me.netfox, me.netfox_worst, me.rollback])
	lines.append(_connection_line())
	if RemoteView.shown_tick >= 0.0:
		lines.append("others drawn %d ms behind" % roundi(RemoteView.buffer_ticks / NetworkTime.tickrate * 1000.0))
	var late: PackedStringArray = []
	var m: Node = get_parent().get_node_or_null(^"Match")
	for p: Player in _players():
		if p.remote_view != null and p.remote_view.active:
			var who: String = m.call("display_name", p.name.to_int()) if m != null and m.has_method("display_name") else str(p.name)
			late.append("%s %d ms" % [who, roundi(p.remote_view.lag_ticks / NetworkTime.tickrate * 1000.0)])
	if not late.is_empty():
		lines.append("inputs late: " + ", ".join(late))
	var own: Player = _own_player()
	if own != null and own.remote_view != null:
		# This game's own numbers: how late the server says our inputs reach it, and how far our tick
		# runs from netfox's estimate of the server's clock (negative: behind, so inputs arrive late).
		lines.append("your inputs %d ms late   clock %+d ms vs the server's" % [
			roundi(own.remote_view.reported_lag_ticks() / NetworkTime.tickrate * 1000.0),
			roundi((NetworkTime.time - NetworkTimeSynchronizer.get_time()) * 1000.0)])
	if not _server.is_empty() and not _is_server():
		var old: String = "  (old)" if now - _server_at > SERVER_STALE_S else ""
		lines.append("server: %d fps   frame %.1f ms (worst %.1f)   netfox %.2f ms (worst %.1f)   replayed %.1f ticks/frame   %d players%s" % [
			roundi(float(_server.get("fps", 0))), float(_server.get("frame", 0)), float(_server.get("frame_worst", 0)),
			float(_server.get("netfox", 0)), float(_server.get("netfox_worst", 0)), float(_server.get("rollback", 0)),
			int(_server.get("players", 0)), old])
		if _server.has("steam_out_kbs"):
			lines.append(steam_server_line(_server))
	elif _is_server():
		lines.append("you are the server (%d players)" % me.players)
		if me.has("steam_out_kbs"):
			lines.append(steam_server_line(me))
	return "\n".join(lines)


## Steam's send queue time (µs) in ms; -1 when it is not a real time. Steam fills it only when a
## connection uses one lane (with several, each lane has its own), else it reads INT64_MAX.
static func queue_ms(usec: int) -> float:
	if usec < 0 or usec > QUEUE_MAX_US:
		return -1.0
	return usec / 1000.0


static func steam_server_line(stats: Dictionary) -> String:
	var q: float = float(stats.get("steam_queue_ms", -1.0))
	return "server Steam upload %d KB/s   send queue %s" % [
		roundi(float(stats.get("steam_out_kbs", 0))), "%.1f ms" % q if q >= 0.0 else "n/a"]


## How this game is connected: the transport, ping and jitter to the server, and loss (ENet) or the
## share of packets delivered (Steam, as Steam measures it).
func _connection_line() -> String:
	var peer: MultiplayerPeer = multiplayer.multiplayer_peer if multiplayer.has_multiplayer_peer() else null
	if peer == null or peer is OfflineMultiplayerPeer:
		return "offline"
	if multiplayer.is_server():
		var kind: String = "Steam + local" if peer is DualPeer else ("Steam" if peer is SteamMultiplayerPeer else "ENet")
		return "hosting (%s)   %d joiners" % [kind, multiplayer.get_peers().size()]
	var kind: String = "Steam" if peer is SteamMultiplayerPeer else "local server (ENet)"
	var line: String = "%s   ping %d ms ±%d" % [kind, roundi(NetworkTime.remote_rtt * 1000.0), roundi(NetworkTimeSynchronizer.rtt_jitter * 1000.0)]
	var steam_peer := peer as SteamMultiplayerPeer
	if steam_peer != null:
		var st: Dictionary = _steam_status(steam_peer, 1)
		if st.has("local_quality"):
			line += "   delivered %d%%" % roundi(float(st.local_quality) * 100.0)
	var enet := peer as ENetMultiplayerPeer
	if enet != null:
		var p: ENetPacketPeer = enet.get_peer(1)
		if p != null:
			var loss: float = p.get_statistic(ENetPacketPeer.PEER_PACKET_LOSS) / float(ENetPacketPeer.PACKET_LOSS_SCALE)
			line += "   loss %.1f%%" % (loss * 100.0)
	return line
