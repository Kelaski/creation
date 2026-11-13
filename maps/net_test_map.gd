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
##
## --mode=tag (on the host) plays tag mode: two teams, joiners on the smaller one, and the
## TagMatch node runs the rounds from the moment the host starts. The mode travels in each
## player's spawn data, so a joining game needs no flag (and one it passes is ignored). If the
## map can't play tag (TagMatch.start() finds no round), it says so and plays free-for-all.

signal player_spawned(peer_id: int, player: Player)

const PLAYER_SCENE: PackedScene = preload("res://player/player.tscn")
const HOST_SPAWN: Vector3 = Vector3(5.4, 0.05, -1.0)
const PLAYER_SPAWN: Vector3 = Vector3(5.4, 0.05, 5.0)
const MODE_FFA: String = "ffa"
const MODE_TAG: String = "tag"
## Tag mode: the most physics frames the host waits for the arena's collision before starting.
const WORLD_WAIT_FRAMES: int = 30

@export var test_active: Ability = preload("res://abilities/active/warp.tres")
@export var test_passive: Ability
@export var test_weapon: String = "ar"

@onready var _players: Node3D = $Players
@onready var _spawner: MultiplayerSpawner = $MultiplayerSpawner
@onready var _hud: PlayerHud = $PlayerHud
@onready var _combat: Combat = $Combat
@onready var _tag_match: TagMatch = $TagMatch

var _ffa: FfaRules = FfaRules.new()
var _rules: MatchRules = _ffa
var _tag_wanted: bool = false  ## --mode=tag (it only counts on the host)
var _starting: bool = false  ## host: waiting for the arena before tag mode starts
var _waiting: Array[int] = []  ## host: peers whose clocks synced meanwhile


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
			_ffa.teams = 2
		elif arg == "--mode=tag":
			_tag_wanted = true


func _load_ability(kind: String, ability_name: String) -> Ability:
	if ability_name == "" or ability_name == "none":
		return null
	var path: String = "res://abilities/%s/%s.tres" % [kind, ability_name]
	if not ResourceLoader.exists(path):
		push_warning("No %s ability called '%s' (looked for %s)" % [kind, ability_name, path])
		return null
	return load(path) as Ability


func _on_hosted() -> void:
	# Spawn a joining player once their clock is synced and ticking (not on connect): a player
	# spawned earlier starts predicting on an unsynced clock and is corrected once it syncs.
	NetworkTime.after_client_sync.connect(_on_client_synced)
	multiplayer.peer_disconnected.connect(_on_peer_left)
	if _tag_wanted:
		_starting = true
		await _start_tag()
		_starting = false
	_spawner.spawn(_spawn_data(1))
	for id: int in _waiting:
		if id in multiplayer.get_peers():
			_join(id)
	_waiting.clear()


## Host: starts the tag match once the arena's collision is in the physics world (the match
## picks zones by line of sight and spawn points by the floor under them), and makes its rules
## Combat's. If no round can be played here, free-for-all stays.
func _start_tag() -> void:
	var waited: int = 0
	while not _tag_match.world_ready() and waited < WORLD_WAIT_FRAMES:
		await get_tree().physics_frame
		waited += 1
	_tag_match.start()
	if _tag_match.active:
		_use_tag_rules()
	else:
		push_error("NetTestMap: --mode=tag, but no tag round can be played on this map; playing free-for-all")


func _use_tag_rules() -> void:
	_rules = _tag_match.rules
	_combat.rules = _rules


func _on_client_synced(id: int) -> void:
	if _starting:
		_waiting.append(id)
	else:
		_join(id)


## Host: a joiner's game gets the tag state first, then their player. If a tag round has been
## announced but hasn't started (its 12-tick lead), the spawn waits until that tick has run:
## everyone moves to their zones on it, and the joiner should be put by their team there.
func _join(id: int) -> void:
	var from: int = _tag_match.pending_round_tick()  # -1 unless a tag round is about to start
	if from >= 0:
		while (await NetworkTime.after_tick)[1] < from:
			pass
		if not id in multiplayer.get_peers():
			return  # left meanwhile
	_tag_match.send_snapshot_to(id)  # nothing unless a tag match is on
	_spawner.spawn(_spawn_data(id))


## What every peer needs to build the same player: its id, team, where it starts, the mode, and
## the host's ability and weapon choice. The team is worked out here on the host (free-for-all:
## join order; tag: the smaller team), so every peer agrees. The place is the rules' spawn point
## if they pick one (tag: near the player's team), else the test's fixed spots.
func _spawn_data(id: int) -> Dictionary:
	var team: int = _rules.assign_team(id)
	var at: Variant = _rules.spawn_point(id)
	if not at is Vector3:
		at = HOST_SPAWN if id == 1 else PLAYER_SPAWN
	return {
		"id": id,
		"active": test_active.resource_path if test_active else "",
		"passive": test_passive.resource_path if test_passive else "",
		"weapon": test_weapon,
		"team": team,
		"pos": at,
		"mode": MODE_TAG if _rules is TagRules else MODE_FFA,
	}


func _on_peer_left(id: int) -> void:
	_waiting.erase(id)
	var p: Node = _players.get_node_or_null(str(id))
	if p != null:
		p.queue_free()


func _spawn_player(data: Variant) -> Node:
	var d: Dictionary = data as Dictionary
	var id: int = d["id"] as int
	if d["mode"] == MODE_TAG and not _rules is TagRules:
		_use_tag_rules()  # a joined game: the host is playing tag
	var p := PLAYER_SCENE.instantiate() as Player
	p.name = str(id)
	p.position = d["pos"] as Vector3
	p.get_node(^"PlayerInput").set_multiplayer_authority(id)
	var slots := p.get_node(^"AbilitySlots") as AbilitySlots
	slots.active = load(d["active"]) as Ability if d["active"] != "" else null
	slots.passive = load(d["passive"]) as Ability if d["passive"] != "" else null
	p.team = d["team"] as int
	_rules.note_team(id, p.team)
	(p.get_node(^"PlayerWeapon") as PlayerWeapon).weapon_id = d["weapon"] as String  # refilled in its _ready
	p.ready.connect(func() -> void: player_spawned.emit(id, p), CONNECT_ONE_SHOT)
	return p


func _on_player_spawned(id: int, p: Player) -> void:
	_combat.register(p)  # on every peer: max health for its weapon, and its shots (host)
	if id == multiplayer.get_unique_id():
		_hud.bind(p)
