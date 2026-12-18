extends Node
## The lobby (autoload "Lobby"): roster, settings, phase and the start / ready / end /
## back-to-lobby match flow. The host owns all of it and replicates it by reliable RPC; peers only
## send requests (req_*), which the host validates against the sender id. Host-only actions
## (start_match, end_match, set_*, kick) are plain methods, so no client can call them over the wire.
##
## Join flow: NetSession's handshake gives a joiner the host's phase and settings; once admitted
## the host adds its roster entry and sends everyone a snapshot.
##
## Server with no player (docs/decisions/2026-12-02-local-server.md): host_init(name, false) opens
## a lobby the host (a separate server process) does not play in. The host's controls then belong
## to `owner_id`: the joiner NetSession recognized by its owner token (the host's own game). Its
## set_* / kick / start_match calls go to the server as _req_owner, checked against the sender.
## has_controls() is who sees the host's buttons; is_host() is still who runs the lobby.

enum Phase { LOBBY, STARTING, IN_MATCH, ENDING }

signal changed
## Host: everyone acked (or the wait ran out), load the map. Client: the host started a match.
signal match_started
signal match_over(text: String)
signal back_to_lobby

const MODES: Array[String] = ["ffa", "tag", "scrapyard"]
## Training's mode (docs/decisions/2026-12-11-training-lobby-news.md): a lobby of our own, opened with
## host_training. Not in MODES, so nothing can pick it in a lobby that others can join.
const TRAINING: String = "training"
## Scrapyard (robot waves) plays this map size only (docs/decisions/2026-12-07-scrapyard-mode.md).
const SCRAPYARD_MAP: String = "small"
const KILL_TARGET_MIN: int = 1
const KILL_TARGET_MAX: int = 100
## Free-for-all time limit in minutes; 0 is no limit (docs/decisions/2026-12-03-ffa-match-flow.md).
const TIME_LIMIT_MIN: int = 1
const TIME_LIMIT_MAX: int = 30
const PRIVACY_MAX: int = 2  ## 0 invite only, 1 friends only, 2 public
const DEFAULT_LOADOUT: String = "ar"
const HOST_ID: int = 1
const DEFAULT_NAME: String = "Player"  ## NetSession's default player_name
const MAX_RESULT: int = 64  ## a match result from the host is shown sanitized, at most this long
const MAX_ROWS: int = 16  ## final scoreboard rows kept from the host
## The time-of-day choice that rolls a preset per round (the default); else a TimeOfDay.NAMES name.
const TOD_RANDOM: String = "random"
## Auto-start (docs/decisions/2026-12-09-lobby-auto-start.md): the fewest players that count down on
## their own when all are ready; a host alone still presses Start.
const AUTO_START_MIN_PLAYERS: int = 2
## A countdown a client takes from a snapshot is clamped to this (the host's word is untrusted).
const MAX_COUNTDOWN: float = 30.0
const DEFAULT_SETTINGS: Dictionary = {
	"mode": "ffa", "kill_target": 20, "time_limit": 10, "privacy": 1, "map": "small",
	"time_of_day": TOD_RANDOM, "tod": "day", "tod_cycle": true, "tod_tick": 0,
	"bot_fill": 0, "bot_level": Bots.DEFAULT_LEVEL,
	"robot_level": ScrapyardLevel.DEFAULT,
}
## Bots (docs/decisions/2026-12-10-lobby-bots.md): the most players a lobby holds, people and bots
## together (NetSession.MAX_CLIENTS joiners and the host), and the modes that have no bots.
const MAX_PLAYERS: int = 10
const NO_BOT_MODES: Array[String] = ["scrapyard", "training"]
## Abilities that need teammates: no bot brings one to a free-for-all.
const TEAM_ABILITIES: Array[String] = ["magnet", "interlink"]

## Seconds the host waits for every peer's req_map_ready before starting without the stragglers.
@export var start_timeout: float = 10.0
## Seconds the end-of-match screen shows before everyone goes back to the lobby.
@export var end_seconds: float = 10.0
## Seconds the lobby counts down once everyone is ready, then the host starts the match.
@export var auto_start_seconds: float = 5.0
## Where the privacy setting is remembered.
@export var config_path: String = "user://lobby.cfg"
## Where this player's ban list is kept ("": nowhere, as in headless runs).
@export var bans_path: String = BanList.default_path()

