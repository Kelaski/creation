class_name NetTestMap
extends Node3D
## The test arena as a networked match. The MultiplayerSpawner's spawn function runs on every peer
## with the same data, so authority and abilities are set the same everywhere: the host controls
## each Player, its owner controls its PlayerInput.
##
## Two ways to start it:
##
## Configured (the game): Main calls configure(settings, roster) with the Lobby's settings and
## roster before the map enters the tree. Hosting and joining are Main's job. The arena (TestArena
## swapped for the one in ARENA_SCENES), the mode and kill target come from the settings, each player's weapon and abilities from their roster entry. The
## host spawns a player once they are in the match (roster in_match) and their clock has synced
## (NetSession.is_synced), checks again on Lobby.changed (a mid-match Join) and NetSession.peer_synced,
## and despawns one whose in_match turns false. The match's end goes to Lobby.end_match.
##
## Unconfigured (opened from the editor, the headless checks): hosts or joins from the command line
## (see NetSession), and the host spawns a player for itself and each peer that joins.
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
const StartTrace := preload("res://net/start_trace.gd")
const HOST_SPAWN: Vector3 = Vector3(5.4, 0.05, -1.0)
const PLAYER_SPAWN: Vector3 = Vector3(5.4, 0.05, 5.0)
const MODE_FFA: String = "ffa"
const MODE_TAG: String = "tag"
## Robot waves (docs/decisions/2026-12-07-scrapyard-mode.md): configured only, small map only.
const MODE_SCRAPYARD: String = "scrapyard"
## The player alone with standing dummies (docs/decisions/2026-12-11-training-lobby-news.md): configured only.
const MODE_TRAINING: String = "training"
## Tag mode: the most physics frames the host waits for the arena's collision before starting.
const WORLD_WAIT_FRAMES: int = 30
## Configured: the arenas a lobby can pick (settings["map"]), each swapped in for TestArena. Its
## keys are Arena.MAP_SIZES (the shared list Lobby.set_map checks; lobby_check keeps them equal).
const ARENA_SCENES: Dictionary[String, PackedScene] = {
	"small": preload("res://maps/arena_small_01.tscn"),
	"medium": preload("res://maps/arena_medium_01.tscn"),
	"large": preload("res://maps/arena_large_01.tscn"),
}
## Configured: the arena when settings has no "map" (or one not in ARENA_SCENES).
const DEFAULT_MAP: String = "small"

@export var test_active: Ability = preload("res://abilities/active/warp.tres")
@export var test_passive: Ability
@export var test_weapon: String = "ar"

## The Lobby to follow when configured; the autoload when unset (tests inject their own).
var lobby: Node

@onready var _players: Node3D = $Players
@onready var _spawner: MultiplayerSpawner = $MultiplayerSpawner
@onready var _hud: PlayerHud = $PlayerHud
@onready var _combat: Combat = $Combat
@onready var _tag_match: TagMatch = $TagMatch
@onready var _scores: MatchScores = $MatchScores
@onready var _ffa_match: FfaMatch = $FfaMatch

var _ffa: FfaRules = FfaRules.new()
var _rules: MatchRules = _ffa
var _tag_wanted: bool = false  ## --mode=tag, or a configured tag match (it only counts on the host)
var _starting: bool = false  ## host: waiting for the arena before tag mode starts
var _waiting: Array[int] = []  ## host, flag path: peers whose clocks synced meanwhile
var _configured: bool = false  ## configure() was called
var _roster: Dictionary[int, Dictionary] = {}  ## configured: the lobby's roster
var _joining: Dictionary[int, bool] = {}  ## host, configured: spawns waiting for a tag round's start
var _time_limit: int = 0  ## configured free-for-all: minutes (0: no clock)
var _scrap_wanted: bool = false  ## configured Scrapyard
var _robot_level: String = ScrapyardLevel.DEFAULT  ## configured Scrapyard: its difficulty
var _scrapyard: ScrapyardMatch  ## Scrapyard's run (every game, same path), else null
var _training_wanted: bool = false  ## configured Training
var _training: TrainingMatch  ## Training's dummies, else null
var _bots: BotDirector  ## host: the bots' routes and brains, made with the first bot
var _flag_bots: int = 0  ## flag path: --bots=N
var _flag_bot_level: String = Bots.DEFAULT_LEVEL  ## flag path: --bot-level=easy|medium|hard


