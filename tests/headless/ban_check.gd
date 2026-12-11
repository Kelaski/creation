extends Node
## Ban lists (docs/decisions/2026-12-08-bans-quickplay-parties.md): BanList, a host banning and
## unbanning, a server with no player taking its owner's list, and the browser hiding a banned
## host's lobbies.
##   godot --headless --path . res://tests/headless/ban_check.tscn
## Each game gets a branch with its own SceneMultiplayer, NetSession and Lobby, as in lobby_check.

const PORT: int = 27361
const PORT_SERVER: int = 27362
const CFG: String = "user://ban_check.cfg"
const BANS_HOST: String = "user://ban_check_host.cfg"
const BANS_OWNER: String = "user://ban_check_owner.cfg"
const TIMEOUT_MS: int = 5000
const BOB: int = 76561190000000111
const CAT: int = 76561190000000222
const OWNER: int = 76561190000000333
const TOKEN: String = "ban-check-token"

var _failed: int = 0


func _ready() -> void:
	_clean_files()
	_run_list()
	await _run_host()
	await _run_server()
	_run_browser()
	await _run_screens()
	_clean_files()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(0 if _failed == 0 else 1)


func _clean_files() -> void:
	for p: String in [CFG, BANS_HOST, BANS_OWNER]:
		DirAccess.remove_absolute(p)


# ---- BanList

func _run_list() -> void:
	_check(BanList.default_path() == "", "headless: the ban list is saved nowhere by default")
	var list := BanList.new()
	list.load_from(BANS_HOST)
	_check(list.size() == 0, "a missing file is an empty list")
	_check(not list.add(0, "Nobody") and not list.add(-4, "Nobody"), "no Steam id, no ban")
	_check(list.add(BOB, " Bo\u0002b\u202E "), "add")
	_check(not list.add(BOB, "Bob again"), "adding twice changes nothing")
	_check(list.add(CAT, "Cat"), "add a second")
	_check(list.has(BOB) and list.has(CAT) and not list.has(OWNER), "has")
	_check(list.ids() == PackedInt64Array([BOB, CAT]), "ids, in the order banned (%s)" % [list.ids()])
	var e: Array[Dictionary] = list.entries()
	_check(e.size() == 2 and e[0] == {"id": CAT, "name": "Cat"} and e[1] == {"id": BOB, "name": "Bob"},
			"entries: newest first, names sanitized (%s)" % [e])
	var again := BanList.new()
	again.load_from(BANS_HOST)
	_check(again.ids() == list.ids() and again.entries() == e, "saved and loaded back (%s)" % [again.entries()])
	_check(again.remove(BOB) and not again.remove(BOB), "remove, once")
	var third := BanList.new()
	third.load_from(BANS_HOST)
	_check(third.ids() == PackedInt64Array([CAT]), "the removal is saved (%s)" % [third.ids()])
	third.remove(CAT)
	_check(not FileAccess.file_exists(BANS_HOST), "an empty list leaves no file")
	var big := BanList.new()
	for i: int in BanList.MAX + 5:
		big.add(1000 + i, "p")
	_check(big.size() == BanList.MAX and not big.has(1000) and big.has(1000 + BanList.MAX + 4),
			"at most %d: the oldest drop off (%d)" % [BanList.MAX, big.size()])
	_check(BanList.clean_ids(PackedInt64Array([5, 0, -2, 5, 9])).keys() == [5, 9], "clean_ids keeps positive ids once")
	_check(BanList.clean_ids([5, 9]).is_empty() and BanList.clean_ids("x").is_empty(), "clean_ids takes a PackedInt64Array only")


# ---- A host that plays

