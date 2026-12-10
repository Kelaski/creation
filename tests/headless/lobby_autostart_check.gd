extends Node
## Lobby auto-start (docs/decisions/2026-12-09-lobby-auto-start.md): when every player in the lobby
## is ready (at least AUTO_START_MIN_PLAYERS), the host counts down and starts the match itself.
## The count cancels when someone un-readies or joins, restarts when someone leaves or the host
## changes a match setting, and replicates to clients in the lobby snapshot.
##   tests/tools/run_headless.sh lobby_autostart_check
## Host and joiners each get a branch with their own SceneMultiplayer, NetSession and Lobby. Exits 0
## on a pass.

const PORT: int = 27341
const CFG: String = "user://lobby_autostart_check.cfg"
const TIMEOUT_MS: int = 5000

var _failed: int = 0


func _ready() -> void:
	DirAccess.remove_absolute(CFG)
	await _run()
	DirAccess.remove_absolute(CFG)
	print("TEST PASS" if _failed == 0 else "TEST FAIL")
	get_tree().quit(0 if _failed == 0 else 1)


func _run() -> void:
	var hb: Node = _branch("Host")
	var jb: Node = _branch("Client")
	var h: Node = hb.get_node(^"Lobby")
	var j: Node = jb.get_node(^"Lobby")
	h.set("auto_start_seconds", 25.0)  # long: the cancel / restart cases must not start a match
	h.set("start_timeout", 0.3)
	j.connect("match_started", func() -> void: j.req_map_ready.rpc_id(1))  # the joiner's map "loads" at once
	hb.get_node(^"Session").host(PORT)
	h.host_init("Hosty")

	# A host alone never auto-starts: Start is how a solo host plays
	h.req_lobby_ready(true)
	await _frames(5)
	_check(h.get("countdown") == 0.0, "solo host ready: no countdown")

	jb.get_node(^"Session").join("127.0.0.1", PORT)
	await _until(func() -> bool: return j.roster.size() == 2)
	var jid: int = j.multiplayer.get_unique_id()
	_check(h.get("countdown") == 0.0 and j.get("countdown") == 0.0, "a joiner arrives not ready: no countdown")

	# Everyone ready: the host counts down and the joiner sees it
	j.req_lobby_ready.rpc_id(1, true)
	await _until(func() -> bool: return j.get("countdown") > 0.0)
	_check(h.get("countdown") > 20.0, "all ready: the host's countdown runs (%.2f)" % h.get("countdown"))
	_check(j.get("countdown") > 20.0 and j.get("countdown") <= 25.0, "all ready: the joiner sees the countdown (%.2f)" % j.get("countdown"))
	var before: float = j.get("countdown")
	await _frames(30)
	_check(j.get("countdown") < before, "the joiner's copy counts down between snapshots (%.2f -> %.2f)" % [before, j.get("countdown")])

	# Un-ready cancels it on both
	j.req_lobby_ready.rpc_id(1, false)
	await _until(func() -> bool: return j.get("countdown") == 0.0)
	_check(h.get("countdown") == 0.0 and j.get("countdown") == 0.0, "un-ready: the countdown cancels on both")
	j.req_lobby_ready.rpc_id(1, true)
	await _until(func() -> bool: return j.get("countdown") > 0.0)
	_check(h.get("countdown") > 0.0, "ready again: the countdown runs again")

	# A loadout change keeps it; a match setting change restarts it from the top
	await _frames(60)
	var running: float = h.get("countdown")
	j.req_loadout.rpc_id(1, "sniper", "", "")
	await _until(func() -> bool: return j.roster[jid]["weapon"] == "sniper")
	_check(h.get("countdown") < running, "a loadout change keeps the countdown going (%.2f, was %.2f)" % [h.get("countdown"), running])
	running = h.get("countdown")
	h.set_kill_target(15)
	_check(h.get("countdown") > running and is_equal_approx(h.get("countdown"), 25.0), "a host setting change restarts the countdown (%.2f, was %.2f)" % [h.get("countdown"), running])

	# A joiner arrives (not ready): cancelled. They ready: it runs. They leave: it restarts in full.
	var cb: Node = _branch("Client2")
	var j2: Node = cb.get_node(^"Lobby")
	cb.get_node(^"Session").join("127.0.0.1", PORT)
	await _until(func() -> bool: return h.roster.size() == 3 and j.roster.size() == 3)
	_check(h.get("countdown") == 0.0 and j.get("countdown") == 0.0, "a new joiner cancels the countdown")
	var j2id: int = j2.multiplayer.get_unique_id()
	j2.req_lobby_ready.rpc_id(1, true)
	await _until(func() -> bool: return h.get("countdown") > 0.0)
	await _frames(60)
	running = h.get("countdown")
	_check(running > 0.0 and running < 25.0, "all three ready: counting (%.2f)" % running)
	h.kick(j2id)
	await _until(func() -> bool: return h.roster.size() == 2)
	_check(is_equal_approx(h.get("countdown"), 25.0), "a player leaving restarts the countdown (%.2f)" % h.get("countdown"))

	# Start pressed during the countdown starts at once and clears it
	h.start_match()
	_check(h.get("phase") == 1 and h.get("countdown") == 0.0, "Start during the countdown: STARTING, countdown cleared")
	await _until(func() -> bool: return j.get("phase") == 2 and h.get("phase") == 2)
	_check(j.get("countdown") == 0.0, "the joiner's countdown is cleared once the match starts")
	h.req_lobby_ready(true)  # outside the lobby: ignored, and no countdown
	await _frames(5)
	_check(h.get("countdown") == 0.0, "no countdown outside the lobby")

	# Back in the lobby everyone is un-ready; readying again runs out and starts the match
	h.set("end_seconds", 0.1)
	h.end_match("done")
	await _until(func() -> bool: return h.get("phase") == 0 and j.get("phase") == 0)
	_check(h.get("countdown") == 0.0, "back in the lobby: no countdown (nobody ready)")
	h.set("auto_start_seconds", 0.5)
	h.req_lobby_ready(true)
	j.req_lobby_ready.rpc_id(1, true)
	await _until(func() -> bool: return h.get("phase") != 0)
	_check(h.get("phase") == 1 or h.get("phase") == 2, "the countdown runs out: the host starts the match (phase %d)" % h.get("phase"))
	_check(h.get("countdown") == 0.0, "auto-started: countdown cleared")
	await _until(func() -> bool: return j.get("phase") == 2)
	_check(j.get("phase") == 2 and j.roster[jid]["in_match"], "auto-started: the joiner is in the match")

	# A forged countdown in a snapshot is clamped
	j._apply_snapshot({"phase": 0, "settings": j.settings.duplicate(), "roster": {}, "result": "", "countdown": 99999.0})
	_check(j.get("countdown") <= 30.0, "snapshot: a huge countdown is clamped (%.2f)" % j.get("countdown"))
	j._apply_snapshot({"phase": 0, "settings": j.settings.duplicate(), "roster": {}, "result": "", "countdown": "x"})
	_check(j.get("countdown") == 0.0, "snapshot: a bad countdown becomes 0")

	for n: String in ["Host", "Client", "Client2"]:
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
