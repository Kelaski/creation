extends Node
## NetSession's join handshake, kick, and ENet throttle tuning.
##   godot --headless --path . res://tests/headless/net_session_check.tscn
## Handshake: the joiner sends its game version; the host rejects a different one, or replies
## with the lobby phase; the joiner is admitted (peer_connected) only once it calls finish_join().
## Throttle: each case pairs NetSession with a raw SceneMultiplayer that does the bare handshake
## and no tuning (ENet copies a throttle_configure to the other end). NetSession turns off ENet's packet-throttle deceleration on every connection, on the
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
const PORT_H: int = 27318
const PORT_I: int = 27319
const PORT_J: int = 27320
const PORT_K: int = 27321
const PORT_L: int = 27322
const PORT_M: int = 27323
const PORT_N: int = 27324
const PORT_O: int = 27325
## NetSession with Steam's lobby membership stood in for (members / deny / allow_all), so the
## host's Steam membership check runs over ENet. Set _steam_transport after host().
const MEMBER_SESSION: String = """extends "res://net/net_session.gd"
var members: Dictionary = {}
var deny: Dictionary = {}
var allow_all: bool = false
func _is_lobby_member(id: int) -> bool:
	return not deny.has(id) and (allow_all or members.has(id))
"""
const LONG_NAME: String = "abcdefghijklmnopqrstuvwxyz0123456789ABCDEFGHIJKLMN"  # 50 characters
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
	await _kick_during_handshake()
	await _reject_closes_joiner()
	await _repeated_phase_ignored()
	await _lobby_full()
	await _hostile_reason_sanitized()
	await _member_list_lag()
	await _member_slot_held()
	await _steam_id_from_owner()
	print("TEST PASS" if _failed == 0 else "TEST FAIL")
	get_tree().quit(0 if _failed == 0 else 1)


## NetSession hosts; a raw SceneMultiplayer joins with the bare handshake and no tuning. The
## host's peer for it must not decelerate (ENet copies a throttle_configure to the other end, so
## the other side must not tune, or this passes with the host's tuning gone). Its name is capped.
func _host_side() -> void:
	var host: Node = _branch("HostA").get_node(^"Session")
	var err: int = host.host(PORT_A)
	_raw_joiner("ClientA", PORT_A, LONG_NAME)
	var server := host.multiplayer.multiplayer_peer as ENetMultiplayerPeer
	var id: int = await _wait_for_peer(host)
	_check(err == OK and id > 0, "host: a peer joined (err %d, id %d)" % [err, id])
	# Joiners talk only to the server: no relaying between them (a Steam joiner can't, and got
	# "add peer" errors for the others)
	_check(not (host.multiplayer as SceneMultiplayer).server_relay, "host: server relay is off")
	if id > 0:
		var dec: int = int(server.get_peer(id).get_statistic(ENetPacketPeer.PEER_PACKET_THROTTLE_DECELERATION))
		_check(dec == 0, "host: throttle deceleration toward the joiner is 0 (got %d)" % dec)
		var names: Dictionary = host.get("peer_names")
		var got: String = str(names.get(id, ""))
		_check(got == LONG_NAME.left(32), "host: the joiner's name is capped at 32 characters (got %d: %s)" % [got.length(), got])
	await _close(["HostA", "ClientA"])


## A raw SceneMultiplayer hosts with the bare handshake and no tuning; NetSession joins. The
## joiner's peer to the host must not decelerate.
func _joiner_side() -> void:
	_raw_host("HostB", PORT_B, [{"phase": 0, "settings": {}}])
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
	var timeout: float = (host.multiplayer as SceneMultiplayer).auth_timeout
	_check(is_equal_approx(timeout, 15.0), "auth timeout is 15 s (a mid-match joiner's map load fits; got %.1f)" % timeout)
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
	var want: String = "Different game version (host has %s)" % GameVersion.current()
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


