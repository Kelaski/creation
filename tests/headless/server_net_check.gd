extends Node
## A server with no player of its own (docs/decisions/2026-12-02-local-server.md) through the real
## Main flow: three games, each this scene with a --role, Main taking its connection flags from the
## same command line. Run with `tests/tools/run_net_check.sh server`.
##   server (--role=server, Main --server --dual-port=<n> --owner-token=<t>): no roster entry and no
##     player of its own, no screen; gives the host's controls to the owner; quits by itself once
##     the owner leaves.
##   owner (--role=owner, joins --port with the same --owner-token): sees the host's settings and
##     Start, sets the kill target from the room (a request the server carries out), Starts, plays
##     a few seconds with the friend, then leaves.
##   friend (--role=friend, joins --dual-port, the stand-in for Steam, with no token): sees no
##     host controls, a forged host request is ignored, plays, and lands on the menu with "Lost
##     connection to the host" when the server closes.
##   launcher (--role=launcher, Main --host --local-server --port=<n>, `run_net_check.sh local`): the
##     owner, but its game starts the server itself (net/local_server.gd) and joins it; after it
##     leaves, the server process must have closed itself, with no script errors in its log. The
##     friend then joins the port after <n>.
##   crash (--role=crash, Main --host --local-server --port=<n>, also `run_net_check.sh local`): once
##     in the lobby it ends its own server's process (a crash), and lands on the menu saying the
##     server stopped.
##   intruder (--role=intruder, joins --port with no token): the local side admits only the owner, so
##     it lands on the menu with NetSession.LOCAL_SIDE_OWNER_ONLY.
## Each game logs PASS / FAIL lines and ends with RESULT PASS or RESULT FAIL (the server's last
## RESULT line counts: it writes one when its owner leaves, and FAIL if it is still up after that).

const MAIN_SCENE: PackedScene = preload("res://ui/main/main.tscn")
const WATCHDOG_S: float = 90.0
const START_TIMEOUT: float = 5.0  ## the server's Lobby.start_timeout
const KILL_TARGET: int = 3  ## the owner sets it from the room
const FORGED_KILL_TARGET: int = 50  ## the friend asks for it, as if it were the owner
const PLAY_S: float = 3.0  ## owner: seconds in the match before it leaves (--play-s=<s> overrides)
const SERVER_QUIT_S: float = 5.0  ## server: how long after its owner left it may still be up
## launcher: how long after leaving its server may still be up (under Main.LOCAL_STOP_S: it must
## close itself, not be ended)
const LOCAL_QUIT_S: float = 2.5
const LocalServer := preload("res://net/local_server.gd")

var _role: String = ""
var _log: FileAccess
var _failed: int = 0
var _done: bool = false
var _main: Main
var _play_s: float = PLAY_S
var _server_log: String = ""  ## --server-log: where this game's own server writes (local mode)
var _user_log_time: int = 0  ## the player's user://local_server.log, as it was when this started


func _ready() -> void:
	var path: String = "server_net_check.log"
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--role="):
			_role = arg.substr(7)
		elif arg.begins_with("--log="):
			path = arg.substr(6)
		elif arg.begins_with("--play-s="):
			_play_s = arg.substr(9).to_float()
		elif arg.begins_with("--server-log="):
			_server_log = arg.substr(13)
	_user_log_time = FileAccess.get_modified_time(LocalServer.LOG_PATH)
	_log = FileAccess.open(path, FileAccess.WRITE)
	get_tree().create_timer(WATCHDOG_S).timeout.connect(func() -> void:
		_check(false, "finished within %d s" % int(WATCHDOG_S))
		_finish())
	Lobby.start_timeout = START_TIMEOUT
	_main = MAIN_SCENE.instantiate() as Main
	# At /root/Main, as when the game runs: a server this game starts (local) runs the real main
	# scene, and the match's node paths must match on every game. Main hosts or joins from the
	# command line here.
	get_tree().root.add_child.call_deferred(_main)
	await _main.ready
	match _role:
		"server":
			await _run_server()
		"owner", "launcher":
			await _run_owner()
		"friend":
			await _run_friend()
		"crash":
			await _run_crash()
		"intruder":
			await _run_intruder()
		_:
			_check(false, "a known --role (server, owner or friend): '%s'" % _role)
	_finish()


# ---- Helpers

func _line(text: String) -> void:
	print(text)
	if _log != null:
		_log.store_line(text)
		_log.flush()


func _check(ok: bool, what: String) -> void:
	_line("%s %s: %s" % ["PASS" if ok else "FAIL", _role, what])
	if not ok:
		_failed += 1


func _until(cond: Callable, seconds: float) -> bool:
	var deadline: int = Time.get_ticks_msec() + int(seconds * 1000.0)
	while not cond.call() and Time.get_ticks_msec() < deadline:
		await get_tree().process_frame
	return cond.call()


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _result() -> void:
	_line("RESULT %s" % ("PASS" if _failed == 0 else "FAIL (%d)" % _failed))


