extends Node
## Lobby: roster, loadouts, settings, and the start / ready / end / back-to-lobby flow.
##   godot --headless --path . res://tests/headless/lobby_check.tscn
## Host and joiner each get a branch with their own SceneMultiplayer, NetSession and Lobby (not the
## autoloads); the Lobbys get their branch's session injected. Exits 0 on a pass.

const PORT: int = 27331
const CFG: String = "user://lobby_check.cfg"
const TIMEOUT_MS: int = 5000
const STEAM_BASE: int = 76561190000000000

var _failed: int = 0


func _ready() -> void:
	DirAccess.remove_absolute(CFG)
	await _run()
	DirAccess.remove_absolute(CFG)
	print("TEST PASS" if _failed == 0 else "TEST FAIL")
	get_tree().quit(0 if _failed == 0 else 1)


func _run() -> void:
	# Loadout
	_check(Loadout.weapons() == Weapons.ORDER, "Loadout.weapons is Weapons.ORDER")
	_check(Loadout.actives()[0] == "" and "grapple" in Loadout.actives(), "Loadout.actives: \"\" first, has grapple")
	_check(Loadout.passives()[0] == "" and "juggernaut" in Loadout.passives(), "Loadout.passives: \"\" first, has juggernaut")
	_check(Loadout.is_valid("sniper", "grapple", "juggernaut") and Loadout.is_valid("ar", "", ""), "Loadout.is_valid accepts real ids and none")
	_check(not Loadout.is_valid("rocket", "", "") and not Loadout.is_valid("ar", "nope", "") and not Loadout.is_valid("ar", "", "nope"), "Loadout.is_valid rejects unknown ids")

	var hb: Node = _branch("Host")
	var jb: Node = _branch("Client")
	var hs: Node = hb.get_node(^"Session")
	var js: Node = jb.get_node(^"Session")
	js.set("player_name", "Bob")
	var h: Node = hb.get_node(^"Lobby")
	var j: Node = jb.get_node(^"Lobby")
	_check(h.settings["map"] == "small", "a fresh Lobby defaults to the small map")
	h.set("end_seconds", 0.2)
	# Steam ids come from the host's own lookup (the Steam peer), never from what a client says
	h.set("steam_id_of", func(id: int) -> int: return STEAM_BASE + id)
	var h_started: Array[int] = [0]
	var j_started: Array[int] = [0]
	var h_over: Array[String] = []
	var j_over: Array[String] = []
	var h_back: Array[int] = [0]
	var j_back: Array[int] = [0]
	h.connect("match_started", func() -> void: h_started[0] += 1)
	j.connect("match_started", func() -> void: j_started[0] += 1)
	h.connect("match_over", func(t: String) -> void: h_over.append(t))
	j.connect("match_over", func(t: String) -> void: j_over.append(t))
	h.connect("back_to_lobby", func() -> void: h_back[0] += 1)
	j.connect("back_to_lobby", func() -> void: j_back[0] += 1)

	hs.host(PORT)
	h.host_init("Hosty")
	_check(h.roster.size() == 1 and h.roster[1]["name"] == "Hosty", "host_init: the host is the first member")
	js.join("127.0.0.1", PORT)
	await _until(func() -> bool: return j.roster.size() == 2)
	var jid: int = j.multiplayer.get_unique_id()
	_check(h.roster.size() == 2 and h.roster.has(jid) and h.roster[jid]["name"] == "Bob", "join: the host's roster has the joiner by its handshake name")
	_check(j.roster.size() == 2 and j.roster[1]["name"] == "Hosty" and j.roster[jid]["name"] == "Bob", "join: the joiner's roster matches")
	_check(h.roster[jid]["weapon"] == "ar" and h.roster[jid]["active"] == "" and h.roster[jid]["passive"] == "", "join: default loadout ar / none / none")
	_check(h.roster[1].get("steam_id") == STEAM_BASE + 1 and h.roster[jid].get("steam_id") == STEAM_BASE + jid, "join: roster entries carry the host-looked-up steam_id (%s / %s)" % [h.roster[1].get("steam_id"), h.roster[jid].get("steam_id")])
	_check(j.roster[jid].get("steam_id") == STEAM_BASE + jid, "join: steam_id replicates to the joiner")
	# Without a stand-in, a joiner's Steam id is the one the session recorded at its handshake
	(hs.get("peer_steam_ids") as Dictionary)[4242] = 5555
	_check(int(Callable(h, "_steam_id_from_peer").call(4242)) == 5555, "steam id: the default lookup reads the session's handshake record")
	_check(j.get("phase") == 0 and h.get("phase") == 0, "join: both in LOBBY")
	await _until(func() -> bool: return j_back[0] == 1)
	_check(j_back[0] == 1 and h_back[0] == 0, "join into LOBBY: the joiner gets one back_to_lobby (a no-op with no Match), the host none")

	# Loadout requests
	j.req_loadout.rpc_id(1, "sniper", "grapple", "juggernaut")
	await _until(func() -> bool: return j.roster[jid]["weapon"] == "sniper")
	_check(h.roster[jid]["weapon"] == "sniper" and h.roster[jid]["active"] == "grapple" and h.roster[jid]["passive"] == "juggernaut", "req_loadout: stored on the host")
	_check(j.roster[jid]["weapon"] == "sniper" and j.roster[jid]["passive"] == "juggernaut", "req_loadout: replicated to the joiner")
	j.req_loadout.rpc_id(1, "rocket", "", "")
	j.req_loadout.rpc_id(1, "ar", "nope", "")
	j.req_loadout.rpc_id(1, "ar", "", "nope")
	await _frames(20)
	_check(h.roster[jid]["weapon"] == "sniper" and h.roster[jid]["active"] == "grapple", "req_loadout with an unknown weapon, active or passive is ignored")
	h.req_loadout("shotgun", "", "")  # the host itself (sender 0)
	await _until(func() -> bool: return j.roster[1]["weapon"] == "shotgun")
	_check(h.roster[1]["weapon"] == "shotgun" and j.roster[1]["weapon"] == "shotgun", "req_loadout: the host's own works too")

	# Body colors
	_check(h.roster[1]["color"] == 0 and h.roster[jid]["color"] == 1, "colors: each joiner gets the first free one (%s / %s)" % [h.roster[1]["color"], h.roster[jid]["color"]])
	_check(j.roster[jid]["color"] == 1, "colors: replicated to the joiner")
	j.req_color.rpc_id(1, 0)  # the host's
	j.req_color.rpc_id(1, 42)  # not a color
	await _frames(20)
	_check(h.roster[jid]["color"] == 1, "req_color: a taken or unknown color is refused")
	j.req_color.rpc_id(1, 6)
	await _until(func() -> bool: return j.roster[jid]["color"] == 6)
	_check(h.roster[jid]["color"] == 6 and j.roster[jid]["color"] == 6, "req_color: a free color is granted and replicated")
	var close: PackedStringArray = []
	for a: int in PlayerColors.PALETTE.size():
		for b: int in a:
			var d := Vector3(PlayerColors.PALETTE[a].r, PlayerColors.PALETTE[a].g, PlayerColors.PALETTE[a].b) - Vector3(PlayerColors.PALETTE[b].r, PlayerColors.PALETTE[b].g, PlayerColors.PALETTE[b].b)
			if d.length() < 0.2:
				close.append("%s / %s" % [PlayerColors.NAMES[a], PlayerColors.NAMES[b]])
	_check(close.is_empty(), "no two player colors look alike (%s)" % ", ".join(close))
	_check(PlayerColors.PALETTE.all(func(c: Color) -> bool: return maxf(c.r, maxf(c.g, c.b)) > 0.65), "every player color is bright (none blends into brick and dirt)")
	_check(PlayerColors.color_of(jid, j) == PlayerColors.PALETTE[6], "PlayerColors.color_of reads the roster")
	_check(PlayerColors.color_of(777, j) == PlayerColors.PALETTE[777 % PlayerColors.PALETTE.size()], "PlayerColors.color_of: someone not in the roster gets one from their id")
	var full: Dictionary = {}
	for i: int in PlayerColors.PALETTE.size():
		full[100 + i] = {"color": i}
	_check(PlayerColors.free_index(full) == -1 and PlayerColors.free_index(full, 3, 103) == 3, "PlayerColors.free_index: -1 when all are taken; your own counts as free")
	# Lobby ready-up
	_check(h.ready_count() == Vector2i(0, 2) and not h.roster[jid]["lobby_ready"], "ready-up: nobody is ready on arrival")
	j.req_lobby_ready.rpc_id(1, true)
	await _until(func() -> bool: return j.roster[jid].get("lobby_ready", false))
	_check(h.roster[jid]["lobby_ready"] and h.ready_count() == Vector2i(1, 2) and j.ready_count() == Vector2i(1, 2), "ready-up: a joiner's Ready reaches the host and replicates")
	h.req_lobby_ready(true)
	await _until(func() -> bool: return j.roster[1].get("lobby_ready", false))
	_check(j.ready_count() == Vector2i(2, 2), "ready-up: the host can ready too")
	j.req_lobby_ready.rpc_id(1, false)
	await _until(func() -> bool: return not j.roster[jid].get("lobby_ready", true))
	_check(h.ready_count() == Vector2i(1, 2), "ready-up: un-ready works")
	j.req_lobby_ready.rpc_id(1, true)
	await _until(func() -> bool: return j.roster[jid].get("lobby_ready", false))

	# Forged requests
	j._ev_start_match.rpc_id(1)  # an authority-only event sent by a client: the host refuses it
	j.req_join_match.rpc_id(1)  # not in a match
	j.req_map_ready.rpc_id(1)  # not starting
	await _frames(20)
	_check(h.get("phase") == 0 and h_started[0] == 0, "forged _ev_start_match from a client does nothing (phase %d)" % h.get("phase"))
	_check(not h.roster[jid]["in_match"] and not h.roster[jid]["ready"], "req_join_match / req_map_ready outside their phase do nothing")

	# Settings
	h.set_kill_target(500)
	_check(h.settings["kill_target"] == 100, "kill target clamps to 100")
	h.set_kill_target(0)
	_check(h.settings["kill_target"] == 1, "kill target clamps to 1")
	h.set_kill_target(30)
	_check(h.settings.get("time_limit") == 10, "time limit defaults to 10 min (got %s)" % h.settings.get("time_limit"))
	h.set_time_limit(99)
	_check(h.settings["time_limit"] == 30, "time limit clamps to 30")
	h.set_time_limit(-4)
	_check(h.settings["time_limit"] == 1, "time limit clamps to 1 (below 0)")
	h.set_time_limit(0)
	_check(h.settings["time_limit"] == 0, "time limit 0 means no limit")
	j.set_time_limit(5)
	_check(h.settings["time_limit"] == 0, "a joiner without controls can't set the time limit")
	h.set_time_limit(7)
	h.set_mode("tag")
	h.set_mode("bogus")
	_check(h.settings["mode"] == "tag", "set_mode takes ffa / tag / scrapyard only")
	h.set_privacy(9)
	_check(h.settings["privacy"] == 2, "privacy clamps to 0..2")
	h.set_privacy(0)
	await _until(func() -> bool: return j.settings["privacy"] == 0)
	_check(j.settings["mode"] == "tag" and j.settings["kill_target"] == 30 and j.settings["privacy"] == 0, "settings replicate to the joiner")
	_check(j.settings["time_limit"] == 7, "the time limit replicates to the joiner")
	var fresh: Node = _branch("Fresh").get_node(^"Lobby")
	_check(fresh.settings["privacy"] == 0, "privacy is remembered by a fresh Lobby (got %s)" % fresh.settings["privacy"])
	# Tag teams: the joiner went to the smaller team; Shuffle keeps the sizes at most one apart
	_check(h.roster[1]["team"] == 0 and h.roster[jid]["team"] == 1, "teams: a joiner goes to the smaller team (%s / %s)" % [h.roster[1]["team"], h.roster[jid]["team"]])
	_check(j.roster[jid]["team"] == 1, "teams: replicated to the joiner")
	j.shuffle_teams()
	_check(h.roster[1]["team"] == 0 and h.roster[jid]["team"] == 1, "teams: a joiner without controls can't shuffle")
	var split_ok: bool = true
	var seen: Dictionary = {}
	seed(12)  # shuffle_teams uses the global RNG: a fixed seed, so the run can't land on one team 12 times (1 in 4096)
	for n: int in 12:
		h.shuffle_teams()
		var sizes: Array[int] = h.team_sizes()
		split_ok = split_ok and sizes[0] + sizes[1] == 2 and absi(sizes[0] - sizes[1]) <= 1
		seen[h.roster[1]["team"]] = true
	_check(split_ok and seen.size() == 2, "teams: shuffle splits evenly and really shuffles (%s)" % [seen.keys()])
	h.shuffle_teams()
	var host_team: int = h.roster[1]["team"]
	await _until(func() -> bool: return j.roster[1]["team"] == host_team)
	_check(j.roster[1]["team"] == host_team, "teams: a shuffle replicates")
	h.set_mode("ffa")
	var team_before: int = h.roster[1]["team"]
	for n: int in 6:
		h.shuffle_teams()
	_check(h.roster[1]["team"] == team_before, "teams: no shuffle outside tag")

	# Map
	_check(Array(Arena.MAP_SIZES) == ["small", "large"], "two map sizes: small and large (%s)" % [Arena.MAP_SIZES])
	_check(Array(Arena.MAP_SIZES) == NetTestMap.ARENA_SCENES.keys(), "Arena.MAP_SIZES matches NetTestMap.ARENA_SCENES's keys (%s / %s)" % [Arena.MAP_SIZES, NetTestMap.ARENA_SCENES.keys()])
	_check(not FileAccess.get_file_as_string("res://net/lobby.gd").contains("NetTestMap"), "Lobby doesn't reference NetTestMap (it would preload the player and every arena)")
	h.set_map("large")
	_check(h.settings["map"] == "large", "set_map sets the map")
	await _until(func() -> bool: return j.settings["map"] == "large")
	_check(j.settings["map"] == "large", "set_map replicates to the joiner")
	h.set_map("huge")
	_check(h.settings["map"] == "large", "set_map ignores an unknown size")
	j.set_map("small")
	await _frames(20)
	_check(h.settings["map"] == "large", "set_map from a non-host does nothing")
	# Scrapyard plays the small map only (docs/decisions/2026-12-07-scrapyard-mode.md, build run)
	h.set_mode("scrapyard")
	_check(h.settings["mode"] == "scrapyard" and h.settings["map"] == "small", "Scrapyard: picking it moves the map to small (%s, %s)" % [h.settings["mode"], h.settings["map"]])
	h.set_map("large")
	_check(h.settings["map"] == "small", "Scrapyard: set_map keeps the small map")
	h.set_mode("ffa")
	h.set_map("large")
	_check(h.settings["map"] == "large", "free-for-all: other maps again")

	# Start with both acking
	h.start_match()
	_check(h.get("phase") == 1 and h.roster[1]["in_match"] and h.roster[jid]["in_match"], "start_match: STARTING with everyone in_match")
	h.set_map("small")
	_check(h.settings["map"] == "large", "set_map is blocked during STARTING")
	await _until(func() -> bool: return j_started[0] == 1)
	_check(j_started[0] == 1 and h_started[0] == 0, "start: the joiner gets match_started, the host not yet")
	j.req_map_ready.rpc_id(1)
	await _until(func() -> bool: return h_started[0] == 1)
	await _until(func() -> bool: return j.get("phase") == 2)
	_check(h.get("phase") == 2 and h_started[0] == 1, "all acked: host IN_MATCH, match_started once on the host")
	_check(h.roster[1]["in_match"] and h.roster[jid]["in_match"] and j.roster[jid]["in_match"], "all acked: both in_match")
	_check(j.get("phase") == 2, "all acked: the joiner's phase is IN_MATCH")
	h.start_match()
	_check(h.get("phase") == 2, "start_match mid-match does nothing")

	# End and back
	var final_rows: Array[Dictionary] = [
		{"id": jid, "name": "Bob", "team": jid, "kills": 3, "deaths": 1, "ping": 40},
		{"id": 1, "name": "Hosty", "team": 1, "kills": 1, "deaths": 3, "ping": 0},
	]
	h.end_match("X wins", final_rows, [2, 1])
	await _until(func() -> bool: return not h_over.is_empty() and not j_over.is_empty())
	_check(j.get("result_rows") == final_rows and j.get("result_team_scores") == [2, 1], "end_match: the final rows and team scores reach the joiner (%s)" % [j.get("result_rows")])
	_check(h_over == ["X wins"] and j_over == ["X wins"], "end_match: both get match_over(\"X wins\")")
	_check(h.get("phase") == 3, "end_match: ENDING")
	_check(h.get("result") == "X wins" and j.get("result") == "X wins", "end_match: the result is in the snapshot on both")
	await _until(func() -> bool: return j_back[0] == 2 and h_back[0] == 1)
	await _until(func() -> bool: return j.get("phase") == 0)
	_check((j.get("result_rows") as Array).is_empty() and (h.get("result_rows") as Array).is_empty(), "back in the lobby: the final rows are cleared")
	_check(h_back[0] == 1 and j_back[0] == 2, "back_to_lobby on both (the joiner's second: its first came with its join)")
	_check(h.get("result") == "" and j.get("result") == "", "the result is cleared back in the lobby")
	_check(h.get("phase") == 0 and j.get("phase") == 0, "back to LOBBY on both")
	_check(not h.roster[1]["in_match"] and not h.roster[jid]["in_match"] and not j.roster[jid]["in_match"], "nobody in match after the lobby returns")
	_check(h.ready_count().x == 0 and j.ready_count().x == 0, "ready-up starts over when the lobby returns (%s)" % j.ready_count())
	_check(h.roster[jid]["weapon"] == "sniper" and h.roster[1]["weapon"] == "shotgun", "loadouts are kept")

	# Start where the joiner never acks
	h.set("start_timeout", 0.5)
	h.start_match()
	await _until(func() -> bool: return h.get("phase") == 2)
	await _until(func() -> bool: return j.roster[jid]["in_match"] == false and j.get("phase") == 2)
	_check(h.get("phase") == 2 and h.roster[1]["in_match"] and not h.roster[jid]["in_match"], "timeout: IN_MATCH, the joiner is out of the match")
	_check(j.get("phase") == 2 and not j.in_match() and j.my_screen() == 0, "timeout: the joiner's phase is IN_MATCH, it is not in the match, its screen is LOBBY")
	j.req_loadout.rpc_id(1, "ar", "", "")  # in the match: ignored (this joiner is out, so use the host)
	h.req_loadout("ar", "", "")
	await _frames(20)
	_check(h.roster[1]["weapon"] == "shotgun", "req_loadout while in_match is ignored (no match gate set)")
	h.set("loadout_gate", func(_id: int) -> bool: return false)  # the match: alive
	h.req_loadout("ar", "", "")
	await _frames(5)
	_check(h.roster[1]["weapon"] == "shotgun", "in the match and alive: req_loadout is ignored")
	h.set("loadout_gate", func(_id: int) -> bool: return true)  # the match: dead, waiting to respawn
	h.req_loadout("ar", "", "")
	await _frames(5)
	_check(h.roster[1]["weapon"] == "ar", "in the match and dead: req_loadout is taken (the next life starts with it)")
	h.req_loadout("shotgun", "", "")
	h.set("loadout_gate", Callable())
	await _frames(5)
	j.req_join_match.rpc_id(1)
	await _until(func() -> bool: return h.roster[jid]["in_match"])
	await _until(func() -> bool: return j.get("phase") == 2)
	_check(h.roster[jid]["in_match"] and j.get("phase") == 2, "mid-match req_join_match puts the joiner in the match")

	# A joiner connecting mid-match sees the real phase after its first snapshot
	var cb: Node = _branch("Client2")
	var j2: Node = cb.get_node(^"Lobby")
	cb.get_node(^"Session").join("127.0.0.1", PORT)
	await _until(func() -> bool: return j2.roster.size() == 3)
	_check(j2.get("phase") == 2 and not j2.in_match() and j2.my_screen() == 0, "mid-match joiner: phase IN_MATCH after its first snapshot, not in_match, screen LOBBY")
	var j2id: int = j2.multiplayer.get_unique_id()

	# ENet joiners without a name become "Player N" by join order, and N is never reused
	_check(h.roster[j2id]["name"] == "Player 2", "unnamed joiner is Player 2 (got %s)" % h.roster[j2id]["name"])
	var c3: Node = _branch("Client3")
	c3.get_node(^"Session").join("127.0.0.1", PORT)
	await _until(func() -> bool: return h.roster.size() == 4)
	var j3id: int = c3.get_node(^"Lobby").multiplayer.get_unique_id()
	_check(h.roster.has(j3id) and h.roster[j3id]["name"] == "Player 3", "next unnamed joiner is Player 3")
	h.kick(j3id)
	await _until(func() -> bool: return h.roster.size() == 3)
	var c4: Node = _branch("Client4")
	c4.get_node(^"Session").join("127.0.0.1", PORT)
	await _until(func() -> bool: return h.roster.size() == 4)
	var j4id: int = c4.get_node(^"Lobby").multiplayer.get_unique_id()
	_check(h.roster.has(j4id) and h.roster[j4id]["name"] == "Player 4", "after a leave the next joiner is Player 4 (got %s)" % h.roster.get(j4id, {}).get("name"))
	h.kick(j4id)
	await _until(func() -> bool: return h.roster.size() == 3)

	# Kick, which also removes the roster entry
	var reasons: Array[String] = []
	js.connect("disconnected", func(r: String) -> void: reasons.append(r))
	h.kick(jid)
	await _until(func() -> bool: return not h.roster.has(jid))
	await _until(func() -> bool: return not reasons.is_empty())
	_check(h.roster.size() == 2 and not h.roster.has(jid), "disconnect: the host's roster entry is gone")
	_check(reasons == ["Kicked by the host"], "kick: the joiner is told why (got %s)" % [reasons])

	# A peer that never acks leaves during STARTING: the match begins at once, not at the timeout
	h.end_match("done")
	await _until(func() -> bool: return h.get("phase") == 0)
	h.set("start_timeout", 8.0)
	var before: int = h_started[0]
	var t0: int = Time.get_ticks_msec()
	h.start_match()
	_check(h.get("phase") == 1, "leave during STARTING: waiting on the second peer")
	h.kick(j2id)
	await _until(func() -> bool: return h.get("phase") == 2)
	var took: int = Time.get_ticks_msec() - t0
	_check(h.get("phase") == 2 and h_started[0] == before + 1 and took < 3000, "leave during STARTING: IN_MATCH with match_started once, well before the timeout (%d ms)" % took)

	# A joiner whose handshake said IN_MATCH loads a Match (here a marker); if the host goes back to
	# the lobby before that joiner finishes, it still gets back_to_lobby and drops its stale Match.
	var c5: Node = _branch("Client5")
	var s5: Node = c5.get_node(^"Session")
	var j5: Node = c5.get_node(^"Lobby")
	s5.set("auto_finish", false)
	var stale_match: Array[bool] = [false]
	var hs_phase: Array[int] = [-1]
	var j5_back: Array[int] = [0]
	s5.connect("handshake", func(p: int, _s: Dictionary) -> void:
		hs_phase[0] = p
		stale_match[0] = p != 0)  # Main loads its Match for a non-LOBBY handshake
	j5.connect("back_to_lobby", func() -> void:
		j5_back[0] += 1
		stale_match[0] = false)  # Main frees its Match on back_to_lobby
	s5.join("127.0.0.1", PORT)
	await _until(func() -> bool: return hs_phase[0] != -1)
	_check(hs_phase[0] == 2 and stale_match[0], "late joiner: handshake during IN_MATCH, Match marker loaded (phase %d)" % hs_phase[0])
	h.end_match("over")
	await _until(func() -> bool: return h.get("phase") == 0)
	_check(h.get("phase") == 0, "late joiner: the host is back in the lobby before the joiner finishes")
	s5.call("finish_join")
	await _until(func() -> bool: return j5.roster.size() == 2 and j5_back[0] > 0)
	await _frames(10)
	_check(j5_back[0] == 1 and not stale_match[0], "late joiner: gets back_to_lobby once and has no stale Match (back %d, stale %s)" % [j5_back[0], stale_match[0]])
	_check(j5.get("phase") == 0, "late joiner: in LOBBY")

	# A snapshot is untrusted: a client sanitizes the roster names it applies
	var hostile: String = "  Ev\u0001il\u202E\u200B " + "z".repeat(500)
	j._apply_snapshot({"phase": 0, "settings": j.settings.duplicate(), "roster": {7: {"name": hostile, "weapon": "ar", "active": "", "passive": "", "in_match": false, "ready": false}}, "result": ""})
	var applied: String = str(j.roster.get(7, {}).get("name", ""))
	_check(applied.begins_with("Evil z") and applied.length() <= 24, "snapshot: a hostile roster name is sanitized to <= 24 (%d: %s)" % [applied.length(), applied])

	# A steam_id in a snapshot is untrusted too: anything but a positive int becomes 0
	j._apply_snapshot({"phase": 0, "settings": j.settings.duplicate(), "roster": {7: {"name": "a", "steam_id": "x"}, 8: {"name": "b", "steam_id": -5}, 9: {"name": "c"}}, "result": ""})
	_check(j.roster[7]["steam_id"] == 0 and j.roster[8]["steam_id"] == 0 and j.roster[9]["steam_id"] == 0, "snapshot: a bad or missing steam_id becomes 0")

	# The final rows are untrusted too: names sanitized, numbers non-negative ints, at most 16 rows
	var bad_rows: Array = [{"id": "x", "name": hostile, "team": 1.5, "kills": -3, "deaths": "9", "ping": 12}, "junk"]
	for i: int in 30:
		bad_rows.append({"id": i, "name": "p", "team": 0, "kills": 0, "deaths": 0, "ping": 0})
	j._apply_snapshot({"phase": 3, "settings": j.settings.duplicate(), "roster": {}, "result": "", "rows": bad_rows, "team_scores": ["a", -1, 4, 5]})
	var got_rows: Array = j.get("result_rows")
	var r0: Dictionary = got_rows[0] if not got_rows.is_empty() else {}
	_check(got_rows.size() == 16 and r0.get("id") == 0 and str(r0.get("name")).length() <= 24 and r0.get("kills") == 0 and r0.get("deaths") == 0 and r0.get("team") == 0, "snapshot: hostile rows are sanitized and capped at 16 (%d: %s)" % [got_rows.size(), r0])
	_check(j.get("result_team_scores") == [0, 0], "snapshot: team scores are two non-negative ints (%s)" % [j.get("result_team_scores")])

	# The match result is the host's untrusted text too: sanitized and capped at 64 on a client
	var bad_result: String = "Red\u0001\u202E\u200B\nwins " + "w".repeat(500)
	j._apply_snapshot({"phase": 3, "settings": j.settings.duplicate(), "roster": {}, "result": bad_result})
	var shown: String = str(j.get("result"))
	_check(shown.begins_with("Red wins w") and shown.length() <= 64 and _clean(shown), "snapshot: a hostile result is sanitized to <= 64 (%d: %s)" % [shown.length(), shown.left(20)])
	j._ev_match_over(bad_result)
	var told: String = j_over.back() if not j_over.is_empty() else ""
	_check(told.begins_with("Red wins w") and told.length() <= 64 and _clean(told), "match_over: a hostile result is sanitized to <= 64 (%d: %s)" % [told.length(), told.left(20)])

	for n: String in ["Host", "Client", "Client2", "Client3", "Client4", "Client5", "Fresh"]:
		var b: Node = get_node(NodePath(n))
		var mp := b.multiplayer as SceneMultiplayer
		if mp.multiplayer_peer != null:
			mp.multiplayer_peer.close()
		b.queue_free()
	await get_tree().process_frame


## A child with its own SceneMultiplayer, a NetSession and a Lobby using it.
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
	b.add_child(l)
	return b


func _frames(n: int) -> void:
	for i: int in n:
		await get_tree().process_frame


func _until(done: Callable) -> void:
	var start: int = Time.get_ticks_msec()
	while not done.call() and Time.get_ticks_msec() - start < TIMEOUT_MS:
		await get_tree().process_frame


## No control, zero-width or bidi characters.
func _clean(s: String) -> bool:
	for i: int in s.length():
		var c: int = s.unicode_at(i)
		if c < 32 or (c >= 0x200B and c <= 0x202E):
			return false
	return true


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):  # PASS lines only on request: printing is slow
		print(("PASS " if ok else "FAIL ") + what)
	_failed += 0 if ok else 1
