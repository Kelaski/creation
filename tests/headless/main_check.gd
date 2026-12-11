extends Node
## The Main scene on an offline host: menu -> lobby -> match -> end screen -> lobby -> menu on a
## disconnect, driven through the real autoloads (Lobby, NetSession). Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/main_check.tscn

const MAIN_SCENE: PackedScene = preload("res://ui/main/main.tscn")
const TIMEOUT_S: float = 6.0
const JOIN_PORT: int = 27421
const DebugStats := preload("res://ui/debug_stats.gd")
const StartTrace := preload("res://net/start_trace.gd")

var _failed: int = 0
var _main: Main
var _host_pid: int = 0  ## the host process the ENet join test starts


func _ready() -> void:
	get_tree().create_timer(90.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		_quit(1))
	await _run()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	_quit(0 if _failed == 0 else 1)


## The one way out: kills the host process (if one was started), then quits.
func _quit(code: int) -> void:
	if _host_pid > 0:
		OS.kill(_host_pid)
		_host_pid = 0
	get_tree().quit(code)


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):  # PASS lines only on request: printing is slow
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _until(cond: Callable) -> bool:
	var t: float = 0.0
	while not cond.call() and t < TIMEOUT_S:
		await get_tree().process_frame
		t += get_process_delta_time()
	return cond.call()


## Whether the room's host-only setting controls (mode, kill target, privacy) are all `enabled`.
func _host_controls_enabled(room: LobbyRoom, enabled: bool) -> bool:
	for n: String in ["%Ffa", "%Tag", "%InviteOnly", "%FriendsOnly", "%Public", "%Small", "%Medium", "%Large"]:
		if (room.get_node(NodePath(n)) as Button).disabled == enabled:
			return false
	if (room.get_node(^"%NoLimit") as Button).disabled == enabled:
		return false
	return (room.get_node(^"%KillTarget") as SpinBox).editable == enabled


## Whether every loadout option button is `enabled`.
func _picker_enabled(room: LobbyRoom, enabled: bool) -> bool:
	var p: LoadoutPicker = room.picker()
	for b: Button in p.buttons("weapon") + p.buttons("active") + p.buttons("passive"):
		if b.disabled == enabled:
			return false
	return true


func _match() -> Node:
	return _main.get_node_or_null(^"Match")


func _has_player() -> bool:
	var m: Node = _match()
	return m != null and m.get_node(^"Players").get_node_or_null(^"1") != null


## Esc over the running match: the pause menu, its Settings, Esc back out of each; the match runs on.
func _check_pause() -> void:
	_esc()
	await get_tree().process_frame
	var pause: PauseMenu = _main.pause_menu()
	_check(pause != null and PlayerInput.menu_open and _match() != null, "Esc in a match opens the pause menu over the running match and stops the player")
	_check(pause != null and pause.is_host, "the host's pause menu knows it is the host (Leave and Quit ask first)")
	_check(pause != null and pause.find_child("SelfKill", true, false) is Button, "a dev build's pause menu has Kill yourself")
	if pause == null:
		return
	(pause.get_node(^"%Settings") as Button).pressed.emit()
	await get_tree().process_frame
	_check(_main.settings_screen() != null and _main.pause_menu() != null, "Settings opens the settings screen over the pause menu")
	_esc()
	await get_tree().process_frame
	_check(_main.settings_screen() == null and _main.pause_menu() != null and PlayerInput.menu_open, "Esc closes the settings, back to the pause menu")
	_esc()
	await get_tree().process_frame
	_check(_main.pause_menu() == null and not PlayerInput.menu_open and _has_player(), "Esc again closes the pause menu: the player takes input, the match still runs")
	_main.open_pause()
	(_main.pause_menu().get_node(^"%Leave") as Button).pressed.emit()
	_check(_match() != null and (_main.pause_menu().get_node(^"%Confirm") as ConfirmationDialog).visible, "the host's Leave asks first and leaves nothing yet")
	_main.close_pause()


