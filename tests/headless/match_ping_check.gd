extends Node
## A joined game reports its ping to the host while a match runs (MatchScores), and at no other time:
## its own map can be up before the host's is loaded and after the host's is gone, and a report then
## lands on a missing node ("Node not found ... Match/MatchScores"). A host and one joined game in
## this process over local ENet.
##   tests/tools/run_headless.sh match_ping_check  (real time: ENet)
## Exits 0 on a pass.

const PORT: int = 27338  ## its own: checks run side by side
const OLD_PING: int = 500

var _failed: int = 0
var _server_mp := SceneMultiplayer.new()
var _joined_mp := SceneMultiplayer.new()


func _ready() -> void:
	get_tree().create_timer(60.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	await _run()
	Lobby.phase = Lobby.Phase.LOBBY
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _until(cond: Callable, seconds: float) -> bool:
	var end: int = Time.get_ticks_msec() + int(seconds * 1000.0)
	while not cond.call() and Time.get_ticks_msec() < end:
		await get_tree().process_frame
	return cond.call()


func _branch(branch_name: String, mp: SceneMultiplayer, peer: ENetMultiplayerPeer) -> MatchScores:
	var root: Node = Node.new()
	root.name = branch_name
	add_child(root)
	mp.multiplayer_peer = peer
	get_tree().set_multiplayer(mp, root.get_path())
	var scores: MatchScores = MatchScores.new()
	scores.name = "MatchScores"
	root.add_child(scores)
	return scores


func _run() -> void:
	var host: ENetMultiplayerPeer = ENetMultiplayerPeer.new()
	_check(host.create_server(PORT, 4) == OK, "the host listens")
	var client: ENetMultiplayerPeer = ENetMultiplayerPeer.new()
	client.create_client("127.0.0.1", PORT)
	var scores: MatchScores = _branch("Host", _server_mp, host)
	_branch("Joined", _joined_mp, client)
	_check(await _until(func() -> bool: return _server_mp.get_peers().size() == 1 and client.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED, 5.0), "a game joins")
	var id: int = client.get_unique_id()
	scores.add_player(id)
	var reported: Callable = func() -> bool: return scores.ping_of(id) != OLD_PING
	var wait: float = MatchScores.PING_EVERY * 1.5
	Lobby.phase = Lobby.Phase.IN_MATCH
	scores.set_ping(id, OLD_PING)
	_check(await _until(reported, wait), "in a match: it reports its ping")
	for quiet: Lobby.Phase in [Lobby.Phase.ENDING, Lobby.Phase.LOBBY, Lobby.Phase.STARTING]:
		Lobby.phase = quiet
		await get_tree().create_timer(0.2).timeout  # one sent just before
		scores.set_ping(id, OLD_PING)
		_check(not await _until(reported, wait), "%s: no reports" % Lobby.Phase.keys()[quiet])
