extends MoveTestBase
## Screenshots of a rifle burst: the charging handle working and the casings flying out, in your own
## view (hip and aimed) and on another player. PNGs into --out=<dir> (default user://casing_shots).
## Needs a window (not --headless):
##   tools/run_background.sh res://tests/tools/casing_shots.tscn -- --out=<dir> [--weapon-fov=60] [--fov=120]

const FRAME: float = 1.0 / 60.0
const SHOT_EVERY: int = 7  ## frames, as the rifle fires at 60 Hz
const SHOTS: int = 5
const AFTER: Array[int] = [1, 2, 4, 6]  ## frames after the last shot to take a picture at

var _out: String = "user://casing_shots"
var _fx: Effects


func _ready() -> void:
	var fov: float = 0.0
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
		elif a.begins_with("--weapon-fov="):
			GameSettings.weapon_fov = float(a.trim_prefix("--weapon-fov="))
		elif a.begins_with("--fov="):
			fov = float(a.trim_prefix("--fov="))
	DirAccess.make_dir_recursive_absolute(_out)
	await _setup(120.0)
	get_tree().root.size = Vector2i(1600, 900)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50.0, 35.0, 0.0)
	add_child(sun)
	var combat := Combat.new()
	add_child(combat)
	_p.input.set_multiplayer_authority(1)
	combat.register(_p)
	_fx = Effects.new()
	_fx.combat = combat
	add_child(_fx)
	_fx.casings.set_process(false)
	await _place(Vector3(0.0, 0.05, 0.0))
	var vm: ViewModel = _p.view_model
	if fov > 0.0:
		vm.base_fov = fov
	vm.setup(_p, true)
	vm.set_process(false)
	_p.weapon.weapon_id = "ar"
	_p.weapon.ammo = 20
	for ads: float in [0.0, 1.0]:
		_p.weapon.ads_t = ads
		await _burst(_p, func() -> void: vm._process(FRAME), "aim" if ads > 0.0 else "hip")
	var other := PLAYER_SCENE.instantiate() as Player
	other.get_node(^"PlayerInput").set_multiplayer_authority(2)
	add_child(other)
	await get_tree().physics_frame
	combat.register(other)
	other.global_position = Vector3(0.0, 0.05, -6.0)
	other.weapon.weapon_id = "ar"
	other.weapon.ammo = 20
	other.world_model.set_process(false)
	_p.visible = false
	var cam := Camera3D.new()
	cam.fov = 45.0
	add_child(cam)
	cam.look_at_from_position(Vector3(2.1, 1.5, -7.3), Vector3(0.4, 1.0, -6.2))
	cam.make_current()
	await _burst(other, func() -> void: other.world_model._process(FRAME), "other")
	_finish()


func _burst(p: Player, frame: Callable, label: String) -> void:
	_fx.casings.clear()
	for i: int in SHOT_EVERY * SHOTS:
		if i % SHOT_EVERY == 0:
			p.weapon.shot_count += 1
			p.events.poll()
		frame.call()
		_fx.casings.step(FRAME)
		var since: int = i - SHOT_EVERY * (SHOTS - 1) + 1
		if since in AFTER:
			await RenderingServer.frame_post_draw
			await RenderingServer.frame_post_draw
			var path: String = "%s/%s_%d.png" % [_out, label, since]
			get_viewport().get_texture().get_image().save_png(path)
			print("shot ", path)
