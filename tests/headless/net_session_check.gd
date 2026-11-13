extends Node
## NetSession's join handshake, kick, and ENet throttle tuning.
##   godot --headless --path . res://tests/headless/net_session_check.tscn
## Handshake: the joiner sends its game version; the host rejects a different one, or replies
## with the lobby phase; the joiner is admitted (peer_connected) only once it calls finish_join().
## Throttle: NetSession turns off ENet's packet-throttle deceleration on every connection, on the
## host (per joining peer) and on the joiner (its peer to the host). With ENet's default (2), RTT
## jitter on a loaded machine just after a join throttles unreliable packets for a whole 5 s epoch
## and drops most of netfox's inputs and states (Task 8d).
## Each side runs in its own branch with its own SceneMultiplayer, so netfox (on the root
## multiplayer) stays out of it. Exits 0 on a pass. New-API calls go through call/set/has_signal so
## a missing piece fails a check instead of stopping the run.

const PORT_A: int = 27311
const PORT_B: int = 27312
const PORT_C: int = 27313
const PORT_D: int = 27314
const PORT_E: int = 27315
const PORT_F: int = 27316
const PORT_G: int = 27317
const TIMEOUT_MS: int = 5000
const HOLD_FRAMES: int = 30

var _failed: int = 0


func _ready() -> void:
	await _host_side()
	await _joiner_side()
	await _handshake_same_version()
	await _handshake_holds_until_ready()
	await _handshake_auto_finish()
	await _handshake_version_mismatch()
	await _kick()
	print("TEST PASS" if _failed == 0 else "TEST FAIL")
	get_tree().quit(0 if _failed == 0 else 1)


## NetSession hosts and another joins. The host's peer for the joiner must not decelerate.
func _host_side() -> void:
	var host: Node = _branch("HostA").get_node(^"Session")
	var joiner: Node = _branch("ClientA").get_node(^"Session")
	var err: int = host.host(PORT_A)
	joiner.join("127.0.0.1", PORT_A)
	var server := host.multiplayer.multiplayer_peer as ENetMultiplayerPeer
	var id: int = await _wait_for_peer(host)
	_check(err == OK and id > 0, "host: a peer joined (err %d, id %d)" % [err, id])
	if id > 0:
		var dec: int = int(server.get_peer(id).get_statistic(ENetPacketPeer.PEER_PACKET_THROTTLE_DECELERATION))
		_check(dec == 0, "host: throttle deceleration toward the joiner is 0 (got %d)" % dec)
	await _close(["HostA", "ClientA"])


## NetSession joins a NetSession host. The joiner's peer to the host must not decelerate.
func _joiner_side() -> void:
	var host: Node = _branch("HostB").get_node(^"Session")
	host.host(PORT_B)
	var session: Node = _branch("ClientB").get_node(^"Session")
	var joined: Array[bool] = [false]
	session.joined.connect(func() -> void: joined[0] = true)
	var err: int = session.join("127.0.0.1", PORT_B)
	await _until(func() -> bool: return joined[0])
	_check(err == OK and joined[0], "joiner: connected (err %d)" % err)
	if joined[0]:
		var mine := session.multiplayer.multiplayer_peer as ENetMultiplayerPeer
		var dec: int = int(mine.get_peer(1).get_statistic(ENetPacketPeer.PEER_PACKET_THROTTLE_DECELERATION))
		_check(dec == 0, "joiner: throttle deceleration toward the host is 0 (got %d)" % dec)
	await _close(["HostB", "ClientB"])


## Same version: the joiner gets handshake(0, {}); the host admits it only after finish_join().
func _handshake_same_version() -> void:
	var host: Node = _branch("HostC").get_node(^"Session")
	var joiner: Node = _branch("ClientC").get_node(^"Session")
	joiner.set("auto_finish", false)
	var connected: Array[int] = []
	host.multiplayer.peer_connected.connect(func(id: int) -> void: connected.append(id))
	var got: Array = []
	if joiner.has_signal("handshake"):
		joiner.connect("handshake", func(phase: int, settings: Dictionary) -> void: got.append([phase, settings]))
	host.host(PORT_C)
	joiner.join("127.0.0.1", PORT_C)
	await _until(func() -> bool: return not got.is_empty() or not connected.is_empty())
	_check(got.size() == 1 and got[0] == [0, {}], "same version: the joiner gets handshake(0, {}) (got %s)" % [got])
	_check(connected.is_empty(), "same version: no peer_connected on the host before finish_join (got %s)" % [connected])
	if joiner.has_method("finish_join"):
		joiner.call("finish_join")
	await _until(func() -> bool: return not connected.is_empty())
	_check(connected.size() == 1, "same version: peer_connected on the host after finish_join (got %s)" % [connected])
	await _close(["HostC", "ClientC"])


