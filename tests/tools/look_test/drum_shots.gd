extends MoveTestBase
## Pictures of your own launcher's drum, the finds in its spare chambers included: at rest after none to
## three shots, through every shot's turn, and through the inspect.
##   tools/run_background.sh res://tests/tools/look_test/drum_shots.tscn --fixed-fps 60 -- --out=<dir>

var _out: String = "user://drum_shots"
var _vm: ViewModel


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
	DirAccess.make_dir_recursive_absolute(_out)
	await _setup(120.0)
	_place(Vector3(0.0, 1.0, 0.0))
	_vm = _p.view_model
	_vm.setup(_p, true)
	_vm.set_process(false)
	get_tree().root.size = Vector2i(1920, 1080)
	var w: PlayerWeapon = _p.weapon
	w.weapon_id = "gl"
	w.ammo = w.stats().mag
	await _run(90)
	await _keep("rest0")
	for shot: int in 4:
		w.ammo -= 1
		w.shot_count += 1
		_vm.raise_for_shot()
		_vm.on_fired()
		for i: int in 12:
			await _run(4)
			await _keep("turn%d_%02d" % [shot + 1, i])
		await _run(40)
		await _keep("rest%d" % (shot + 1))
		if shot == 1:
			_vm.inspect()
			for i: int in 14:
				await _run(12)
				await _keep("inspect_%02d" % i)
			await _run(60)
	_finish()


func _run(frames: int) -> void:
	for i: int in frames:
		_vm._process(DT)


func _keep(label: String) -> void:
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [_out, label])