## The NetSession to use; the autoload when unset (tests inject their own).
var session: Node
## Everyone's spray pictures (/root/Lobby/Sprays on every game; docs/decisions/2026-12-03-sprays.md).
var sprays: SprayShare
## Dev builds: this lobby's balance changes (docs/decisions/2026-12-10-dev-balancing.md).
var balance: DevBalance
var phase: Phase = Phase.LOBBY
## peer id -> {"name", "steam_id", "color", "team", "weapon", "active", "passive", "in_match", "ready", "lobby_ready"}
## A bot's entry (its id is a Bots id, never a peer) also has "bot": true and "bot_level".
## team: the player's tag team (0 red, 1 blue), kept in every mode so switching to tag needs no
## new split; a joiner goes to the smaller team, shuffle_teams() splits everyone at random.
## ready: loaded the map (match start); lobby_ready: the player marked themselves ready in the lobby.
## steam_id: for avatars, from the session's handshake record (NetSession.peer_steam_ids); 0 off Steam.
var roster: Dictionary[int, Dictionary] = {}
## {"mode": "ffa"|"tag"|"scrapyard", "kill_target": int, "time_limit": minutes (0: none), "privacy": int, "map": "small"|"medium"|"large",
##  "time_of_day": TOD_RANDOM or a TimeOfDay.NAMES preset (the host's pick),
##  "tod": the round's preset, rolled or picked by the host at start_match (with the cycle: where it starts),
##  "tod_cycle": the day/night cycle runs (the host's toggle, default on),
##  "tod_tick": the host's network tick at start_match, the cycle's clock origin,
##  "bot_fill": bots fill the lobby up to this many players (0: no bots),
##  "bot_level": the bots' difficulty (Bots.LEVELS),
##  "robot_level": Scrapyard's difficulty (ScrapyardLevel.IDS)}
## "tod" travels in every snapshot and the handshake, so a joiner and a late joiner light the
## round as the host does. Render-only: it never enters rollback state.
var settings: Dictionary = DEFAULT_SETTINGS.duplicate()
## The finished match's result text while ENDING (in the snapshot, so a late spectator sees it).
var result: String = ""
## The finished match's final scoreboard while ENDING ({id, name, team, kills, deaths, ping} per
## player, MatchScores.rows order), and tag's two team round scores ([] in free-for-all).
var result_rows: Array[Dictionary] = []
var result_team_scores: Array[int] = []
## Seconds left of the lobby's auto-start countdown; 0: none. The host's is the truth (it starts the
## match when it runs out); a client counts its copy down between snapshots, for the screen.
var countdown: float = 0.0
## The peer with the host's controls: the host itself (HOST_ID), or on a server with no player the
## owner's game (0 until it arrives). In every snapshot.
var owner_id: int = HOST_ID
## Host: this lobby's host does not play (a server process).
var dedicated: bool = false
## Host, during a match: whether a player in it may change their loadout now (the match sets it:
## only while dead, docs/decisions/2026-12-03-loadout-screen.md). Unset: nobody in the match may.
var loadout_gate: Callable = Callable()
## Host: a peer's Steam id (0 when not on Steam). Reads it from the Steam peer, never from what a
## client claims; tests replace it.
var steam_id_of: Callable = _steam_id_from_peer
## This player's own ban list (docs/decisions/2026-12-08-bans-quickplay-parties.md): applied to
## every lobby they host, and their browser hides the banned players' lobbies.
var bans: BanList = BanList.new()

var _timer_gen: int = 0  ## bumped to void a pending start timeout or end timer
var _join_counter: int = 1  ## host: the last "Player N" given out (the host is 1), never reused
var _open: bool = false  ## host: host_init ran (joiners get roster entries)
var _owner_name: String = ""  ## host, server with no player: the name the owner's game gets
var _bans_sent: bool = false  ## the owner's game: this server has our ban list


func _init() -> void:
	sprays = SprayShare.new()
	sprays.name = &"Sprays"
	add_child(sprays)
	balance = DevBalance.new()
	balance.name = &"DevBalance"
	add_child(balance)


func _ready() -> void:
	# The first game code to read user data (lobby.cfg, bans.cfg), so the dev test client copies
	# the live client's data here, before anything is read (DevChannel).
	DevChannel.adopt_on_start()
	if session == null:
		session = get_node_or_null(^"/root/NetSession")
	_load_privacy()
	bans.load_from(bans_path)
	multiplayer.peer_connected.connect(_on_peer_connected)
	multiplayer.peer_disconnected.connect(_on_peer_disconnected)
	if session != null and session.has_signal("handshake"):
		session.connect("handshake", _on_handshake)


func is_host() -> bool:
	return multiplayer.is_server()


## Whether this game has the host's controls (settings, kick, Start): the host, or the owner's game
## of a server with no player.
func has_controls() -> bool:
	return owner_id != 0 and multiplayer.get_unique_id() == owner_id


## Host: opens the lobby, with the host as its first member unless `plays` is false (a server
## process: the owner's game, when it joins, gets the host's controls and is named `host_name`).
func host_init(host_name: String, plays: bool = true) -> void:
	_timer_gen += 1
	phase = Phase.LOBBY
	roster.clear()
	_join_counter = 1
	_open = true
	dedicated = not plays
	owner_id = HOST_ID if plays else 0
	_owner_name = host_name
	if plays:
		roster[HOST_ID] = _new_entry(host_name, HOST_ID)
	if session != null:
		session.set("phase_provider", _provide_phase)
	_apply_bans(bans.ids() if plays else PackedInt64Array())
	_mirror()
	changed.emit()


