extends Node
## The real Main flow over ENet with three games: a host and two joiners, each one this scene with
## a --role. Main hosts or joins from the same command line (--host / --join=<address>, --port=<n>);
## this script clicks through the screens as a player would and logs PASS / FAIL lines, ending with
## RESULT PASS or RESULT FAIL. Run with `tests/tools/run_net_check.sh lobby`, which also greps every
## game's output for missing-node and script errors.
##   host (--role=host): waits for joiner A, sets the kill target to 1, Starts a free-for-all once A
##     has picked sniper / grapple; A's scripted sniper shots kill the host's (still) player, so A
##     wins. Back in the lobby it switches to tag and Starts again, writes --marker=<file> (the
##     runner starts joiner B on it), waits for B's player, then quits.
##   a (--role=a): joins, picks sniper / grapple, shoots the host's player until the end screen,
##     plays the tag match, sees B arrive, and lands on the menu with "Lost connection to the host".
##   b (--role=b): joins the running tag match: the map loads before the handshake finishes (so
##     before the host's peer_connected), then it presses Join, spawns on the smaller team, and
##     lands on the menu when the host quits.
## --map=<small|medium|large> (every role; default small, the lobby's default): the host picks that
## map size from the room before the first Start, and every game checks both matches load that arena.
## Time of day: the host picks FFA_TOD from the room for the free-for-all (host and A light it), and
## TAG_TOD (a different preset, so a stale one can't pass) for the tag match: the host writes the
## round's preset into the marker, and A and the late joiner B check their arena plays it. (Random's
## roll itself is time_of_day_check's.)
## LOBBY_SPAWNS=<joiner A's>,<host's> (arena spawn names, e.g. SpawnE,SpawnA; optional) starts the
## free-for-all's two players there instead of where the match put them, to repeat a run; a failed
## shoot-out logs the line to use.

const MAIN_SCENE: PackedScene = preload("res://ui/main/main.tscn")
const WATCHDOG_S: float = 110.0  ## any role: gives up (FAIL) after this long
const END_SECONDS: float = 2.0  ## Lobby.end_seconds: the end screen's countdown
const START_TIMEOUT: float = 5.0  ## Lobby.start_timeout: the wait for every map_ready
const KILL_TARGET: int = 1
const FIRE_AFTER_S: float = 2.0  ## a: seconds after spawning before it starts shooting
const FIRE_EVERY: int = 10  ## a: ticks between trigger presses (the sniper rechambers in 2.5 s anyway)
const CHEST: float = 1.0  ## m above the target's feet that a aims at
const HOST_LINGER_S: float = 3.0  ## host: seconds it stays after B's player spawned (B and A see it)
const LOBBY_PAUSE_S: float = 1.0  ## host: seconds in the lobby before the tag match (as a person would)
const FFA_TOD: String = "dusk"  ## host: the time of day it picks for the free-for-all
const TAG_TOD: String = "night"  ## host: the one it picks for the tag match (not FFA_TOD)
const MARKER_PREFIX: String = "tag running "  ## the marker's line: this, then the tag match's preset

var _role: String = ""
var _spray_a: String = "user://lobby_net_check_spray_a_%d.webp" % OS.get_process_id()  ## a: one per game, so runs can go side by side
var _marker: String = ""
var _map: String = NetTestMap.DEFAULT_MAP  ## --map: the map size the host picks (and every game expects)
var _log: FileAccess
var _failed: int = 0
var _done: bool = false
var _main: Main
var _match_at_handshake: bool = false  ## b: Match was loaded when Main finished the handshake
var _phase_at_handshake: int = -1
var _match_at_connected: bool = false  ## b: Match was loaded when the host let us in (connected_to_server)
var _connected: bool = false
## Main's state the moment back_to_lobby arrived. A joiner can get back_to_lobby and the next
## match's start in one network poll, so the lobby may never last a whole frame there.
var _back_in_lobby_seen: bool = false


