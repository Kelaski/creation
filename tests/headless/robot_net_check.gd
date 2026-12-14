extends Node
## RobotSwarm over the network (docs/decisions/2026-12-07-scrapyard-mode.md, "Who runs the
## robots"): a server and two players' games in this process over local ENet, each with its own
## RobotSwarm at the same path. The server moves robots; the first game sees each spawn, follows it
## from 20 Hz snapshots (interpolated, close behind the server), and drops it when it dies. The
## second game joins after the spawns and gets every robot alive. Plus RobotView's interpolation.
##   tests/tools/run_headless.sh robot_net_check  (real time: ENet)

const PORT: int = 27337  ## its own: checks run side by side (lobby_check has 27331)

var _failed: int = 0
var _server_mp := SceneMultiplayer.new()
var _a_mp := SceneMultiplayer.new()
var _b_mp := SceneMultiplayer.new()


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _until(cond: Callable, seconds: float = 5.0) -> bool:
	var end: int = Time.get_ticks_msec() + int(seconds * 1000.0)
	while not cond.call() and Time.get_ticks_msec() < end:
		await get_tree().process_frame
	return cond.call()


func _branch(branch_name: String, mp: SceneMultiplayer) -> RobotSwarm:
	var root: Node3D = Node3D.new()
	root.name = branch_name
	add_child(root)
	var swarm: RobotSwarm = RobotSwarm.new()
	swarm.name = "Swarm"
	root.add_child(swarm)
	get_tree().set_multiplayer(mp, root.get_path())
	return swarm