## The loadout screen (B): only while dead; open, it holds the respawn (Combat) and a pick reaches
## the roster; B closes it and lets the respawn go. (No netfox ticks run here, so the death is set
## by hand and the respawn itself is combat_check's.)
func _check_loadout() -> void:
	var m: NetTestMap = _match() as NetTestMap
	var me: Player = m.local_player()
	_press(PlayerInput.LOADOUT_ACTION)
	await get_tree().process_frame
	_check(_main.loadout_screen() == null, "B while alive opens nothing")
	var fm: FfaMatch = m.get_node(^"FfaMatch")
	fm.host_tick(fm.state.freeze_until_tick)  # the countdown's end, by hand
	_press(PlayerInput.SELF_KILL_ACTION)  # K: the host kills us (a suicide), dev builds only
	await _until(func() -> bool: return m.combat().is_waiting_respawn(1))
	_check(m.combat().is_waiting_respawn(1), "K kills yourself (the host has you waiting to respawn)")
	me.life.alive = false  # what the death request does on its tick (no netfox ticks here)
	_press(PlayerInput.LOADOUT_ACTION)
	await get_tree().process_frame
	var ls: LoadoutScreen = _main.loadout_screen()
	_check(ls != null and PlayerInput.menu_open, "B while dead opens the loadout screen and stops the player")
	if ls == null:
		return
	await _until(func() -> bool: return m.combat().is_held(1))
	_check(m.combat().is_held(1), "...and holds the respawn")
	_check(ls.picker().info_text("weapon") != "" and ls.picker().info_text("active") != "", "each row says what the pick does")
	for b: Button in ls.picker().buttons("weapon"):
		if b.get_meta(&"id") == "shotgun":
			b.button_pressed = true
	await _until(func() -> bool: return Lobby.roster[1]["weapon"] == "shotgun")
	_check(Lobby.roster[1]["weapon"] == "shotgun", "a pick while dead reaches the roster")
	_press(PlayerInput.LOADOUT_ACTION)
	await get_tree().process_frame
	_check(_main.loadout_screen() == null and not PlayerInput.menu_open, "B again closes it")
	await _until(func() -> bool: return not m.combat().is_held(1))
	_check(not m.combat().is_held(1), "...and lets the respawn go")
	_press(PlayerInput.LOADOUT_ACTION)
	await get_tree().process_frame
	me.life.alive = true  # as a respawn: the screen closes itself
	await get_tree().process_frame
	await get_tree().process_frame
	_check(_main.loadout_screen() == null, "the screen closes itself once the player is alive")


func _press(action: StringName) -> void:
	var ev := InputEventAction.new()
	ev.action = action
	ev.pressed = true
	Input.parse_input_event(ev)


func _esc() -> void:
	var ev := InputEventAction.new()
	ev.action = &"ui_cancel"
	ev.pressed = true
	Input.parse_input_event(ev)