func _run_host() -> void:
	var hb: Node = _branch("Host", BANS_HOST)
	var bb: Node = _branch("Bob", "")
	var cb: Node = _branch("Cat", "")
	var hs: Node = hb.get_node(^"Session")
	var bs: Node = bb.get_node(^"Session")
	var cs: Node = cb.get_node(^"Session")
	var h: Node = hb.get_node(^"Lobby")
	var b: Node = bb.get_node(^"Lobby")
	var c: Node = cb.get_node(^"Lobby")
	hs.set("trust_claimed_ids", true)  # ENet has no Steam ids: take the ones the joiners say
	bs.set("player_name", "Bob")
	bs.set("steam_self_id", BOB)
	cs.set("player_name", "Cat")
	cs.set("steam_self_id", CAT)
	var bob_left: Array[String] = []
	bs.connect("disconnected", func(r: String) -> void: bob_left.append(r))
	hs.host(PORT)
	h.host_init("Hosty")
	bs.join("127.0.0.1", PORT)
	cs.join("127.0.0.1", PORT)
	await _until(func() -> bool: return b.roster.size() == 3 and c.roster.size() == 3)
	_check(h.roster.size() == 3, "host: both joiners are in (%d)" % h.roster.size())
	var bid: int = b.multiplayer.get_unique_id()
	_check(int(h.roster.get(bid, {}).get("steam_id", 0)) == BOB, "host: knows Bob's Steam id")

	# Only the host bans
	c.ban(bid)
	c._req_owner.rpc_id(1, "set_bans", PackedInt64Array([BOB]))
	await _frames(20)
	_check(h.roster.size() == 3 and bob_left.is_empty(), "a joiner's ban (and a forged list) does nothing")
	h.ban(1)
	_check(h.roster.has(1) and h.bans.size() == 0, "the host can't ban itself")

	h.ban(bid)
	await _until(func() -> bool: return not bob_left.is_empty() and h.roster.size() == 2)
	_check(bob_left == [NetSession.BANNED], "ban: Bob is told '%s' (%s)" % [NetSession.BANNED, bob_left])
	_check(h.roster.size() == 2 and not h.roster.has(bid), "ban: Bob is out of the lobby")
	_check(h.bans.has(BOB) and h.bans.entries()[0] == {"id": BOB, "name": "Bob"}, "ban: on the host's list, by name (%s)" % [h.bans.entries()])
	var saved := BanList.new()
	saved.load_from(BANS_HOST)
	_check(saved.has(BOB), "ban: saved")

	# Coming back
	bob_left.clear()
	bs.join("127.0.0.1", PORT)
	await _until(func() -> bool: return not bob_left.is_empty())
	_check(bob_left == [NetSession.BANNED], "banned: turned away at the door (%s)" % [bob_left])
	await _frames(10)
	_check(h.roster.size() == 2 and c.roster.size() == 2, "banned: never back in the lobby")

	h.unban(BOB)
	_check(not h.bans.has(BOB) and not FileAccess.file_exists(BANS_HOST), "unban: off the list and the file")
	bob_left.clear()
	bs.join("127.0.0.1", PORT)
	await _until(func() -> bool: return h.roster.size() == 3 and b.roster.size() == 3)
	_check(h.roster.size() == 3 and bob_left.is_empty(), "unbanned: Bob joins again")
	await _close(["Host", "Bob", "Cat"])


# ---- A server with no player: its owner's game holds the list

