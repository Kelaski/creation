extends Node
## Pictures of the motion trails (docs/decisions/2026-12-18-motion-trails.md): your own bat swing,
## another player's swing and dash, Warp and a grenade, at 1920x1080 on the small map. Every frame of
## every move goes to <out>/<move>/NNN.jpg. Run with a fixed clock:
##   tools/run_background.sh res://tests/tools/look_test/trail_shots.tscn --fixed-fps 60 -- --out=<dir> [--only=view,swing,warp,grenade]
## `--only=cost` (no --fixed-fps) instead prints what eight players swinging at once cost a frame, with
## the trails and without.

const PLAYER: PackedScene = preload("res://player/player.tscn")
const ARENA: PackedScene = preload("res://maps/arena_small_01.tscn")
const BLUE: Color = Color(0.2, 0.5, 1.0)
const DT: float = 1.0 / 60.0

var _out: String = "user://trail_shots"
var _only: PackedStringArray = ["view", "swing", "warp", "grenade"]
var _cam: Camera3D
var _start: Vector3 = Vector3.ZERO  ## a clear stretch of street...
var _yaw: float = 0.0  ## ...and the way along it
var _dir: String = ""
var _n: int = 0


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
		elif a.begins_with("--only="):
			_only = a.trim_prefix("--only=").split(",")
	get_window().size = Vector2i(1920, 1080)
	var arena: Node3D = ARENA.instantiate() as Node3D
	add_child(arena)
	(arena.get_node(^"TimeOfDay") as ArenaTimeOfDay).use_preset("day")
	_cam = Camera3D.new()
	_cam.far = 600.0
	add_child(_cam)
	_cam.make_current()
	for i: int in 30:
		await get_tree().process_frame
	_find_lane()
	for move: String in _only:
		_dir = "%s/%s" % [_out, move]
		if move != "cost":
			DirAccess.make_dir_recursive_absolute(_dir)
		_n = 0
		await call("_" + move)
		print("done ", move)
	get_tree().quit()


## The clearest stretch: as much room as there is for a run, 3 m to its left and a camera to its right, nearest the square.
func _find_lane() -> void:
	var space: PhysicsDirectSpaceState3D = _cam.get_world_3d().direct_space_state
	var q := PhysicsShapeQueryParameters3D.new()
	var box := BoxShape3D.new()
	q.shape = box
	q.collision_mask = Combat.MASK_WALLS
	for room: Vector2 in [Vector2(10, 19), Vector2(9, 17), Vector2(8.5, 15), Vector2(8, 13), Vector2(7.5, 12), Vector2(7, 11)]:
		box.size = Vector3(room.x, 1.5, room.y)
		var best: float = INF
		for turn: int in 8:
			var b := Basis(Vector3.UP, PI * 0.25 * turn)
			for x: int in range(-34, 35):
				for z: int in range(-34, 35):
					var at := Vector3(x, 0.05, z)
					var away: float = (at + b * Vector3(0, 0, -8)).length()
					if away >= best:
						continue
					q.transform = Transform3D(b, at + b * Vector3(room.x * 0.5 - 3.0, 1.15, 1.0 - room.y * 0.5))
					if not space.intersect_shape(q, 1).is_empty():
						continue
					var flat: bool = true
					var low: float = INF
					var top: float = -INF
					for k: int in 8:
						var p: Vector3 = at + b * Vector3(0, 0, -room.y / 8.0 * k)
						var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * 2.0, p + Vector3.DOWN, 0xFFFFFFFF))
						flat = flat and not hit.is_empty() and absf((hit.position as Vector3).y) < 0.3
						low = minf(low, (hit.position as Vector3).y if flat else 0.0)
						top = maxf(top, (hit.position as Vector3).y if flat else 9.0)
					if flat and top - low < 0.04:
						best = away
						_start = Vector3(at.x, top + 0.01, at.z)
						_yaw = PI * 0.25 * turn
		if best < INF:
			print("lane ", _start, " yaw ", rad_to_deg(_yaw), " room ", room)
			return


## A point `right`, `up`, `ahead` of the start, along the lane.
func _at(right: float, up: float, ahead: float) -> Vector3:
	return _start + Basis(Vector3.UP, _yaw) * Vector3(right, up, -ahead)


func _player(local: bool, weapon: String, at: Vector3, yaw: float) -> Player:
	var p: Player = PLAYER.instantiate() as Player
	p.get_node(^"PlayerInput").set_multiplayer_authority(1 if local else 2)
	add_child(p)
	await get_tree().physics_frame
	p.set_physics_process(false)
	p.refresh_owner()
	p.remote_view.active = false
	p.remote_view.set_process(false)
	p.weapon.weapon_id = weapon
	p.visuals.set_color(BLUE)
	_put(p, at, yaw)
	for i: int in 70:  # drawn, held, settled
		await get_tree().process_frame
	return p


func _put(p: Player, at: Vector3, yaw: float, vel: Vector3 = Vector3.ZERO) -> void:
	p.global_position = at
	p.rotation.y = yaw
	p.input.yaw = yaw
	p.velocity = vel
	p.motor.hvel = Vector3(vel.x, 0.0, vel.z)


