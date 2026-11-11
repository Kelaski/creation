class_name NetTestMap
extends Node3D
## The test arena as a networked match: hosts or joins from the command line (see NetSession),
## and the host spawns a player for itself and each peer that joins. The MultiplayerSpawner's
## spawn function runs on every peer with the same peer id, so authority is set the same
## everywhere: the host controls each Player, its owner controls its PlayerInput.

signal player_spawned(peer_id: int, player: Player)

const PLAYER_SCENE: PackedScene = preload("res://player/player.tscn")
const DEFAULT_ACTIVE: Ability = preload("res://abilities/active/warp.tres")
const HOST_SPAWN: Vector3 = Vector3(5.4, 0.05, -1.0)
const PLAYER_SPAWN: Vector3 = Vector3(5.4, 0.05, 5.0)

@onready var _players: Node3D = $Players
@onready var _spawner: MultiplayerSpawner = $MultiplayerSpawner


func _ready() -> void:
	_spawner.spawn_function = _spawn_player
	NetSession.hosted.connect(_on_hosted)
	NetSession.start_from_args()


func _on_hosted() -> void:
	_spawner.spawn(1)
	# Spawn a joining player once their clock is synced and ticking (not on connect): a player
	# spawned earlier starts predicting on an unsynced clock and is corrected once it syncs.
	NetworkTime.after_client_sync.connect(func(id: int) -> void: _spawner.spawn(id))
	multiplayer.peer_disconnected.connect(_on_peer_left)


func _on_peer_left(id: int) -> void:
	var p: Node = _players.get_node_or_null(str(id))
	if p != null:
		p.queue_free()


func _spawn_player(data: Variant) -> Node:
	var id: int = data as int
	var p := PLAYER_SCENE.instantiate() as Player
	p.name = str(id)
	p.position = HOST_SPAWN if id == 1 else PLAYER_SPAWN
	p.get_node(^"PlayerInput").set_multiplayer_authority(id)
	(p.get_node(^"AbilitySlots") as AbilitySlots).active = DEFAULT_ACTIVE
	p.ready.connect(func() -> void: player_spawned.emit(id, p), CONNECT_ONE_SHOT)
	return p