## Main, before the map enters the tree: the lobby's settings ({mode, kill_target, ...}) and roster
## (peer id -> {name, weapon, active, passive, in_match, ...}).
func configure(settings: Dictionary, roster: Dictionary[int, Dictionary]) -> void:
	_configured = true
	_roster = roster
	_tag_wanted = settings.get("mode", MODE_FFA) == MODE_TAG
	_scrap_wanted = settings.get("mode", MODE_FFA) == MODE_SCRAPYARD
	_robot_level = str(settings.get("robot_level", ScrapyardLevel.DEFAULT))
	_training_wanted = settings.get("mode", MODE_FFA) == MODE_TRAINING
	_ffa.kill_target = settings.get("kill_target", 0) as int if not _training_wanted else 0
	_time_limit = maxi(int(settings.get("time_limit", 0)), 0)
	_use_arena(Lobby.SCRAPYARD_MAP if _scrap_wanted else str(settings.get("map", DEFAULT_MAP)))
	_use_time_of_day(str(settings.get("tod", ArenaTimeOfDay.DEFAULT_PRESET)), settings.get("tod_cycle", false) == true,
			int(settings.get("tod_tick", 0)))


## Configured: the round's time-of-day preset (the host's roll, from settings["tod"]) on the
## arena's TimeOfDay node, before it enters the tree. Render-only: each peer lights its own copy.
## With the cycle on, the preset is where the day/night loop starts, counted from origin_tick.
func _use_time_of_day(preset_id: String, cycle: bool, origin_tick: int) -> void:
	var tod := get_node(^"Arena").get_node_or_null(^"TimeOfDay") as ArenaTimeOfDay
	if tod == null:
		push_warning("NetTestMap: the arena has no TimeOfDay node")
		return
	if cycle:
		tod.use_cycle(preset_id, origin_tick)
	else:
		tod.use_preset(preset_id)


## Configured: swaps TestArena for the chosen arena and points Combat and TagMatch at its spawns,
## tag spots, team zones and min_zone_dist. It runs here, out of the tree, because Combat's and
## TagMatch's _ready() (children: before ours) read those; so the onready vars aren't set yet either.
func _use_arena(map_id: String) -> void:
	if not map_id in Arena.MAP_SIZES or not ARENA_SCENES.has(map_id):
		push_warning("NetTestMap: no map called '%s' (one of %s); playing %s" % [map_id, Arena.MAP_SIZES, DEFAULT_MAP])
		map_id = DEFAULT_MAP
	var old: Node = get_node(^"TestArena")
	remove_child(old)
	old.queue_free()
	var arena: Arena = ARENA_SCENES[map_id].instantiate() as Arena
	arena.name = "Arena"
	add_child(arena)
	(get_node(^"Combat") as Combat).spawn_root = arena.get_node(^"Spawns")
	var tm := get_node(^"TagMatch") as TagMatch
	tm.spots_root = arena.get_node(^"TagSpots")
	tm.zones_root = arena.get_node(^"TeamZones")
	tm.min_zone_dist = arena.min_zone_dist


## This game's own player, or null (not spawned, or a server with no player).
func local_player() -> Player:
	return _players.get_node_or_null(str(multiplayer.get_unique_id())) as Player


func combat() -> Combat:
	return _combat


## Whether a living player may change their loadout now: Scrapyard's breaks between waves, and
## always in Training.
func loadout_open_alive() -> bool:
	return _training_wanted or _scrapyard != null and _scrapyard.loadout_open()