func _run_server() -> void:
	var seeded := BanList.new()
	seeded.load_from(BANS_OWNER)
	seeded.add(CAT, "Cat")  # banned in an earlier session
	var sb: Node = _branch("Server", "")
	var ob: Node = _branch("Owner", BANS_OWNER)
	var bb: Node = _branch("Bob", "")
	var cb: Node = _branch("Cat", "")
	var ss: Node = sb.get_node(^"Session")
	var os: Node = ob.get_node(^"Session")
	var bs: Node = bb.get_node(^"Session")
	var cs: Node = cb.get_node(^"Session")
	var s: Node = sb.get_node(^"Lobby")
	var o: Node = ob.get_node(^"Lobby")
	var b: Node = bb.get_node(^"Lobby")
	ss.set("trust_claimed_ids", true)
	ss.set("owner_token", TOKEN)
	os.set("owner_token", TOKEN)
	os.set("steam_self_id", OWNER)
	bs.set("player_name", "Bob")
	bs.set("steam_self_id", BOB)
	cs.set("steam_self_id", CAT)
	var bob_left: Array[String] = []
	var cat_left: Array[String] = []
	bs.connect("disconnected", func(r: String) -> void: bob_left.append(r))
	cs.connect("disconnected", func(r: String) -> void: cat_left.append(r))
	ss.host(PORT_SERVER)
	s.host_init("Hosty", false)
	os.join("127.0.0.1", PORT_SERVER)
	await _until(func() -> bool: return o.has_controls() and ss.get("banned_ids").has(CAT))
	_check(o.has_controls(), "the owner's game has the host's controls")
	_check(ss.get("banned_ids").keys() == [CAT], "the server takes the owner's saved list (%s)" % [ss.get("banned_ids").keys()])
	_check(s.bans.size() == 0, "the server keeps no list of its own")
	cs.join("127.0.0.1", PORT_SERVER)
	await _until(func() -> bool: return not cat_left.is_empty())
	_check(cat_left == [NetSession.BANNED], "banned in an earlier session: turned away (%s)" % [cat_left])
	bs.join("127.0.0.1", PORT_SERVER)
	await _until(func() -> bool: return b.roster.size() == 2 and o.roster.size() == 2)
	_check(s.roster.size() == 2, "server: the owner and Bob (%d)" % s.roster.size())
	var bid: int = b.multiplayer.get_unique_id()

	# Not the owner: nothing
	b._req_owner.rpc_id(1, "set_bans", PackedInt64Array([OWNER]))
	await _frames(20)
	_check(ss.get("banned_ids").keys() == [CAT], "a friend's forged list is ignored")

	o.ban(bid)
	await _until(func() -> bool: return not bob_left.is_empty() and s.roster.size() == 1)
	_check(bob_left == [NetSession.BANNED], "the owner's ban: Bob is told (%s)" % [bob_left])
	_check(s.roster.size() == 1 and o.bans.has(BOB) and o.bans.has(CAT), "...is out, and on the owner's list")
	var saved := BanList.new()
	saved.load_from(BANS_OWNER)
	_check(saved.has(BOB) and saved.has(CAT), "...which is saved on the owner's PC")
	bob_left.clear()
	bs.join("127.0.0.1", PORT_SERVER)
	await _until(func() -> bool: return not bob_left.is_empty())
	_check(bob_left == [NetSession.BANNED], "...and turned away when coming back (%s)" % [bob_left])

	# The owner can't be banned, whatever list arrives
	o._req_owner.rpc_id(1, "set_bans", PackedInt64Array([OWNER]))
	await _frames(20)
	_check(s.roster.has(o.multiplayer.get_unique_id()), "the owner stays, even on its own list")

	o.unban(BOB)
	bob_left.clear()
	bs.join("127.0.0.1", PORT_SERVER)
	await _until(func() -> bool: return s.roster.size() == 2 and b.roster.size() == 2)
	_check(s.roster.size() == 2 and bob_left.is_empty(), "unbanned by the owner: Bob joins again")
	await _close(["Server", "Owner", "Bob", "Cat"])


# ---- The browser

func _run_browser() -> void:
	var raw: Array[Dictionary] = [
		{"id": 11, "game": "creation", "name": "A", "host": str(BOB), "players": 2, "max": 10},
		{"id": 12, "game": "creation", "name": "B", "host": str(CAT), "players": 2, "max": 10},
		{"id": 13, "game": "creation", "name": "C", "host": "junk", "players": 2, "max": 10},
		{"id": 14, "game": "creation", "name": "D", "players": 2, "max": 10},
	]
	var parsed: Array[Dictionary] = SteamLobbies.parse_lobbies(raw)
	_check(parsed.size() == 4 and parsed[0]["host"] == BOB and parsed[2]["host"] == 0 and parsed[3]["host"] == 0,
			"parse_lobbies: the host's Steam id, 0 when missing or junk")
	var list := BanList.new()
	list.add(BOB, "Bob")
	var shown: Array[Dictionary] = SteamLobbies.without_hosts(parsed, list.ids())
	var ids: Array = shown.map(func(l: Dictionary) -> int: return l["id"])
	_check(ids == [12, 13, 14], "the browser hides a banned host's lobby (%s)" % [ids])
	_check(SteamLobbies.without_hosts(parsed, PackedInt64Array()).size() == 4, "no bans: every lobby shows")