func _finish() -> void:
	if _done:
		return
	_done = true
	_result()
	if _log != null:
		_log.close()
		_log = null
	get_tree().quit(0 if _failed == 0 else 1)


func _player(id: int) -> Player:
	var m: Node = _main.get_node_or_null(^"Match")
	if m == null or not m.is_inside_tree():
		return null
	return m.get_node(^"Players").get_node_or_null(str(id)) as Player


func _player_count() -> int:
	var m: Node = _main.get_node_or_null(^"Match")
	return 0 if m == null else m.get_node(^"Players").get_child_count()


func _room() -> LobbyRoom:
	return _main.current_screen() as LobbyRoom


func _in_room(rows: int) -> bool:
	var room: LobbyRoom = _room()
	return room != null and Lobby.roster.size() == rows and room.row_count() == rows


func _kick_buttons(room: LobbyRoom) -> int:
	var n: int = 0
	for b: Node in room.get_node(^"%Players").find_children("*", "MenuButton", true, false):
		if (b as MenuButton).get_popup().get_item_text(0) == "Kick":
			n += 1
	return n


# ---- Server

func _run_server() -> void:
	var ok: bool = await _until(func() -> bool: return Lobby.owner_id > 1 and Lobby.roster.size() == 2, 30.0)
	_check(ok, "the owner and the friend are in the lobby (owner %d, roster %s)" % [Lobby.owner_id, Lobby.roster.keys()])
	if not ok:
		return
	_check(Lobby.dedicated and not Lobby.roster.has(Lobby.HOST_ID), "no roster entry of its own")
	_check(not Lobby.has_controls(), "the host's controls are not its own")
	_check(_main.current_screen() == null, "no screen")
	_check(Lobby.roster[Lobby.owner_id]["name"] == Main.HOST_NAME, "the owner is named %s (%s)" % [Main.HOST_NAME, Lobby.roster[Lobby.owner_id]["name"]])
	var owner: int = Lobby.owner_id
	ok = await _until(func() -> bool: return _player_count() == 2, 30.0)
	_check(ok, "the match runs with both joiners' players (%d)" % _player_count())
	_check(_player(1) == null, "no player of its own")
	_check(Lobby.settings["kill_target"] == KILL_TARGET, "kill target is the owner's %d (%s)" % [KILL_TARGET, Lobby.settings["kill_target"]])
	ok = await _until(func() -> bool: return not Lobby.roster.has(owner), 30.0)
	_check(ok, "the owner left")
	_result()  # Main quits now; if it does not, the FAIL below follows
	await _wait(SERVER_QUIT_S)
	_check(false, "quit within %.0f s of its owner leaving" % SERVER_QUIT_S)


# ---- Owner

func _run_owner() -> void:
	var ok: bool = await _until(func() -> bool: return _in_room(2), 30.0)
	_check(ok, "lobby room with 2 names (roster %d)" % Lobby.roster.size())
	if not ok:
		return
	var room: LobbyRoom = _room()
	_check(Lobby.has_controls() and Lobby.owner_id == multiplayer.get_unique_id(), "has the host's controls")
	_check((room.get_node(^"%HostSettings") as Control).visible, "sees the host's settings")
	_check((room.get_node(^"%Start") as Control).visible, "sees Start")
	_check(_kick_buttons(room) == 1, "a Kick button for the friend only (%d)" % _kick_buttons(room))
	(room.get_node(^"%KillTarget") as SpinBox).value = KILL_TARGET
	ok = await _until(func() -> bool: return Lobby.settings["kill_target"] == KILL_TARGET, 10.0)
	_check(ok, "the kill target set from the room reaches the server and back (%s)" % Lobby.settings["kill_target"])
	await _wait(1.0)  # the friend's forged request goes in meanwhile
	_check(Lobby.settings["kill_target"] == KILL_TARGET, "the friend's forged request changed nothing (%s)" % Lobby.settings["kill_target"])
	_check(Lobby.phase == Lobby.Phase.LOBBY, "the friend's forged Start started nothing")
	(_room().get_node(^"%Start") as Button).pressed.emit()
	# Nobody readied up, so Start asks first (ready-up, 97db133); go ahead anyway.
	var confirm := _room().get_node(^"%StartConfirm") as ConfirmationDialog
	_check(confirm.visible and Lobby.phase == Lobby.Phase.LOBBY, "Start with nobody ready asks first")
	confirm.get_ok_button().pressed.emit()
	var me: int = multiplayer.get_unique_id()
	ok = await _until(func() -> bool: return _player(me) != null, 30.0)
	# The Loading cover stays until our player is in and drawn (its first frames can stall: they
	# showed a bare gray map in a playtest)
	_check(ok and _main.loading_shown(), "Start: the Loading cover is still up when our player appears")
	ok = await _until(func() -> bool: return _player(me) != null and _player_count() == 2, 30.0)
	_check(ok, "Start: the match loads with its own and the friend's players")
	ok = await _until(func() -> bool: return not _main.loading_shown(), 10.0)
	_check(ok, "...and the cover comes off once our player is drawn")
	_check(_player(1) == null, "the server has no player")
	await _wait(_play_s)
	_check(_player(me) != null and _player(me).life.alive, "still playing after %.0f s" % _play_s)
	var stats: Node = _main.get_node(^"DebugStats")
	var server_stats: Dictionary = stats.get("_server")
	_check(int(server_stats.get("players", 0)) == 2 and float(server_stats.get("fps", 0)) > 0.0,
			"debug stats: the server's numbers arrive (%s)" % server_stats)
	var text: String = stats.call("_text", Time.get_ticks_msec() / 1000.0)
	_check(text.contains("ping") and text.contains("server:") and text.contains("inputs late"),
			"debug stats: the overlay shows ping, the server and lateness")
	_line(text)
	_check(text.contains("your inputs") and text.contains("clock"),
			"debug stats: the overlay shows this game's own lateness and its clock against the server's")
	if _role != "launcher":
		_main.leave()
		return
	var server: RefCounted = _main.get("_local")
	_check(server != null and server.call("running"), "its own server process is running")
	if server == null:
		return
	var pid: int = server.get("pid")
	_main.leave()
	ok = await _until(func() -> bool: return not OS.is_process_running(pid), LOCAL_QUIT_S)
	_check(ok, "its server closed itself within %.1f s of leaving" % LOCAL_QUIT_S)
	var log_text: String = FileAccess.get_file_as_string(_server_log)
	_check(FileAccess.get_modified_time(LocalServer.LOG_PATH) == _user_log_time,
			"the player's own %s is left alone (the server wrote %s)" % [LocalServer.LOG_PATH, _server_log])
	_check(log_text.length() > 0, "the server wrote its log (%d bytes)" % log_text.length())
	_check(not log_text.contains("SCRIPT ERROR"), "no script errors in the server's log")