## Training: a lobby with only this player in it. Its mode stays Training until reset().
func host_training(host_name: String) -> void:
	settings["mode"] = TRAINING
	host_init(host_name)


func is_training() -> bool:
	return settings["mode"] == TRAINING


func _process(delta: float) -> void:
	if countdown <= 0.0:
		return
	countdown = maxf(countdown - delta, 0.0)
	if countdown == 0.0 and is_host():
		start_match()


# --- Host-local actions -------------------------------------------------------------------------

func set_mode(m: String) -> void:
	if _to_owner_request("set_mode", m):
		return
	if not is_host() or phase != Phase.LOBBY or not m in MODES or is_training():
		return
	settings["mode"] = m
	if m == "scrapyard":
		settings["map"] = SCRAPYARD_MAP
	_settings_changed()


## Validated against Arena.MAP_SIZES (the one list of map sizes; the match map's arena scenes are
## keyed by it). The match map falls back to its default arena for anything else, so an unreachable
## size here would just mean that fallback, never a broken match. Lobby names no match-map class
## here on purpose: that would preload the player and every arena with this autoload.
func set_map(size: String) -> void:
	if _to_owner_request("set_map", size):
		return
	if not is_host() or phase != Phase.LOBBY or not size in Arena.MAP_SIZES:
		return
	if settings["mode"] == "scrapyard" and size != SCRAPYARD_MAP:
		return
	settings["map"] = size
	_settings_changed()


## TOD_RANDOM or a TimeOfDay.NAMES preset (TimeOfDay names no preloads, like Arena).
func set_time_of_day(choice: String) -> void:
	if _to_owner_request("set_time_of_day", choice):
		return
	if not is_host() or phase != Phase.LOBBY or not (choice == TOD_RANDOM or choice in TimeOfDay.NAMES):
		return
	settings["time_of_day"] = choice
	_settings_changed()


## The day/night cycle on or off (2026-12-08-day-night-cycle.md).
func set_tod_cycle(on: bool) -> void:
	if _to_owner_request("set_tod_cycle", on):
		return
	if not is_host() or phase != Phase.LOBBY:
		return
	settings["tod_cycle"] = on
	_settings_changed()


## The preset a round with this choice plays (with the cycle: starts at): the choice itself, or a
## random one for TOD_RANDOM (with the cycle: one of TimeOfDay.CYCLE_NAMES).
static func roll_time_of_day(choice: String, cycle: bool = false) -> String:
	if choice in TimeOfDay.NAMES:
		return choice
	var pool: PackedStringArray = TimeOfDay.CYCLE_NAMES if cycle else TimeOfDay.NAMES
	return pool[randi() % pool.size()]


func set_kill_target(n: int) -> void:
	if _to_owner_request("set_kill_target", n):
		return
	if not is_host() or phase != Phase.LOBBY:
		return
	settings["kill_target"] = clampi(n, KILL_TARGET_MIN, KILL_TARGET_MAX)
	_settings_changed()


## Minutes, clamped to TIME_LIMIT_MIN..MAX; 0 is no limit.
func set_time_limit(n: int) -> void:
	if _to_owner_request("set_time_limit", n):
		return
	if not is_host() or phase != Phase.LOBBY:
		return
	settings["time_limit"] = 0 if n == 0 else clampi(n, TIME_LIMIT_MIN, TIME_LIMIT_MAX)
	_settings_changed()


## Bots fill the empty slots up to `n` players in all (0: no bots). One leaves when a person
## joins, one comes back when a person leaves, mid-match too.
func set_bot_fill(n: int) -> void:
	if _to_owner_request("set_bot_fill", n):
		return
	if not is_host():
		return
	settings["bot_fill"] = clampi(n, 0, MAX_PLAYERS)
	_settings_changed()


## The bots' difficulty: one of Bots.LEVELS. Bots already in a match keep the level they spawned
## with until their next match.
func set_bot_level(level: String) -> void:
	if _to_owner_request("set_bot_level", level):
		return
	if not is_host() or not Bots.valid_level(level):
		return
	settings["bot_level"] = level
	_settings_changed()


## Scrapyard's difficulty: one of ScrapyardLevel.IDS. Only in the lobby; a run keeps the one it began with.
func set_robot_level(level: String) -> void:
	if _to_owner_request("set_robot_level", level):
		return
	if not is_host() or phase != Phase.LOBBY or not ScrapyardLevel.valid(level):
		return
	settings["robot_level"] = level
	_settings_changed()