## A name is green once its player is ready, and an open Kick / Ban menu outlives the list's updates.
func _player_rows(room: LobbyRoom, menu: MenuButton) -> void:
	_check(not _name_is_green(room, "Bob"), "lobby room: a name isn't green before its player is ready")
	menu.show_popup()
	await _frames(1)
	Lobby.roster[5]["lobby_ready"] = true
	Lobby.changed.emit()
	await _frames(2)
	_check(is_instance_valid(menu) and menu.is_inside_tree() and menu.get_popup().visible, "lobby room: an update leaves an open menu open")
	menu.get_popup().hide()
	await _frames(2)
	_check(_name_is_green(room, "Bob") and not _name_is_green(room, "Local"), "lobby room: once it closes, the ready player's name is green")


func _name_is_green(room: LobbyRoom, who: String) -> bool:
	for l: Node in room.get_node(^"%Players").find_children("*", "Label", true, false):
		if (l as Label).text == who:
			return (l as Label).get_theme_color(&"font_color") == LobbyRoom.READY_COLOR
	return false


# ---- Screens (the Lobby autoload: offline it is its own host)

func _run_screens() -> void:
	var entry: Dictionary = {"weapon": "ar", "active": "", "passive": "", "in_match": false, "ready": false}
	Lobby._apply_snapshot({"phase": 0, "settings": Lobby.settings.duplicate(), "owner": 1, "roster": {
		1: entry.merged({"name": "Hosty", "steam_id": OWNER}),
		5: entry.merged({"name": "Bob", "steam_id": BOB}),
		6: entry.merged({"name": "Local", "steam_id": 0}),
	}})
	var room := (load("res://ui/main/lobby_room.tscn") as PackedScene).instantiate() as LobbyRoom
	add_child(room)
	await _frames(2)
	var texts: Array[String] = []
	var menus: Array[MenuButton] = []
	menus.assign(room.get_node(^"%Players").find_children("*", "MenuButton", true, false))
	for m: MenuButton in menus:
		for i: int in m.get_popup().item_count:
			texts.append(m.get_popup().get_item_text(i))
	_check(texts.count("Kick") == 2 and texts.count("Ban") == 1,
			"lobby room: Kick for both joiners, Ban for the one with a Steam id (%s)" % [texts])
	await _player_rows(room, menus[0])
	room.queue_free()
	Lobby.reset()

	var menu := (load("res://ui/main/main_menu.tscn") as PackedScene).instantiate() as MainMenu
	add_child(menu)
	await _frames(2)
	var open := (menu.get_node(^"%PartyStrip") as PartyStrip).bans_button()
	_check(open != null and open.text == "Banned players", "main menu: Banned players, with the party's buttons")
	_check(Lobby.bans.path == "" and Lobby.bans.size() == 0, "headless: the player's own list is empty and unsaved")
	Lobby.bans.add(BOB, "Bob")
	Lobby.bans.add(CAT, "")
	if open != null:
		open.pressed.emit()
	var ui := menu.get_node_or_null(^"BannedPlayers") as BannedPlayers
	_check(ui != null and ui.visible and ui.row_count() == 2, "Banned players lists both (%s)" % [ui.row_count() if ui != null else -1])
	if ui != null:
		_check(ui.note().begins_with("2 banned"), "...and says how many (%s)" % ui.note())
		ui.unban_button(BOB).pressed.emit()
		_check(not Lobby.bans.has(BOB) and ui.row_count() == 1 and ui.unban_button(BOB) == null, "Unban takes Bob off the list and the screen")
		ui.unban_button(CAT).pressed.emit()
		_check(ui.row_count() == 0 and ui.note() == BannedPlayers.NOBODY, "an empty list says so (%s)" % ui.note())
	menu.queue_free()
	await _frames(2)


# ---- Helpers

## A child with its own SceneMultiplayer, a NetSession and a Lobby using it, its ban list at
## `bans_path`.
func _branch(branch_name: String, bans_path: String) -> Node:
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
	l.set("bans_path", bans_path)
	b.add_child(l)
	return b


func _close(names: Array[String]) -> void:
	for n: String in names:
		var b: Node = get_node(NodePath(n))
		var mp := b.multiplayer as SceneMultiplayer
		if mp.multiplayer_peer != null:
			mp.multiplayer_peer.close()
		b.name = n + "Closed"
		b.queue_free()
	await _frames(2)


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