func _ready() -> void:
	get_tree().create_timer(60.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	_interpolation()
	await _network()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(0 if _failed == 0 else 1)


func _interpolation() -> void:
	var v: RobotView = RobotView.create(RobotSwarm.KINDS[&"standard"])
	_check(v.sample(1.0).is_empty(), "view: nothing to show before a snapshot")
	v.push(1.0, Vector3(0, 0, 0), 0.0, Robot.Move.WALK, Vector4(6.0, 0.2, 0.0, 0.0))
	v.push(1.05, Vector3(1, 0, 0), 0.0, Robot.Move.WALK, Vector4(0.4, 0.6, 1.0, -1.0))
	v.push(1.04, Vector3(9, 9, 9), 0.0, Robot.Move.WALK, Vector4.ZERO)
	_check((v.sample(1.025)[0] as Vector3).is_equal_approx(Vector3(0.5, 0, 0)), "view: halfway between two snapshots (%s)" % v.sample(1.025)[0])
	var mid: Vector4 = v.sample(1.025)[3]
	_check(absf(angle_difference(mid.x, 0.06)) < 0.12 and is_equal_approx(mid.y, 0.4) and is_equal_approx(mid.z, 0.5) and is_equal_approx(mid.w, -0.5), "view: ...and its pose, the stride going on past a full turn (%s)" % mid)
	for p: Vector4 in [Vector4(4.0, 0.7, 0.25, 0.0), Vector4(2.0, 0.6, -1.0, 1.0), Vector4(5.0, 0.3, -0.5, -0.75)]:
		var wire: Vector4 = RobotPose.unpack(RobotPose.pack(Vector4(1, 0.1, 0, 0)) + RobotPose.pack(p), 1)
		_check((wire - p).length() < 0.03, "view: a pose survives the snapshot's packing (%s)" % wire)
	_check(RobotPose.unpack(RobotPose.pack(Vector4.ZERO), 0) == Vector4.ZERO, "view: ...and standing is exactly standing")
	_check((v.sample(0.5)[0] as Vector3).is_equal_approx(Vector3.ZERO), "view: before the first, the first")
	_check((v.sample(1.10)[0] as Vector3).is_equal_approx(Vector3(2, 0, 0)), "view: past the newest, a short extrapolation (%s)" % v.sample(1.10)[0])
	# Other players are drawn a blending buffer back, and a shot's view tick (what the server rewinds
	# robots by) includes it: robots are drawn back by the same, or limbs would be tested off.
	var sw: RobotSwarm = RobotSwarm.new()
	sw.local_time = func() -> float: return 10.0
	var alone: float = sw.render_time()
	var shown: float = RemoteView.shown_tick
	var buffer: float = RemoteView.buffer_ticks
	RemoteView.shown_tick = 100.0
	RemoteView.buffer_ticks = 0.05 * NetworkTime.tickrate
	for i: int in 60:
		sw.ease_buffer(1.0 / 60.0)
	_check(is_equal_approx(alone - sw.render_time(), 0.05), "view: robots are drawn the players' buffer further back (%.3f s)" % (alone - sw.render_time()))
	RemoteView.shown_tick = -1.0
	for i: int in 60:
		sw.ease_buffer(1.0 / 60.0)
	_check(is_equal_approx(sw.render_time(), alone), "view: ...and not with nobody else in the match")
	RemoteView.shown_tick = shown
	RemoteView.buffer_ticks = buffer
	sw.free()
	_check((v.sample(5.0)[0] as Vector3).is_equal_approx(Vector3(4, 0, 0)), "view: extrapolation stops after %.2f s (%s)" % [RobotView.EXTRAPOLATE_S, v.sample(5.0)[0]])
	v.free()


func _network() -> void:
	var server: RobotSwarm = _branch("Server", _server_mp)
	var a: RobotSwarm = _branch("A", _a_mp)
	var b: RobotSwarm = _branch("B", _b_mp)
	var ground: StaticBody3D = StaticBody3D.new()
	ground.collision_layer = Motor.L_SOLID
	var shape: CollisionShape3D = CollisionShape3D.new()
	var box: BoxShape3D = BoxShape3D.new()
	box.size = Vector3(200, 1, 200)
	shape.shape = box
	ground.add_child(shape)
	add_child(ground)
	ground.position = Vector3(0, -0.5, 0)

	var host: ENetMultiplayerPeer = ENetMultiplayerPeer.new()
	_check(host.create_server(PORT, 8) == OK, "server listens")
	_server_mp.multiplayer_peer = host
	var ca: ENetMultiplayerPeer = ENetMultiplayerPeer.new()
	ca.create_client("127.0.0.1", PORT)
	_a_mp.multiplayer_peer = ca
	_check(await _until(func() -> bool: return _server_mp.get_peers().size() == 1 and ca.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED), "game A connects")

	var spawned: Array[int] = []
	a.robot_spawned.connect(func(id: int) -> void: spawned.append(id))
	var died: Array[int] = []
	a.robot_died.connect(func(id: int, _k: int, _p: Vector3) -> void: died.append(id))
	var r1: Robot = server.spawn(&"standard", Vector3(0, 0.05, 0))
	var r2: Robot = server.spawn(&"runner", Vector3(5, 0.05, 0))
	var r3: Robot = server.spawn(&"heavy", Vector3(-5, 0.05, 0))
	_check(await _until(func() -> bool: return a.view_count() == 3), "A: a view for each of 3 spawns (%d)" % a.view_count())
	_check(spawned == [r1.id, r2.id, r3.id], "A: spawns arrive in order, same ids (%s)" % [spawned])
	_check(server.view_count() == 0, "server: no views of its own")
	_check(a.view(r2.id) != null and a.view(r2.id).kind.id == &"runner", "A: the runner is shown as a runner")

	r1.target = Vector3(0, 0, 30)
	r2.target = Vector3(30, 0, 0)
	await get_tree().create_timer(1.5).timeout
	var v1: RobotView = a.view(r1.id)
	var lag: float = v1.global_position.distance_to(r1.global_position)
	_check(r1.global_position.z > 4.0, "server: robot 1 walks (z %.1f)" % r1.global_position.z)
	_check(lag < r1.kind.speed * (RobotSwarm.INTERP_DELAY + 0.1) + 0.3, "A: its view follows close behind (%.2f m back)" % lag)
	_check(v1.global_position.z > 3.0, "A: the view moved too (z %.1f)" % v1.global_position.z)
	_check(absf(v1.rotation.y - r1.rotation.y) < 0.2, "A: facing the way it walks (%.2f / %.2f)" % [v1.rotation.y, r1.rotation.y])

	# The legs the player sees are the legs the server tests shots against, at the moment shown.
	var ago: float = (Time.get_ticks_usec() / 1000000.0) - a.render_time()
	v1.show_at(a.render_time())
	var was: Array = server.state_ago(r1.id, ago)
	var leg: Transform3D = RobotHitboxes.part_transform(r1.kind, "LegL", was[0] as Vector3, float(was[1]), was[2] as Vector4)
	var tip: Vector3 = Vector3(0, -0.5, 0)
	var off: float = (leg * tip).distance_to(v1.part("LegL").global_transform * tip)
	_check((was[2] as Vector4).y > 0.5 and absf(v1.part("LegL").rotation.x) + absf(v1.part("ArmL").rotation.x + 0.4) > 0.0, "A: its stride arrives (%s)" % was[2])
	_check(off < 0.08, "A: a foot is shown where the server's shape of it was (%.1f cm)" % (off * 100.0))

	# What a runner is up to arrives too, with its pose.
	var told: Array[int] = []
	a.robot_acted.connect(func(id: int, act: int, _at: Vector3) -> void:
		if id == r2.id:
			told.append(act))
	r2.flank.begin()
	r2.target = r2.global_position + Vector3(30, 0, 0)
	_check(await _until(func() -> bool: return a.view(r2.id).act == Robot.Act.SNEAK and a.view(r2.id).part("LegL").rotation.x > 0.1), "A: a sneaking runner is shown sneaking")
	await get_tree().create_timer(0.3).timeout
	var head: float = a.view(r2.id).part("Head").global_position.y - a.view(r2.id).global_position.y
	_check(head < 0.97, "A: ...bent over (its neck at %.2f m)" % head)
	_check(is_equal_approx(a.view(r2.id).part("Head").get_parent_node_3d().global_rotation.z, 0.0), "A: ...and not leaning sideways")
	r2.flank.hurt()
	_check(await _until(func() -> bool: return a.view(r2.id).act == Robot.Act.REV), "A: then revving up")
	_check(await _until(func() -> bool: return a.view(r2.id).act == Robot.Act.SPRINT), "A: then sprinting")
	_check(told == [Robot.Act.SNEAK, Robot.Act.REV, Robot.Act.SPRINT], "A: told of each once, in order (%s)" % [told])

	var most: Array[float] = [0.0]  # the most it is shown leaning sideways
	var model: Node3D = a.view(r2.id).get_node(^"Model") as Node3D
	r2.dodge.shot(r2, r2.global_position - Vector3(20, 0, 0))
	_check(r2.act() == Robot.Act.SIDESTEP, "server: shot from 20 m, the runner jumps aside")
	_check(await _until(func() -> bool:
		most[0] = maxf(most[0], absf(model.rotation.z))
		return most[0] > 0.2 and told.has(Robot.Act.SIDESTEP)), "A: ...and is shown leaning into it (%.2f rad)" % most[0])

	var cb: ENetMultiplayerPeer = ENetMultiplayerPeer.new()
	cb.create_client("127.0.0.1", PORT)
	_b_mp.multiplayer_peer = cb
	_check(await _until(func() -> bool: return _server_mp.get_peers().size() == 2 and cb.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED), "game B joins late")
	server.send_snapshot_to(_b_mp.get_unique_id())
	_check(await _until(func() -> bool: return b.view_count() == 3), "B: every robot alive arrives (%d)" % b.view_count())
	_check(await _until(func() -> bool: return b.view(r1.id).global_position.distance_to(r1.global_position) < 1.5), "B: and follows the snapshots")

	var gone: int = r2.id
	server.kill(gone, 7)
	_check(await _until(func() -> bool: return a.view(gone) == null and b.view(gone) == null), "a death removes the view on both games")
	_check(died == [gone], "A: robot_died for it (%s)" % [died])
	_check(server.alive_count() == 2, "server: 2 left")
	server.clear()
	_check(await _until(func() -> bool: return a.view_count() == 0 and b.view_count() == 0), "clear removes every view")

	# A host who also plays (draws_own) draws its own robots, INTERP_DELAY behind the bodies as
	# a joiner does (the lag compensation's rewind assumes it).
	server.draws_own = true
	var r4: Robot = server.spawn(&"standard", Vector3(0, 0.05, 0))
	_check(server.view(r4.id) != null, "a playing host: a view of its own")
	r4.target = Vector3(0, 0, 30)
	await get_tree().create_timer(1.5).timeout
	var v4: RobotView = server.view(r4.id)
	var lag4: float = v4.global_position.distance_to(r4.global_position) if v4 != null else INF
	_check(v4 != null and v4.global_position.z > 3.0 and lag4 < r4.kind.speed * (RobotSwarm.INTERP_DELAY + 0.05) + 0.3,
			"a playing host: the view follows the body (%.2f m back)" % lag4)
	server.kill(r4.id, 0)
	_check(server.view_count() == 0, "a playing host: a death removes its view")
	ca.close()
	cb.close()
	host.close()