## Kills, deaths and ping for every player (both modes).
func scores() -> MatchScores:
	return _scores


func is_configured() -> bool:
	return _configured


## --mode=tag was given (or a configured tag match).
func tag_wanted() -> bool:
	return _tag_wanted


## The name to show for player `id`: their lobby name, else "Player <id>".
func display_name(id: int) -> String:
	return PlayerNames.display_name(id, lobby)


func _ready() -> void:
	_spawner.spawn_function = _spawn_player
	player_spawned.connect(_on_player_spawned)
	if _configured:
		if lobby == null:
			lobby = get_node_or_null(^"/root/Lobby")
		_tag_match.auto_restart = false  # the match ends once; the lobby takes over
		_ffa.ffa_match = _ffa_match  # a lobby free-for-all: FfaMatch runs the countdown, clock and target
		_ffa_match.rules = _ffa
		if _tag_wanted and not multiplayer.is_server():
			_use_tag_rules()
		if _scrap_wanted:
			_use_scrapyard()
		_combat.rules = _rules
		if lobby != null:
			lobby.connect("match_over", _on_lobby_match_over)
		if multiplayer.is_server():
			_host_configured()
		return
	read_args(OS.get_cmdline_user_args())
	_combat.rules = _rules
	NetSession.hosted.connect(_on_hosted)
	NetSession.start_from_args()


## The flag path's command line (after `--`).
func read_args(args: PackedStringArray) -> void:
	for arg: String in args:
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
		elif arg.begins_with("--bots="):
			_flag_bots = clampi(arg.substr(7).to_int(), 0, Bots.MAX_BOTS)
		elif arg.begins_with("--bot-level=") and Bots.valid_level(arg.substr(12)):
			_flag_bot_level = arg.substr(12)


func _load_ability(kind: String, ability_name: String) -> Ability:
	if ability_name == "" or ability_name == "none":
		return null
	var path: String = "res://abilities/%s/%s.tres" % [kind, ability_name]
	if not ResourceLoader.exists(path):
		push_warning("No %s ability called '%s' (looked for %s)" % [kind, ability_name, path])
		return null
	return load(path) as Ability


# ---- Host, configured

func _host_configured() -> void:
	multiplayer.peer_disconnected.connect(_on_peer_left)
	# The loadout screen: a player in the match may change their loadout only while dead, and the
	# change starts their next life (docs/decisions/2026-12-03-loadout-screen.md).
	_combat.loadout_of = func(id: int) -> Dictionary:
		var e: Dictionary = _roster.get(id, {})
		return {} if e.is_empty() else {"weapon": e["weapon"], "active": e["active"], "passive": e["passive"]}
	if lobby != null:
		# ...or, in Scrapyard, alive too during a break between waves.
		lobby.set("loadout_gate", func(id: int) -> bool:
			return _combat.is_waiting_respawn(id) or loadout_open_alive())
		tree_exiting.connect(func() -> void: lobby.set("loadout_gate", Callable()), CONNECT_ONE_SHOT)
	if _tag_wanted:
		_starting = true
		await _start_tag()
		_starting = false
	if _scrap_wanted:
		await _start_scrapyard()
	elif _training_wanted:
		await _start_training()
	elif not _rules is TagRules:
		_ffa_match.start(_ffa.kill_target, _time_limit)  # before anyone spawns: they spawn frozen
	_rules.match_over.connect(_on_match_over)
	if lobby != null:
		lobby.connect("changed", _on_lobby_changed)
	NetSession.peer_synced.connect(_on_peer_synced)
	_sync_players()


func _on_lobby_changed() -> void:
	if lobby != null:
		_roster = lobby.get("roster")
	_sync_players()


func _on_peer_synced(_id: int) -> void:
	_sync_players()


## Host, configured: whether `id` should have a player now.
func _wanted(id: int) -> bool:
	return _roster.get(id, {}).get("in_match", false) == true and (Bots.is_bot(id) or NetSession.is_synced(id))