func set_privacy(p: int) -> void:
	if _to_owner_request("set_privacy", p):
		return
	if not is_host() or phase != Phase.LOBBY:
		return
	settings["privacy"] = clampi(p, 0, PRIVACY_MAX)
	var cfg := ConfigFile.new()
	cfg.load(config_path)
	cfg.set_value("lobby", "privacy", settings["privacy"])
	cfg.save(config_path)
	_broadcast()


## Host: splits everyone into the two tag teams at random, sizes at most one apart. Lobby only.
## A lobby opened by quick play: public, playing `m` ("": the mode stays). The privacy remembered
## for the player's own lobbies is left as it is.
func set_quick(m: String) -> void:
	if _to_owner_request("set_quick", m):
		return
	if not is_host() or phase != Phase.LOBBY:
		return
	settings["privacy"] = PRIVACY_MAX
	if m in MODES:
		settings["mode"] = m
		if m == "scrapyard":
			settings["map"] = SCRAPYARD_MAP
	_settings_changed()


func shuffle_teams() -> void:
	if _to_owner_request("shuffle_teams", null):
		return
	if not is_host() or phase != Phase.LOBBY or settings["mode"] != "tag":
		return
	var ids: Array[int] = roster.keys()
	ids.shuffle()
	var first: int = randi() % 2  # which team takes the odd player
	for i: int in ids.size():
		roster[ids[i]]["team"] = (i + first) % 2
	_settings_changed()


## [red players, blue players] in the roster.
func team_sizes() -> Array[int]:
	var sizes: Array[int] = [0, 0]
	for id: int in roster:
		sizes[clampi(int(roster[id].get("team", 0)), 0, 1)] += 1
	return sizes


func kick(id: int) -> void:
	if _to_owner_request("kick", id):
		return
	if not is_host() or id == HOST_ID or id == owner_id or not roster.has(id) or Bots.is_bot(id):
		return  # (a bot has no connection to drop: the fill setting is how bots leave)
	if session != null:
		session.call("kick", id, "Kicked by the host")


## Whoever has the host's controls: bans the player behind `id` from every lobby this player hosts,
## until unbanned, and removes them from this one. With no Steam id (a local test player) there is
## nothing to remember, so it is a kick.
func ban(id: int) -> void:
	if not has_controls() or id == HOST_ID or id == owner_id or not roster.has(id):
		return
	var e: Dictionary = roster[id]
	if not bans.add(int(e.get("steam_id", 0)), str(e.get("name", ""))):
		kick(id)
		return
	_push_bans()


## Takes a Steam id off this player's ban list (from the menu too, with no lobby open).
func unban(steam_id: int) -> void:
	if bans.remove(steam_id):
		_push_bans()


## The ban list changed, or its host has not seen it yet: the host applies it (a server process
## gets it from its owner's game).
func _push_bans() -> void:
	if not _in_session() or not has_controls():
		return
	if is_host():
		_apply_bans(bans.ids())
	else:
		_bans_sent = true
		_req_owner.rpc_id(HOST_ID, "set_bans", bans.ids())


## Whether a lobby is open here: hosting one, or joined to one.
func _in_session() -> bool:
	return _open if is_host() else HOST_ID in multiplayer.get_peers()


## Host: these Steam ids are turned away at the door from now on, and any of them in the lobby
## (never the owner) is removed.
func _apply_bans(ids: Variant) -> void:
	var banned: Dictionary[int, bool] = BanList.clean_ids(ids)
	if session == null:
		return
	session.set("banned_ids", banned)
	for id: int in roster.keys():
		if id != HOST_ID and id != owner_id and banned.has(int(roster[id].get("steam_id", 0))):
			session.call("kick", id, NetSession.BANNED)


## Dev builds, host: this lobby's balance changes (DevBalance keys -> values), cleaned and sent to
## everyone. Only in the lobby: a match runs on the values it started with.
func set_balance(values: Dictionary) -> void:
	if _to_owner_request("set_balance", values):
		return
	if not is_host() or phase != Phase.LOBBY or not DevBalance.enabled():
		return
	balance.receive(values)
	_settings_changed()  # a running countdown starts over


## Host: everyone in the lobby goes to the map; they ack with req_map_ready.
func start_match() -> void:
	if _to_owner_request("start_match", null):
		return
	if not is_host() or phase != Phase.LOBBY or not roster.has(owner_id):
		return
	phase = Phase.STARTING
	settings["tod"] = roll_time_of_day(str(settings.get("time_of_day", TOD_RANDOM)), settings.get("tod_cycle", true) == true)
	settings["tod_tick"] = NetworkTime.tick
	_roll_bot_loadouts()
	for id: int in roster:
		roster[id]["in_match"] = true
		roster[id]["ready"] = id == HOST_ID or Bots.is_bot(id)  # a bot has no map to load
	_timer_gen += 1
	_broadcast()
	_ev_start_match.rpc()
	get_tree().create_timer(start_timeout).timeout.connect(_on_start_timeout.bind(_timer_gen))
	_check_all_ready()


