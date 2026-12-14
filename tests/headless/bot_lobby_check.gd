extends Node
## Bots fill the lobby (docs/decisions/2026-12-10-lobby-bots.md): the host sets "fill with bots up
## to N players" and a difficulty; bots take the empty slots, are marked as bots with a loadout of
## their own, count as ready, leave one by one as people join and come back when people leave, and
## the joiner's game sees the same roster. Scrapyard gets none.
##   tests/tools/run_headless.sh bot_lobby_check
## Host and joiner each get a branch with their own SceneMultiplayer, NetSession and Lobby.

const PORT: int = 27463
const CFG: String = "user://bot_lobby_check.cfg"
const TIMEOUT_MS: int = 5000

var _failed: int = 0


func _ready() -> void:
	DirAccess.remove_absolute(CFG)
	await _run()
	DirAccess.remove_absolute(CFG)
	print("TEST PASS" if _failed == 0 else "TEST FAIL")
	get_tree().quit(0 if _failed == 0 else 1)


func _bots(l: Node) -> Array[int]:
	var out: Array[int] = []
	for id: int in l.roster:
		if l.roster[id].get("bot", false) == true:
			out.append(id)
	return out


func _run() -> void:
	var hb: Node = _branch("Host")
	var jb: Node = _branch("Client")
	var h: Node = hb.get_node(^"Lobby")
	var j: Node = jb.get_node(^"Lobby")
	h.set("auto_start_seconds", 25.0)
	h.set("start_timeout", 0.3)
	hb.get_node(^"Session").host(PORT)
	h.host_init("Hosty")
	_check(h.settings.get("bot_fill") == 0 and h.settings.get("bot_level") == "medium", "defaults: no bots, medium")
	_check(_bots(h).is_empty(), "no bots until the host asks for them")

	h.set_bot_fill(4)
	_check(h.roster.size() == 4 and _bots(h).size() == 3, "fill to 4: the host and 3 bots (%d, %d)" % [h.roster.size(), _bots(h).size()])
	var all_marked: bool = true
	var names: Dictionary[String, bool] = {}
	var colors: Dictionary[int, bool] = {}
	for id: int in _bots(h):
		var e: Dictionary = h.roster[id]
		all_marked = all_marked and Bots.is_bot(id) and e["bot_level"] == "medium" and e["lobby_ready"] == true \
				and e["steam_id"] == 0 and Loadout.is_valid(e["weapon"], e["active"], e["passive"])
		names[e["name"]] = true
		colors[e["color"]] = true
	_check(all_marked, "bots: bot ids, the lobby's level, ready, a valid loadout")
	_check(names.size() == 3 and colors.size() == 3 and not colors.has(h.roster[1]["color"]), "bots have names and colors of their own")

	h.set_bot_level("hard")
	var hard: bool = h.settings["bot_level"] == "hard"
	for id: int in _bots(h):
		hard = hard and h.roster[id]["bot_level"] == "hard"
	_check(hard, "the difficulty applies to every bot")
	h.set_bot_level("godlike")
	_check(h.settings["bot_level"] == "hard", "an unknown difficulty is ignored")

	# A person joins: one bot leaves; the joiner sees the bots.
	jb.get_node(^"Session").join("127.0.0.1", PORT)
	await _until(func() -> bool: return j.roster.size() == 4)
	var jid: int = j.multiplayer.get_unique_id()
	_check(h.roster.size() == 4 and _bots(h).size() == 2 and h.roster.has(jid), "a joiner takes a bot's slot (2 bots left)")
	_check(_bots(j).size() == 2 and j.settings.get("bot_fill") == 4, "the joiner's game sees the bots and the setting")
	var jbot: int = _bots(j)[0]
	_check(j.roster[jbot]["bot_level"] == "hard" and str(j.roster[jbot]["name"]) != "", "...with their level and names")

	# Ready-up: bots never hold the countdown back.
	h.req_lobby_ready(true)
	j.req_lobby_ready.rpc_id(1, true)
	await _until(func() -> bool: return h.get("countdown") > 0.0)
	_check(h.get("countdown") > 0.0, "both people ready: the countdown runs (bots count as ready)")
	h.req_lobby_ready(false)
	await _frames(3)

	# Tag: bots keep the teams even.
	h.set_mode("tag")
	h.set_bot_fill(6)
	var sizes: Array[int] = h.team_sizes()
	_check(h.roster.size() == 6 and absi(sizes[0] - sizes[1]) <= 1, "tag: 6 players in even teams (%s)" % [sizes])
	var team_only: bool = false
	h.set_mode("ffa")
	h.start_match()
	for id: int in _bots(h):
		team_only = team_only or h.roster[id]["active"] in ["magnet", "interlink"]
	_check(not team_only, "free-for-all: no bot brings a teammates-only ability")
	var in_match: bool = true
	for id: int in _bots(h):
		in_match = in_match and h.roster[id]["in_match"] == true and h.roster[id]["ready"] == true
	_check(in_match, "starting: bots are in the match and need no map-ready")
	j.req_map_ready.rpc_id(1)
	await _until(func() -> bool: return h.get("phase") == 2)
	_check(h.get("phase") == 2, "the match starts once the people are ready")

	# Mid-match: the joiner leaves, a bot comes back, already in the match.
	jb.get_node(^"Session").leave()
	await _until(func() -> bool: return not h.roster.has(jid))
	await _frames(3)
	_check(h.roster.size() == 6 and _bots(h).size() == 5, "a leaver's slot goes back to a bot (%d players, %d bots)" % [h.roster.size(), _bots(h).size()])
	var back_in: bool = true
	for id: int in _bots(h):
		back_in = back_in and h.roster[id]["in_match"] == true
	_check(back_in, "...which joins the running match")

	h.end_match("done")
	h.call("_on_end_timeout", h.get("_timer_gen"))
	var ready_again: bool = true
	for id: int in _bots(h):
		ready_again = ready_again and h.roster[id]["lobby_ready"] == true and h.roster[id]["in_match"] == false
	_check(ready_again, "back in the lobby: bots are ready for the next match")

	h.set_bot_fill(0)
	_check(_bots(h).is_empty() and h.roster.size() == 1, "fill 0: the bots leave")
	h.set_bot_fill(99)
	_check(h.roster.size() == 10, "the fill never goes past a full lobby (%d)" % h.roster.size())
	h.set_mode("scrapyard")
	_check(_bots(h).is_empty(), "Scrapyard has no bots")
	h.set_mode("ffa")
	_check(_bots(h).size() == 9, "...and they return with a mode that has them")
	_check("training" in h.NO_BOT_MODES, "Training has no bots (its targets are dummies)")
	await _run_room()


