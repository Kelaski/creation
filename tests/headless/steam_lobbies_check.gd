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
		_check((b["name"] as String).length() == 24 and (b["version"] as String).length() <= 16 and (b["mode"] as String).length() <= 16 and (b["status"] as String).length() <= 24, "parse_lobbies caps every text field (%s)" % [b])
		_check(not a.has("game"), "parse_lobbies leaves the game tag out")

	# Privacy (Lobby: 0 invite only, 1 friends only, 2 public)
	_check(SteamLobbies.lobby_type(0) == Steam.LOBBY_TYPE_PRIVATE, "privacy 0 (invite only) is LOBBY_TYPE_PRIVATE")
	_check(SteamLobbies.lobby_type(1) == Steam.LOBBY_TYPE_FRIENDS_ONLY, "privacy 1 (friends only) is LOBBY_TYPE_FRIENDS_ONLY")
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
	_check(s.invite_overlay() == false, "invite_overlay() is false without Steam")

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
		{"id": 1, "name": "Open", "version": GameVersion.CURRENT, "mode": "ffa", "status": "In lobby", "players": 3, "max": 10},
		{"id": 2, "name": "Full", "version": GameVersion.CURRENT, "mode": "tag", "status": "In lobby", "players": 10, "max": 10},
	]
	browser.show_lobbies(found)
	var joins: Array[Button] = []
	for row: Node in browser.get_node(^"%Lobbies").get_children():
		if row.is_queued_for_deletion():
			continue
		joins.append(row.find_children("*", "Button", true, false)[0] as Button)
	_check(joins.size() == 2 and not joins[0].disabled and joins[1].disabled and joins[1].tooltip_text != "", "browser: Join is disabled (with a tooltip) for a full lobby")
	browser.queue_free()
