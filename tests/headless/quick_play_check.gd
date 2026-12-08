extends Node
## Quick play (docs/decisions/2026-12-08-bans-quickplay-parties.md): which lobby it picks, the tries
## before it hosts, a host opening a public lobby for it, and the menu's button and mode picker.
##   godot --headless --path . res://tests/headless/quick_play_check.tscn

const PORT: int = 27365
const CFG: String = "user://quick_play_check.cfg"
const TIMEOUT_MS: int = 5000
const V: String = "1.0"
const BAD_HOST: int = 76561190000000111
const TOKEN: String = "quick-check-token"

var _failed: int = 0


func _ready() -> void:
	DirAccess.remove_absolute(CFG)
	_run_pick()
	_run_tries()
	await _run_host()
	await _run_menu()
	await _run_main()
	DirAccess.remove_absolute(CFG)
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(0 if _failed == 0 else 1)


func _lobby(id: int, mode: String, players: int, more: Dictionary = {}) -> Dictionary:
	var l: Dictionary = {"id": id, "name": "L%d" % id, "version": V, "mode": mode, "status": "In lobby",
			"players": players, "max": 10, "host": 0, "friend": false}
	l.merge(more, true)
	return l


# ---- Which lobby

func _run_pick() -> void:
	var none: Array[Dictionary] = []
	var no_ids := PackedInt64Array()
	_check(SteamLobbies.pick_quick(none, V, "", 1, no_ids, no_ids) == 0, "no lobbies: none")
	var found: Array[Dictionary] = [
		_lobby(1, "ffa", 3, {"version": "0.9"}),
		_lobby(2, "ffa", 10),
		_lobby(3, "tag", 4, {"host": BAD_HOST}),
		_lobby(4, "tag", 8),
		_lobby(5, "ffa", 2),
		_lobby(6, "ffa", 0),
	]
	_check(SteamLobbies.pick_quick(found, V, "", 1, no_ids, no_ids) == 3, "any mode: the first with our version and room (%d)" % SteamLobbies.pick_quick(found, V, "", 1, no_ids, no_ids))
	var banned := PackedInt64Array([BAD_HOST])
	_check(SteamLobbies.pick_quick(found, V, "", 1, banned, no_ids) == 4, "a banned host's lobby is skipped")
	_check(SteamLobbies.pick_quick(found, V, "ffa", 1, banned, no_ids) == 5, "a mode: only lobbies playing it, and never an old version or a full one")
	_check(SteamLobbies.pick_quick(found, V, "", 3, banned, no_ids) == 5, "a party of 3 needs 3 free places")
	_check(SteamLobbies.pick_quick(found, V, "", 1, banned, PackedInt64Array([4, 5])) == 0, "lobbies already tried are skipped, and an empty one never counts")
	_check(SteamLobbies.pick_quick(found, V, "scrapyard", 1, no_ids, no_ids) == 0, "nobody plays that mode: none")
	var in_match: Array[Dictionary] = [_lobby(7, "ffa", 4, {"status": "In match"}), _lobby(8, "ffa", 2)]
	_check(SteamLobbies.pick_quick(in_match, V, "", 1, no_ids, no_ids) == 7, "a match in progress counts (drop-in)")


# ---- Tries

func _run_tries() -> void:
	var q := QuickPlay.new("ffa")
	var found: Array[Dictionary] = [_lobby(1, "ffa", 2), _lobby(2, "tag", 2), _lobby(3, "ffa", 2), _lobby(4, "ffa", 2), _lobby(5, "ffa", 2)]
	var no_ids := PackedInt64Array()
	var picks: Array[int] = []
	for i: int in QuickPlay.MAX_TRIES + 1:
		picks.append(q.next(found, V, no_ids))
	_check(picks == [1, 3, 4, 0], "each try takes the next lobby; after %d it gives up and hosts (%s)" % [QuickPlay.MAX_TRIES, picks])
	var any := QuickPlay.new("nonsense")
	_check(any.mode == "" and any.next(found, V, no_ids) == 1, "an unknown mode means any")
	_check(QuickPlay.MODE_ANY == "" and QuickPlay.choices()[0] == "" and QuickPlay.choices().slice(1) == Lobby.MODES,
			"the choices: any, then every mode the lobby offers (%s)" % [QuickPlay.choices()])
	_check(QuickPlay.label("") == "Any mode" and QuickPlay.label("ffa") == "Free for all" and QuickPlay.label("tag") == "Tag", "mode labels")


# ---- Hosting for quick play: public, the picked mode, the remembered privacy left alone