## kick() on a joiner still in the handshake turns it away with the reason; it's never admitted.
func _kick_during_handshake() -> void:
	var host: Node = _branch("HostH").get_node(^"Session")
	var joiner: Node = _branch("ClientH").get_node(^"Session")
	joiner.set("auto_finish", false)
	var connected: Array[int] = []
	host.multiplayer.peer_connected.connect(func(id: int) -> void: connected.append(id))
	var got: Array[bool] = [false]
	if joiner.has_signal("handshake"):
		joiner.connect("handshake", func(_p: int, _s: Dictionary) -> void: got[0] = true)
	var reasons: Array[String] = []
	if joiner.has_signal("disconnected"):
		joiner.connect("disconnected", func(reason: String) -> void: reasons.append(reason))
	host.host(PORT_H)
	joiner.join("127.0.0.1", PORT_H)
	await _until(func() -> bool: return got[0])
	var mp := host.multiplayer as SceneMultiplayer
	var pending: PackedInt32Array = mp.get_authenticating_peers()
	_check(got[0] and pending.size() == 1, "kick mid-handshake: the joiner is waiting (pending %s)" % [pending])
	if pending.size() == 1 and host.has_method("kick"):
		host.call("kick", pending[0], "Kicked by the host")
	await _until(func() -> bool: return not reasons.is_empty())
	for i: int in 20:
		await get_tree().process_frame
	_check(reasons == ["Kicked by the host"], "kick mid-handshake: the joiner gets the reason once (got %s)" % [reasons])
	_check(connected.is_empty() and mp.get_authenticating_peers().is_empty(), "kick mid-handshake: never admitted, and dropped (admitted %s)" % [connected])
	await _close(["HostH", "ClientH"])


## A host that rejects but never drops the joiner: the joiner closes its own connection.
func _reject_closes_joiner() -> void:
	_raw_host("HostI", PORT_I, [{"reject": "No room"}])
	var joiner: Node = _branch("ClientI").get_node(^"Session")
	var reasons: Array[String] = []
	if joiner.has_signal("disconnected"):
		joiner.connect("disconnected", func(reason: String) -> void: reasons.append(reason))
	joiner.join("127.0.0.1", PORT_I)
	var peer: MultiplayerPeer = joiner.multiplayer.multiplayer_peer
	await _until(func() -> bool: return not reasons.is_empty())
	for i: int in 5:
		await get_tree().process_frame
	_check(reasons == ["No room"], "reject: the joiner gets the host's reason (got %s)" % [reasons])
	var status: int = peer.get_connection_status()
	_check(status == MultiplayerPeer.CONNECTION_DISCONNECTED, "reject: the joiner closed its own connection (status %d)" % status)
	await _close(["HostI", "ClientI"])


## A host that sends its phase reply twice: the joiner hands it on once and still gets in.
func _repeated_phase_ignored() -> void:
	var host_mp: SceneMultiplayer = _raw_host("HostJ", PORT_J, [{"phase": 1, "settings": {}}, {"phase": 1, "settings": {}}])
	var joiner: Node = _branch("ClientJ").get_node(^"Session")
	var count: Array[int] = [0]
	if joiner.has_signal("handshake"):
		joiner.connect("handshake", func(_p: int, _s: Dictionary) -> void: count[0] += 1)
	joiner.join("127.0.0.1", PORT_J)
	await _until(func() -> bool: return not host_mp.get_peers().is_empty())
	for i: int in 10:
		await get_tree().process_frame
	_check(count[0] == 1, "repeated phase: handshake emitted once (got %d)" % count[0])
	_check(host_mp.get_peers().size() == 1, "repeated phase: the joiner still got in")
	await _close(["HostJ", "ClientJ"])


