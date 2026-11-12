class_name NetTestMap
extends Node3D
## The test arena as a networked match: hosts or joins from the command line (see NetSession),
## and the host spawns a player for itself and each peer that joins. The MultiplayerSpawner's
## spawn function runs on every peer with the same data, so authority and abilities are set the
## same everywhere: the host controls each Player, its owner controls its PlayerInput.
##
## Abilities for this test: set Test Active / Test Passive on this node in the Inspector, or
## override on the command line (after `--`) with --active=<name> --passive=<name>, where
## <name> is a file in abilities/active/ or abilities/passive/ (e.g. grapple, double_jump).
## The host's choice applies to everyone. --weapon=<id> (an id in Weapons.ORDER, e.g. sniper)
## gives everyone that weapon; --teams=2 puts players on teams 0 and 1 by join order instead of
## free-for-all.

signal player_spawned(peer_id: int, player: Player)

const PLAYER_SCENE: PackedScene = preload("res://player/player.tscn")
const HOST_SPAWN: Vector3 = Vector3(5.4, 0.05, -1.0)
const PLAYER_SPAWN: Vector3 = Vector3(5.4, 0.05, 5.0)

@export var test_active: Ability = preload("res://abilities/active/warp.tres")
@export var test_passive: Ability
@export var test_weapon: String = "ar"

@onready var _players: Node3D = $Players
@onready var _spawner: MultiplayerSpawner = $MultiplayerSpawner
@onready var _hud: PlayerHud = $PlayerHud
@onready var _combat: Combat = $Combat

var _rules: FfaRules = FfaRules.new()


func _ready() -> void:
	_read_ability_args()
	_combat.rules = _rules
	_spawner.spawn_function = _spawn_player
	player_spawned.connect(_on_player_spawned)
	NetSession.hosted.connect(_on_hosted)
	NetSession.start_from_args()


func _read_ability_args() -> void:
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--active="):
			test_active = _load_ability("active", arg.substr(9))
		elif arg.begins_with("--passive="):
			test_passive = _load_ability("passive", arg.substr(10))
		elif arg.begins_with("--weapon="):
			var id: String = arg.substr(9)
			if Weapons.of(id) != null:
				test_weapon = id
			else:
				push_warning("No weapon called '%s' (one of %s)" % [id, Weapons.ORDER])
		elif arg == "--teams=2":
			_rules.teams = 2


func _load_ability(kind: String, ability_name: String) -> Ability:
	if ability_name == "" or ability_name == "none":
		return null
	var path: String = "res://abilities/%s/%s.tres" % [kind, ability_name]
	if not ResourceLoader.exists(path):
		push_warning("No %s ability called '%s' (looked for %s)" % [kind, ability_name, path])
		return null
	return load(path) as Ability


func _on_hosted() -> void:
	_spawner.spawn(_spawn_data(1))
	# Spawn a joining player once their clock is synced and ticking (not on connect): a player
	# spawned earlier starts predicting on an unsynced clock and is corrected once it syncs.
	NetworkTime.after_client_sync.connect(func(id: int) -> void: _spawner.spawn(_spawn_data(id)))
	multiplayer.peer_disconnected.connect(_on_peer_left)


## What every peer needs to build the same player: its id, team, and the host's ability and
## weapon choice. The team is worked out here on the host (join order), so every peer agrees.
func _spawn_data(id: int) -> Dictionary:
	return {
		"id": id,
		"active": test_active.resource_path if test_active else "",
		"passive": test_passive.resource_path if test_passive else "",
		"weapon": test_weapon,
		"team": _rules.team_of(id),
	}


func _on_peer_left(id: int) -> void:
	var p: Node = _players.get_node_or_null(str(id))
	if p != null:
		p.queue_free()


func _spawn_player(data: Variant) -> Node:
	var d: Dictionary = data as Dictionary
	var id: int = d["id"] as int
	var p := PLAYER_SCENE.instantiate() as Player
	p.name = str(id)
	p.position = HOST_SPAWN if id == 1 else PLAYER_SPAWN
	p.get_node(^"PlayerInput").set_multiplayer_authority(id)
	var slots := p.get_node(^"AbilitySlots") as AbilitySlots
	slots.active = load(d["active"]) as Ability if d["active"] != "" else null
	slots.passive = load(d["passive"]) as Ability if d["passive"] != "" else null
	p.team = d["team"] as int
	(p.get_node(^"PlayerWeapon") as PlayerWeapon).weapon_id = d["weapon"] as String  # refilled in its _ready
	p.ready.connect(func() -> void: player_spawned.emit(id, p), CONNECT_ONE_SHOT)
	return p


func _on_player_spawned(id: int, p: Player) -> void:
	_combat.register(p)  # on every peer: max health for its weapon, and its shots (host)
	if id == multiplayer.get_unique_id():
		_hud.bind(p)
