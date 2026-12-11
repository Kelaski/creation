class_name RobotSwarm
extends Node3D
## Scrapyard's robots on the network (docs/decisions/2026-12-07-scrapyard-mode.md, "Who runs the
## robots"). The server owns them: it moves every Robot each physics frame and sends all of them as
## one unreliable snapshot SEND_HZ times a second; spawns and deaths go out reliably. Players'
## games only show RobotView puppets, interpolated INTERP_DELAY behind the newest snapshot.
## Entirely outside netfox rollback: nothing here is rewound or predicted.
## Must sit at the same node path on every game so its RPCs arrive.

## A robot appeared (every game; on players' games once its view exists).
signal robot_spawned(id: int)
## A robot died (every game). killer: the peer id that killed it, 0 for none.
signal robot_died(id: int, killer: int, pos: Vector3)

## A robot is seen to begin something (Robot.Act: sneaking, revving up...; players' games).
signal robot_acted(id: int, act: int, pos: Vector3)

const PILE_RADIUS: float = 2.0  ## m, flat: climbers this close on one wall make a pile
const PILE_FACING: float = 0.7  ## their walls face the same way (normals' dot)
const PILE_STEP: float = 0.25  ## of the climb speed, per climber below
const PILE_MAX: int = 4  ## climbers below that count
const SEND_HZ: float = 20.0
## Server: each robot's snapshots are kept this long (s), for shots resolved as the shooter saw them:
## read back the way the views blend them, so the server finds a limb where the shooter saw it.
const HISTORY_S: float = 0.6
## Views show the robots this long behind the newest snapshot (s): two snapshots of slack.
const INTERP_DELAY: float = 0.1
## How fast the views follow a change of the other players' blending buffer (s per s).
const BUFFER_EASE: float = 0.1
## Draws every robot's hit shapes over it, in games run from the editor or a debug build only (they
## show through walls).
const HIT_SHAPES_KEY: Key = KEY_F4
## The kinds by id, as spawns name them.
const KINDS: Dictionary[StringName, RobotKind] = {
	&"standard": preload("res://modes/scrapyard/standard.tres"),
	&"heavy": preload("res://modes/scrapyard/heavy.tres"),
	&"runner": preload("res://modes/scrapyard/runner.tres"),
}

## Server: the routes robots walk (null: straight at their targets).
var nav: ScrapyardNav
## Server: robots move only while this is on (the match turns it off between runs).
var running: bool = true
## Server: replaceable clock (s) for the snapshots' stamps.
var server_time: Callable = func() -> float: return Time.get_ticks_usec() / 1000000.0
## Players' games: replaceable clock (s) the views are timed by.
## Server: draw the robots here too (a host who plays; off on a server with no player). Its views
## are fed the bodies each step and shown INTERP_DELAY behind, as a joiner's are.
var draws_own: bool = false
var local_time: Callable = func() -> float: return Time.get_ticks_usec() / 1000000.0

var _robots: Dictionary[int, Robot] = {}
var _history: Dictionary[int, Array] = {}  ## server: robot id -> [[time, feet, yaw, pose], ...], oldest first
var _views: Dictionary[int, RobotView] = {}
var _next_id: int = 1
var _send_t: float = 0.0
var _clock_offset: float = 0.0  ## players' games: server time minus local time
var _clock_known: bool = false
var _draw_hit_shapes: bool = false
var _buffer: float = 0.0  ## s the other players are drawn back here (RemoteView), eased
var _bodies: Node3D
var _view_root: Node3D


func _ready() -> void:
	_bodies = Node3D.new()
	_bodies.name = "Bodies"
	add_child(_bodies)
	_view_root = Node3D.new()
	_view_root.name = "Views"
	add_child(_view_root)


func _is_server() -> bool:
	return multiplayer.multiplayer_peer == null or multiplayer.is_server()


# --- server -----------------------------------------------------------------------------------

## Server: a new robot of `kind_id` at `at`, told to every game.
func spawn(kind_id: StringName, at: Vector3) -> Robot:
	var k: RobotKind = KINDS.get(kind_id, KINDS[&"standard"])
	var r: Robot = Robot.create(k, nav)
	r.doors = DoorSystem.find(get_tree())
	r.id = _next_id
	_next_id += 1
	r.name = "R%d" % r.id
	_bodies.add_child(r)
	r.global_position = at
	r.target = at
	_robots[r.id] = r
	if draws_own:
		_clock_offset = 0.0
		_clock_known = true
		_add_view(r.id, k.id, at, false)
	if multiplayer.multiplayer_peer != null:
		_ev_spawn.rpc(r.id, String(k.id), at)
	robot_spawned.emit(r.id)
	return r


