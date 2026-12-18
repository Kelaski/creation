extends MoveTestBase
## Every time of day on the small map at 1920x1080 as a player sees it: your gun, two other players in
## their team colors, three spots. One PNG per spot and time into --out=<dir>. Needs a window:
##   tools/run_background.sh res://tests/tools/tod_shots.tscn -- --out=<dir> [--tods=day,dusk] [--views=street]
##       [--cycle=330,435] [--preset=0]
## --cycle shoots the day/night cycle at those seconds instead; --preset is the quality (0 Low to 2 High).
## Run it with its own APPDATA, since picking a quality saves it.

const ARENA: String = "res://maps/arena_small_01.tscn"
const SETTLE: int = 40
## view -> [your feet, what you look at, the other players' feet...]
const VIEWS: Dictionary[String, Array] = {
	"street": [Vector3(12.5, 0.1, 1.8), Vector3(20.8, 3.4, -7.0), Vector3(16.2, 0.1, -3.0), Vector3(20.2, 0.1, -2.4)],
	"square": [Vector3(6.5, 0.1, 8.5), Vector3(-2.5, 2.4, 0.0), Vector3(2.6, 0.1, 3.0), Vector3(0.6, 0.1, 6.2)],
	"motel": [Vector3(3.0, 0.1, 2.0), Vector3(14.0, 3.2, 12.0), Vector3(7.4, 0.1, 4.4), Vector3(5.6, 0.1, 6.8)],
}

var _opts: Dictionary[String, String] = {"out": "user://tod_shots", "tods": ",".join(TimeOfDay.NAMES), "views": "street,square,motel", "cycle": "", "preset": "1"}
var _others: Array[Player] = []


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--"):
			_opts[a.get_slice("=", 0).trim_prefix("--")] = a.get_slice("=", 1)
	DirAccess.make_dir_recursive_absolute(_opts["out"])
	await _setup(280.0)
	for c: Node in get_children():
		if c != _p:
			c.queue_free()
	var arena: Node3D = (load(ARENA) as PackedScene).instantiate() as Node3D
	add_child(arena)
	var clock := arena.get_node(^"TimeOfDay") as ArenaTimeOfDay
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
	VideoQuality.use_preset(int(_opts["preset"]))
	GameSettings.apply_video()
	get_tree().root.size = Vector2i(1920, 1080)
	var now: Array[float] = [0.0]
	if _opts["cycle"] != "":
		clock.use_cycle("day", 0)
		clock.cycle_clock = func() -> float: return now[0]
		clock.set_process(false)  # only the shots' times
	for view: String in _opts["views"].split(","):
		for tod: String in (_opts["cycle"] if _opts["cycle"] != "" else _opts["tods"]).split(","):
			if _opts["cycle"] != "":
				now[0] = float(tod)
				clock.update_cycle()
			else:
				clock.use_preset(tod)
			_frame(view)
			for i: int in SETTLE:
				await get_tree().process_frame
			_frame(view)
			await get_tree().process_frame
			await RenderingServer.frame_post_draw
			var path: String = "%s/%s_%s.png" % [_opts["out"], view, tod]
			get_viewport().get_texture().get_image().save_png(path)
			print("wrote ", path)
	get_tree().quit(0)


func _frame(view: String) -> void:
	var v: Array = VIEWS[view]
	var feet: Vector3 = v[0]
	var to: Vector3 = (v[1] as Vector3) - (feet + Vector3(0.0, 1.6, 0.0))
	var yaw: float = atan2(-to.x, -to.z)
	_place(feet, Vector3.ZERO, yaw)
	_p.global_position = feet
	_p.rotation.y = yaw
	get_viewport().get_camera_3d().look_at(v[1] as Vector3)
	for i: int in _others.size():
		_others[i].global_position = v[2 + i]
		_others[i].rotation.y = yaw + PI * (0.75 if i == 0 else 1.2)