## Host: the map reports the result and the final scoreboard (tag: and its team round scores); the
## lobby returns after end_seconds.
func end_match(text: String, rows: Array = [], team_scores: Array = []) -> void:
	if not is_host() or phase != Phase.IN_MATCH:
		return
	phase = Phase.ENDING
	result = text
	result_rows = clean_rows(rows)
	result_team_scores = clean_team_scores(team_scores)
	_timer_gen += 1
	_broadcast()
	_ev_match_over.rpc(text)
	get_tree().create_timer(end_seconds).timeout.connect(_on_end_timeout.bind(_timer_gen))


# --- Requests (any peer -> host) ----------------------------------------------------------------

## The owner's game of a server with no player: sends a host action to the server instead (true:
## sent, nothing to do here).
func _to_owner_request(action: String, value: Variant) -> bool:
	if is_host() or not has_controls():
		return false
	_req_owner.rpc_id(HOST_ID, action, value)
	return true


## Server with no player: a host action from the owner's game, done as if the host had done it.
## Anyone else's is ignored.
@rpc("any_peer", "call_remote", "reliable")
func _req_owner(action: String, value: Variant) -> void:
	if not is_host() or not dedicated or owner_id == 0 or _sender() != owner_id:
		return
	var n: int = value if value is int else 0
	match action:
		"set_mode":
			set_mode(str(value))
		"set_map":
			set_map(str(value))
		"set_time_of_day":
			set_time_of_day(str(value))
		"set_tod_cycle":
			if value is bool:
				set_tod_cycle(value)
		"set_kill_target":
			if value is int:
				set_kill_target(n)
		"set_time_limit":
			if value is int:
				set_time_limit(n)
		"set_privacy":
			if value is int:
				set_privacy(n)
		"kick":
			if value is int:
				kick(n)
		"set_quick":
			set_quick(str(value))
		"set_bans":
			_apply_bans(value)
		"set_balance":
			if value is Dictionary:
				set_balance(value)
		"set_bot_fill":
			if value is int:
				set_bot_fill(n)
		"set_bot_level":
			set_bot_level(str(value))
		"set_robot_level":
			set_robot_level(str(value))
		"start_match":
			start_match()
		"shuffle_teams":
			shuffle_teams()


## Asks for body color `index` (PlayerColors.PALETTE). The host grants it when nobody else has
## it; otherwise the player keeps their color.
@rpc("any_peer", "call_local", "reliable")
func req_color(index: int) -> void:
	var id: int = _sender()
	if not is_host() or not roster.has(id) or not PlayerColors.valid(index):
		return
	if PlayerColors.free_index(roster, index, id) != index or roster[id].get("color", -1) == index:
		return
	roster[id]["color"] = index
	_broadcast()


## Marks the sender ready (or not) for the next match (docs/decisions/2026-12-03-lobby-ready.md).
## Only in the lobby. When everyone is ready the lobby counts down and starts on its own
## (docs/decisions/2026-12-09-lobby-auto-start.md).
@rpc("any_peer", "call_local", "reliable")
func req_lobby_ready(on: bool) -> void:
	var id: int = _sender()
	if not is_host() or phase != Phase.LOBBY or not roster.has(id) or roster[id].get("lobby_ready", false) == on:
		return
	roster[id]["lobby_ready"] = on
	_broadcast()


## [ready players, players] in the roster (lobby ready-up).
func ready_count() -> Vector2i:
	var n: int = 0
	for id: int in roster:
		if roster[id].get("lobby_ready", false):
			n += 1
	return Vector2i(n, roster.size())


@rpc("any_peer", "call_local", "reliable")
func req_loadout(weapon: String, active: String, passive: String) -> void:
	var id: int = _sender()
	if not is_host() or not roster.has(id):
		return
	if roster[id]["in_match"] and not (loadout_gate.is_valid() and loadout_gate.call(id)):
		return
	if not Loadout.is_valid(weapon, active, passive):
		return
	roster[id]["weapon"] = weapon
	roster[id]["active"] = active
	roster[id]["passive"] = passive
	_broadcast()


@rpc("any_peer", "call_local", "reliable")
func req_map_ready() -> void:
	var id: int = _sender()
	if not is_host() or phase != Phase.STARTING or not roster.has(id) or not roster[id]["in_match"]:
		return
	roster[id]["ready"] = true
	_check_all_ready()


@rpc("any_peer", "call_local", "reliable")
func req_join_match() -> void:
	var id: int = _sender()
	if not is_host() or phase != Phase.IN_MATCH or not roster.has(id):
		return
	roster[id]["in_match"] = true
	roster[id]["ready"] = true
	_broadcast()