func _ready() -> void:
	var path: String = "lobby_net_check.log"
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--role="):
			_role = arg.substr(7)
		elif arg.begins_with("--log="):
			path = arg.substr(6)
		elif arg.begins_with("--marker="):
			_marker = arg.substr(9)
		elif arg.begins_with("--map="):
			_map = arg.substr(6)
	_log = FileAccess.open(path, FileAccess.WRITE)
	if _role == "a":  # joiner A has a spray (sent to the host when it joins; SprayShare)
		SprayImage.path_override = _spray_a
		var pic := Image.create(SprayImage.SIZE, SprayImage.SIZE, false, Image.FORMAT_RGBA8)
		pic.fill(Color(0.9, 0.3, 0.2))
		SprayImage.save_bytes(SprayImage.encode(pic))
	get_tree().create_timer(WATCHDOG_S).timeout.connect(func() -> void:
		_check(false, "finished within %d s" % int(WATCHDOG_S))
		_finish())
	# Only the host's values count (it runs the lobby); set before Main hosts in its _ready.
	Lobby.end_seconds = END_SECONDS
	Lobby.start_timeout = START_TIMEOUT
	_main = MAIN_SCENE.instantiate() as Main
	add_child(_main)  # Main hosts or joins from the command line here
	# Connected after Main's own handlers, so these see what Main did.
	NetSession.handshake.connect(_on_handshake)
	multiplayer.connected_to_server.connect(_on_connected)
	Lobby.back_to_lobby.connect(func() -> void: _back_in_lobby_seen = _back_in_lobby())
	match _role:
		"host":
			await _run_host()
		"a":
			await _run_a()
		"b":
			await _run_b()
		_:
			_check(false, "a known --role (host, a or b): '%s'" % _role)
	_finish()


# ---- Helpers

func _line(text: String) -> void:
	print(text)
	if _log != null:
		_log.store_line(text)
		_log.flush()