## Server: removes robot `id` (killed by peer `killer`, 0 for none) on every game.
func kill(id: int, killer: int = 0) -> void:
	var r: Robot = _robots.get(id)
	if r == null:
		return
	var at: Vector3 = r.global_position
	_robots.erase(id)
	_history.erase(id)
	_bodies.remove_child(r)
	r.queue_free()
	_remove_view(id)
	if multiplayer.multiplayer_peer != null:
		_ev_died.rpc(id, killer, at)
	robot_died.emit(id, killer, at)


## Server: removes every robot (no killer).
func clear() -> void:
	for id: int in _robots.keys():
		kill(id, 0)


func robot(id: int) -> Robot:
	return _robots.get(id)


func robots() -> Array[Robot]:
	var out: Array[Robot] = []
	out.assign(_robots.values())
	return out


func alive_count() -> int:
	return _robots.size()


## Server: a joiner's game gets every robot alive now (then the snapshots).
func send_snapshot_to(peer: int) -> void:
	var ids: PackedInt32Array = PackedInt32Array()
	var kinds: PackedStringArray = PackedStringArray()
	var at: PackedVector3Array = PackedVector3Array()
	for r: Robot in _robots.values():
		ids.append(r.id)
		kinds.append(String(r.kind.id))
		at.append(r.global_position)
	_ev_all.rpc_id(peer, ids, kinds, at)


## Server, each step: robots climbing the same stretch of wall make a pile (the decision's
## "Stacking": behavior, not bodies standing on each other). Each climbs PILE_STEP of its climb
## speed faster for every climber below it within PILE_RADIUS (flat) on a wall facing the same way,
## up to PILE_MAX of them. Everyone else's bonus is 0.
static func pile(robots: Array) -> void:
	for r: Robot in robots:
		r.climb_bonus = 0.0
		var n: Vector3 = r.wall_normal()
		if n == Vector3.ZERO:
			continue
		var below: int = 0
		for o: Robot in robots:
			if o == r or o.position.y >= r.position.y:
				continue
			var on: Vector3 = o.wall_normal()
			var d: Vector2 = Vector2(o.position.x - r.position.x, o.position.z - r.position.z)
			if on != Vector3.ZERO and on.dot(n) > PILE_FACING and d.length() < PILE_RADIUS:
				below += 1
		r.climb_bonus = r.kind.climb_speed * PILE_STEP * mini(below, PILE_MAX)


func _physics_process(delta: float) -> void:
	if not _is_server() or _robots.is_empty():
		return
	if running:
		pile(_robots.values())
		for r: Robot in _robots.values():
			r.tick(delta)
	for r: Robot in _robots.values():
		r.advance_pose(delta)
	_send_t += delta
	if _send_t >= 1.0 / SEND_HZ:
		_send_t = fmod(_send_t, 1.0 / SEND_HZ)
		_record()
		if draws_own:
			var now: float = local_time.call()
			for r: Robot in _robots.values():
				var v: RobotView = _views.get(r.id)
				if v != null:
					v.push(now, r.global_position, r.rotation.y, r.state_byte(), r.pose)
		if multiplayer.multiplayer_peer != null and not multiplayer.get_peers().is_empty():
			var snap: Array = snapshot()
			_ev_snap.rpc(snap[0], snap[1], snap[2], snap[3], snap[4])


## Server: the robots as they go out in this snapshot, into the history.
func _record() -> void:
	var now: float = server_time.call() as float
	for id: int in _robots:
		var h: Array = _history.get(id, [])
		h.append([now, _robots[id].global_position, _robots[id].rotation.y, _robots[id].pose])
		while h.size() > 2 and float(h[0][0]) < now - HISTORY_S:
			h.pop_front()
		_history[id] = h


## Server: robot `id` as it was `ago` seconds back: [feet, yaw, pose (RobotPose)]. Its oldest kept
## moment at most; as it is now without history; [] for no such robot.
func state_ago(id: int, ago: float) -> Array:
	var r: Robot = _robots.get(id)
	if r == null:
		return []
	var h: Array = _history.get(id, [])
	var now: float = server_time.call() as float
	var t: float = now - ago
	var after: Array = [now, r.global_position, r.rotation.y, r.pose]
	if ago <= 0.0:
		return after.slice(1)
	for i: int in range(h.size() - 1, -1, -1):
		var before: Array = h[i]
		if float(before[0]) <= t:
			var w: float = (t - float(before[0])) / maxf(float(after[0]) - float(before[0]), 0.0001)
			return [(before[1] as Vector3).lerp(after[1] as Vector3, w),
					lerp_angle(float(before[2]), float(after[2]), w),
					RobotPose.blend(before[3] as Vector4, after[3] as Vector4, w)]
		after = before
	return after.slice(1)