func _run_host() -> void:
	var sb: Node = _branch("Server")
	var ob: Node = _branch("Owner")
	var fb: Node = _branch("Friend")
	var ss: Node = sb.get_node(^"Session")
	var os: Node = ob.get_node(^"Session")
	var fs: Node = fb.get_node(^"Session")
	var s: Node = sb.get_node(^"Lobby")
	var o: Node = ob.get_node(^"Lobby")
	var f: Node = fb.get_node(^"Lobby")
	ss.set("owner_token", TOKEN)
	os.set("owner_token", TOKEN)
	ss.host(PORT)
	s.host_init("Hosty", false)
	_check(s.settings["privacy"] == 1 and s.settings["mode"] == "ffa", "a fresh lobby: friends only, free-for-all")
	os.join("127.0.0.1", PORT)
	await _until(func() -> bool: return o.has_controls())
	fs.join("127.0.0.1", PORT)
	await _until(func() -> bool: return f.roster.size() == 2)
	f.set_quick("tag")
	f._req_owner.rpc_id(1, "set_quick", "tag")
	await _frames(20)
	_check(s.settings["privacy"] == 1 and s.settings["mode"] == "ffa", "a friend's request changes nothing")
	o.set_quick("tag")
	await _until(func() -> bool: return f.settings["privacy"] == 2)
	_check(s.settings["privacy"] == 2 and s.settings["mode"] == "tag", "the owner's quick play: public, and its mode (%s)" % [s.settings])
	_check(f.settings["mode"] == "tag" and o.settings["privacy"] == 2, "...which everyone sees")
	_check(not FileAccess.file_exists(CFG), "...and the remembered privacy is left alone")
	o.set_quick("")
	await _frames(20)
	_check(s.settings["privacy"] == 2 and s.settings["mode"] == "tag", "any mode keeps the mode as it is")
	for n: String in ["Server", "Owner", "Friend"]:
		var b: Node = get_node(NodePath(n))
		(b.multiplayer as SceneMultiplayer).multiplayer_peer.close()
		b.queue_free()
	await _frames(2)


# ---- The menu

func _run_menu() -> void:
	var menu := (load("res://ui/main/main_menu.tscn") as PackedScene).instantiate() as MainMenu
	add_child(menu)
	await _frames(2)
	var quick := menu.get_node_or_null(^"%QuickPlay") as Button
	_check(quick != null and quick.text == "Quick play" and quick.get_index() == menu.get_node(^"%Host").get_index() - 1,
			"main menu's play list: Quick play, above Host")
	if quick == null:
		return
	_check(quick.disabled, "no Steam: Quick play is off")
	menu.set_steam_available(true)
	_check(not quick.disabled, "Steam: on")
	var asked: Array[String] = []
	menu.quick_play_pressed.connect(func(mode: String) -> void: asked.append(mode))
	quick.pressed.emit()
	var panel := menu.get_node_or_null(^"QuickPlayPanel") as QuickPlayPanel
	_check(panel != null and panel.visible and asked.is_empty(), "Quick play opens the mode picker first")
	if panel == null:
		return
	_check(panel.choice_count() == Lobby.MODES.size() + 1 and panel.picked() == "", "one choice per mode plus Any mode, which is picked")
	panel.find_button().pressed.emit()
	_check(asked == [""] and not panel.visible, "Find a game: any mode (%s)" % [asked])
	quick.pressed.emit()
	panel.choice_button("tag").pressed.emit()
	_check(panel.picked() == "tag", "picking Tag")
	panel.find_button().pressed.emit()
	_check(asked == ["", "tag"], "Find a game: tag (%s)" % [asked])
	quick.pressed.emit()
	_check(panel.picked() == "tag", "the pick is remembered while the game runs")
	menu.queue_free()
	await _frames(2)


# ---- Main: with no Steam (headless) the search finds nothing, hosting fails, and it gives up

func _run_main() -> void:
	var main := (load("res://ui/main/main.tscn") as PackedScene).instantiate() as Main
	add_child(main)
	await _frames(3)
	_check(main.current_screen() is MainMenu and not main.quick_play_active(), "Main starts on the menu, no search running")
	main.quick_play("tag")
	_check(main.quick_play_active() and main.current_screen() is ConnectingScreen, "quick play: searching, on the Connecting screen")
	await _until(func() -> bool: return main.current_screen() is MainMenu)
	var menu := main.current_screen() as MainMenu
	_check(menu != null and not main.quick_play_active(), "no Steam: back on the menu, the search over")
	if menu != null:
		var status: String = (menu.get_node(^"%Status") as Label).text
		_check(status == NetSession.steam.error(), "...which says why (%s)" % status)
	main.quick_play("")
	main.leave()
	await _frames(5)
	_check(not main.quick_play_active() and main.current_screen() is MainMenu, "Cancel ends the search")
	main.queue_free()
	await _frames(2)


# ---- Helpers

func _branch(branch_name: String) -> Node:
	var b := Node.new()
	b.name = branch_name
	add_child(b)
	get_tree().set_multiplayer(SceneMultiplayer.new(), b.get_path())
	var s: Node = (load("res://net/net_session.gd") as GDScript).new() as Node
	s.name = "Session"
	b.add_child(s)
	var l: Node = (load("res://net/lobby.gd") as GDScript).new() as Node
	l.name = "Lobby"
	l.set("session", s)
	l.set("config_path", CFG)
	l.set("bans_path", "")
	b.add_child(l)
	return b


func _frames(n: int) -> void:
	for i: int in n:
		await get_tree().process_frame


func _until(done: Callable) -> void:
	var start: int = Time.get_ticks_msec()
	while not done.call() and Time.get_ticks_msec() - start < TIMEOUT_MS:
		await get_tree().process_frame


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):  # PASS lines only on request: printing is slow
		print(("PASS " if ok else "FAIL ") + what)
	_failed += 0 if ok else 1
