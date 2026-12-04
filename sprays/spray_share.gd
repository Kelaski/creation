class_name SprayShare
extends Node
## Shares every player's spray picture (docs/decisions/2026-12-03-sprays.md). A child of the Lobby
## autoload (/root/Lobby/Sprays on every game). Once a game is in the lobby's roster it sends its
## saved spray to the host, once; the host checks it (SprayImage.decode) and relays it to everyone,
## and sends the ones it has to each new joiner. Every game keeps a texture per player. Nothing here
## is in rollback: placing a spray is SprayLayer's job, and sends only a position.

signal image_changed(id: int)

## peer id -> that player's spray (every game).
var textures: Dictionary[int, Texture2D] = {}
var _bytes: Dictionary[int, PackedByteArray] = {}  ## host: what it relays to new joiners
var _sent: bool = false  ## ours went out for this roster membership
var _lobby: Node


func _ready() -> void:
	_lobby = get_parent()
	if _lobby.has_signal("changed"):
		_lobby.connect("changed", _on_lobby_changed)
	multiplayer.peer_connected.connect(_on_peer_connected)
	multiplayer.peer_disconnected.connect(_on_peer_disconnected)


## This player's spray, or null.
func texture_of(id: int) -> Texture2D:
	return textures.get(id) as Texture2D


## Sends our saved spray to the host (again, after the player picked a new one). False if there is
## no spray or no host to send to.
func share() -> bool:
	var bytes: PackedByteArray = SprayImage.load_saved()
	if bytes.is_empty() or not _connected():
		return false
	req_upload.rpc_id(Lobby.HOST_ID, bytes)
	return true


## Forgets every spray (leaving the lobby).
func clear() -> void:
	textures.clear()
	_bytes.clear()
	_sent = false


@rpc("any_peer", "call_local", "reliable")
func req_upload(bytes: PackedByteArray) -> void:
	if not multiplayer.is_server():
		return
	var id: int = multiplayer.get_remote_sender_id()
	if id == 0:
		id = multiplayer.get_unique_id()
	var roster: Dictionary = _lobby.get("roster")
	if not roster.has(id) or SprayImage.decode(bytes) == null:
		return
	_bytes[id] = bytes
	_ev_image.rpc(id, bytes)


@rpc("authority", "call_local", "reliable")
func _ev_image(id: int, bytes: PackedByteArray) -> void:
	var img: Image = SprayImage.decode(bytes)
	if img == null:
		return
	textures[id] = SprayImage.texture(img)
	image_changed.emit(id)


@rpc("authority", "call_local", "reliable")
func _ev_drop(id: int) -> void:
	if textures.erase(id):
		image_changed.emit(id)


func _connected() -> bool:
	var peer: MultiplayerPeer = multiplayer.multiplayer_peer
	return peer != null and not peer is OfflineMultiplayerPeer \
			and peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED


func _on_lobby_changed() -> void:
	if not _connected():
		return
	var roster: Dictionary = _lobby.get("roster")
	if not roster.has(multiplayer.get_unique_id()):
		_sent = false
		return
	if not _sent:
		_sent = true
		share()


func _on_peer_connected(id: int) -> void:
	if not multiplayer.is_server():
		return
	for owner: int in _bytes:
		_ev_image.rpc_id(id, owner, _bytes[owner])


func _on_peer_disconnected(id: int) -> void:
	if multiplayer.is_server() and _bytes.erase(id):
		_ev_drop.rpc(id)