## The snapshot the server sends now: [time, ids, (x, y, z, yaw) per robot, Robot.state_byte per robot,
## packed pose per robot (RobotPose.BYTES each)].
func snapshot() -> Array:
	var ids: PackedInt32Array = PackedInt32Array()
	var xyzw: PackedFloat32Array = PackedFloat32Array()
	var states: PackedByteArray = PackedByteArray()
	var poses: PackedByteArray = PackedByteArray()
	for r: Robot in _robots.values():
		ids.append(r.id)
		var p: Vector3 = r.global_position
		xyzw.append_array([p.x, p.y, p.z, r.rotation.y])
		states.append(r.state_byte())
		poses.append_array(RobotPose.pack(r.pose))
	return [server_time.call() as float, ids, xyzw, states, poses]


# --- players' games ---------------------------------------------------------------------------

func view(id: int) -> RobotView:
	return _views.get(id)


func view_count() -> int:
	return _views.size()


## Players' games: a snapshot in (also called directly by tests).
func apply_snapshot(t: float, ids: PackedInt32Array, xyzw: PackedFloat32Array, states: PackedByteArray, poses: PackedByteArray) -> void:
	var offset: float = t - (local_time.call() as float)
	if not _clock_known or offset > _clock_offset:
		_clock_offset = offset  # the quickest packet yet: the best estimate of the server's clock
		_clock_known = true
	else:
		_clock_offset = lerpf(_clock_offset, offset, 0.02)  # drift down slowly as delays grow
	for i: int in ids.size():
		var v: RobotView = _views.get(ids[i])
		if v != null:
			v.push(t, Vector3(xyzw[i * 4], xyzw[i * 4 + 1], xyzw[i * 4 + 2]), xyzw[i * 4 + 3], states[i], RobotPose.unpack(poses, i))


## The server time the views show now: INTERP_DELAY back, and as much further as the other players
## are drawn (RemoteView's buffer). A shot reports the tick those players were seen at, and the
## server rewinds robots by the same tick, so both must be shown for the same moment.
func render_time() -> float:
	return (local_time.call() as float) + _clock_offset - INTERP_DELAY - _buffer


## Each frame: the views' extra delay follows RemoteView's buffer (none while nobody else is drawn).
func ease_buffer(delta: float) -> void:
	var want: float = RemoteView.buffer_ticks / float(NetworkTime.tickrate) if RemoteView.shown_tick >= 0.0 else 0.0
	_buffer = move_toward(_buffer, want, BUFFER_EASE * delta)


func _unhandled_key_input(event: InputEvent) -> void:
	var k: InputEventKey = event as InputEventKey
	if k == null or not k.pressed or k.echo or k.keycode != HIT_SHAPES_KEY or not OS.is_debug_build():
		return
	_draw_hit_shapes = not _draw_hit_shapes
	for v: RobotView in _views.values():
		v.show_hit_shapes(_draw_hit_shapes)


func _process(delta: float) -> void:
	ease_buffer(delta)
	if _views.is_empty() or not _clock_known:
		return
	var rt: float = render_time()
	for v: RobotView in _views.values():
		v.show_at(rt)


func _add_view(id: int, kind_id: StringName, at: Vector3, announce: bool = true) -> void:
	if _views.has(id):
		return
	var v: RobotView = RobotView.create(KINDS.get(kind_id, KINDS[&"standard"]))
	v.name = "V%d" % id
	_view_root.add_child(v)
	v.acted.connect(func(act: int) -> void: robot_acted.emit(id, act, v.global_position))
	v.global_position = at
	_views[id] = v
	if _draw_hit_shapes:
		v.show_hit_shapes(true)
	if announce:
		robot_spawned.emit(id)


func _remove_view(id: int) -> void:
	var v: RobotView = _views.get(id)
	if v != null:
		_views.erase(id)
		v.queue_free()


@rpc("authority", "call_remote", "reliable")
func _ev_spawn(id: int, kind_id: String, at: Vector3) -> void:
	_add_view(id, StringName(kind_id), at)


@rpc("authority", "call_remote", "reliable")
func _ev_died(id: int, killer: int, at: Vector3) -> void:
	_remove_view(id)
	robot_died.emit(id, killer, at)


@rpc("authority", "call_remote", "reliable")
func _ev_all(ids: PackedInt32Array, kinds: PackedStringArray, at: PackedVector3Array) -> void:
	for id: int in _views.keys():
		if not id in ids:
			_remove_view(id)
	for i: int in ids.size():
		_add_view(ids[i], StringName(kinds[i]), at[i])


@rpc("authority", "call_remote", "unreliable_ordered")
func _ev_snap(t: float, ids: PackedInt32Array, xyzw: PackedFloat32Array, states: PackedByteArray, poses: PackedByteArray) -> void:
	apply_snapshot(t, ids, xyzw, states, poses)
