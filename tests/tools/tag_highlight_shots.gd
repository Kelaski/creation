extends MoveTestBase
## Screenshots of Tag's countdown wall highlight (docs/decisions/2026-12-08-tag-runner-highlight.md):
## a runner in plain sight without and with it, behind a wall (red and blue), and hidden by Hider.
## One PNG per shot into --out=<dir> (default user://tag_highlight_shots). Needs a window:
##   <godot> --path . res://tests/tools/tag_highlight_shots.tscn -- --out=<dir>

const HIDER: String = "res://abilities/active/hider.tres"

var _out: String = "user://tag_highlight_shots"
var _cam: Camera3D


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
	DirAccess.make_dir_recursive_absolute(_out)
	await _setup(120.0)
	get_tree().root.size = Vector2i(1920, 1080)
	await _place(Vector3(50, 0.05, 80))
	var p: Player = _p
	p.set_physics_process(false)
	p.weapon.weapon_id = "ar"
	p.input.set_multiplayer_authority(2)  # seen from outside: another player's copy
	p.refresh_owner()
	_cam = Camera3D.new()
	add_child(_cam)
	_cam.current = true
	var at: Vector3 = p.global_position + Vector3(0, 1.0, 0)
	var side: Vector3 = Vector3(4.5, 0.6, 4.5)
	_cam.global_position = at + side
	_cam.look_at(at)
	var red: Color = PlayerColors.TEAM[0]
	var blue: Color = PlayerColors.TEAM[1]
	p.visuals.set_color(red)
	await _shot("1_in_sight_no_highlight")
	p.visuals.set_highlight(red, 1.0)
	await _shot("2_in_sight_highlight")
	var wall: MeshInstance3D = _wall()
	add_child(wall)
	wall.global_position = at + side * 0.5 - Vector3(0, 0.6, 0)
	wall.look_at(at + side, Vector3.UP)
	p.visuals.set_highlight(red, 0.0)
	await _shot("3_behind_wall_no_highlight")
	p.visuals.set_highlight(red, 1.0)
	await _shot("4_behind_wall_red")
	p.visuals.set_color(blue)
	p.visuals.set_highlight(blue.lerp(Color.WHITE, 0.35), 1.0)
	await _shot("5_behind_wall_blue_pulse_top")
	wall.queue_free()
	p.slots.active = load(HIDER) as Ability
	p.slots.invis_t = 10.0
	p.visuals.set_highlight(blue, p.visuals.opacity())
	for i: int in 4:
		p.visuals._process(DT)
		await get_tree().process_frame
	await _shot("6_hidden_runner_faded")
	p.slots.invis_t = 0.0
	_finish()


func _wall() -> MeshInstance3D:
	var m := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = Vector3(4.0, 3.5, 0.35)
	m.mesh = box
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.62, 0.55, 0.48)
	m.material_override = mat
	return m


func _shot(label: String) -> void:
	for i: int in 3:
		await RenderingServer.frame_post_draw
	var path: String = "%s/%s.png" % [_out, label]
	get_viewport().get_texture().get_image().save_png(path)
	print("shot ", path)