## Host, configured: spawns everyone wanted who has no player, despawns players no longer wanted.
func _sync_players() -> void:
	if _starting or not is_inside_tree():
		return
	for id: int in _roster:
		if _wanted(id) and not _joining.has(id) and _players.get_node_or_null(str(id)) == null:
			if id == 1:
				_spawner.spawn(_spawn_data(1))
			else:
				_join(id)
	for p: Node in _players.get_children():
		if not _wanted(p.name.to_int()):
			_despawn(p.name.to_int())


## Host: removes `id`'s player. Taking it out of the spawn path despawns it on every peer.
func _despawn(id: int) -> void:
	var p: Node = _players.get_node_or_null(str(id))
	if p != null:
		_players.remove_child(p)
		p.queue_free()
		if Bots.is_bot(id):  # a bot has no connection to drop: tell the match it left, as a peer's leaving does
			_tag_match._on_peer_disconnected(id)
			_scores.forget(id)


## Configured, every game: the match is over (the end screen shows until the lobby's back). The
## match's network traffic stops now, end_seconds before every game frees its Match, so nothing is
## still on the way to a game that has dropped its Match then (a "Node not found" there): the host
## sends no player's state to anyone (and so gets no acks), and a joiner gives its input to the host
## (it stops sending it). Players are left to stand.
func _on_lobby_match_over(_text: String) -> void:
	var me: int = multiplayer.get_unique_id()
	for n: Node in _players.get_children():
		var p := n as Player
		if p == null or p.rollback == null:
			continue
		if multiplayer.is_server():
			p.rollback.visibility_filter.default_visibility = false
			p.rollback.visibility_filter.update_visibility()
		elif p.input.get_multiplayer_authority() == me:
			p.input.set_multiplayer_authority(1)
			# process_settings, not just process_authority: process_authority only re-reads who owns
			# which property, while process_settings also reconfigures the history transmitter (its
			# input encoder) and recorder for it, so nothing is left set up for input we no longer
			# own; transmit_input then sends nothing. Only this game changes: the host's copy keeps
			# the joiner as its input's owner and just hears no more input. It only affects the view
			# behind the end screen (hence no refresh_owner: the camera stays ours).
			p.rollback.process_settings()


## Free-for-all: the winner's name. Tag: the winning team.
func _on_match_over(winner: int) -> void:
	var text: String = "%s team wins" % TagMatch.team_name(winner) if _rules is TagRules else "%s wins" % display_name(winner)
	if winner == 0 and not _rules is TagRules:
		text = "Nobody wins"  # everyone left before the clock ran out
	var rows: Array[Dictionary] = _scores.rows(_rules.team_of, display_name)
	var team_scores: Array[int] = []
	if _rules is TagRules:
		team_scores.assign(_tag_match.state.scores)
	if lobby != null:
		lobby.call("end_match", text, rows, team_scores)


# ---- Host, flag path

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
	for i: int in _flag_bots:
		_spawner.spawn(_spawn_data(Bots.FIRST_ID + i))


func _on_client_synced(id: int) -> void:
	if _starting:
		_waiting.append(id)
	else:
		_join(id)


# ---- Host, both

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
		push_error("NetTestMap: tag mode, but no tag round can be played on this map; playing free-for-all")


## Every game, configured Scrapyard: the run's node (at the same path everywhere: its RPCs), its
## rules (one team; the dead wait for the wave's end) and its bar on the screen.
func _use_scrapyard() -> void:
	_scrapyard = ScrapyardMatch.new()
	_scrapyard.name = "ScrapyardMatch"
	_scrapyard.use_level(_robot_level)
	add_child(_scrapyard)
	_rules = ScrapyardRules.new()
	var hud: ScrapyardHud = ScrapyardHud.new()
	hud.name = "ScrapyardHud"
	add_child(hud)
	hud.bind(_scrapyard)
	var fx: ScrapyardFx = ScrapyardFx.new()
	fx.name = "ScrapyardFx"
	add_child(fx)
	fx.bind(_scrapyard.swarm)


