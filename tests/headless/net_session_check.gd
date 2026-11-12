extends Node
## NetSession turns off ENet's packet-throttle deceleration on every connection, on the host
## (per joining peer) and on the joiner (its peer to the host). With ENet's default (2), RTT jitter
## on a loaded machine just after a join throttles unreliable packets for a whole 5 s epoch and
## drops most of netfox's inputs and states (Task 8d).
##   godot --headless --path . res://tests/headless/net_session_check.tscn
## Each side runs in its own branch with its own SceneMultiplayer, so netfox (on the root
## multiplayer) stays out of it. Exits 0 on a pass.

const PORT_A: int = 27311
const PORT_B: int = 27312
const TIMEOUT_MS: int = 5000

var _failed: int = 0


func _ready() -> void:
	await _host_side()
	await _joiner_side()
	print("TEST PASS" if _failed == 0 else "TEST FAIL")
	get_tree().quit(0 if _failed == 0 else 1)


## NetSession hosts; a plain ENet client joins. The host's peer for it must not decelerate.
func _host_side() -> void:
	var session: Node = _branch("HostA").get_node(^"Session")
	var err: int = session.host(PORT_A)
	var client := ENetMultiplayerPeer.new()
	client.create_client("127.0.0.1", PORT_A)
	_branch("ClientA", false).multiplayer.multiplayer_peer = client
	var server := session.multiplayer.multiplayer_peer as ENetMultiplayerPeer
	var id: int = await _wait_for_peer(session)
	_check(err == OK and id > 0, "host: a peer joined (err %d, id %d)" % [err, id])
	if id > 0:
		var dec: int = int(server.get_peer(id).get_statistic(ENetPacketPeer.PEER_PACKET_THROTTLE_DECELERATION))
		_check(dec == 0, "host: throttle deceleration toward the joiner is 0 (got %d)" % dec)
	await _close(["HostA", "ClientA"])


## A plain ENet server; NetSession joins it. The joiner's peer to the host must not decelerate.
func _joiner_side() -> void:
	var server := ENetMultiplayerPeer.new()
	server.create_server(PORT_B, 1)
	_branch("HostB", false).multiplayer.multiplayer_peer = server
	var session: Node = _branch("ClientB").get_node(^"Session")
	var joined: Array[bool] = [false]
	session.joined.connect(func() -> void: joined[0] = true)
	var err: int = session.join("127.0.0.1", PORT_B)
	var start: int = Time.get_ticks_msec()
	while not joined[0] and Time.get_ticks_msec() - start < TIMEOUT_MS:
		await get_tree().process_frame
	_check(err == OK and joined[0], "joiner: connected (err %d)" % err)
	if joined[0]:
		var mine := session.multiplayer.multiplayer_peer as ENetMultiplayerPeer
		var dec: int = int(mine.get_peer(1).get_statistic(ENetPacketPeer.PEER_PACKET_THROTTLE_DECELERATION))
		_check(dec == 0, "joiner: throttle deceleration toward the host is 0 (got %d)" % dec)
	await _close(["HostB", "ClientB"])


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


func _close(names: Array[String]) -> void:
	for n: String in names:
		var b: Node = get_node(NodePath(n))
		b.multiplayer.multiplayer_peer.close()
		b.queue_free()
	await get_tree().process_frame


func _check(ok: bool, what: String) -> void:
	print(("PASS " if ok else "FAIL ") + what)
	_failed += 0 if ok else 1