# --- Host -> all --------------------------------------------------------------------------------

@rpc("authority", "call_local", "reliable")
func _ev_lobby(snapshot: Dictionary) -> void:
	if is_host():
		changed.emit()
		return
	_apply_snapshot(snapshot)
	if has_controls():
		_mirror()  # the owner's game of a server process holds the Steam lobby the browser shows
		if not _bans_sent:
			_push_bans()
	changed.emit()


## Client: takes the host's state (also tests, to stand in for a snapshot).
func _apply_snapshot(snapshot: Dictionary) -> void:
	roster.clear()
	var r: Dictionary = snapshot.get("roster", {})
	for id: int in r:
		var e: Dictionary = r[id] as Dictionary
		# Names are shown as they come: the host's word for them is untrusted text.
		e["name"] = SteamLobbies.sanitize(str(e.get("name", "")), SteamLobbies.MAX_NAME)
		var sid: Variant = e.get("steam_id", 0)
		e["steam_id"] = sid if sid is int and sid > 0 else 0
		var col: Variant = e.get("color", -1)
		e["color"] = col if col is int and PlayerColors.valid(col) else -1
		e["lobby_ready"] = e.get("lobby_ready", false) == true
		e["team"] = 1 if e.get("team", 0) is int and e.get("team", 0) == 1 else 0
		roster[id] = e
	settings = snapshot.get("settings", settings) as Dictionary
	result = SteamLobbies.sanitize(str(snapshot.get("result", "")), MAX_RESULT)  # shown as it comes
	var rows: Variant = snapshot.get("rows", [])
	result_rows = clean_rows(rows if rows is Array else [])
	var ts: Variant = snapshot.get("team_scores", [])
	result_team_scores = clean_team_scores(ts if ts is Array else [])
	var cd: Variant = snapshot.get("countdown", 0.0)
	countdown = clampf(float(cd), 0.0, MAX_COUNTDOWN) if (cd is float or cd is int) else 0.0
	var owner: Variant = snapshot.get("owner", HOST_ID)
	owner_id = owner if owner is int else HOST_ID
	balance.receive(snapshot.get("balance", {}))  # cleaned there: the host's values are untrusted
	_apply_phase(snapshot.get("phase", Phase.LOBBY) as int)


@rpc("authority", "call_local", "reliable")
func _ev_start_match() -> void:
	if not is_host():
		match_started.emit()  # the host's comes when the phase turns IN_MATCH


@rpc("authority", "call_local", "reliable")
func _ev_match_over(text: String) -> void:
	match_over.emit(SteamLobbies.sanitize(text, MAX_RESULT))  # the host's text is untrusted


@rpc("authority", "call_local", "reliable")
func _ev_back_to_lobby() -> void:
	back_to_lobby.emit()


# --- Internals ----------------------------------------------------------------------------------

func _sender() -> int:
	var id: int = multiplayer.get_remote_sender_id()
	return HOST_ID if id == 0 else id


func _new_entry(player_name: String, id: int) -> Dictionary:
	var color: int = PlayerColors.free_index(roster, -1, id)
	var sizes: Array[int] = team_sizes()
	return {
		"name": player_name, "steam_id": int(steam_id_of.call(id)), "color": color,
		"team": 1 if sizes[1] < sizes[0] else 0,
		"weapon": DEFAULT_LOADOUT, "active": "", "passive": "",
		"in_match": false, "ready": false, "lobby_ready": false,
	}


## The Steam id behind peer `id`: this game's own when it is `id`, else the Steam peer's mapping. 0
## off Steam (ENet).
func _steam_id_from_peer(id: int) -> int:
	var s: Node = session if session != null else get_node_or_null(^"/root/NetSession")
	if s == null:
		return 0
	if id == multiplayer.get_unique_id():
		var steam: SteamLobbies = s.get("steam") as SteamLobbies
		return int(Steam.getSteamID()) if steam != null and steam.available() else 0
	var ids: Dictionary = s.get("peer_steam_ids") if s.get("peer_steam_ids") is Dictionary else {}
	return int(ids.get(id, 0))


## Final scoreboard rows as the host sent them, made safe to show: dictionaries only, names
## sanitized, numbers non-negative ints, at most MAX_ROWS.
static func clean_rows(rows: Array) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for r: Variant in rows:
		if out.size() >= MAX_ROWS:
			break
		if not r is Dictionary:
			continue
		var d: Dictionary = r
		var row: Dictionary = {"name": SteamLobbies.sanitize(str(d.get("name", "")), SteamLobbies.MAX_NAME)}
		for k: String in ["id", "team", "kills", "deaths", "ping"]:
			var v: Variant = d.get(k, 0)
			row[k] = v if v is int and v >= 0 else 0
		out.append({"id": row["id"], "name": row["name"], "team": row["team"], "kills": row["kills"],
				"deaths": row["deaths"], "ping": row["ping"]})
	return out