func _run() -> void:
	Lobby.end_seconds = 0.4
	_main = MAIN_SCENE.instantiate() as Main
	add_child(_main)
	await get_tree().process_frame
	_check(_main.current_screen() is MainMenu, "Main starts on the main menu")
	# Steam's send queue time is only valid on one lane; else it reads INT64_MAX µs (shown as n/a)
	_check(DebugStats.queue_ms(9223372036854775807) < 0.0 and DebugStats.queue_ms(-1) < 0.0 and is_equal_approx(DebugStats.queue_ms(2500), 2.5), "Steam's queue time: µs to ms, its sentinels invalid")
	_check(DebugStats.steam_server_line({"steam_out_kbs": 61.0, "steam_queue_ms": -1.0}).contains("send queue n/a"), "an invalid send queue shows n/a")
	_check(DebugStats.steam_server_line({"steam_out_kbs": 61.0, "steam_queue_ms": 2.5}).contains("send queue 2.5 ms"), "a valid send queue shows its ms")
	var menu := _main.current_screen() as MainMenu
	_check((menu.get_node(^"%Play") as Button).disabled and (menu.get_node(^"%Host") as Button).disabled and (menu.get_node(^"%Browse") as Button).disabled, "Play, Host and Browse are disabled without Steam")

	Lobby.host_init("Player 1")
	await get_tree().process_frame
	_check(_main.current_screen() is LobbyRoom, "host_init shows the lobby room")
	var room := _main.current_screen() as LobbyRoom
	_check(room.row_count() == 1, "the lobby room has one player row (%d)" % room.row_count())
	_check(not (room.get_node(^"%Invite") as Button).visible, "Invite friends is hidden outside a Steam lobby")
	# Settings sits second in the ready-up bar, after Leave, and opens the settings screen over the lobby
	var lobby_settings := room.get_node_or_null(^"%Settings") as Button
	_check(lobby_settings != null and lobby_settings.get_index() == 1 and lobby_settings.get_parent() == room.get_node(^"%Ready").get_parent(), "the lobby bar has a Settings button right after Leave")
	if lobby_settings != null:
		lobby_settings.pressed.emit()
		await get_tree().process_frame
		_check(_main.settings_screen() != null and _main.current_screen() == room, "Settings in the lobby opens the settings screen over the lobby")
		_esc()
		await get_tree().process_frame
		_check(_main.settings_screen() == null and _main.current_screen() == room, "Esc closes the settings, back to the lobby")
	room._on_invite_pressed()
	var invite_ui := room.find_child("InviteFriends", true, false) as InviteFriends
	_check(invite_ui != null and invite_ui.visible, "Invite friends opens the game's own invite screen")
	if invite_ui != null:
		invite_ui.close()
		_check(not invite_ui.visible, "the invite screen closes")
	# An invite from a friend shows in the game; Join goes to that lobby
	var notice := _main.invite_notice()
	_check(notice != null and not notice.showing(), "no invite notice until someone invites us")
	NetSession.steam.invited.emit(4242, 99, "Bea")
	_check(notice.showing() and notice.text().contains("Bea"), "a friend's invite shows in the game (%s)" % notice.text())
	notice.dismiss()

	# Free-for-all time limit: a minutes SpinBox and a No limit box next to the kill target
	var limit := room.get_node_or_null(^"%TimeLimit") as SpinBox
	var no_limit := room.get_node_or_null(^"%NoLimit") as CheckBox
	_check(limit != null and no_limit != null, "the lobby room has a time limit and a No limit box")
	if limit != null and no_limit != null:
		_check(limit.value == 10 and not no_limit.button_pressed and limit.editable, "time limit shows 10 min, limit on")
		limit.value = 4
		_check(Lobby.settings["time_limit"] == 4, "the time limit SpinBox sets the setting (%s)" % Lobby.settings["time_limit"])
		no_limit.button_pressed = true
		await get_tree().process_frame
		_check(Lobby.settings["time_limit"] == 0 and not limit.editable, "No limit sets 0 and locks the minutes (%s)" % Lobby.settings["time_limit"])
		no_limit.button_pressed = false
		await get_tree().process_frame
		_check(Lobby.settings["time_limit"] == 4 and limit.editable, "unticking No limit brings back the minutes shown (%s)" % Lobby.settings["time_limit"])
		Lobby.set_time_limit(10)

	var picker: LoadoutPicker = room.picker()
	var weapons: Array[Button] = picker.buttons("weapon")
	var actives: Array[Button] = picker.buttons("active")
	var passives: Array[Button] = picker.buttons("passive")
	_check(weapons.size() == 5 and actives.size() == 10 and passives.size() == 13, "picker lists 5 weapons, 10 actives, 13 passives (%d %d %d)" % [weapons.size(), actives.size(), passives.size()])
	var all_visible: bool = true
	for b: Button in weapons + actives + passives:
		all_visible = all_visible and b.is_visible_in_tree()
	_check(all_visible, "every option is visible")
	var got: Array = []
	picker.loadout_changed.connect(func(w: String, a: String, p: String) -> void: got.append([w, a, p]))
	for b: Button in weapons:
		if b.get_meta(&"id") == "sniper":
			b.button_pressed = true
	_check(got.size() == 1 and got[0] == ["sniper", "", ""], "clicking sniper emits loadout_changed (%s)" % [got])
	await _until(func() -> bool: return Lobby.roster[1]["weapon"] == "sniper")
	_check(Lobby.roster[1]["weapon"] == "sniper", "the roster updates")

	(room.get_node(^"%Ready") as Button).button_pressed = true  # everyone ready: Start starts at once
	await _until(func() -> bool: return Lobby.ready_count() == Vector2i(1, 1))
	(room.get_node(^"%Start") as Button).pressed.emit()
	await _until(_has_player)
	_check(_match() != null and _has_player(), "Start loads Match with a spawned player")
	_check(_main.current_screen() == null, "no screen over the running match")

	Lobby.end_match("X wins", [{"id": 1, "name": "Player 1", "team": 1, "kills": 2, "deaths": 0, "ping": 0}])
	await get_tree().process_frame
	_check(_main.current_screen() is EndScreen and (_main.current_screen() as EndScreen).text().contains("X wins"), "end_match shows the end screen with the winner")
	var es := _main.current_screen() as EndScreen
	_check(es != null and es.board().shown_ids() == [1], "the end screen shows the final scoreboard (%s)" % [es.board().shown_ids() if es else []])
	await _until(func() -> bool: return _match() == null and _main.current_screen() is LobbyRoom)
	_check(_match() == null and _main.current_screen() is LobbyRoom, "after end_seconds: Match gone, lobby room shown")

	(_main.current_screen().get_node(^"%Ready") as Button).button_pressed = true  # ready cleared when the lobby came back
	await _until(func() -> bool: return Lobby.ready_count() == Vector2i(1, 1))
	(_main.current_screen().get_node(^"%Start") as Button).pressed.emit()
	await _until(_has_player)
	_check(_has_player(), "a second Start works")
	await _check_pause()
	await _check_loadout()
	var old: Node = _match()
	_main.free_match()
	_check(not is_instance_valid(old), "free_match frees the Match at once (nothing of it hears another tick out of the tree)")

	NetSession.disconnected.emit("Kicked by the host")
	await get_tree().process_frame
	_check(_match() == null and _main.current_screen() is MainMenu, "disconnected: Match gone, main menu shown")
	_check((_main.current_screen().get_node(^"%Status") as Label).text.contains("Kicked by the host"), "the menu shows the reason")

	# Lobby.reset on leaving: settings back to the defaults
	Lobby.host_init("Player 1")
	Lobby.set_kill_target(55)
	await get_tree().process_frame
	_check(Lobby.settings["kill_target"] == 55, "kill target set to 55")
	# The host loads its map last: not while a peer has yet to ack its map
	Lobby.start_timeout = 1.0
	Lobby.roster[2] = {"name": "Bob", "weapon": "ar", "active": "", "passive": "", "in_match": false, "ready": false}
	Lobby.start_match()
	await get_tree().create_timer(0.3).timeout
	_check(Lobby.phase == Lobby.Phase.STARTING and _match() == null, "the host has no Match while a peer has not acked (phase %d)" % Lobby.phase)
	await _until(func() -> bool: return _match() != null)
	_check(_match() != null and Lobby.phase == Lobby.Phase.IN_MATCH, "the host loads its Match once the wait is over")
	Lobby.start_timeout = 10.0
	NetSession.disconnected.emit("gone")
	await get_tree().process_frame
	_check(_match() == null and Lobby.settings["kill_target"] == 20 and Lobby.roster.is_empty() and Lobby.phase == Lobby.Phase.LOBBY, "leaving resets the Lobby (kill target %s)" % Lobby.settings["kill_target"])

	# While a match starts the host's settings and the loadout picker are locked; in LOBBY they're not
	Lobby.host_init("Player 1")
	await get_tree().process_frame
	var lr := _main.current_screen() as LobbyRoom
	_check(lr != null and _host_controls_enabled(lr, true) and _picker_enabled(lr, true), "in LOBBY: the host's mode / kill target / privacy controls and the picker are enabled")
	_check((lr.get_node(^"%Small") as Button).button_pressed, "map row highlights the default map (small)")
	Lobby.set_map("large")
	await get_tree().process_frame
	_check((lr.get_node(^"%Large") as Button).button_pressed and not (lr.get_node(^"%Small") as Button).button_pressed, "map row highlights the current map after it changes")
	Lobby.start_timeout = 30.0
	Lobby.roster[2] = {"name": "Bob", "weapon": "ar", "active": "", "passive": "", "in_match": false, "ready": false}
	Lobby.start_match()
	await get_tree().process_frame
	_check(Lobby.phase == Lobby.Phase.STARTING and _main.current_screen() == lr, "STARTING: the lobby room stays up while a peer loads")
	_check(_host_controls_enabled(lr, false), "STARTING: the host's mode / kill target / privacy controls are disabled")
	_check(_picker_enabled(lr, false), "STARTING: the loadout picker is disabled (we are in the match)")
	Lobby.phase = Lobby.Phase.LOBBY  # as if the lobby came back
	for id: int in Lobby.roster:
		Lobby.roster[id]["in_match"] = false
		Lobby.roster[id]["ready"] = false
	Lobby.changed.emit()
	_check(_host_controls_enabled(lr, true) and _picker_enabled(lr, true), "back in LOBBY: the controls and the picker are enabled again")
	# Setting the screen that is already up changes nothing (no re-add, no free, no mouse change)
	_main._set_screen(lr)
	await get_tree().process_frame
	_check(is_instance_valid(lr) and lr.is_inside_tree() and _main.current_screen() == lr, "setting the current screen again keeps it as it is")
	Lobby.start_timeout = 10.0
	NetSession.disconnected.emit("gone")
	await get_tree().process_frame

	# A mid-match joiner: Match is loaded as a spectator, then the join is finished
	Lobby.host_init("Player 1")
	NetSession.set("_awaiting_finish", true)
	_main._on_handshake(Lobby.Phase.IN_MATCH, {})
	_check(_match() != null, "handshake into IN_MATCH loads the Match")
	_check(NetSession.get("_awaiting_finish") == false, "handshake into IN_MATCH finishes the join")
	Lobby.phase = Lobby.Phase.IN_MATCH
	Lobby.changed.emit()
	_check(_main.current_screen() is LobbyRoom, "a spectator sees the lobby room over the match")
	Lobby.req_join_match.rpc_id(Lobby.HOST_ID)
	await get_tree().process_frame
	_check(Lobby.in_match() and _main.current_screen() == null, "req_join_match: in the match, no screen")

	# A spectator arriving during ENDING sees the result
	Lobby.end_match("Z wins")
	_main.show_lobby_room()
	Lobby.changed.emit()
	_check(_main.current_screen() is EndScreen and (_main.current_screen() as EndScreen).text().contains("Z wins"), "the end screen keeps the result for a late spectator")
	await _until(func() -> bool: return _match() == null)
	_check(_match() == null and _main.current_screen() is LobbyRoom, "back to the lobby after the end")
	NetSession.disconnected.emit("")
	await get_tree().process_frame

	# A spectator joining during ENDING gets the result with the snapshot
	Lobby.host_init("Player 1")
	_main.load_match()
	Lobby._apply_snapshot({"phase": Lobby.Phase.ENDING, "settings": Lobby.settings.duplicate(), "roster": Lobby.roster.duplicate(true), "result": "Q wins"})
	Lobby.changed.emit()
	_check(_main.current_screen() is EndScreen and (_main.current_screen() as EndScreen).text() == "Q wins", "a snapshot in ENDING shows its result on the end screen")
	NetSession.disconnected.emit("")
	await get_tree().process_frame

	# A real ENet join into a host process: the handshake completes and the lobby shows both
	_host_pid = OS.create_process(OS.get_executable_path(), ["--headless", "--path", ProjectSettings.globalize_path("res://"), "--", "--host", "--port=%d" % JOIN_PORT])
	_check(_host_pid > 0, "started a host process")
	if _host_pid <= 0:
		_main.queue_free()
		return
	var deadline: int = Time.get_ticks_msec() + 10000
	while Lobby.roster.size() < 2 and Time.get_ticks_msec() < deadline:
		_main.join_enet("127.0.0.1", JOIN_PORT)  # retried until the host process is up
		var attempt: int = Time.get_ticks_msec()
		while Lobby.roster.size() < 2 and Time.get_ticks_msec() - attempt < 1500 and not _main.current_screen() is MainMenu:
			await get_tree().process_frame
		if Lobby.roster.size() < 2:
			_main.leave()
			await get_tree().create_timer(0.3).timeout
	var me: Dictionary = Lobby.roster.get(multiplayer.get_unique_id(), {})
	_check(_main.current_screen() is LobbyRoom and Lobby.roster.size() == 2 and me.get("name") == "Player 2", "joined over ENet: lobby room with two players, we are Player 2 (%s)" % [me.get("name")])
	_check(multiplayer.get_peers().has(1) and NetSession.get("_awaiting_finish") == false, "the handshake completed (connected to the host)")
	await _until(func() -> bool: return NetworkTime._is_active())
	# A joiner's match start: the map's first render can take a second or two, so a Loading cover
	# is drawn first and the map loads under it.
	Lobby.match_started.emit()
	_check(_main.loading_shown() and _match() == null, "a joiner's match start shows Loading before it loads the map")
	await _until(func() -> bool: return _match() != null and not _main.loading_shown())
	_check(_match() != null and not _main.loading_shown(), "...then loads the map and takes the cover away")
	_check(Array(StartTrace.lines).any(func(l: String) -> bool: return l.contains("map in")), "the start's steps go in the log with their times (%s)" % [StartTrace.lines])
	# The map has no camera until our player spawns, so its first draw (1-2 s in a playtest) came then:
	# a warm-up camera draws it, and every gun, under the cover first, and is gone after.
	_check(Array(StartTrace.lines).any(func(l: String) -> bool: return l.contains("warm-up drawn")), "the map and the guns are drawn once under the cover (%s)" % [StartTrace.lines])
	_check(_match().find_children("", "Camera3D", true, false).is_empty() and _match().find_child("Warmup", true, false) == null, "...and the warm-up camera and guns are gone")
	_main.leave()
	# Leaving stops netfox's clock (it only stops by itself when the server drops us): else the next
	# join keeps this game's tick and rejects every snapshot from a new server (a gray screen).
	_check(not NetworkTime._is_active(), "leaving as a joiner stops netfox's clock, so the next join starts it afresh")
	_main.queue_free()
