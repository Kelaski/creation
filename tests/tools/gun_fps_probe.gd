extends MoveTestBase
## What the gun models cost to draw, on the small map at 1920x1080 with vsync off (a real GPU: run it
## on the PC). For each gun: you holding it and seven other players in view holding it too. Prints one
## "GUNFPS" line per gun and time of day: average frame time, slowest 1%, CPU and GPU render time,
## draw calls, primitives. Compare two commits by running it in a worktree of each, turn about:
##   tools/run_background.sh res://tests/tools/gun_fps_probe.tscn -- [--tod=day,night]

const ARENA: String = "res://maps/arena_small_01.tscn"
const SPOT: Vector3 = Vector3(15.0, 0.1, -1.0)  ## main street, facing the cinema
const LOOK: Vector3 = Vector3(20.8, 0.1, -8.0)
const GUNS: Array[String] = ["ar", "shotgun", "sniper", "gl", "bat"]
const SETTLE: int = 120
const SAMPLES: int = 600

var _tods: PackedStringArray = ["day"]


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--tod="):
			_tods = a.trim_prefix("--tod=").split(",")
	await _setup(280.0)
	get_tree().root.size = Vector2i(1920, 1080)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	for c: Node in get_children():
		if c != _p:
			c.queue_free()
	var arena: Node3D = (load(ARENA) as PackedScene).instantiate() as Node3D
	add_child(arena)
	var clock := arena.get_node(^"TimeOfDay") as ArenaTimeOfDay
	_p.set_physics_process(false)
	var ahead: Vector3 = (LOOK - SPOT).normalized()
	var side: Vector3 = ahead.cross(Vector3.UP)
	var yaw: float = atan2(-ahead.x, -ahead.z)
	_place(SPOT, Vector3.ZERO, yaw)
	_p.rotation.y = yaw
	_p.global_position = SPOT
	var others: Array[Player] = []
	for i: int in 7:
		var other: Player = PLAYER_SCENE.instantiate() as Player
		add_child(other)
		await get_tree().physics_frame
		other.set_physics_process(false)
		other.input.set_multiplayer_authority(2)
		other.refresh_owner()
		other.global_position = SPOT + ahead * (3.0 + 0.8 * (i % 3)) + side * (-2.4 + 0.8 * i)
		other.rotation.y = yaw + PI * 0.5
		other.visuals.set_color(PlayerColors.PALETTE[i % PlayerColors.PALETTE.size()])
		others.append(other)
	_p.view_model.setup(_p, true)
	var vp: RID = get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	for tod: String in _tods:
		clock.use_preset(tod)
		for id: String in GUNS:
			_p.weapon.weapon_id = id
			for o: Player in others:
				o.weapon.weapon_id = id
			for i: int in SETTLE:
				await get_tree().process_frame
			await _measure(vp, "%s %s" % [tod, id])
	_finish()


func _measure(vp: RID, label: String) -> void:
	var times: Array[float] = []
	var cpu: float = 0.0
	var gpu: float = 0.0
	var total: float = 0.0
	var t0: int = Time.get_ticks_usec()
	for i: int in SAMPLES:
		await get_tree().process_frame
		var t1: int = Time.get_ticks_usec()
		times.append((t1 - t0) / 1000.0)
		total += times[-1]
		t0 = t1
		cpu += RenderingServer.viewport_get_measured_render_time_cpu(vp) + RenderingServer.get_frame_setup_time_cpu()
		gpu += RenderingServer.viewport_get_measured_render_time_gpu(vp)
	times.sort()
	var slow: float = 0.0
	var count: int = maxi(1, SAMPLES / 100)
	for i: int in count:
		slow += times[-1 - i]
	print("GUNFPS %s: %.2f ms avg, 1%% low %.2f ms, cpu %.2f ms, gpu %.2f ms, %d calls, %d prims" % [label,
		total / SAMPLES, slow / count, cpu / SAMPLES, gpu / SAMPLES,
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
	if label.ends_with("ar"):
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("user://gun_fps_probe.png")
