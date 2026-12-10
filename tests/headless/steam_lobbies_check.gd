extends Node
## SteamLobbies' pure helpers (Steam can't run headless): sanitizing, lobby-list parsing, the
## privacy mapping, `+connect_lobby` parsing, and init() refusing to touch Steam here.
##   godot --headless --path . res://tests/headless/steam_lobbies_check.tscn

const NOT_RUNNING: String = "Couldn't connect to Steam. Start Steam and sign in, then restart to play online."

var _failed: int = 0


func _ready() -> void:
	_run()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(0 if _failed == 0 else 1)


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):  # PASS lines only on request: printing is slow
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _run() -> void:
	# Sanitize
	_check(SteamLobbies.sanitize("  Bob  ") == "Bob", "sanitize trims")
	_check(SteamLobbies.sanitize("B\u0002o\u0007b\u200B\u202E") == "Bob", "sanitize strips control, zero-width and bidi characters")
	_check(SteamLobbies.sanitize("a\tb\nc") == "a b c", "sanitize turns tabs and newlines into spaces")
	var long_name: String = "x".repeat(40)
	_check(SteamLobbies.sanitize(long_name).length() == 24, "sanitize caps at 24 characters")
	_check(SteamLobbies.sanitize("abcdefghij", 4) == "abcd", "sanitize takes a cap")

	# Lobby-list parsing
	var raw: Array[Dictionary] = [
		{"id": 11, "game": "creation", "name": " Host\u0001y ", "version": "0.1", "mode": "tag", "status": "In lobby", "players": 3, "max": 10},
		{"id": 12, "game": "spacewar", "name": "Other", "version": "1", "mode": "ffa", "status": "", "players": 1, "max": 4},
		{"id": 13, "game": "creation", "name": "y".repeat(50), "version": "v".repeat(40), "mode": "m".repeat(40), "status": "s".repeat(40), "players": 10, "max": 10},
	]
	var parsed: Array[Dictionary] = SteamLobbies.parse_lobbies(raw)
	_check(parsed.size() == 2, "parse_lobbies drops lobbies of another game (%d)" % parsed.size())
	if parsed.size() == 2:
		var a: Dictionary = parsed[0]
		_check(a["id"] == 11 and a["name"] == "Hosty" and a["version"] == "0.1" and a["mode"] == "tag" and a["status"] == "In lobby" and a["players"] == 3 and a["max"] == 10, "parse_lobbies keeps and sanitizes the fields (%s)" % [a])
		var b: Dictionary = parsed[1]
		_check((b["name"] as String).length() == 24 and (b["version"] as String).length() <= SteamLobbies.MAX_VERSION and (b["mode"] as String).length() <= 16 and (b["status"] as String).length() <= 24, "parse_lobbies caps every text field (%s)" % [b])
		_check(not a.has("game"), "parse_lobbies leaves the game tag out")

	# Release tags reach the browser whole, so a lobby on our version reads as ours: dev builds'
	# tags (dev-v2026.12.09.2) are longer than live ones, and a cut one never matched.
	for tag: String in ["v2026.12.09.2", "dev-v2026.12.09.2", "dev-v2026.12.31.99"]:
		var lob: Array[Dictionary] = SteamLobbies.parse_lobbies([{"id": 5, "game": "creation", "name": "H", "version": tag, "mode": "ffa", "status": "", "players": 1, "max": 10}] as Array[Dictionary])
		var got: String = str(lob[0]["version"]) if lob.size() == 1 else ""
		_check(got == tag, "parse_lobbies keeps the whole release tag %s (got %s)" % [tag, got])
		_check(SteamLobbies.pick_quick(lob, tag, "", 1, PackedInt64Array(), PackedInt64Array()) == 5, "quick play finds a lobby on %s" % tag)

	# Friends' lobbies: Steam's lobby list never holds friends-only lobbies, so the browser also
	# asks which lobbies our friends are in.
	var playing: Array[Dictionary] = [
		{"id": 480, "lobby": 21},
		{"id": 480, "lobby": 0},  # in the game, no lobby
		{"id": 730, "lobby": 22},  # another game
		{"id": 480, "lobby": 21},  # two friends in one lobby
		{},  # not playing
		{"id": 480, "lobby": 23},
	]
	var ids: PackedInt64Array = SteamLobbies.friend_lobby_ids(playing)
	_check(ids == PackedInt64Array([21, 23]), "friend_lobby_ids: this app's lobbies, once each (%s)" % [ids])
	var from_list: Array[Dictionary] = [
		{"id": 11, "name": "Public", "version": "0.1", "mode": "ffa", "status": "", "players": 1, "max": 10},
		{"id": 21, "name": "Both", "version": "0.1", "mode": "ffa", "status": "", "players": 1, "max": 10},
	]
	var from_friends: Array[Dictionary] = [
		{"id": 21, "name": "Both", "version": "0.1", "mode": "ffa", "status": "", "players": 2, "max": 10},
		{"id": 23, "name": "FriendsOnly", "version": "0.1", "mode": "tag", "status": "", "players": 1, "max": 10},
	]
	var merged: Array[Dictionary] = SteamLobbies.merge_lobbies(from_list, from_friends)
	_check(merged.size() == 3, "merge_lobbies: a lobby in both lists shows once (%d)" % merged.size())
	if merged.size() == 3:
		_check(merged[0]["id"] == 21 and merged[1]["id"] == 23 and merged[2]["id"] == 11, "merge_lobbies: friends' lobbies first")
		_check(merged[0]["friend"] == true and merged[1]["friend"] == true and merged[2]["friend"] == false, "merge_lobbies marks friends' lobbies")

	# Privacy (Lobby: 0 invite only, 1 friends only, 2 public)
	_check(SteamLobbies.lobby_type(0) == Steam.LOBBY_TYPE_PRIVATE, "privacy 0 (invite only) is LOBBY_TYPE_PRIVATE")
	_check(SteamLobbies.lobby_type(1) == Steam.LOBBY_TYPE_PUBLIC, "privacy 1 (friends only) is a listed lobby too: the game hides it from non-friends")
	_check(SteamLobbies.privacy_tag(1) == "friends" and SteamLobbies.privacy_tag(2) == "" and SteamLobbies.privacy_tag(0) == "", "only friends-only lobbies carry the friends tag")

	# Friends-only lobbies come through Steam's lobby list, whatever the host's Steam privacy:
	# the browser shows one only to the host's Steam friends (2026-12-10-friends-lobbies.md).
	var raw_f: Array[Dictionary] = [
		{"id": 31, "game": "creation", "name": "Pub", "version": "1", "mode": "ffa", "status": "", "players": 1, "max": 10, "host": "500", "privacy": ""},
		{"id": 32, "game": "creation", "name": "MyFriend", "version": "1", "mode": "ffa", "status": "", "players": 1, "max": 10, "host": "600", "privacy": "friends"},
		{"id": 33, "game": "creation", "name": "Stranger", "version": "1", "mode": "ffa", "status": "", "players": 1, "max": 10, "host": "700", "privacy": "friends"},
		{"id": 34, "game": "creation", "name": "NoHost", "version": "1", "mode": "ffa", "status": "", "players": 1, "max": 10, "host": "", "privacy": "friends"},
		{"id": 35, "game": "creation", "name": "PubFriend", "version": "1", "mode": "ffa", "status": "", "players": 1, "max": 10, "host": "601", "privacy": "junk"},
	]
	var parsed_f: Array[Dictionary] = SteamLobbies.parse_lobbies(raw_f)
	_check(parsed_f.size() == 5 and parsed_f[0]["friends_only"] == false and parsed_f[1]["friends_only"] == true and parsed_f[4]["friends_only"] == false, "parse_lobbies reads the friends-only tag")
	var mine: PackedInt64Array = PackedInt64Array([600, 601])
	var seen: Array[Dictionary] = SteamLobbies.for_viewer(SteamLobbies.merge_lobbies(parsed_f, []), mine)
	var seen_ids: PackedInt64Array = []
	for e: Dictionary in seen:
		seen_ids.append(int(e["id"]))
	_check(seen_ids == PackedInt64Array([32, 35, 31]), "for_viewer: a friends-only lobby shows only to the host's friends; friends' hosts first (%s)" % [seen_ids])
	if seen.size() == 3:
		_check(seen[0]["friend"] == true and seen[1]["friend"] == true and seen[2]["friend"] == false, "for_viewer marks lobbies hosted by a friend")
	var with_member: Array[Dictionary] = SteamLobbies.for_viewer(SteamLobbies.merge_lobbies([], [parsed_f[2], parsed_f[0]]), mine)
	_check(with_member.size() == 1 and with_member[0]["id"] == 31 and with_member[0]["friend"] == true, "for_viewer: a stranger's friends-only lobby stays hidden even with a friend of ours in it")
	_check(SteamLobbies.pick_quick(SteamLobbies.for_viewer(SteamLobbies.merge_lobbies(parsed_f.slice(1, 2), []), mine), "1", "", 1, PackedInt64Array(), PackedInt64Array()) == 0, "quick play never picks a friends-only lobby")

	# Host: who of the Steam lobby's members may play in a friends-only lobby: the host's friends,
	# and anyone invited by someone who may play (each member lists who they invited).
	var none: Dictionary[int, PackedInt64Array] = {}
	var members: PackedInt64Array = PackedInt64Array([1, 600, 700, 800, 900])
	_check(SteamLobbies.allowed_members(members, 1, mine, none, false) == members, "allowed_members: a public lobby lets every member play")
	_check(SteamLobbies.allowed_members(members, 1, mine, none, true) == PackedInt64Array([1, 600]), "allowed_members: friends only: the host and the host's friends")
	var vouch: Dictionary[int, PackedInt64Array] = {600: PackedInt64Array([700]), 700: PackedInt64Array([800]), 900: PackedInt64Array([900])}
	_check(SteamLobbies.allowed_members(members, 1, mine, vouch, true) == PackedInt64Array([1, 600, 700, 800]), "allowed_members: invited by someone who may play, in a chain; inviting yourself doesn't count (%s)" % [SteamLobbies.allowed_members(members, 1, mine, vouch, true)])
	_check(SteamLobbies.parse_vouches("700,abc,,800, 12") == PackedInt64Array([700, 800, 12]) and SteamLobbies.parse_vouches("").is_empty(), "parse_vouches reads the invited ids, junk dropped")
	var many: PackedStringArray = []
	for i: int in 80:
		many.append(str(1000 + i))
	_check(SteamLobbies.parse_vouches(",".join(many)).size() == SteamLobbies.MAX_VOUCHES, "parse_vouches caps the list")
	_check(SteamLobbies.lobby_type(2) == Steam.LOBBY_TYPE_PUBLIC, "privacy 2 (public) is LOBBY_TYPE_PUBLIC")

	# +connect_lobby
	_check(SteamLobbies.launch_lobby(PackedStringArray(["+connect_lobby", "123"])) == 123, "launch_lobby reads +connect_lobby 123")
	_check(SteamLobbies.launch_lobby(PackedStringArray(["--path", ".", "+connect_lobby", "109775241"])) == 109775241, "launch_lobby finds it among other arguments")
	_check(SteamLobbies.launch_lobby(PackedStringArray(["--path", "."])) == 0, "launch_lobby: no such argument is 0")
	_check(SteamLobbies.launch_lobby(PackedStringArray(["+connect_lobby"])) == 0, "launch_lobby: a missing id is 0")
	_check(SteamLobbies.launch_lobby(PackedStringArray(["+connect_lobby", "abc"])) == 0, "launch_lobby: a non-number is 0")

	# Headless: Steam is never touched
	var s := SteamLobbies.new()
	_check(not s.init(), "init() is false headless")
	_check(not s.available(), "available() is false headless")
	_check(s.error() == NOT_RUNNING, "error() is the not-running message (%s)" % s.error())
	_check(s.persona_name() == "" and s.name_of(76561197960287930) == "", "names are empty without Steam")
	_check(NetSession.steam != null and not NetSession.steam.available() and not NetSession.is_steam(), "NetSession's SteamLobbies is unavailable headless")
	_check(not s.is_member(76561197960287930), "is_member is false without Steam")
	_check(not s.in_lobby(), "in_lobby() is false without Steam")
	_check(s.friends().is_empty(), "friends() is empty without Steam")
	_check(not s.invite(76561197960287930), "invite() is false without Steam")

	# The invite list: online friends only, those already in the game first, then by name
	var raw_friends: Array[Dictionary] = [
		{"id": 1, "name": "zed", "state": 1, "app": 0},
		{"id": 2, "name": "Offline", "state": 0, "app": 0},
		{"id": 3, "name": "Bea", "state": 3, "app": 0},
		{"id": 4, "name": "Moe\u0001", "state": 1, "app": 480},
		{"id": 5, "name": "Other game", "state": 1, "app": 730},
		{"id": 6, "name": "", "state": 1, "app": 0},  # Steam doesn't know the name yet
	]
	var inv: Array[Dictionary] = SteamLobbies.invite_list(raw_friends)
	var order: PackedInt64Array = []
	for f: Dictionary in inv:
		order.append(f["id"] as int)
	_check(order == PackedInt64Array([4, 3, 5, 1]), "invite_list: online only, in this game first, then by name (%s)" % [order])
	if inv.size() == 4:
		_check(inv[0]["name"] == "Moe" and inv[0]["in_game"] == true and inv[1]["in_game"] == false and inv[2]["in_game"] == false, "invite_list sanitizes names and marks who is in this game")

	# The invite screen: one row per friend; Invite asks once and then reads Invited
	var panel := InviteFriends.new()
	add_child(panel)
	var asked: Array[int] = []
	panel.invite_pressed.connect(func(id: int) -> void: asked.append(id))
	panel.show_friends(inv)
	_check(panel.row_count() == 4, "invite screen: one row per friend (%d)" % panel.row_count())
	var first: Button = panel.invite_button(4)
	_check(first != null and first.text == "Invite" and not first.disabled, "invite screen: each friend has an Invite button")
	if first != null:
		first.pressed.emit()
		_check(asked.size() == 1 and asked[0] == 4 and first.disabled and first.text == "Invited", "invite screen: Invite asks for that friend and then reads Invited (%s)" % [asked])
		panel.show_friends(inv)
		_check(panel.invite_button(4).disabled, "invite screen: a refresh keeps Invited")
		_check(is_equal_approx(InviteFriends.COOLDOWN_S, InviteNotice.SHOW_S) and InviteNotice.SHOW_S == 15.0, "invite card and re-invite cooldown are both 15 s")
		_check(first.text == "Invited", "invite screen: reads plain Invited, no countdown (%s)" % first.text)
		panel.advance(10.0)
		_check(panel.invite_button(4).disabled and panel.invite_button(4).text == "Invited", "invite screen: 10 s later still locked (%s)" % panel.invite_button(4).text)
		_check(not panel.invite_button(3).disabled, "invite screen: other friends can be invited meanwhile")
		panel.advance(5.0)
		_check(not panel.invite_button(4).disabled and panel.invite_button(4).text == "Invite", "invite screen: after 15 s the friend can be invited again (%s)" % panel.invite_button(4).text)
		panel.invite_button(4).pressed.emit()
		_check(asked.size() == 2 and panel.invite_button(4).disabled, "invite screen: a second invite goes out after the cooldown (%s)" % [asked])
		panel.advance(15.0)
	# Friend avatars: the colored letter until Steam's picture arrives, then the picture
	var asked_av: Array[int] = []
	panel.avatars = Avatars.new(func(sid: int) -> void: asked_av.append(sid))
	panel.show_friends(inv)
	var pic: TextureRect = panel.picture_of(4)
	_check(asked_av.size() == 4 and asked_av.has(4), "invite screen: asks Steam for every friend's avatar (%s)" % [asked_av])
	_check(pic != null and not pic.visible and panel.letter_of(4) == "M", "invite screen: a colored letter until it arrives (%s)" % panel.letter_of(4))
	var px := PackedByteArray()
	px.resize(2 * 2 * 4)
	px.fill(200)
	panel.avatars.on_avatar_loaded(4, 2, px)
	pic = panel.picture_of(4)
	_check(pic != null and pic.visible and pic.texture != null, "invite screen: then the friend's Steam avatar")
	panel.show_friends(inv)
	_check(panel.picture_of(4).visible and asked_av.size() == 4, "invite screen: a refresh keeps it without asking again")
	var no_friends: Array[Dictionary] = []
	panel.show_friends(no_friends)
	_check(panel.row_count() == 0 and panel.note() != "", "invite screen: says so when no friends are online (%s)" % panel.note())
	panel.queue_free()

	# The invite notice: who invited us, Join or Dismiss, gone after 15 s
	var notice := InviteNotice.new()
	add_child(notice)
	var accepted: Array[int] = []
	notice.accepted.connect(func(id: int) -> void: accepted.append(id))
	_check(not notice.showing(), "invite notice: hidden until an invite arrives")
	notice.show_invite(77, "Bea")
	_check(notice.showing() and notice.text().contains("Bea"), "invite notice: names who invited us (%s)" % notice.text())
	notice.advance(14.0)
	_check(notice.showing(), "invite notice: still up after 14 s")
	notice.advance(2.0)
	_check(not notice.showing(), "invite notice: gone after 15 s")
	notice.show_invite(77, "Bea")
	notice.dismiss()
	_check(not notice.showing() and accepted.is_empty(), "invite notice: Dismiss hides it and joins nothing")
	notice.show_invite(78, "")
	_check(notice.text().contains("A friend"), "invite notice: an unknown name reads A friend (%s)" % notice.text())
	notice.accept()
	_check(accepted.size() == 1 and accepted[0] == 78 and not notice.showing(), "invite notice: Join accepts that lobby and hides (%s)" % [accepted])
	notice.queue_free()

	# Steam's answer for a name it doesn't know yet
	_check(SteamLobbies.known_name("Bob", 42) == "Bob", "known_name keeps a real name")
	_check(SteamLobbies.known_name("1234", 42) == "1234", "known_name keeps a numeric persona")
	_check(SteamLobbies.known_name("42", 42) == "", "known_name: the id itself is unknown")
	_check(SteamLobbies.known_name("[unknown]", 42) == "" and SteamLobbies.known_name("", 42) == "", "known_name: [unknown] and empty are unknown")
	_check(SteamLobbies.known_name(" B\u0001ob ", 42) == "Bob", "known_name sanitizes")

	# Lobby enter errors by GodotSteam's names
	_check(SteamLobbies._enter_error(Steam.CHAT_ROOM_ENTER_RESPONSE_FULL) == "The lobby is full.", "enter error FULL")
	_check(SteamLobbies._enter_error(Steam.CHAT_ROOM_ENTER_RESPONSE_DOESNT_EXIST) == "That lobby doesn't exist any more.", "enter error DOESNT_EXIST")
	_check(SteamLobbies._enter_error(Steam.CHAT_ROOM_ENTER_RESPONSE_NOT_ALLOWED).begins_with("You're not allowed"), "enter error NOT_ALLOWED")
	_check(SteamLobbies._enter_error(Steam.CHAT_ROOM_ENTER_RESPONSE_BANNED) == "You're banned from that lobby.", "enter error BANNED")

	# The browser: a full lobby can't be joined
	var browser := (load("res://ui/main/browser.tscn") as PackedScene).instantiate() as BrowserScreen
	add_child(browser)
	var found: Array[Dictionary] = [
		{"id": 1, "name": "Open", "version": GameVersion.current(), "mode": "ffa", "status": "In lobby", "players": 3, "max": 10},
		{"id": 2, "name": "Full", "version": GameVersion.current(), "mode": "tag", "status": "In lobby", "players": 10, "max": 10},
	]
	browser.show_lobbies(found)
	var joins: Array[Button] = []
	for row: Node in browser.get_node(^"%Lobbies").get_children():
		if row.is_queued_for_deletion():
			continue
		joins.append(row.find_children("*", "Button", true, false)[0] as Button)
	_check(joins.size() == 2 and not joins[0].disabled and joins[1].disabled and joins[1].tooltip_text != "", "browser: Join is disabled (with a tooltip) for a full lobby")
	var with_friend: Array[Dictionary] = [
		{"id": 3, "name": "Pal", "version": GameVersion.current(), "mode": "ffa", "status": "In lobby", "players": 1, "max": 10, "friend": true},
		{"id": 1, "name": "Open", "version": GameVersion.current(), "mode": "ffa", "status": "In lobby", "players": 3, "max": 10, "friend": false},
	]
	browser.show_lobbies(with_friend)
	var tags: PackedStringArray = []
	for row: Node in browser.get_node(^"%Lobbies").get_children():
		if row.is_queued_for_deletion():
			continue
		var tag: Node = row.find_child("FriendTag", true, false)
		tags.append((tag as Label).text if tag != null else "")
	_check(tags == PackedStringArray(["FRIEND", ""]), "browser: a friend's lobby is marked (%s)" % [tags])
	browser.queue_free()