## A host with room for one joiner: the first gets in, the second is turned away with
## "The lobby is full." and never admitted.
func _lobby_full() -> void:
	var host: Node = _branch("HostK").get_node(^"Session")
	host.set("max_clients", 1)
	var first: Node = _branch("ClientK").get_node(^"Session")
	var second: Node = _branch("ClientK2").get_node(^"Session")
	var reasons: Array[String] = []
	second.connect("disconnected", func(reason: String) -> void: reasons.append(reason))
	host.host(PORT_K)
	first.join("127.0.0.1", PORT_K)
	await _until(func() -> bool: return host.multiplayer.get_peers().size() == 1)
	_check(host.multiplayer.get_peers().size() == 1, "full: the first joiner gets in")
	second.join("127.0.0.1", PORT_K)
	await _until(func() -> bool: return not reasons.is_empty())
	for i: int in 10:
		await get_tree().process_frame
	_check(reasons == ["The lobby is full."], "full: the extra joiner is told the lobby is full (got %s)" % [reasons])
	_check(host.multiplayer.get_peers().size() == 1, "full: the host still has one peer (%d)" % host.multiplayer.get_peers().size())
	await _close(["HostK", "ClientK", "ClientK2"])


## A host's reject reason is untrusted text: the joiner sanitizes it (control and bidi characters
## gone, at most 120 characters) before passing it on.
func _hostile_reason_sanitized() -> void:
	var hostile: String = "Bad\u0001\u202E\u200B\nhost " + "x".repeat(500)
	_raw_host("HostL", PORT_L, [{"reject": hostile}])
	var joiner: Node = _branch("ClientL").get_node(^"Session")
	var reasons: Array[String] = []
	joiner.connect("disconnected", func(reason: String) -> void: reasons.append(reason))
	joiner.join("127.0.0.1", PORT_L)
	await _until(func() -> bool: return not reasons.is_empty())
	var got: String = reasons[0] if not reasons.is_empty() else ""
	_check(got.begins_with("Bad host x") and got.length() <= 120, "hostile reject: sanitized and capped (%d chars: %s)" % [got.length(), got.left(20)])
	var clean: bool = true
	for i: int in got.length():
		var c: int = got.unicode_at(i)
		clean = clean and c >= 32 and not (c >= 0x200B and c <= 0x202E)
	_check(clean, "hostile reject: no control, zero-width or bidi characters left")
	await _close(["HostL", "ClientL"])


## Steam's member list can lag a joiner's connection: the host keeps checking (every 0.25 s for
## about 3 s) before turning it away. One that shows up as a member in time gets in; one that
## never does is told to join the lobby after the wait; one that leaves mid-wait frees its slot.
func _member_list_lag() -> void:
	var host: Node = _member_host("HostM")
	var late: Node = _branch("ClientM").get_node(^"Session")
	var late_reasons: Array[String] = []
	late.connect("disconnected", func(reason: String) -> void: late_reasons.append(reason))
	host.host(PORT_M)
	host.set("_steam_transport", true)
	var mp := host.multiplayer as SceneMultiplayer
	late.join("127.0.0.1", PORT_M)
	await _until(func() -> bool: return mp.get_authenticating_peers().size() == 1 or not late_reasons.is_empty())
	var pending: PackedInt32Array = mp.get_authenticating_peers()
	await get_tree().create_timer(0.6).timeout  # not a member yet: past the first few checks
	_check(late_reasons.is_empty() and mp.get_peers().is_empty(), "member lag: a joiner Steam doesn't list yet is not turned away at once (got %s)" % [late_reasons])
	if pending.size() == 1:
		(host.get("members") as Dictionary)[pending[0]] = true
	await _until(func() -> bool: return not mp.get_peers().is_empty() or not late_reasons.is_empty())
	_check(mp.get_peers().size() == 1 and late_reasons.is_empty(), "member lag: listed a moment later, it gets in (peers %s, reasons %s)" % [mp.get_peers(), late_reasons])

	var gone: Node = _branch("ClientM2").get_node(^"Session")
	gone.join("127.0.0.1", PORT_M)
	await _until(func() -> bool: return mp.get_authenticating_peers().size() == 1)
	await get_tree().create_timer(0.3).timeout
	gone.leave()  # leaves while the host is still checking
	await _until(func() -> bool: return mp.get_authenticating_peers().is_empty())
	await get_tree().create_timer(0.5).timeout
	var held: int = _held(host)
	_check(mp.get_authenticating_peers().is_empty() and held == 0, "member lag: a joiner that leaves mid-check frees its slot (held %d)" % held)

	var never: Node = _branch("ClientM3").get_node(^"Session")
	var reasons: Array[String] = []
	never.connect("disconnected", func(reason: String) -> void: reasons.append(reason))
	var t0: int = Time.get_ticks_msec()
	never.join("127.0.0.1", PORT_M)
	await _until(func() -> bool: return not reasons.is_empty())
	var took: int = Time.get_ticks_msec() - t0
	_check(reasons == ["Join the host's lobby to play."] and took >= 2500, "member lag: never listed, turned away after the wait (%s after %d ms)" % [reasons, took])
	await get_tree().create_timer(0.3).timeout
	_check(mp.get_peers().size() == 1 and _held(host) == 0, "member lag: the host still has one peer and holds no slot (peers %d)" % mp.get_peers().size())
	await _close(["HostM", "ClientM", "ClientM2", "ClientM3"])


