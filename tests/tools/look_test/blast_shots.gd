extends "res://tests/tools/look_test/trail_shots.gd"
## Clips of the grenade's blast (BlastFx) on the small map at 1920x1080: beside a player it goes off next
## to, the same at dusk, and from your own eyes with a player right behind it (how long it hides them).
##   tools/run_background.sh res://tests/tools/look_test/blast_shots.tscn --fixed-fps 60 -- --out=<dir> [--every=1]
## `--only=cost` (no --fixed-fps) instead prints what six blasts in one frame, filling the view, cost.

var _every: int = 1


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
		elif a.begins_with("--every="):
			_every = int(a.trim_prefix("--every="))
		elif a.begins_with("--only="):
			_only = a.trim_prefix("--only=").split(",")
	get_window().size = Vector2i(1920, 1080)
	var arena: Node3D = ARENA.instantiate() as Node3D
	add_child(arena)
	var tod := arena.get_node(^"TimeOfDay") as ArenaTimeOfDay
	tod.use_preset("day")
	_cam = Camera3D.new()
	_cam.far = 600.0
	add_child(_cam)
	_cam.make_current()
	for i: int in 30:
		await get_tree().process_frame
	_find_lane()
	if _only == PackedStringArray(["cost"]):
		await _cost()
		get_tree().quit()
		return
	var other: Player = await _player(false, "ar", _at(1.9, 0, 10.4), _yaw + PI)
	var me: Player = await _player(true, "gl", _at(0, 0, 2.0), _yaw)
	_cam.make_current()
	_cam.fov = 60.0
	_cam.look_at_from_position(_at(2.6, 1.7, 3.4), _at(0.2, 1.5, 10.0))
	await _shot("side", _at(0.0, 2.2, 1.0), _at(0.0, 0.1, 10.0))
	tod.use_preset("dusk")
	await _shot("dusk", _at(0.0, 2.2, 1.0), _at(0.0, 0.1, 10.0))
	tod.use_preset("day")
	_put(other, _at(0.25, 0, 12.2), _yaw + PI)  # right behind it, seen from your eyes
	me.head.camera.make_current()
	await _shot("behind", Vector3.INF, Vector3.ZERO)
	other.queue_free()
	me.queue_free()
	get_tree().quit()


## One grenade from `from` to `to` (INF: fired down the middle of your view), and its blast.
func _shot(called: String, from: Vector3, to: Vector3) -> void:
	_dir = "%s/%s" % [_out, called]
	DirAccess.make_dir_recursive_absolute(_dir)
	_n = 0
	for i: int in 40:
		await get_tree().process_frame
	var speed: float = 25.0
	var start: Vector3 = from
	var vel: Vector3
	if from == Vector3.INF:
		start = _at(0.15, 1.5, 2.6)
		to = _at(0.0, 0.1, 10.0)
		vel = (to - start) / (8.0 / speed) + Vector3.UP * 0.5 * 9.8 * 8.0 / speed
	else:
		var t: float = from.distance_to(to) / speed
		vel = (to - from) / t + Vector3.UP * 0.5 * 9.8 * t
	var g := Grenade.new()
	g.setup(1, 2, start, vel, 0)
	add_child(g)
	var fx: BlastFx
	var left: int = 170
	var i: int = 0
	while left > 0:
		if fx == null and g.step(_cam.get_world_3d().direct_space_state, DT):
			seed(11)
			fx = BlastFx.at(_cam.get_world_3d().direct_space_state, g.pos, 2.25)
			fx.set_process(false)
			add_child(fx)
			g.queue_free()
		elif fx != null:
			fx.step(DT)
			left -= 1
		await get_tree().process_frame
		if i % _every == 0:
			await _keep()
		i += 1
	fx.queue_free()


## Six blasts in the same frame, 5 to 11 m ahead, over and over, with rounds of none in between.
func _cost() -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	var vp: RID = get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	_cam.fov = 75.0
	_cam.look_at_from_position(_at(0, 1.6, 0), _at(0, 1.2, 8.0))
	var keep := Decal.new()  # as Effects does
	keep.texture_albedo = BlastFx.scorch_texture()
	keep.visible = false
	add_child(keep)
	var frames: Array[PackedFloat32Array] = [[], []]
	var gpu: Array[PackedFloat32Array] = [[], []]
	var worst: Array[PackedFloat32Array] = [[], []]
	var made: PackedFloat32Array = []
	for turn: int in 24:
		var on: int = turn % 2
		var t0: int = Time.get_ticks_usec()
		if on == 1:
			for k: int in 6:
				add_child(BlastFx.at(_cam.get_world_3d().direct_space_state, _at(float(k % 3) * 2.4 - 2.4, 0.1, 5.0 + 3.0 * floorf(k / 3.0)), 2.25))
			made.append((Time.get_ticks_usec() - t0) / 6000.0)
		var last: int = t0
		var top: float = 0.0
		while Time.get_ticks_usec() - t0 < 700000:
			await get_tree().process_frame
			var now: int = Time.get_ticks_usec()
			top = maxf(top, (now - last) / 1000.0)
			if now - t0 < 350000:
				frames[on].append((now - last) / 1000.0)
				gpu[on].append(RenderingServer.viewport_get_measured_render_time_gpu(vp))
			last = now
		if turn > 1:  # the first round compiles shaders (the map warm-up does in a match)
			worst[on].append(top)
		get_tree().call_group(Effects.G_BLAST, &"queue_free")
		await get_tree().create_timer(0.2).timeout
	print("COST 6 blasts: frame %.2f ms without, %.2f ms with; GPU %.2f / %.2f ms; worst frame %.2f / %.2f ms; making one %.2f ms" % [
			_median(frames[0]), _median(frames[1]), _median(gpu[0]), _median(gpu[1]), _median(worst[0]), _median(worst[1]), _median(made)])