## The joiner holds finish_join for HOLD_FRAMES frames: the host admits no one meanwhile, then does.
func _handshake_holds_until_ready() -> void:
	var host: Node = _branch("HostD").get_node(^"Session")
	var joiner: Node = _branch("ClientD").get_node(^"Session")
	joiner.set("auto_finish", false)
	var connected: Array[int] = []
	host.multiplayer.peer_connected.connect(func(id: int) -> void: connected.append(id))
	var joined: Array[bool] = [false]
	joiner.joined.connect(func() -> void: joined[0] = true)
	var got: Array[bool] = [false]
	if joiner.has_signal("handshake"):
		joiner.connect("handshake", func(_p: int, _s: Dictionary) -> void: got[0] = true)
	host.host(PORT_D)
	joiner.join("127.0.0.1", PORT_D)
	await _until(func() -> bool: return got[0] or not connected.is_empty())
	_check(got[0], "hold: the joiner gets handshake")
	var early: bool = false
	for i: int in HOLD_FRAMES:
		await get_tree().process_frame
		early = early or not connected.is_empty() or joined[0]
	_check(not early, "hold: no peer_connected (host) or joined (joiner) for %d frames before finish_join" % HOLD_FRAMES)
	if joiner.has_method("finish_join"):
		joiner.call("finish_join")
	await _until(func() -> bool: return not connected.is_empty() and joined[0])
	_check(connected.size() == 1 and joined[0], "hold: admitted after finish_join (host %s, joined %s)" % [connected, joined[0]])
	await _close(["HostD", "ClientD"])


## With auto_finish (the default, as on NetTestMap's flag path) the joiner finishes by itself.
func _handshake_auto_finish() -> void:
	var host: Node = _branch("HostE").get_node(^"Session")
	var joiner: Node = _branch("ClientE").get_node(^"Session")
	_check(joiner.get("auto_finish") == true, "auto finish: on by default")
	host.host(PORT_E)
	joiner.join("127.0.0.1", PORT_E)
	var id: int = await _wait_for_peer(host)
	_check(id > 0, "auto finish: the host admits the joiner with no finish_join call")
	await _close(["HostE", "ClientE"])


## A different version: the joiner is told why and disconnected; the host never admits it.
func _handshake_version_mismatch() -> void:
	var host: Node = _branch("HostF").get_node(^"Session")
	var joiner: Node = _branch("ClientF").get_node(^"Session")
	joiner.set("game_version", "0.0.0")
	var connected: Array[int] = []
	host.multiplayer.peer_connected.connect(func(id: int) -> void: connected.append(id))
	var reasons: Array[String] = []
	if joiner.has_signal("disconnected"):
		joiner.connect("disconnected", func(reason: String) -> void: reasons.append(reason))
	host.host(PORT_F)
	joiner.join("127.0.0.1", PORT_F)
	await _until(func() -> bool: return not reasons.is_empty() or not connected.is_empty())
	for i: int in 20:  # let the host's disconnect land: no second reason, no late admit
		await get_tree().process_frame
	var want: String = "Different game version (host has 0.1.0)"
	_check(reasons == [want], "mismatch: the joiner gets disconnected(\"%s\") once (got %s)" % [want, reasons])
	_check(connected.is_empty(), "mismatch: the host never sees peer_connected (got %s)" % [connected])
	_check(host.multiplayer.get_peers().is_empty(), "mismatch: the host has no peers left")
	await _close(["HostF", "ClientF"])


## kick() gives the joiner the host's reason and drops it.
func _kick() -> void:
	var host: Node = _branch("HostG").get_node(^"Session")
	var joiner: Node = _branch("ClientG").get_node(^"Session")
	var reasons: Array[String] = []
	if joiner.has_signal("disconnected"):
		joiner.connect("disconnected", func(reason: String) -> void: reasons.append(reason))
	host.host(PORT_G)
	joiner.join("127.0.0.1", PORT_G)
	var id: int = await _wait_for_peer(host)
	_check(id > 0, "kick: connected first")
	if id > 0 and host.has_method("kick"):
		host.call("kick", id, "Kicked by the host")
	await _until(func() -> bool: return not reasons.is_empty())
	for i: int in 20:
		await get_tree().process_frame
	_check(reasons == ["Kicked by the host"], "kick: the joiner gets disconnected(\"Kicked by the host\") once (got %s)" % [reasons])
	_check(host.multiplayer.get_peers().is_empty(), "kick: the host dropped the joiner")
	await _close(["HostG", "ClientG"])


## A child with its own SceneMultiplayer; with_session adds a fresh NetSession under it.
func _branch(branch_name: String, with_session: bool = true) -> Node:
	var b := Node.new()
	b.name = branch_name
	add_child(b)
	get_tree().set_multiplayer(SceneMultiplayer.new(), b.get_path())
	if with_session:
		var s: Node = (load("res://net/net_session.gd") as GDScript).new() as Node
		s.name = "Session"
		b.add_child(s)
	return b


func _wait_for_peer(session: Node) -> int:
	var start: int = Time.get_ticks_msec()
	while Time.get_ticks_msec() - start < TIMEOUT_MS:
		var ids: PackedInt32Array = session.multiplayer.get_peers()
		if not ids.is_empty():
			await get_tree().process_frame  # let peer_connected handlers run
			return ids[0]
		await get_tree().process_frame
	return -1


## Waits frames until done() is true or TIMEOUT_MS passes.
func _until(done: Callable) -> void:
	var start: int = Time.get_ticks_msec()
	while not done.call() and Time.get_ticks_msec() - start < TIMEOUT_MS:
		await get_tree().process_frame


func _close(names: Array[String]) -> void:
	for n: String in names:
		var b: Node = get_node(NodePath(n))
		b.multiplayer.multiplayer_peer.close()
		b.queue_free()
	await get_tree().process_frame


func _check(ok: bool, what: String) -> void:
	print(("PASS " if ok else "FAIL ") + what)
	_failed += 0 if ok else 1
