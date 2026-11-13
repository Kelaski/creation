extends Node
## Starting and joining a match (autoload "NetSession"). ENet for now; the Steam peer and lobby
## come with the lobby work. netfox's clock is started by its NetworkEvents autoload once the
## connection is up (netfox/events/enabled), so nothing here calls NetworkTime.start().
##
## Joining goes through a handshake on SceneMultiplayer's authentication (the same for any
## MultiplayerPeer, ENet or Steam), so a peer is "connected" (peer_connected, connected_to_server)
## only once it is through:
##   joiner -> host  {"version": GameVersion, "name": player_name}
##   host -> joiner  {"reject": reason} (and drops it), or {"phase": int, "settings": Dictionary}
##   joiner          handshake(phase, settings); gets ready (loads the map...), then finish_join()
##   joiner -> host  {"ready": true}; both complete the authentication
##
## Command line (after `--`): --host, --join=<address>, --port=<n> (default 27205).
## With neither, start_from_args() hosts, so running a map from the editor just works.

signal hosted
signal joined
signal failed(reason: String)
## Joiner: the host let us in, in this lobby phase with these settings. Call finish_join() once
## ready for it (auto_finish does so at once).
signal handshake(phase: int, settings: Dictionary)
## Joiner: we were turned away or kicked (with the host's reason), or lost the host.
signal disconnected(reason: String)

const DEFAULT_PORT: int = 27205
const MAX_CLIENTS: int = 9  ## 10 players including the host
## Seconds either side waits for the handshake to finish before dropping the connection.
const AUTH_TIMEOUT: float = 5.0
## Frames the host waits after sending a reject before dropping the peer, so the reject arrives.
const REJECT_FLUSH_FRAMES: int = 2
const LOST_HOST: String = "Lost connection to the host"
## ENet's packet throttle, set on every connection: interval (ms), acceleration, deceleration.
## Deceleration 0 turns the throttle-down off. With ENet's default (2), ordinary RTT jitter on a
## busy machine just after a join looked like congestion: the throttle fell to 2-8 of 32 for a
## whole 5 s epoch and ENet dropped 70-94% of netfox's unreliable packets (inputs and states),
## more in a row than netfox's input redundancy covers, so the host skipped the joiner's ticks
## (measured in Task 8d). netfox's redundancy already deals with real packet loss.
const THROTTLE_INTERVAL_MS: int = 5000
const THROTTLE_ACCELERATION: int = 2
const THROTTLE_DECELERATION: int = 0

## Host: returns [phase: int, settings: Dictionary] for a joiner's handshake reply. Unset, the
## reply is phase 0 with no settings. Lobby sets it.
var phase_provider: Callable
## Joiner: the name sent in the handshake (the host may use another, e.g. the Steam name).
var player_name: String = "Player"
## Joiner: the version sent in the handshake. Only tests change it.
var game_version: String = GameVersion.CURRENT
## Joiner: call finish_join() as soon as handshake arrives (the flag path, headless checks). Main
## turns it off and finishes once the map is loaded.
var auto_finish: bool = true
## Host: the name each joiner gave in its handshake, by peer id.
var peer_names: Dictionary[int, String] = {}

var _greeted: Dictionary[int, bool] = {}  ## host: joiners that passed the version check
var _turned_away: Dictionary[int, bool] = {}  ## host: joiners rejected, waiting to be dropped
var _joining: bool = false  ## the last start was join() (the joiner handlers below stay connected)
var _awaiting_finish: bool = false  ## joiner: handshake received, finish_join() not yet called
var _left: bool = true  ## joiner: disconnected already emitted for this join


## Hosts or joins from the command line. Returns "host" or "join".
func start_from_args() -> String:
	var port: int = DEFAULT_PORT
	var address: String = ""
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--port="):
			port = arg.substr(7).to_int()
		elif arg.begins_with("--join="):
			address = arg.substr(7)
	if address != "":
		join(address, port)
		return "join"
	host(port)
	return "host"


func host(port: int) -> Error:
	var peer := ENetMultiplayerPeer.new()
	var err: Error = peer.create_server(port, MAX_CLIENTS)
	if err != OK:
		failed.emit("Couldn't host on port %d (%s)" % [port, error_string(err)])
		return err
	_joining = false
	peer_names.clear()
	_greeted.clear()
	_turned_away.clear()
	var mp := _scene_multiplayer()
	mp.auth_callback = _on_auth_host
	mp.auth_timeout = AUTH_TIMEOUT
	_connect_once(mp.peer_authenticating, _tune)
	_connect_once(mp.peer_authentication_failed, _forget)
	_connect_once(mp.peer_disconnected, _forget)
	multiplayer.multiplayer_peer = peer  # netfox's NetworkEvents starts NetworkTime from here
	hosted.emit()
	return OK