func _swing_now(p: Player) -> void:
	p.weapon.swing_t = 1.0
	p.weapon.fire_cd = 1.75
	p.weapon.shot_count += 1
	if p.input.is_local():
		p.view_model.on_fired()


func _keep() -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("%s/%03d.jpg" % [_dir, _n], 0.9)
	_n += 1


## Your own swing.
func _view() -> void:
	var p: Player = await _player(true, "bat", _start, _yaw)
	p.head.camera.make_current()
	for i: int in 50:
		if i == 6:
			_swing_now(p)
		if i >= 6:
			p.global_position += -p.global_basis.z * 5.0 * DT * maxf(0.0, 1.0 - float(i - 6) / 30.0)
		await get_tree().process_frame
		await _keep()
	p.queue_free()
	_cam.make_current()


## Another player running, swinging the bat and dashing past.
func _swing() -> void:
	var p: Player = await _player(false, "bat", _start, _yaw)
	var ahead: float = 0.0
	for i: int in 62:
		var v: float = 7.4 if i < 14 else lerpf(15.0, 8.0, clampf(float(i - 34) / 20.0, 0.0, 1.0))
		ahead += v * DT
		_put(p, _at(0, 0, ahead), _yaw, Basis(Vector3.UP, _yaw) * Vector3(0, 0, -v))
		p.motor.sprinting = i < 14
		if i == 14:
			_swing_now(p)
		_cam.fov = 60.0
		_cam.look_at_from_position(_at(4.4, 1.7, ahead + 1.2), _at(0, 1.0, ahead - 1.0))
		await get_tree().process_frame
		await _keep()
	p.queue_free()


func _warp() -> void:
	var p: Player = await _player(false, "ar", _start, _yaw)
	p.slots.active = load("res://abilities/active/warp.tres") as Ability
	_cam.fov = 70.0
	_cam.look_at_from_position(_at(4.2, 2.2, 12.6), _at(0, 0.8, 5.6))
	for i: int in 130:
		if i == 8:
			p.slots.active_use_count += 1
			p.global_position = _at(0, 0, 10.0)
		await get_tree().process_frame
		await _keep()
	p.queue_free()


## A grenade lobbed down the street, the camera riding beside it.
func _grenade() -> void:
	var g: Grenade = Grenade.new()
	g.setup(1, 2, _at(0.2, 1.5, 0.6), Basis(Vector3.UP, _yaw) * Vector3(0.0, 0.42, -1.0).normalized() * 25.0, 0)
	add_child(g)
	var b := Basis(Vector3.UP, _yaw)
	_cam.fov = 55.0
	for i: int in 60:
		g.step(g.get_world_3d().direct_space_state, DT)
		_cam.look_at_from_position(g.pos + b * Vector3(2.1, 0.35, -0.7), g.pos + b * Vector3(0.0, -0.1, 1.1))
		await get_tree().process_frame
		await _keep()
	g.queue_free()


## Eight players swinging at once, over and over, trails on and off by turns: the time one
## SwingTrail.update takes, and the whole frame's CPU and GPU time (medians).
func _cost() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	var vp: RID = get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	var ps: Array[Player] = []
	for k: int in 8:
		ps.append(await _player(false, "bat", _at(float(k % 4) * 1.2 - 1.8, 0, 3.0 + 2.0 * floorf(k / 4.0)), _yaw))
	_cam.fov = 70.0
	_cam.look_at_from_position(_at(0, 2.0, -1.5), _at(0, 1.0, 4.0))
	var frames: Array[PackedFloat32Array] = [[], []]
	var gpu: Array[PackedFloat32Array] = [[], []]
	var feed: PackedFloat32Array = []
	for turn: int in 24:
		var on: int = turn % 2
		for p: Player in ps:
			p.swing_trail.set_process(on == 1)
			_swing_now(p)
		var t0: int = Time.get_ticks_usec()
		var last: int = t0
		while Time.get_ticks_usec() - t0 < 900000:
			for p: Player in ps:
				p.global_position += p.global_basis * Vector3(0, 0, -1.0 if (turn / 2) % 2 == 0 else 1.0) * 6.0 * get_process_delta_time()
			await get_tree().process_frame
			var now: int = Time.get_ticks_usec()
			if now - t0 < 350000 and now - t0 > 20000:
				frames[on].append((now - last) / 1000.0)
				gpu[on].append(RenderingServer.viewport_get_measured_render_time_gpu(vp))
				if on == 1 and ps[0].swing_trail.busy():
					var f0: int = Time.get_ticks_usec()
					ps[0].swing_trail.update(0.002)
					feed.append(float(Time.get_ticks_usec() - f0))
			last = now
	print("COST 8 swings: frame %.2f ms without, %.2f ms with; GPU %.2f / %.2f ms; one standing update %.0f us; frames %d / %d" % [
			_median(frames[0]), _median(frames[1]), _median(gpu[0]), _median(gpu[1]), _median(feed), frames[0].size(), frames[1].size()])
	for p: Player in ps:
		p.queue_free()


func _median(a: PackedFloat32Array) -> float:
	a.sort()
	return a[a.size() / 2] if not a.is_empty() else -1.0