func _check(ok: bool, what: String) -> void:
	_line("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


## Waits up to `seconds` for cond; returns whether it held.
func _until(cond: Callable, seconds: float) -> bool:
	var deadline: int = Time.get_ticks_msec() + int(seconds * 1000.0)
	while not cond.call() and Time.get_ticks_msec() < deadline:
		await get_tree().process_frame
	return cond.call()


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _finish() -> void:
	if _done:
		return
	_done = true
	_line("RESULT %s" % ("PASS" if _failed == 0 else "FAIL (%d)" % _failed))
	if _log != null:
		_log.close()
		_log = null
	get_tree().quit(0 if _failed == 0 else 1)


func _match() -> Node:
	return _main.get_node_or_null(^"Match")


func _sprays() -> SprayLayer:
	var m: Node = _match()
	return m.get_node_or_null(^"Sprays") as SprayLayer if m != null else null


func _player(id: int) -> Player:
	var m: Node = _match()
	if m == null or not m.is_inside_tree():
		return null
	return m.get_node(^"Players").get_node_or_null(str(id)) as Player


func _player_count() -> int:
	var m: Node = _match()
	return 0 if m == null else m.get_node(^"Players").get_child_count()


func _ffa() -> FfaMatch:
	return _match().get_node_or_null(^"FfaMatch") as FfaMatch if _match() != null else null


func _scores() -> MatchScores:
	return _match().get_node_or_null(^"MatchScores") as MatchScores if _match() != null else null


## This game's FfaMatch has the host's countdown, and `p` is frozen for it.
func _frozen_for_countdown(p: Player) -> bool:
	var fm: FfaMatch = _ffa()
	return fm != null and p != null and fm.state.freeze_until_tick > fm.state.freeze_from_tick 			and p.frozen_from_tick == fm.state.freeze_from_tick and p.frozen_until_tick == fm.state.freeze_until_tick


## The end screen's scoreboard, top row first (empty: no end screen).
func _end_ids() -> Array[int]:
	var es := _main.current_screen() as EndScreen
	return es.board().shown_ids() if es != null else []


func _room() -> LobbyRoom:
	return _main.current_screen() as LobbyRoom


func _me() -> int:
	return multiplayer.get_unique_id()


func _other_ids() -> Array[int]:
	var out: Array[int] = []
	for id: int in Lobby.roster:
		if id != Lobby.HOST_ID:
			out.append(id)
	out.sort()
	return out


func _in_lobby_room(rows: int) -> bool:
	var room: LobbyRoom = _room()
	return room != null and Lobby.roster.size() == rows and room.row_count() == rows


func _back_in_lobby() -> bool:
	return _match() == null and _room() != null and Lobby.phase == Lobby.Phase.LOBBY


func _loadout_ok(p: Player) -> bool:
	var slots := p.get_node(^"AbilitySlots") as AbilitySlots
	return p.weapon.weapon_id == "sniper" and slots.active != null \
			and slots.active.resource_path == Loadout.ACTIVE_DIR + "grapple.tres"


## Host: joiner `a` and our player start over at these two arena spawns (LOBBY_SPAWNS).
func _place(spawns: PackedStringArray, a: int) -> void:
	var root: Node = _match().get_node(^"Arena/Spawns")
	var at: Dictionary[int, Vector3] = {
		a: (root.get_node(NodePath(spawns[0])) as Node3D).global_position,
		1: (root.get_node(NodePath(spawns[1])) as Node3D).global_position}
	var combat: Combat = _match().get_node(^"Combat") as Combat
	combat.round_reset(at, int(combat.now_tick.call()) + Combat.respawn_lead(), "test@spawns")


## The name of the arena spawn nearest `at`.
func _spawn_near(at: Vector3) -> String:
	var best: Node3D = null
	for n: Node in _match().get_node(^"Arena/Spawns").get_children():
		var s: Node3D = n as Node3D
		if best == null or s.global_position.distance_to(at) < best.global_position.distance_to(at):
			best = s
	return best.name if best != null else ""


## The team a joiner should get: the smaller of 0 and 1, 0 when they are level (TagRules).
func _smaller_team(teams: Array[int]) -> int:
	return 0 if teams.count(0) <= teams.count(1) else 1


## Whether the loaded Match plays the --map arena (an Arena from its scene, no TestArena).
func _arena_ok() -> bool:
	var m: Node = _match()
	if m == null:
		return false
	var arena := m.get_node_or_null(^"Arena") as Arena
	return m.get_node_or_null(^"TestArena") == null and arena != null \
			and arena.scene_file_path == NetTestMap.ARENA_SCENES[_map].resource_path


func _arena_name() -> String:
	var m: Node = _match()
	var arena: Node = m.get_node_or_null(^"Arena") if m != null else null
	return arena.scene_file_path if arena != null else "none"


## The time-of-day preset the loaded Match's arena plays ("none" without one).
func _arena_tod() -> String:
	var m: Node = _match()
	var tod := m.get_node_or_null(^"Arena/TimeOfDay") as ArenaTimeOfDay if m != null else null
	return tod.preset_name if tod != null else "none"


## Picks a Time of day choice in the room's menu as a person would (select, then item_selected).
func _pick_tod(choice: String) -> void:
	var ob := _room().get_node(^"%TimeOfDay") as OptionButton
	var i: int = (PackedStringArray([Lobby.TOD_RANDOM]) + TimeOfDay.NAMES).find(choice)
	ob.select(i)
	ob.item_selected.emit(i)


## The tag match's preset from the host's marker ("" until the marker is written).
func _marker_tod() -> String:
	if not FileAccess.file_exists(_marker):
		return ""
	var line: String = FileAccess.get_file_as_string(_marker).strip_edges()
	return line.substr(MARKER_PREFIX.length()) if line.begins_with(MARKER_PREFIX) else ""


func _menu_says_lost() -> bool:
	var menu := _main.current_screen() as MainMenu
	return menu != null and (menu.get_node(^"%Status") as Label).text.contains(NetSession.LOST_HOST)


func _on_handshake(phase: int, _settings: Dictionary) -> void:
	_phase_at_handshake = phase
	_match_at_handshake = _match() != null and _match().is_inside_tree()


func _on_connected() -> void:
	_connected = true
	_match_at_connected = _match() != null and _match().is_inside_tree()


# ---- Host

func _run_host() -> void:
	var ok: bool = await _until(func() -> bool: return _in_lobby_room(2), 30.0)
	_check(ok, "1. host: lobby room with 2 names (roster %d)" % Lobby.roster.size())
	if not ok:
		return
	var a: int = _other_ids()[0]
	(_room().get_node(^"%KillTarget") as SpinBox).value = KILL_TARGET
	_check(Lobby.settings["kill_target"] == KILL_TARGET, "host: kill target set to %d from the room" % KILL_TARGET)
	(_room().get_node(NodePath("%" + _map.capitalize())) as Button).button_pressed = true
	_check(Lobby.settings["map"] == _map, "host: map set to %s from the room (%s)" % [_map, Lobby.settings["map"]])
	_check(Lobby.settings["time_of_day"] == Lobby.TOD_RANDOM, "host: time of day defaults to Random (%s)" % Lobby.settings["time_of_day"])
	_pick_tod(FFA_TOD)
	_check(Lobby.settings["time_of_day"] == FFA_TOD, "host: time of day set to %s from the room (%s)" % [FFA_TOD, Lobby.settings["time_of_day"]])

	ok = await _until(func() -> bool:
		var e: Dictionary = Lobby.roster.get(a, {})
		return e.get("weapon") == "sniper" and e.get("active") == "grapple", 30.0)
	_check(ok, "2. host: the joiner's roster entry is sniper / grapple (%s)" % [Lobby.roster.get(a)])
	if not ok:
		return
	ok = await _until(func() -> bool: return Lobby.roster.get(a, {}).get("lobby_ready", false), 30.0)
	_check(ok and (_room().get_node(^"%ReadyCount") as Label).text.begins_with("1/2"), "2. host: the joiner is ready: '%s'" % (_room().get_node(^"%ReadyCount") as Label).text)
	(_room().get_node(^"%Ready") as Button).button_pressed = true
	ok = await _until(func() -> bool: return Lobby.ready_count() == Vector2i(2, 2), 10.0)
	_check(ok, "2. host: everyone ready (%s)" % Lobby.ready_count())
	await get_tree().process_frame
	var count_text: String = (_room().get_node(^"%ReadyCount") as Label).text
	_check(Lobby.countdown > 0.0 and count_text.begins_with("STARTING IN"), "2. host: everyone ready: the lobby counts down ('%s')" % count_text)
	ok = await _until(func() -> bool: return Lobby.sprays.texture_of(a) != null, 15.0)
	_check(ok, "2. host: the joiner's spray picture arrived")

	# Everyone ready: nobody presses Start, the countdown starts the match
	ok = await _until(func() -> bool: return _player(1) != null and _player(a) != null, 30.0)
	_check(ok, "3. host: the countdown loads Match and both players spawn")
	if not ok:
		return
	_check(_main.current_screen() == null and Lobby.phase == Lobby.Phase.IN_MATCH, "host: no screen over the match, phase IN_MATCH")
	_check(_loadout_ok(_player(a)), "3. host: the joiner's player has the sniper and grapple (%s)" % _player(a).weapon.weapon_id)
	_check(_arena_ok(), "3. host: the match plays the %s arena (%s)" % [_map, _arena_name()])
	_check(_arena_tod() == FFA_TOD, "3. host: the match is lit %s (%s)" % [FFA_TOD, _arena_tod()])
	_check(_frozen_for_countdown(_player(a)) and _frozen_for_countdown(_player(1)), "3. host: free-for-all starts with the countdown freeze on both players")
	_check(_ffa().state.end_tick > 0 and _ffa().state.kill_target == KILL_TARGET, "3. host: the match has the lobby's clock and kill target")
	_player(1).input.set_process(false)  # stand still: the joiner's target
	# The joiner walks through buildings on its way: no shut doors (door_check covers those).
	var doors: DoorSystem = DoorSystem.find(get_tree())
	if doors != null:
		doors.open_all()
		NetworkRollback.mutate(doors)
	if OS.has_environment("LOBBY_SPAWNS"):
		_place(OS.get_environment("LOBBY_SPAWNS").split(","), a)

	# 4. Ended by the joiner's scripted sniper kill (kill target 1), not by calling Lobby.end_match.
	ok = await _until(func() -> bool: return _main.current_screen() is EndScreen, 40.0)
	var end_text: String = (_main.current_screen() as EndScreen).text() if ok else ""
	var a_name: String = str(Lobby.roster.get(a, {}).get("name", "?"))
	_check(ok and end_text == "%s wins" % a_name, "4. host: the joiner's kill ends the match: end screen '%s'" % end_text)
	if not ok:
		return
	var sc: MatchScores = _scores()
	_check(sc != null and sc.kills_of(a) == 1 and sc.deaths_of(1) == 1, "4. host: MatchScores has the kill (%s)" % [sc.state() if sc else {}])
	_check(_end_ids() == [a, 1], "4. host: the end screen's scoreboard, the winner first (%s)" % [_end_ids()])
	ok = await _until(func() -> bool: return _back_in_lobby_seen, END_SECONDS + 10.0)
	_check(ok, "4. host: back in the lobby room with no Match")
	if not ok:
		return
	await _wait(LOBBY_PAUSE_S)

	(_room().get_node(^"%Tag") as Button).button_pressed = true
	_check(Lobby.settings["mode"] == "tag", "5. host: mode switched to tag from the room")
	_pick_tod(TAG_TOD)
	_check(Lobby.settings["time_of_day"] == TAG_TOD, "5. host: time of day set to %s from the room" % TAG_TOD)
	_check(Lobby.ready_count().x == 0 and not (_room().get_node(^"%Ready") as Button).button_pressed, "5. host: ready-up starts over after a match (%s)" % Lobby.ready_count())
	(_room().get_node(^"%Start") as Button).pressed.emit()
	var confirm := _room().get_node(^"%StartConfirm") as ConfirmationDialog
	_check(confirm.visible and Lobby.phase == Lobby.Phase.LOBBY, "5. host: Start with nobody ready asks first")
	confirm.get_ok_button().pressed.emit()
	ok = await _until(func() -> bool: return _player(1) != null and _player(a) != null, 30.0)
	_check(ok, "5. host: tag Start loads Match and both players spawn")
	if not ok:
		return
	_check(_player(1).team == 0 and _player(a).team == 1,
			"5. host: opposite teams, the host 0 and the joiner 1 (host %d, joiner %d)" % [_player(1).team, _player(a).team])
	_check(_arena_ok(), "5. host: the tag match plays the %s arena (%s)" % [_map, _arena_name()])
	var rolled: String = str(Lobby.settings.get("tod", ""))
	_check(rolled == TAG_TOD and _arena_tod() == TAG_TOD, "5. host: the tag match is lit %s, not the last match's %s (settings %s, arena %s)" % [TAG_TOD, FFA_TOD, rolled, _arena_tod()])
	var marker := FileAccess.open(_marker, FileAccess.WRITE)  # the runner starts joiner B now
	if marker != null:
		marker.store_line(MARKER_PREFIX + rolled)
		marker.close()
	ok = await _until(func() -> bool: return _sprays() != null and _sprays().decal_of(a) != null, 30.0)
	var spray_at: Vector3 = _sprays().decal_of(a).global_position if ok else Vector3.INF
	_check(ok and spray_at.distance_to(_player(a).global_position) < 5.0, "5. host: the joiner's spray is on the ground near them (%s, joiner at %s)" % [spray_at, _player(a).global_position])

	ok = await _until(func() -> bool: return Lobby.roster.size() == 3, 45.0)
	_check(ok, "6. host: joiner B is in the roster")
	if not ok:
		return
	var b: int = _other_ids()[1] if _other_ids()[0] == a else _other_ids()[0]
	ok = await _until(func() -> bool: return _player(b) != null, 30.0)
	_check(ok, "6. host: B's player spawned after B pressed Join")
	if not ok:
		return
	var others: Array[int] = [_player(1).team, _player(a).team]
	var want: int = _smaller_team(others)
	_check(_player(b).team == want, "6. host: B is on the smaller team, %d (team 0 has %d, team 1 has %d; B got %d)"
			% [want, others.count(0), others.count(1), _player(b).team])
	_check(_player_count() == 3, "6. host: three players in the match (%d)" % _player_count())
	await _wait(HOST_LINGER_S)
	_line("host quits")  # 7: the joiners must land on the menu


# ---- Joiner A

func _run_a() -> void:
	var ok: bool = await _until(func() -> bool: return _in_lobby_room(2), 30.0)
	_check(ok, "1. a: lobby room with 2 names (roster %d)" % Lobby.roster.size())
	if not ok:
		return
	_check(Lobby.roster[_me()]["name"] == "Player 2", "a: we are Player 2 (%s)" % Lobby.roster[_me()]["name"])
	var picker: LoadoutPicker = _room().picker()
	for b: Button in picker.buttons("weapon"):
		if b.get_meta(&"id") == "sniper":
			b.button_pressed = true
	for b: Button in picker.buttons("active"):
		if b.get_meta(&"id") == "grapple":
			b.button_pressed = true
	ok = await _until(func() -> bool:
		var e: Dictionary = Lobby.roster.get(_me(), {})
		return e.get("weapon") == "sniper" and e.get("active") == "grapple", 15.0)
	_check(ok, "2. a: picked sniper / grapple; the host's snapshot has it")
	(_room().get_node(^"%Ready") as Button).button_pressed = true
	ok = await _until(func() -> bool: return Lobby.roster.get(_me(), {}).get("lobby_ready", false), 15.0)
	_check(ok, "2. a: Ready marks us ready in the host's snapshot")

	ok = await _until(func() -> bool: return _player(_me()) != null and _player(1) != null, 40.0)
	_check(ok, "3. a: Match loaded and both players spawned")
	if not ok:
		return
	_check(_main.current_screen() == null, "a: no screen over the match")
	_check(_loadout_ok(_player(_me())), "3. a: our player has the sniper and grapple (%s)" % _player(_me()).weapon.weapon_id)
	_check(_arena_ok(), "3. a: the match plays the %s arena (%s)" % [_map, _arena_name()])
	_check(_arena_tod() == FFA_TOD, "3. a: the match is lit %s, the host's pick (%s)" % [FFA_TOD, _arena_tod()])
	_check(_frozen_for_countdown(_player(_me())), "3. a: our player is frozen for the host's countdown")
	_back_in_lobby_seen = false  # a join into LOBBY brings its own (no-op) back_to_lobby: wait for the match's

	ok = await _shoot_host()
	var end_text: String = (_main.current_screen() as EndScreen).text() if ok else ""
	_check(ok and end_text == "Player 2 wins", "4. a: our sniper kill ends the match: end screen '%s'" % end_text)
	if not ok:
		return
	var sc: MatchScores = _scores()
	_check(sc != null and sc.kills_of(_me()) == 1 and sc.deaths_of(1) == 1, "4. a: the host's scores reached us (%s)" % [sc.state() if sc else {}])
	_check(_end_ids() == [_me(), 1], "4. a: the end screen's scoreboard, us first (%s)" % [_end_ids()])
	ok = await _until(func() -> bool: return _back_in_lobby_seen, END_SECONDS + 10.0)
	_check(ok, "4. a: back in the lobby room with no Match")
	if not ok:
		return

	ok = await _until(func() -> bool: return _player(_me()) != null and _player(1) != null, 40.0)
	_check(ok, "5. a: tag match loaded and both players spawned")
	if not ok:
		return
	_check(_player(1).team == 0 and _player(_me()).team == 1, "5. a: opposite teams, the host 0 and us 1 (host %d, us %d)" % [_player(1).team, _player(_me()).team])
	_check(_arena_ok(), "5. a: the tag match plays the %s arena (%s)" % [_map, _arena_name()])
	ok = await _until(func() -> bool: return _marker_tod() != "", 30.0)
	_check(ok and _marker_tod() == TAG_TOD and _arena_tod() == TAG_TOD, "5. a: the tag match is lit as the host's, %s, not %s (marker %s, arena %s)" % [TAG_TOD, FFA_TOD, _marker_tod(), _arena_tod()])

	var me: Player = _player(_me())
	me.input.pitch = -1.4  # look at our feet: the ground is in reach
	var sprayed: Array[bool] = [false]  # _until asks once more after it holds: latch the one press
	ok = await _until(func() -> bool:
		sprayed[0] = sprayed[0] or _sprays().try_spray()
		return sprayed[0], 15.0)
	_check(ok, "5. a: T sprays the ground at our feet")
	ok = ok and await _until(func() -> bool: return _sprays().decal_of(_me()) != null, 10.0)
	_check(ok, "5. a: the host agreed: our spray shows here")
	me.input.pitch = 0.0
	DirAccess.remove_absolute(ProjectSettings.globalize_path(_spray_a))

	ok = await _until(func() -> bool: return _player_count() == 3, 60.0)
	_check(ok, "6. a: joiner B's player shows up here (%d players)" % _player_count())

	ok = await _until(_menu_says_lost, 30.0)
	_check(ok, "7. a: host quit: main menu with '%s'" % NetSession.LOST_HOST)
	_check(_match() == null, "7. a: no Match left")


## Every door of the map stands open and still (also with no doors).
func _doors_open() -> bool:
	var ds: DoorSystem = DoorSystem.find(get_tree())
	if ds == null:
		return true
	for d: Door in ds.doors:
		if not ds.wide_open(d):
			return false
	return true


## Aims at the host's player (where this game shows it) and fires the sniper until the end screen.
## The players start on the arena's spawns, some of them indoors, behind building cover (the arena
## contract guarantees that line is blocked): while the line to the target is blocked it walks the
## map's routes towards it (ScrapyardNav, baked here once the host's open doors reached us, their
## leaves included: through doorways, round furniture; asked again every ROUTE_AGAIN_S), still facing the target, hopping
## over low props on the way, and only fires once the line is clear.
func _shoot_host() -> bool:
	var me: Player = _player(_me())
	me.input.set_process(false)  # the script drives its input
	var from: int = Time.get_ticks_msec() + int(FIRE_AFTER_S * 1000.0)
	var deadline: int = Time.get_ticks_msec() + 40000
	var ok: bool = await _until(_doors_open, 10.0)
	_check(ok, "4. a: the doors the host opened stand open here")
	var nav: ScrapyardNav = ScrapyardNav.new()
	_match().add_child(nav)
	_check(nav.bake(_match().get_node(^"Arena") as Node3D, ScrapyardNav.WORLD_MASK | Door.L_DOOR, false), "4. a: the map's routes were baked")
	var route: PackedVector3Array = PackedVector3Array()
	var route_i: int = 0
	var route_at: int = 0
	var began: String = ""
	var got_to: Vector3 = Vector3.INF  # the host may quit first, and our player with it
	while not _main.current_screen() is EndScreen and Time.get_ticks_msec() < deadline:
		await get_tree().process_frame
		me = _player(_me())
		var target: Player = _player(1)
		if me == null or target == null:
			continue
		if began == "" and Time.get_ticks_msec() >= from:
			began = "%s,%s" % [_spawn_near(me.global_position), _spawn_near(target.global_position)]
		got_to = me.global_position
		var eye: Vector3 = me.motor.eye_position()
		var chest: Vector3 = target.global_position + Vector3.UP * CHEST
		var d: Vector3 = chest - eye
		me.input.yaw = atan2(-d.x, -d.z)
		me.input.pitch = asin(clampf(d.y / d.length(), -1.0, 1.0))
		var space: PhysicsDirectSpaceState3D = me.get_world_3d().direct_space_state
		var skip: Array[RID] = [me.get_rid(), target.get_rid()]
		var clear: bool = space.intersect_ray(PhysicsRayQueryParameters3D.create(eye, chest, 0xFFFFFFFF, skip)).is_empty()
		var move: Vector2 = Vector2.ZERO
		if not clear and nav.is_ready():
			if Time.get_ticks_msec() >= route_at:
				route = nav.path(me.global_position, target.global_position)
				route_i = 0
				route_at = Time.get_ticks_msec() + int(ROUTE_AGAIN_S * 1000.0)
			while route_i < route.size() and Vector2(route[route_i].x - me.global_position.x, route[route_i].z - me.global_position.z).length() < WAYPOINT_NEAR:
				route_i += 1
			if route_i < route.size():
				var w: Vector3 = route[route_i] - me.global_position
				# Move input is in the view's frame: turn the world direction into it.
				var local: Vector3 = Basis(Vector3.UP, me.input.yaw).inverse() * Vector3(w.x, 0.0, w.z).normalized()
				move = Vector2(local.x, local.z)
		var fire: bool = clear and Time.get_ticks_msec() >= from and NetworkTime.tick % FIRE_EVERY < 2
		# Routes go over low props (a trash pile's 0.3 m steps): stopped by one, it hops on, as a player does.
		var stopped: bool = move != Vector2.ZERO and me.motor.contact_wall and Vector2(me.velocity.x, me.velocity.z).length() < STOPPED_SPEED
		me.input._latch(stopped and me.motor.on_floor_now(), false, false, false, move, fire, true)
	ok = _main.current_screen() is EndScreen
	if not ok:
		_line("INFO no kill: LOBBY_SPAWNS=%s, we got to %s" % [began, got_to])
	return ok


const ROUTE_AGAIN_S: float = 1.0  ## a: seconds between asking for the route again while the line is blocked
const STOPPED_SPEED: float = 1.0  ## a: walking its route but slower than this against something: it jumps
const WAYPOINT_NEAR: float = 0.5  ## a: m from a route point that counts as reached


# ---- Joiner B

func _run_b() -> void:
	var ok: bool = await _until(func() -> bool: return _in_lobby_room(3) and Lobby.phase == Lobby.Phase.IN_MATCH, 30.0)
	_check(ok, "6. b: lobby room over the running match, 3 names (roster %d, phase %d)" % [Lobby.roster.size(), Lobby.phase])
	if not ok:
		return
	_check(_phase_at_handshake == Lobby.Phase.IN_MATCH and _match_at_handshake,
			"6. b: the map was loaded when the handshake finished (phase %d, Match %s)" % [_phase_at_handshake, _match_at_handshake])
	_check(_connected and _match_at_connected, "6. b: ...so before the host let us in (Match at connected_to_server: %s)" % _match_at_connected)
	_check(_player(_me()) == null and _player_count() == 2, "6. b: spectating: the two players, none of ours (%d)" % _player_count())
	var join := _room().get_node(^"%JoinMatch") as Button
	_check(join.visible, "6. b: Join match is on offer")
	var others: Array[int] = []
	for id: int in Lobby.roster:
		if id != _me() and id != 1:
			others.append(id)
	ok = await _until(func() -> bool: return others.size() == 1 and Lobby.sprays.texture_of(others[0]) != null, 15.0)
	_check(ok, "6. b: joining late, the host relayed joiner A's spray picture to us")
	ok = ok and await _until(func() -> bool: return _sprays() != null and _sprays().decal_of(others[0]) != null, 10.0)
	_check(ok, "6. b: joining late, joiner A's spray, placed before we came, shows here")
	_check(_arena_ok(), "6. b: the running match plays the %s arena (%s)" % [_map, _arena_name()])
	_check(_marker_tod() == TAG_TOD and _arena_tod() == TAG_TOD, "6. b: joining late, the match is lit as the host's, %s (marker %s, arena %s)" % [TAG_TOD, _marker_tod(), _arena_tod()])
	var teams: Array[int] = []
	for p: Node in _match().get_node(^"Players").get_children():
		teams.append((p as Player).team)
	join.pressed.emit()
	ok = await _until(func() -> bool: return _player(_me()) != null, 30.0)
	_check(ok, "6. b: Join spawns our player")
	if not ok:
		return
	var mine: int = _player(_me()).team
	var want: int = _smaller_team(teams)
	_check(mine == want, "6. b: on the smaller team, %d (team 0 has %d, team 1 has %d; we got %d)" % [want, teams.count(0), teams.count(1), mine])
	_check(_main.current_screen() == null, "6. b: no screen over the match")
	var sc: MatchScores = _scores()
	ok = await _until(func() -> bool: return sc != null and sc.ids().size() == 3, 10.0)
	_check(ok and sc.kills_of(_me()) == 0 and 1 in sc.ids(), "6. b: joining late, we have the scores of everyone, ours at 0 (%s)" % [sc.state() if sc else {}])

	ok = await _until(_menu_says_lost, 30.0)
	_check(ok, "7. b: host quit: main menu with '%s'" % NetSession.LOST_HOST)
	_check(_match() == null, "7. b: no Match left")
