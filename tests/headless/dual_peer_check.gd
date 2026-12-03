extends Node
## DualPeer (net/dual_peer.gd): a server made of two server peers, one joiner on each, all in this
## process over local ENet. Messages both ways, broadcasts, joiner-to-joiner relay, leaving.
##   godot --headless --path . res://tests/headless/dual_peer_check.tscn

const ECHO: Script = preload("res://tests/headless/dual_peer_echo.gd")
const PORT_A: int = 27311  ## stands in for the local (host's own game) side
const PORT_B: int = 27312  ## stands in for the Steam side

var _failed: int = 0
var _server_mp := SceneMultiplayer.new()
var _a_mp := SceneMultiplayer.new()
var _b_mp := SceneMultiplayer.new()
var _dual: DualPeer
var _joined: Array[int] = []
var _left: Array[int] = []


func _check(ok: bool, what: String) -> void:
	if not ok:
		_failed += 1
		print("FAIL ", what)
	elif OS.get_environment("CHECK_VERBOSE") != "":
		print("PASS ", what)


func _branch(branch_name: String, mp: SceneMultiplayer) -> Node:
	var root := Node.new()
	root.name = branch_name
	add_child(root)
	var echo := Node.new()
	echo.name = "Echo"
	echo.set_script(ECHO)
	root.add_child(echo)
	get_tree().set_multiplayer(mp, root.get_path())
	return echo


func _until(cond: Callable, seconds: float = 5.0) -> bool:
	var end: int = Time.get_ticks_msec() + int(seconds * 1000.0)
	while not cond.call() and Time.get_ticks_msec() < end:
		await get_tree().process_frame
	return cond.call()


func _ready() -> void:
	get_tree().create_timer(60.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	var s_echo: Node = _branch("Server", _server_mp)
	var a_echo: Node = _branch("A", _a_mp)
	var b_echo: Node = _branch("B", _b_mp)
	var la := ENetMultiplayerPeer.new()
	var lb := ENetMultiplayerPeer.new()
	_check(la.create_server(PORT_A, 8) == OK and lb.create_server(PORT_B, 8) == OK, "both listeners up")
	_dual = DualPeer.new(la, lb)
	_server_mp.peer_connected.connect(func(id: int) -> void: _joined.append(id))
	_server_mp.peer_disconnected.connect(func(id: int) -> void: _left.append(id))
	_server_mp.multiplayer_peer = _dual
	var ca := ENetMultiplayerPeer.new()
	var cb := ENetMultiplayerPeer.new()
	ca.create_client("127.0.0.1", PORT_A)
	cb.create_client("127.0.0.1", PORT_B)
	_a_mp.multiplayer_peer = ca
	_b_mp.multiplayer_peer = cb
	_check(await _until(func() -> bool: return _joined.size() == 2 and ca.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED and cb.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED),
			"a joiner on each side connects (%s)" % [_joined])
	var a_id: int = _a_mp.get_unique_id()
	var b_id: int = _b_mp.get_unique_id()
	_check(_dual.owner_of(a_id) == la and _dual.owner_of(b_id) == lb, "each joiner belongs to the side it came through")
	_check(_server_mp.is_server() and _server_mp.get_unique_id() == 1, "the dual peer is the server (id 1)")

	a_echo.say.rpc_id(1, "hi from a")
	b_echo.say.rpc_id(1, "hi from b")
	_check(await _until(func() -> bool: return s_echo.heard.size() >= 2), "the server hears both")
	_check(s_echo.heard.has("hi from a from %d" % a_id) and s_echo.heard.has("hi from b from %d" % b_id), "with the right senders (%s)" % [s_echo.heard])

	s_echo.say.rpc("all")
	_check(await _until(func() -> bool: return a_echo.heard.has("all from 1") and b_echo.heard.has("all from 1")), "a broadcast reaches both sides")
	s_echo.say.rpc_id(b_id, "only b")
	s_echo.say_fast.rpc_id(a_id, "fast a")
	_check(await _until(func() -> bool: return b_echo.heard.has("only b from 1") and a_echo.heard.has("fast a from 1")), "to one joiner, reliable and unreliable")
	await get_tree().create_timer(0.3).timeout
	_check(not a_echo.heard.has("only b from 1"), "a message for b does not reach a")

	a_echo.say.rpc_id(b_id, "a to b")
	b_echo.say.rpc_id(a_id, "b to a")
	_check(await _until(func() -> bool: return b_echo.heard.has("a to b from %d" % a_id) and a_echo.heard.has("b to a from %d" % b_id)),
			"joiner to joiner across the two sides, relayed by the server (%s / %s)" % [a_echo.heard, b_echo.heard])
	_check(s_echo.heard.size() == 2, "relayed messages are not delivered to the server (%s)" % [s_echo.heard])

	var many: int = 300
	for i: int in many:
		s_echo.say.rpc("n%d" % i)
	_check(await _until(func() -> bool: return a_echo.heard.has("n%d from 1" % (many - 1)) and b_echo.heard.has("n%d from 1" % (many - 1))), "300 broadcasts arrive")
	var order_ok: bool = true
	var last: int = -1
	for h: String in b_echo.heard:
		if h.begins_with("n"):
			var n: int = int(h.substr(1, h.find(" ") - 1))
			order_ok = order_ok and n == last + 1
			last = n
	_check(order_ok and last == many - 1, "in order")

	cb.close()
	_check(await _until(func() -> bool: return _left.has(b_id)), "the server sees b leave")
	_check(_dual.owner_of(b_id) == null, "and forgets which side it was on")
	s_echo.say.rpc("after")
	_check(await _until(func() -> bool: return a_echo.heard.has("after from 1")), "a still hears the server")
	_dual.close()
	_check(_dual.get_connection_status() == MultiplayerPeer.CONNECTION_DISCONNECTED, "closing closes")
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(0 if _failed == 0 else 1)