## Tag's team round scores: two non-negative ints, or [] (free-for-all).
static func clean_team_scores(scores: Array) -> Array[int]:
	if scores.is_empty():
		return []
	var out: Array[int] = []
	for i: int in 2:
		var v: Variant = scores[i] if i < scores.size() else 0
		out.append(v if v is int and v >= 0 else 0)
	return out


func _provide_phase() -> Array:
	return [phase as int, settings]


func _snapshot() -> Dictionary:
	return {"phase": phase as int, "settings": settings, "roster": roster, "result": result,
			"rows": result_rows, "team_scores": result_team_scores,
			"owner": owner_id, "countdown": countdown, "balance": balance.values}


## Host: a match setting changed. A running countdown starts over, so nobody is dropped into a
## match the host changed at the last second.
func _settings_changed() -> void:
	countdown = 0.0
	_broadcast()


## Host: whether the lobby counts down to the match: in LOBBY, at least AUTO_START_MIN_PLAYERS, the
## one with the host's controls among them (start_match needs it), and every one of them ready.
func auto_start_ready() -> bool:
	if phase != Phase.LOBBY or roster.size() < AUTO_START_MIN_PLAYERS or not roster.has(owner_id):
		return false
	var count: Vector2i = ready_count()
	return count.x == count.y


## Host, before every snapshot: cancels the countdown when the lobby no longer qualifies, starts it
## (in full) when it does and none runs. Un-ready, a joiner (who arrives not ready) and the match
## starting cancel it; a leave or a setting change zero it first, so it starts over.
func _update_countdown() -> void:
	if not auto_start_ready():
		countdown = 0.0
	elif countdown <= 0.0:
		countdown = maxf(auto_start_seconds, 0.01)


## Host: the roster's bots as the settings ask: enough to fill the lobby to settings["bot_fill"]
## players (people first: never past MAX_PLAYERS, none in NO_BOT_MODES), at the lobby's level,
## always ready. A bot added while a match starts or runs joins it at once. Before every snapshot.
func _sync_bots() -> void:
	if not _open:
		return
	var bots: Array[int] = []
	for id: int in roster:
		if Bots.is_bot(id):
			bots.append(id)
	bots.sort()
	var people: int = roster.size() - bots.size()
	var fill: int = 0 if str(settings.get("mode", "")) in NO_BOT_MODES else int(settings.get("bot_fill", 0))
	var want: int = clampi(mini(fill, MAX_PLAYERS) - people, 0, Bots.MAX_BOTS)
	while bots.size() > want:
		roster.erase(bots.pop_back())  # the newest bot makes room
	var playing: bool = phase == Phase.STARTING or phase == Phase.IN_MATCH
	var next: int = Bots.FIRST_ID
	while bots.size() < want:
		while roster.has(next):
			next += 1
		var sizes: Array[int] = team_sizes()
		roster[next] = {
			"name": Bots.name_of(next), "steam_id": 0, "color": PlayerColors.free_index(roster, -1, next),
			"team": 1 if sizes[1] < sizes[0] else 0,
			"weapon": DEFAULT_LOADOUT, "active": "", "passive": "",
			"in_match": playing, "ready": playing, "lobby_ready": true,
			"bot": true, "bot_level": str(settings.get("bot_level", Bots.DEFAULT_LEVEL)),
		}
		_roll_loadout(next)
		bots.append(next)
	for id: int in bots:
		roster[id]["lobby_ready"] = true
		if not playing:
			roster[id]["bot_level"] = str(settings.get("bot_level", Bots.DEFAULT_LEVEL))


## Host: every bot picks a loadout for the match about to start (each match a fresh one).
func _roll_bot_loadouts() -> void:
	for id: int in roster:
		if Bots.is_bot(id):
			_roll_loadout(id)


## Host: a random weapon, active and passive for bot `id`; never a teammates-only ability
## outside a team mode.
func _roll_loadout(id: int) -> void:
	var weapons: Array[String] = Loadout.weapons()
	var actives: Array[String] = Loadout.actives().filter(func(a: String) -> bool:
		return a != "" and (settings.get("mode", "") == "tag" or not a in TEAM_ABILITIES))
	var passives: Array[String] = Loadout.passives().filter(func(a: String) -> bool: return a != "")
	roster[id]["weapon"] = weapons.pick_random() if not weapons.is_empty() else DEFAULT_LOADOUT
	roster[id]["active"] = actives.pick_random() if not actives.is_empty() else ""
	roster[id]["passive"] = passives.pick_random() if not passives.is_empty() else ""


## Host: sends the state to everyone (and emits changed here, via call_local).
func _broadcast() -> void:
	_sync_bots()
	_update_countdown()
	_mirror()
	_ev_lobby.rpc(_snapshot())


