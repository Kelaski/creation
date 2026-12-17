extends MoveTestBase
## One gun on the small map at 1080p, in real light: in your own view (hip, aimed, reloading, carried
## at a run) and in another player's hands (side, three-quarter, pointed at you). One PNG per shot and
## time of day into --out=<dir>. Needs a window:
##   tools/run_background.sh res://tests/tools/weapon_map_shots.tscn -- --out=<dir> --weapon=<id> [--tod=day,dusk,night] [--gun-fov=60]

const ARENA: String = "res://maps/arena_small_01.tscn"
const SPOT: Vector3 = Vector3(15.0, 0.1, -1.0)  ## main street, facing the cinema
const OTHER: Vector3 = Vector3(17.5, 0.1, 1.5)
## [label, state]: the same state keys as view_hands_shots.gd.
const POSES: Dictionary[String, Array] = {
	"shotgun": [["hip", {}], ["aim", {"ads": 1.0}], ["load", {"reload": 0.2, "hold": 1.0}], ["run", {"chest": 1.0}]],
	"sniper": [["hip", {}], ["bolt", {"reload": 0.25, "empty": true}], ["round", {"reload": 0.45, "empty": true}], ["run", {"chest": 1.0}]],
	"gl": [["hip", {}], ["aim", {"ads": 1.0}], ["load", {"reload": 0.25, "hold": 1.0}], ["run", {"chest": 1.0}]],
	"ar": [["hip", {}], ["aim", {"ads": 1.0}], ["mag", {"reload": 0.5, "empty": true}], ["run", {"chest": 1.0}]],
	"bat": [["hip", {}], ["twirl", {"twirl": 0.3}]],
}

var _out: String = "user://weapon_map_shots"
var _weapon: String = "shotgun"
var _tods: PackedStringArray = ["day", "dusk"]


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
		elif a.begins_with("--weapon="):
			_weapon = a.trim_prefix("--weapon=")
		elif a.begins_with("--tod="):
			_tods = a.trim_prefix("--tod=").split(",")
		elif a.begins_with("--gun-fov="):
			GameSettings.weapon_fov = float(a.trim_prefix("--gun-fov="))
	DirAccess.make_dir_recursive_absolute(_out)
	await _setup(200.0)
	get_tree().root.size = Vector2i(1920, 1080)
	for c: Node in get_children():
		if c != _p:
			c.queue_free()
	var arena: Node3D = (load(ARENA) as PackedScene).instantiate() as Node3D
	add_child(arena)
	var clock := arena.get_node(^"TimeOfDay") as ArenaTimeOfDay
	_p.set_physics_process(false)
	_place(SPOT, Vector3.ZERO, atan2(-(20.8 - SPOT.x), -(-8.0 - SPOT.z)))
	_p.rotation.y = atan2(-(20.8 - SPOT.x), -(-8.0 - SPOT.z))
	_p.global_position = SPOT
	var other: Player = PLAYER_SCENE.instantiate() as Player
	add_child(other)
	await get_tree().physics_frame
	other.set_physics_process(false)
	other.input.set_multiplayer_authority(2)
	other.refresh_owner()
	other.global_position = OTHER
	other.weapon.weapon_id = _weapon
	other.visuals.set_color(PlayerColors.PALETTE[1])
	var cam: Camera3D = Camera3D.new()
	cam.fov = 45.0
	add_child(cam)
	var vm: ViewModel = _p.view_model
	vm.setup(_p, true)
	vm.fov_ease = 0.0
	vm.set_process(false)
	var own: Camera3D = get_viewport().get_camera_3d()
	for tod: String in _tods:
		clock.use_preset(tod)
		own.make_current()
		vm.visible = true
		for pose: Array in POSES[_weapon]:
			_pose(vm, pose[1] as Dictionary)
			await _shot("%s_%s" % [tod, pose[0]])
		vm.visible = false
		cam.make_current()
		var at: Vector3 = OTHER + Vector3(0.0, 1.05, -0.2)
		for view: Array in [["side", Vector3(1.9, 0.25, -0.15)], ["quarter", Vector3(-1.15, 0.35, -1.5)], ["at_you", Vector3(0.1, 0.12, -1.7)]]:
			cam.look_at_from_position(at + (view[1] as Vector3), at + Vector3(0.0, 0.0, 0.0))
			await _shot("%s_%s" % [tod, view[0]])
	_finish()


func _pose(vm: ViewModel, s: Dictionary) -> void:
	var w: PlayerWeapon = _p.weapon
	w.weapon_id = _weapon
	w.ads_t = float(s.get("ads", 0.0))
	vm._process(0.0)
	var frac: float = float(s.get("reload", -1.0))
	w.ammo = 0 if bool(s.get("empty", false)) else 1
	w.reloading = w.reload_duration() * (1.0 - frac) if frac >= 0.0 else 0.0
	vm._reloading = frac >= 0.0
	vm._empty = bool(s.get("empty", true))
	vm._hold = float(s.get("hold", 0.0))
	vm._since_fire = 10.0 * w.shot_interval()
	vm._show.stop(true)
	if s.has("twirl"):
		vm._show.play(GunShow.TWIRL, _weapon)
		vm._show._t = s["twirl"]
	vm._chest_w = float(s.get("chest", 0.0))
	for i: int in 6:
		vm._hands.update(vm._animate(0.0)[2] as Dictionary, 0.05)
	vm._process(0.0)


func _shot(label: String) -> void:
	for i: int in 25:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [_out, label])
	print("shot ", label)