# ---- Friend

func _run_friend() -> void:
	var ok: bool = await _until(func() -> bool: return _in_room(2) and Lobby.owner_id > 1, 30.0)
	_check(ok, "lobby room with 2 names (roster %d)" % Lobby.roster.size())
	if not ok:
		return
	var room: LobbyRoom = _room()
	_check(not Lobby.has_controls(), "no host controls")
	_check(not (room.get_node(^"%HostSettings") as Control).visible and not (room.get_node(^"%Start") as Control).visible, "sees neither the host's settings nor Start")
	_check(_kick_buttons(room) == 0, "no Kick buttons")
	ok = await _until(func() -> bool: return Lobby.settings["kill_target"] == KILL_TARGET, 10.0)
	_check(ok, "sees the owner's kill target %d" % KILL_TARGET)
	Lobby._req_owner.rpc_id(Lobby.HOST_ID, "set_kill_target", FORGED_KILL_TARGET)
	Lobby._req_owner.rpc_id(Lobby.HOST_ID, "start_match", null)
	var me: int = multiplayer.get_unique_id()
	ok = await _until(func() -> bool: return _player(me) != null and _player_count() == 2, 30.0)
	_check(ok, "the owner's Start: the match loads with its own and the owner's players")
	_check(Lobby.settings["kill_target"] == KILL_TARGET, "its forged request changed nothing (%s)" % Lobby.settings["kill_target"])
	ok = await _until(func() -> bool:
		var menu := _main.current_screen() as MainMenu
		return menu != null and (menu.get_node(^"%Status") as Label).text.contains(NetSession.LOST_HOST), 30.0)
	_check(ok, "the server closed when the owner left: menu says '%s'" % NetSession.LOST_HOST)


# ---- Crash

func _run_crash() -> void:
	var ok: bool = await _until(func() -> bool: return _in_room(1), 30.0)
	_check(ok, "lobby room on its own server (roster %d)" % Lobby.roster.size())
	if not ok:
		return
	var server: RefCounted = _main.get("_local")
	server.call("stop")  # as if the server had crashed
	ok = await _until(func() -> bool:
		var menu := _main.current_screen() as MainMenu
		return menu != null and (menu.get_node(^"%Status") as Label).text.begins_with("The server stopped"), 30.0)
	var menu := _main.current_screen() as MainMenu
	_check(ok, "the menu says the server stopped (%s)" % ((menu.get_node(^"%Status") as Label).text if menu != null else "no menu"))
	_check(ok and (menu.get_node(^"%Status") as Label).text.contains(_server_log), "...and points at this game's own server log (%s)" % _server_log)


# ---- Intruder

func _run_intruder() -> void:
	var ok: bool = await _until(func() -> bool:
		var menu := _main.current_screen() as MainMenu
		return menu != null and (menu.get_node(^"%Status") as Label).text.contains(NetSession.LOCAL_SIDE_OWNER_ONLY), 30.0)
	_check(ok, "turned away from the local side: '%s'" % NetSession.LOCAL_SIDE_OWNER_ONLY)
	_check(Lobby.roster.is_empty(), "never in the lobby")