## The host's Change panel has the bots' settings, and the lobby's one-line summary shows them.
func _run_room() -> void:
	var entry: Dictionary = {"weapon": "ar", "active": "", "passive": "", "in_match": false, "ready": false, "steam_id": 0}
	var bot: Dictionary = entry.merged({"name": "Rusty", "bot": true, "bot_level": "hard", "lobby_ready": true})
	Lobby._apply_snapshot({"phase": 0, "settings": Lobby.settings.merged({"mode": "ffa", "time_of_day": "random", "tod_cycle": true, "bot_fill": 2, "bot_level": "hard"}, true),
		"owner": 1, "roster": {1: entry.merged({"name": "Hosty"}), Bots.FIRST_ID: bot}})
	var room := (load("res://ui/main/lobby_room.tscn") as PackedScene).instantiate() as LobbyRoom
	add_child(room)
	await _frames(2)
	var panel: Control = room.get_node(^"%MatchPanel")
	var fill := panel.find_child("BotFill", true, false) as SpinBox
	var level := panel.find_child("BotLevel", true, false) as OptionButton
	_check(fill != null and fill.value == 2.0 and level != null and level.text == "Hard", "the Change panel has the bots' number and level")
	_check(room.match_summary().ends_with("Random start time · Day/night cycle · Bots fill to 2 (Hard)"), "the summary has the bots and the start time (%s)" % room.match_summary())
	_check(room.get_node(^"%Players").find_children("*", "MenuButton", true, false).is_empty(), "a bot has no Kick menu")
	Lobby.settings["tod_cycle"] = false
	Lobby.settings["bot_fill"] = 0
	_check(room.match_summary().ends_with("Random time"), "no cycle and no bots: neither is in the summary (%s)" % room.match_summary())
	Lobby.settings["mode"] = "scrapyard"
	Lobby.settings["bot_fill"] = 2
	room.refresh()
	_check(not fill.is_visible_in_tree() and not (fill.get_parent() as Control).visible and not "Bots" in room.match_summary(), "Scrapyard shows no bot settings")
	room.queue_free()
	Lobby.reset()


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
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print(("PASS " if ok else "FAIL ") + what)
	_failed += 0 if ok else 1
