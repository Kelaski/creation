extends MoveTestBase
## Sketches of the lighting pass on the small map at 1920x1080, with your gun and other players in the
## picture, and what Godot 4.8's contact shadows cost and change. Needs a window; multi-bounce ambient
## occlusion is read at startup, so it comes from an uncommitted override.cfg:
##   tools/run_background.sh res://tests/tools/look_test/lighting_shots.tscn -- --out=<dir>
##       [--looks=today,a,b,c] [--tods=day,dusk] [--views=street,square] [--preset=1] [--contact] [--tag=x] [--time]
## --time measures contact shadows off and on, turn about, on every quality preset instead.

const ARENA: String = "res://maps/arena_small_01.tscn"
const LightingLooks: Script = preload("res://tests/tools/look_test/lighting_looks.gd")
const CONTACT: String = "rendering/lights_and_shadows/contact_shadow/enabled"
const BOUNCE: String = "rendering/lights_and_shadows/multi_bounce_occlusion/enabled"
const SETTLE: int = 40
const ROUNDS: int = 8  ## off and on, this many times each (--rounds)
const SAMPLES: int = 250
## view -> [your feet, what you look at, the other players' feet...]
const VIEWS: Dictionary[String, Array] = {
	"street": [Vector3(12.5, 0.1, 1.8), Vector3(20.8, 3.4, -7.0), Vector3(16.2, 0.1, -3.0), Vector3(20.2, 0.1, -2.4)],
	"square": [Vector3(6.5, 0.1, 8.5), Vector3(-2.5, 2.4, 0.0), Vector3(2.6, 0.1, 3.0), Vector3(0.6, 0.1, 6.2)],
	"motel": [Vector3(3.0, 0.1, 2.0), Vector3(14.0, 3.2, 12.0), Vector3(7.4, 0.1, 4.4), Vector3(5.6, 0.1, 6.8)],
}

var _opts: Dictionary[String, String] = {"out": "user://lighting_shots", "looks": "today,a,b,c", "tods": "day,dusk", "views": "street,square", "preset": "1", "tag": "", "rounds": str(ROUNDS)}
var _clock: ArenaTimeOfDay
var _others: Array[Player] = []


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--"):
			_opts[a.get_slice("=", 0).trim_prefix("--")] = a.get_slice("=", 1) if a.contains("=") else "1"
	DirAccess.make_dir_recursive_absolute(_opts["out"])
	await _setup(560.0)
	get_tree().root.size = Vector2i(1920, 1080)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	for c: Node in get_children():
		if c != _p:
			c.queue_free()
	var arena: Node3D = (load(ARENA) as PackedScene).instantiate() as Node3D
	add_child(arena)
	_clock = arena.get_node(^"TimeOfDay") as ArenaTimeOfDay
	_p.set_physics_process(false)
	_p.weapon.weapon_id = "ar"
	for i: int in 2:
		var o: Player = PLAYER_SCENE.instantiate() as Player
		add_child(o)
		await get_tree().physics_frame
		o.set_physics_process(false)
		o.input.set_multiplayer_authority(2)
		o.refresh_owner()
		o.weapon.weapon_id = ["shotgun", "sniper"][i]
		o.visuals.set_color(PlayerColors.TEAM[i])
		_others.append(o)
	_p.view_model.setup(_p, true)
	_quality(int(_opts["preset"]))
	ProjectSettings.set_setting(CONTACT, _opts.has("contact"))
	print("LIGHT contact %s, multi-bounce %s, %s" % [ProjectSettings.get_setting(CONTACT), ProjectSettings.get_setting(BOUNCE), RenderingServer.get_video_adapter_name()])
	if _opts.has("time"):
		await _time()
	else:
		await _pictures()
	get_tree().quit(0)


func _quality(i: int) -> void:
	VideoQuality.use_preset(i)
	GameSettings.vsync = false
	GameSettings.max_fps = 0
	GameSettings.apply_video()
	get_tree().root.size = Vector2i(1920, 1080)


func _frame(view: String) -> void:
	var v: Array = VIEWS[view]
	var feet: Vector3 = v[0]
	var to: Vector3 = (v[1] as Vector3) - (feet + Vector3(0.0, 1.6, 0.0))
	var yaw: float = atan2(-to.x, -to.z)
	_place(feet, Vector3.ZERO, yaw)
	_p.global_position = feet
	_p.rotation.y = yaw
	var cam: Camera3D = get_viewport().get_camera_3d()
	cam.look_at(v[1] as Vector3)
	for i: int in _others.size():
		_others[i].global_position = v[2 + i]
		_others[i].rotation.y = yaw + PI * (0.75 if i == 0 else 1.2)


func _pictures() -> void:
	for view: String in _opts["views"].split(","):
		_frame(view)
		for tod: String in _opts["tods"].split(","):
			for look: String in _opts["looks"].split(","):
				LightingLooks.use(_clock, look, tod)
				for i: int in SETTLE:
					await get_tree().process_frame
				_frame(view)
				await get_tree().process_frame
				await RenderingServer.frame_post_draw
				var path: String = "%s/%s_%s_%s%s.png" % [_opts["out"], view, tod, look, _opts["tag"]]
				get_viewport().get_texture().get_image().save_png(path)
				print("LIGHT wrote ", path)


func _time() -> void:
	var rounds: int = int(_opts["rounds"])
	var vp: RID = get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	for view: String in _opts["views"].split(","):
		_frame(view)
		for tod: String in _opts["tods"].split(","):
			for look: String in _opts["looks"].split(","):
				LightingLooks.use(_clock, look, tod)
				for q: int in 3:
					_quality(q)
					var sums: Array[Vector2] = [Vector2.ZERO, Vector2.ZERO]  # off, on: (gpu ms, frame ms)
					for r: int in rounds * 2:
						ProjectSettings.set_setting(CONTACT, r % 2 == 1)
						for i: int in SETTLE:
							await get_tree().process_frame
						var t0: int = Time.get_ticks_usec()
						var gpu: float = 0.0
						for i: int in SAMPLES:
							await get_tree().process_frame
							gpu += RenderingServer.viewport_get_measured_render_time_gpu(vp)
						sums[r % 2] += Vector2(gpu / SAMPLES, (Time.get_ticks_usec() - t0) / 1000.0 / SAMPLES) / rounds
					print("LIGHTTIME %s %s %s %s bounce=%s: gpu %.3f -> %.3f ms with contact, frame %.2f -> %.2f ms" % [VideoQuality.PRESETS[q], view, tod, look,
						ProjectSettings.get_setting(BOUNCE), sums[0].x, sums[1].x, sums[0].y, sums[1].y])