## A joiner the host is still checking holds its place: with one slot left and that joiner
## waiting on Steam, the next joiner is told the lobby is full; the first then gets in.
func _member_slot_held() -> void:
	var host: Node = _member_host("HostN")
	host.set("max_clients", 2)
	var first: Node = _branch("ClientN").get_node(^"Session")
	var waiting: Node = _branch("ClientN2").get_node(^"Session")
	var extra: Node = _branch("ClientN3").get_node(^"Session")
	var waiting_reasons: Array[String] = []
	waiting.connect("disconnected", func(reason: String) -> void: waiting_reasons.append(reason))
	var extra_reasons: Array[String] = []
	extra.connect("disconnected", func(reason: String) -> void: extra_reasons.append(reason))
	host.host(PORT_N)
	host.set("_steam_transport", true)
	host.set("allow_all", true)
	var mp := host.multiplayer as SceneMultiplayer
	first.join("127.0.0.1", PORT_N)
	await _until(func() -> bool: return mp.get_peers().size() == 1)
	_check(mp.get_peers().size() == 1, "slot held: the first joiner (a member) gets in")
	host.set("allow_all", false)
	waiting.join("127.0.0.1", PORT_N)
	await _until(func() -> bool: return mp.get_authenticating_peers().size() == 1 or not waiting_reasons.is_empty())
	var pending: PackedInt32Array = mp.get_authenticating_peers()
	await get_tree().create_timer(0.3).timeout
	host.set("allow_all", true)  # anyone else is a member now; the waiting one isn't listed yet
	if pending.size() == 1:
		(host.get("deny") as Dictionary)[pending[0]] = true
	extra.join("127.0.0.1", PORT_N)
	await _until(func() -> bool: return not extra_reasons.is_empty() or mp.get_peers().size() > 1)
	_check(extra_reasons == ["The lobby is full."], "slot held: the next joiner is told the lobby is full (got %s, peers %d)" % [extra_reasons, mp.get_peers().size()])
	if pending.size() == 1:
		(host.get("deny") as Dictionary).erase(pending[0])
	await _until(func() -> bool: return mp.get_peers().size() == 2 or not waiting_reasons.is_empty())
	_check(mp.get_peers().size() == 2 and waiting_reasons.is_empty(), "slot held: the waiting joiner gets in once listed (peers %d, reasons %s)" % [mp.get_peers().size(), waiting_reasons])
	await _close(["HostN", "ClientN", "ClientN2", "ClientN3"])

