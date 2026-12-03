class_name DualPeer
extends MultiplayerPeerExtension
## The host's side of a game served from a separate process (prototype, 2026-12-02,
## docs/decisions/2026-12-02-local-server.md): one MultiplayerPeer for Godot made of two server
## peers, so friends reach the server over Steam while the host's own game, on the same PC and the
## same Steam account (which cannot connect to itself over Steam), reaches it over local ENet.
##
## Both inner peers are servers (unique id 1). Each joiner belongs to the inner peer it connected
## through; packets for it go there, a broadcast goes through both, and everything received from
## either is handed to Godot in arrival order. Server relay (joiner to joiner) works as usual:
## SceneMultiplayer relays through the server by peer id.

var _peers: Array[MultiplayerPeer] = []
var _owner_of: Dictionary[int, MultiplayerPeer] = {}  ## joiner id -> the inner peer it came through
var _queue: Array[Dictionary] = []  ## received: {data, peer, channel, mode}, oldest first
var _target: int = 0
var _channel: int = 0
var _mode: TransferMode = TRANSFER_MODE_RELIABLE
var _refusing: bool = false
var _closed: bool = false


## `a` and `b`: two server peers, already listening (create_server / create_host done).
func _init(a: MultiplayerPeer, b: MultiplayerPeer) -> void:
	for p: MultiplayerPeer in [a, b]:
		_peers.append(p)
		p.peer_connected.connect(_on_inner_connected.bind(p))
		p.peer_disconnected.connect(_on_inner_disconnected)


## The first inner peer (`a`): on a server process, the local side its owner's game joins.
func local_side() -> MultiplayerPeer:
	return _peers[0]


## The second inner peer (`b`): friends' side (Steam).
func remote_side() -> MultiplayerPeer:
	return _peers[1]


## Which inner peer `id` came through (null: not connected).
func owner_of(id: int) -> MultiplayerPeer:
	return _owner_of.get(id)


func _on_inner_connected(id: int, from: MultiplayerPeer) -> void:
	if _owner_of.has(id) or id == 1:
		from.disconnect_peer(id, true)  # the same id on both sides (vanishingly rare): turn it away
		return
	_owner_of[id] = from
	peer_connected.emit(id)


func _on_inner_disconnected(id: int) -> void:
	if _owner_of.erase(id):
		peer_disconnected.emit(id)


func _poll() -> void:
	if _closed:
		return
	for p: MultiplayerPeer in _peers:
		p.poll()
		while p.get_available_packet_count() > 0:
			var from: int = p.get_packet_peer()
			var channel: int = p.get_packet_channel()
			var mode: TransferMode = p.get_packet_mode()
			_queue.append({"data": p.get_packet(), "peer": from, "channel": channel, "mode": mode})


func _get_available_packet_count() -> int:
	return _queue.size()


func _get_packet_script() -> PackedByteArray:
	if _queue.is_empty():
		return PackedByteArray()
	return _queue.pop_front().data


func _get_packet_peer() -> int:
	return _queue[0].peer if not _queue.is_empty() else 0


func _get_packet_channel() -> int:
	return _queue[0].channel if not _queue.is_empty() else 0


func _get_packet_mode() -> TransferMode:
	return _queue[0].mode if not _queue.is_empty() else TRANSFER_MODE_RELIABLE


func _put_packet_script(buffer: PackedByteArray) -> Error:
	if _closed:
		return ERR_UNCONFIGURED
	if _target > 0:
		var p: MultiplayerPeer = _owner_of.get(_target)
		if p == null:
			return ERR_INVALID_PARAMETER
		return _send(p, _target, buffer)
	# 0: everyone; -id: everyone but id (the side without it sends to all of its own)
	var err: Error = OK
	for p: MultiplayerPeer in _peers:
		var e: Error = _send(p, _target, buffer)
		if e != OK:
			err = e
	return err


## The second side (Steam) gets "unreliable ordered" as plain unreliable: Steam has no such mode
## and GodotSteam sends it reliable, so one lost netfox state would hold back every state after
## it until resent (docs/decisions/2026-12-03-steam-sending.md). netfox drops a state that arrives
## after a newer one. The local side keeps the mode (127.0.0.1 loses nothing).
func _send(p: MultiplayerPeer, target: int, buffer: PackedByteArray) -> Error:
	p.transfer_channel = _channel
	p.transfer_mode = TRANSFER_MODE_UNRELIABLE if _mode == TRANSFER_MODE_UNRELIABLE_ORDERED and p != _peers[0] 			else _mode
	p.set_target_peer(target)
	return p.put_packet(buffer)


func _get_max_packet_size() -> int:
	return 1 << 20


func _set_target_peer(peer: int) -> void:
	_target = peer


func _set_transfer_channel(channel: int) -> void:
	_channel = channel


func _get_transfer_channel() -> int:
	return _channel


func _set_transfer_mode(mode: TransferMode) -> void:
	_mode = mode


func _get_transfer_mode() -> TransferMode:
	return _mode


func _get_unique_id() -> int:
	return 1


func _is_server() -> bool:
	return true


func _is_server_relay_supported() -> bool:
	return true


func _set_refuse_new_connections(enable: bool) -> void:
	_refusing = enable
	for p: MultiplayerPeer in _peers:
		p.refuse_new_connections = enable


func _is_refusing_new_connections() -> bool:
	return _refusing


func _disconnect_peer(peer: int, force: bool) -> void:
	var p: MultiplayerPeer = _owner_of.get(peer)
	if p != null:
		p.disconnect_peer(peer, force)


func _get_connection_status() -> ConnectionStatus:
	return CONNECTION_DISCONNECTED if _closed else CONNECTION_CONNECTED


func _close() -> void:
	if _closed:
		return
	_closed = true
	for p: MultiplayerPeer in _peers:
		p.close()
	_owner_of.clear()
	_queue.clear()