## Host (or the owner's game of a server process, which made the Steam lobby): what the Steam lobby
## shows the browser (mode, "In lobby" / "In match") and who may join
## it (privacy). The session ignores it unless we host over Steam.
func _mirror() -> void:
	if session == null or not session.has_method("mirror_lobby"):
		return
	var status: String = "In lobby" if phase == Phase.LOBBY else "In match"
	session.call("mirror_lobby", settings["mode"] as String, status, settings["privacy"] as int)


func _apply_phase(host_phase: int) -> void:
	phase = host_phase as Phase


## Back to a fresh lobby with nobody in it (leaving, a disconnect): roster, phase and settings
## return to their defaults (the privacy is the remembered one).
func reset() -> void:
	_timer_gen += 1
	phase = Phase.LOBBY
	result = ""
	result_rows = []
	result_team_scores = []
	roster.clear()
	countdown = 0.0
	settings = DEFAULT_SETTINGS.duplicate()
	owner_id = HOST_ID
	dedicated = false
	_open = false
	_bans_sent = false
	sprays.clear()
	balance.clear()
	_load_privacy()


## Whether my own roster entry is in the match.
func in_match() -> bool:
	return roster.get(multiplayer.get_unique_id(), {}).get("in_match", false)


## For screens: what this peer should be looking at. A peer not in the match sees the lobby
## while the match starts or runs (phase is always the host's true phase).
func my_screen() -> Phase:
	if (phase == Phase.STARTING or phase == Phase.IN_MATCH) and not in_match():
		return Phase.LOBBY
	return phase


func _check_all_ready() -> void:
	if phase != Phase.STARTING:
		return
	for id: int in roster:
		if roster[id]["in_match"] and not roster[id]["ready"]:
			return
	_begin_match()


func _begin_match() -> void:
	_timer_gen += 1
	phase = Phase.IN_MATCH
	for id: int in roster:
		if not roster[id]["ready"]:
			roster[id]["in_match"] = false
	_broadcast()
	match_started.emit()


func _on_start_timeout(gen: int) -> void:
	if gen == _timer_gen and phase == Phase.STARTING:
		_begin_match()


func _on_end_timeout(gen: int) -> void:
	if gen != _timer_gen or phase != Phase.ENDING:
		return
	phase = Phase.LOBBY
	result = ""
	result_rows = []
	result_team_scores = []
	for id: int in roster:
		roster[id]["in_match"] = false
		roster[id]["ready"] = false
		roster[id]["lobby_ready"] = false  # ready-up starts over for the next match (bots: _sync_bots)
	_broadcast()
	_ev_back_to_lobby.rpc()


func _on_peer_connected(id: int) -> void:
	if not is_host() or not _open:
		return
	var names: Dictionary = session.get("peer_names") if session != null else {}
	var joiner_name: String = str(names.get(id, ""))
	var is_owner: bool = dedicated and owner_id == 0 and session != null \
			and session.get("owner_peer") == id
	if is_owner:
		owner_id = id
		if joiner_name == "" or joiner_name == DEFAULT_NAME:
			joiner_name = _owner_name
	elif joiner_name == "" or joiner_name == DEFAULT_NAME:  # no name of their own (ENet): Player N
		_join_counter += 1
		joiner_name = "Player %d" % _join_counter
	roster[id] = _new_entry(joiner_name, id)
	_broadcast()
	# Its handshake may have said IN_MATCH / ENDING (so it loaded a Match) and the lobby came back
	# while it was still getting ready: it missed that back_to_lobby. (No Match: a no-op there.)
	# Sent to every LOBBY-arriving joiner, not just ones that actually went stale: Main's handler
	# is idempotent, but a future listener must be too, since there's no way to tell from here.
	# Residual gap (rare, self-correcting): if the host starts a new match before this fires, the
	# joiner keeps the dead match's Match until the next real back_to_lobby broadcast.
	if phase == Phase.LOBBY:
		_ev_back_to_lobby.rpc_id(id)


func _on_peer_disconnected(id: int) -> void:
	if not is_host() or not roster.erase(id):
		return
	# owner_id stays: a server whose owner left takes no other (Main closes it)
	countdown = 0.0  # those left may all be ready: their countdown starts over
	_broadcast()
	_check_all_ready()


## Joiner: the host's phase and settings from the handshake, before the first snapshot.
func _on_handshake(host_phase: int, host_settings: Dictionary) -> void:
	phase = host_phase as Phase
	if not host_settings.is_empty():
		settings = host_settings


func _load_privacy() -> void:
	var cfg := ConfigFile.new()
	if cfg.load(config_path) == OK:
		settings["privacy"] = clampi(cfg.get_value("lobby", "privacy", 1) as int, 0, PRIVACY_MAX)