## Host: once the arena's collision is in (its routes are baked from it), the run starts. Robot
## kills count on the scoreboard; everyone dead ends the match with the wave reached.
func _start_scrapyard() -> void:
	for i: int in WORLD_WAIT_FRAMES:
		await get_tree().physics_frame
	_scrapyard.arena = get_node(^"Arena") as Arena
	_scrapyard.use_combat(_combat)
	# A host who plays draws the robots too; a server with no player doesn't.
	_scrapyard.swarm.draws_own = not (lobby != null and bool(lobby.get("dedicated")))
	_scrapyard.swarm.robot_died.connect(func(_id: int, killer: int, _at: Vector3) -> void:
		if killer != 0:
			_scores.note_kill(killer, 0))
	_scrapyard.run_over.connect(_on_scrapyard_over)
	_scrapyard.start()


## Training, once the arena's collision is in (the dummies stand on its floor): no FfaMatch, so no
## countdown, kill target or clock.
func _start_training() -> void:
	for i: int in WORLD_WAIT_FRAMES:
		await get_tree().physics_frame
	_training = TrainingMatch.new()
	_training.name = "TrainingMatch"
	add_child(_training)
	_training.start(_combat, _scores)


func _on_scrapyard_over(wave: int, _kills: Dictionary) -> void:
	if lobby != null:
		lobby.call("end_match", "Reached wave %d" % wave, _scores.rows(_rules.team_of, display_name), [])


func _use_tag_rules() -> void:
	_rules = _tag_match.rules
	_combat.rules = _rules


## Host: a joiner's game gets the tag state first, then their player. If a tag round has been
## announced but hasn't started (its 12-tick lead), the spawn waits until that tick has run:
## everyone moves to their zones on it, and the joiner should be put by their team there.
func _join(id: int) -> void:
	var from: int = _tag_match.pending_round_tick()  # -1 unless a tag round is about to start
	if from >= 0:
		_joining[id] = true
		while (await NetworkTime.after_tick)[1] < from:
			pass
		_joining.erase(id)
		if not _still_wanted(id):
			return  # left (or was taken out of the match) meanwhile
	if not Bots.is_bot(id):  # a bot has no game of its own to tell
		_tag_match.send_snapshot_to(id)  # nothing unless a tag match is on
		_scores.send_snapshot_to(id)
		_ffa_match.send_snapshot_to(id)  # nothing unless a lobby free-for-all is on
		if _scrapyard != null:
			_scrapyard.send_snapshot_to(id)
	_spawner.spawn(_spawn_data(id))


func _still_wanted(id: int) -> bool:
	if _configured:
		return _wanted(id) and _players.get_node_or_null(str(id)) == null
	return id in multiplayer.get_peers() or Bots.is_bot(id)


## What every peer needs to build the same player: its id, team, where it starts, the mode, and
## its weapon and abilities (configured: from its roster entry; flag path: the host's choice). The
## team is worked out here on the host (free-for-all: join order; tag: the smaller team), so every
## peer agrees. The place is the rules' spawn point if they pick one (tag: near the player's
## team); else, configured, the arena's spawn farthest from everyone else (Combat.find_spawn, as a
## respawn); else the test's fixed spots (TestArena's).
func _spawn_data(id: int) -> Dictionary:
	if _configured and _rules is TagRules and _roster.has(id):
		_rules.note_team(id, clampi(int(_roster[id].get("team", 0)), 0, 1))  # the lobby's split
	var team: int = _rules.assign_team(id)
	var at: Variant = _rules.spawn_point(id)
	if not at is Vector3 and _configured and not _combat.spawn_points.is_empty():
		at = _combat.find_spawn(id)  # the arena's Spawns: the fixed spots below are TestArena's, inside cover on others
	if not at is Vector3:
		at = HOST_SPAWN if id == 1 else PLAYER_SPAWN
	var active: String = test_active.resource_path if test_active else ""
	var passive: String = test_passive.resource_path if test_passive else ""
	var weapon: String = test_weapon
	if _configured:
		var e: Dictionary = _roster.get(id, {})
		weapon = str(e.get("weapon", test_weapon))
		active = _ability_path(Loadout.ACTIVE_DIR, str(e.get("active", "")))
		passive = _ability_path(Loadout.PASSIVE_DIR, str(e.get("passive", "")))
	return {
		"id": id,
		"active": active,
		"passive": passive,
		"weapon": weapon,
		"team": team,
		"pos": at,
		"mode": MODE_TAG if _rules is TagRules else (MODE_SCRAPYARD if _scrap_wanted else MODE_FFA),
	}


