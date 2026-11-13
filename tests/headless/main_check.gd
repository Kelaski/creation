extends Node
## The Main scene on an offline host: menu -> lobby -> match -> end screen -> lobby -> menu on a
## disconnect, driven through the real autoloads (Lobby, NetSession). Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/main_check.tscn

const MAIN_SCENE: PackedScene = preload("res://ui/main/main.tscn")
const TIMEOUT_S: float = 6.0

var _failed: int = 0
var _main: Main


func _ready() -> void:
	get_tree().create_timer(90.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	await _run()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(0 if _failed == 0 else 1)


func _check(ok: bool, what: String) -> void:
	print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _until(cond: Callable) -> bool:
	var t: float = 0.0
	while not cond.call() and t < TIMEOUT_S:
		await get_tree().process_frame
		t += get_process_delta_time()
	return cond.call()


func _match() -> Node:
	return _main.get_node_or_null(^"Match")


func _has_player() -> bool:
	var m: Node = _match()
	return m != null and m.get_node(^"Players").get_node_or_null(^"1") != null


func _run() -> void:
	Lobby.end_seconds = 0.4
	_main = MAIN_SCENE.instantiate() as Main
	add_child(_main)
	await get_tree().process_frame
	_check(_main.current_screen() is MainMenu, "Main starts on the main menu")
	var menu := _main.current_screen() as MainMenu
	_check((menu.get_node(^"%Host") as Button).disabled and (menu.get_node(^"%Browse") as Button).disabled, "Host and Browse are disabled without Steam")

	Lobby.host_init("Player 1")
	await get_tree().process_frame
	_check(_main.current_screen() is LobbyRoom, "host_init shows the lobby room")
	var room := _main.current_screen() as LobbyRoom
	_check(room.row_count() == 1, "the lobby room has one player row (%d)" % room.row_count())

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

	(room.get_node(^"%Start") as Button).pressed.emit()
	await _until(_has_player)
	_check(_match() != null and _has_player(), "Start loads Match with a spawned player")
	_check(_main.current_screen() == null, "no screen over the running match")

	Lobby.end_match("X wins")
	await get_tree().process_frame
	_check(_main.current_screen() is EndScreen and (_main.current_screen() as EndScreen).text().contains("X wins"), "end_match shows the end screen with the winner")
	await _until(func() -> bool: return _match() == null and _main.current_screen() is LobbyRoom)
	_check(_match() == null and _main.current_screen() is LobbyRoom, "after end_seconds: Match gone, lobby room shown")

	(_main.current_screen().get_node(^"%Start") as Button).pressed.emit()
	await _until(_has_player)
	_check(_has_player(), "a second Start works")

	NetSession.disconnected.emit("Kicked by the host")
	await get_tree().process_frame
	_check(_match() == null and _main.current_screen() is MainMenu, "disconnected: Match gone, main menu shown")
	_check((_main.current_screen().get_node(^"%Status") as Label).text.contains("Kicked by the host"), "the menu shows the reason")

	# Lobby.reset on leaving: settings back to the defaults
	Lobby.host_init("Player 1")
	Lobby.set_kill_target(55)
	await get_tree().process_frame
	_check(Lobby.settings["kill_target"] == 55, "kill target set to 55")
	# Race: the host started between our handshake and our ready, so no _ev_start_match reached us
	Lobby.phase = Lobby.Phase.STARTING
	Lobby.changed.emit()
	_check(_match() != null, "a changed with a running phase and no Match loads the Match")
	NetSession.disconnected.emit("gone")
	await get_tree().process_frame
	_check(_match() == null and Lobby.settings["kill_target"] == 20 and Lobby.roster.is_empty() and Lobby.phase == Lobby.Phase.LOBBY, "leaving resets the Lobby (kill target %s)" % Lobby.settings["kill_target"])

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
	_main.queue_free()