func join(address: String, port: int) -> Error:
	var peer := ENetMultiplayerPeer.new()
	var err: Error = peer.create_client(address, port)
	if err != OK:
		failed.emit("Couldn't join %s:%d (%s)" % [address, port, error_string(err)])
		return err
	_joining = true
	_awaiting_finish = false
	_left = false
	var mp := _scene_multiplayer()
	mp.auth_callback = _on_auth_joiner
	mp.auth_timeout = AUTH_TIMEOUT
	_connect_once(mp.peer_authenticating, _on_joiner_authenticating)
	_connect_once(mp.peer_authentication_failed, _on_joiner_auth_failed)
	_connect_once(mp.server_disconnected, _on_server_disconnected)
	multiplayer.multiplayer_peer = peer
	_connect_once(multiplayer.connected_to_server, _on_connected)
	multiplayer.connection_failed.connect(func() -> void: failed.emit("Couldn't reach %s:%d" % [address, port]), CONNECT_ONE_SHOT)
	return OK


## Joiner: ready to play (map loaded); tells the host and finishes the handshake.
func finish_join() -> void:
	if not _awaiting_finish:
		return
	_awaiting_finish = false
	var mp := _scene_multiplayer()
	mp.send_auth(1, var_to_bytes({"ready": true}))
	mp.complete_auth(1)


## Host: drops a joiner, telling them why.
func kick(id: int, reason: String) -> void:
	if not multiplayer.is_server() or not id in multiplayer.get_peers():
		return
	_rejected.rpc_id(id, reason)
	await get_tree().process_frame  # the reliable RPC goes out before the disconnect
	if id in multiplayer.get_peers():
		_scene_multiplayer().disconnect_peer(id)


## Joiner: the host kicked us.
@rpc("authority", "call_remote", "reliable")
func _rejected(reason: String) -> void:
	_leave(reason)


## Host: a joiner's handshake message (hello or ready).
func _on_auth_host(id: int, data: PackedByteArray) -> void:
	if _turned_away.has(id):
		return
	var msg: Variant = bytes_to_var(data)
	if not msg is Dictionary:
		_turn_away(id, "Bad handshake")
		return
	var d: Dictionary = msg
	if d.has("version"):
		if str(d["version"]) != GameVersion.CURRENT:
			_turn_away(id, "Different game version (host has %s)" % GameVersion.CURRENT)
			return
		peer_names[id] = str(d.get("name", ""))
		_greeted[id] = true
		var reply: Array = phase_provider.call() if phase_provider.is_valid() else [0, {}]
		_send_auth(id, {"phase": reply[0] as int, "settings": reply[1] as Dictionary})
	elif d.get("ready", false) == true and _greeted.has(id):
		_greeted.erase(id)
		_scene_multiplayer().complete_auth(id)
	else:
		_turn_away(id, "Bad handshake")


## Host: sends a reject, then drops the joiner once it has had time to go out.
func _turn_away(id: int, reason: String) -> void:
	_turned_away[id] = true
	_greeted.erase(id)
	_send_auth(id, {"reject": reason})
	for i: int in REJECT_FLUSH_FRAMES:
		await get_tree().process_frame
	if _turned_away.has(id) and multiplayer.multiplayer_peer != null \
			and multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED:
		_scene_multiplayer().disconnect_peer(id)
	_turned_away.erase(id)


## Host: a joiner left or never got through.
func _forget(id: int) -> void:
	peer_names.erase(id)
	_greeted.erase(id)


## Joiner: connected to the host, handshake starting; says who we are.
func _on_joiner_authenticating(id: int) -> void:
	if not _joining:
		return
	_tune(id)
	_send_auth(id, {"version": game_version, "name": player_name})


## Joiner: the host's reply.
func _on_auth_joiner(_id: int, data: PackedByteArray) -> void:
	var msg: Variant = bytes_to_var(data)
	if not msg is Dictionary:
		return
	var d: Dictionary = msg
	if d.has("reject"):
		_leave(str(d["reject"]))
	elif d.has("phase"):
		_awaiting_finish = true
		handshake.emit(d["phase"] as int, d.get("settings", {}) as Dictionary)
		if auto_finish:
			finish_join()


func _on_joiner_auth_failed(_id: int) -> void:
	if _joining:
		_leave(LOST_HOST)


func _on_server_disconnected() -> void:
	if _joining:
		_leave(LOST_HOST)


## Joiner: emits disconnected once per join, with the first reason heard.
func _leave(reason: String) -> void:
	_awaiting_finish = false
	if _left:
		return
	_left = true
	disconnected.emit(reason)


func _on_connected() -> void:
	joined.emit()  # netfox's NetworkEvents starts (and syncs) NetworkTime on connection


func _send_auth(id: int, msg: Dictionary) -> void:
	_scene_multiplayer().send_auth(id, var_to_bytes(msg))


func _scene_multiplayer() -> SceneMultiplayer:
	return multiplayer as SceneMultiplayer


func _connect_once(sig: Signal, callable: Callable) -> void:
	if not sig.is_connected(callable):
		sig.connect(callable)


## ENet's throttle for one connection (see THROTTLE_DECELERATION for why). Other peers (Steam)
## have no such throttle.
func _tune(id: int) -> void:
	var enet := multiplayer.multiplayer_peer as ENetMultiplayerPeer
	if enet == null:
		return
	var p: ENetPacketPeer = enet.get_peer(id)
	if p != null:
		p.throttle_configure(THROTTLE_INTERVAL_MS, THROTTLE_ACCELERATION, THROTTLE_DECELERATION)