## A roster ability id as the path spawn data carries ("" for none).
func _ability_path(dir: String, ability_id: String) -> String:
	return "" if ability_id == "" else "%s%s.tres" % [dir, ability_id]


func _on_peer_left(id: int) -> void:
	_waiting.erase(id)
	_despawn(id)


# ---- Every game

func _spawn_player(data: Variant) -> Node:
	var d: Dictionary = data as Dictionary
	var id: int = d["id"] as int
	StartTrace.mark("spawning player %d (%s)" % [id, d["weapon"]])
	if d["mode"] == MODE_TAG and not _rules is TagRules:
		_use_tag_rules()  # a joined game: the host is playing tag
	var p := PLAYER_SCENE.instantiate() as Player
	p.name = str(id)
	p.position = d["pos"] as Vector3
	var input := p.get_node(^"PlayerInput") as PlayerInput
	if Bots.is_bot(id):
		input.bot_id = id  # the host fills its input (BotBrain): its authority stays the host's
	else:
		input.set_multiplayer_authority(id)
	var slots := p.get_node(^"AbilitySlots") as AbilitySlots
	slots.active = load(d["active"]) as Ability if d["active"] != "" else null
	slots.passive = load(d["passive"]) as Ability if d["passive"] != "" else null
	p.team = d["team"] as int
	p.team_colors = d["mode"] == MODE_TAG
	_rules.note_team(id, p.team)
	(p.get_node(^"PlayerWeapon") as PlayerWeapon).weapon_id = d["weapon"] as String  # refilled in its _ready
	StartTrace.mark("player %d made" % id)
	p.ready.connect(func() -> void: player_spawned.emit(id, p), CONNECT_ONE_SHOT)
	return p


func _on_player_spawned(id: int, p: Player) -> void:
	_combat.register(p)  # on every peer: max health for its weapon, and its shots (host)
	StartTrace.mark("player %d ready" % id)
	if id == multiplayer.get_unique_id():
		_hud.bind(p)
		StartTrace.mark("HUD bound to our player")
		if PlayRecorder.wanted():  # -- --record-play: this player's play, for training bots later
			var rec := PlayRecorder.new()
			rec.name = "PlayRecorder"
			add_child(rec)
			rec.start(p, _combat)
			p.tree_exiting.connect(rec.queue_free)
	if Bots.is_bot(id) and multiplayer.is_server():
		_bot_director().adopt(p, str(_roster.get(id, {}).get("bot_level", _flag_bot_level)))


## Host: the bots' runner, made when the first bot spawns (a match without bots bakes no routes).
func _bot_director() -> BotDirector:
	if _bots == null:
		_bots = BotDirector.new()
		_bots.name = "Bots"
		_bots.combat = _combat
		_bots.tag_match = _tag_match
		_bots.scrapyard = _scrapyard
		_bots.arena = get_node_or_null(^"Arena") as Node3D
		if _bots.arena == null:
			_bots.arena = get_node_or_null(^"TestArena") as Node3D
		add_child(_bots)
	return _bots


## Host: the bots' runner, or null when no bot has spawned.
func bots() -> BotDirector:
	return _bots