## Steam ids for the avatars: the owner's game (proven by the owner token) is trusted with the
## Steam id its hello claims, since it joins a server process over ENet on this PC, where no Steam
## peer can look it up. Anyone else's claim over ENet is ignored (0).
func _steam_id_from_owner() -> void:
	var host: Node = _branch("HostO").get_node(^"Session")
	var owner: Node = _branch("OwnerO").get_node(^"Session")
	var other: Node = _branch("OtherO").get_node(^"Session")
	host.set("owner_token", "tok")
	owner.set("owner_token", "tok")
	owner.set("steam_self_id", 111)
	other.set("steam_self_id", 222)
	host.host(PORT_O)
	owner.join("127.0.0.1", PORT_O)
	await _until(func() -> bool: return host.multiplayer.get_peers().size() == 1)
	other.join("127.0.0.1", PORT_O)
	await _until(func() -> bool: return host.multiplayer.get_peers().size() == 2)
	var ids: Dictionary = host.get("peer_steam_ids") if host.get("peer_steam_ids") != null else {}
	var oid: int = owner.multiplayer.get_unique_id()
	var xid: int = other.multiplayer.get_unique_id()
	_check(int(ids.get(oid, 0)) == 111, "steam id: the owner's claimed Steam id is kept (got %s)" % [ids.get(oid)])
	_check(int(ids.get(xid, -1)) == 0, "steam id: a non-owner's claim over ENet is ignored (got %s)" % [ids.get(xid)])
	await _close(["HostO", "OwnerO", "OtherO"])



## A branch whose NetSession stands in for Steam's lobby membership (MEMBER_SESSION).
func _member_host(branch_name: String) -> Node:
	var b: Node = _branch(branch_name, false)
	var gd := GDScript.new()
	gd.source_code = MEMBER_SESSION
	gd.reload()
	var s: Node = gd.new() as Node
	s.name = "Session"
	b.add_child(s)
	return s


## Joiners the host holds a place for while their handshake is under way.
func _held(host: Node) -> int:
	var greeted: Dictionary = host.get("_greeted")
	var checking: Variant = host.get("_checking")
	return greeted.size() + (checking as Dictionary).size() if checking is Dictionary else greeted.size()


## A raw SceneMultiplayer host (no NetSession, no tuning) on `port`: to a version message it
## sends each of `replies`; on ready it completes the handshake.
func _raw_host(branch_name: String, port: int, replies: Array[Dictionary]) -> SceneMultiplayer:
	var mp := _branch(branch_name, false).multiplayer as SceneMultiplayer
	mp.auth_callback = func(id: int, data: PackedByteArray) -> void:
		var d: Dictionary = bytes_to_var(data)
		if d.has("version"):
			for reply: Dictionary in replies:
				mp.send_auth(id, var_to_bytes(reply))
		elif d.has("ready"):
			mp.complete_auth(id)
	var server := ENetMultiplayerPeer.new()
	server.create_server(port, 1)
	mp.multiplayer_peer = server
	return mp


## A raw SceneMultiplayer joiner (no NetSession, no tuning) with the bare handshake.
func _raw_joiner(branch_name: String, port: int, player_name: String) -> SceneMultiplayer:
	var mp := _branch(branch_name, false).multiplayer as SceneMultiplayer
	mp.auth_callback = func(_id: int, data: PackedByteArray) -> void:
		var d: Dictionary = bytes_to_var(data)
		if d.has("phase"):
			mp.send_auth(1, var_to_bytes({"ready": true}))
			mp.complete_auth(1)
	mp.peer_authenticating.connect(func(_id: int) -> void:
		mp.send_auth(1, var_to_bytes({"version": GameVersion.current(), "name": player_name})))
	var client := ENetMultiplayerPeer.new()
	client.create_client("127.0.0.1", port)
	mp.multiplayer_peer = client
	return mp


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
		var mp := b.multiplayer as SceneMultiplayer
		mp.multiplayer_peer.close()
		mp.auth_callback = Callable()  # the raw sides' lambdas hold their SceneMultiplayer
		for c: Dictionary in mp.peer_authenticating.get_connections():
			mp.peer_authenticating.disconnect(c["callable"] as Callable)
		b.queue_free()
	await get_tree().process_frame


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):  # PASS lines only on request: printing is slow
		print(("PASS " if ok else "FAIL ") + what)
	_failed += 0 if ok else 1
