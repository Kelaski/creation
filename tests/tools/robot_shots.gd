extends MoveTestBase
## Screenshots of the Scrapyard robots (assets/models/robots/, RobotView) on the small arena: the
## standard, runner and heavy standing, then mid-stride and climbing, from the front and at an
## angle. One PNG per shot into --out=<dir> (default user://robot_shots). Needs a window:
##   tools/run_background.sh res://tests/tools/robot_shots.tscn -- --out=<dir>

const SPOT: Vector3 = Vector3(50, 0.05, 80)
const KINDS: Array[String] = ["standard", "runner", "heavy"]

var _out: String = "user://robot_shots"
var _cam: Camera3D
var _views: Array[RobotView] = []


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
	DirAccess.make_dir_recursive_absolute(_out)
	await _setup(120.0)
	get_tree().root.size = Vector2i(1600, 900)
	_p.global_position = SPOT + Vector3(0, 0, 40)  # the test base's player, out of the way
	for i: int in KINDS.size():
		var v: RobotView = RobotView.create(load("res://modes/scrapyard/%s.tres" % KINDS[i]) as RobotKind)
		add_child(v)
		v.global_position = SPOT + Vector3((i - 1) * 1.6, 0, 0)
		v.rotation.y = PI  # face the camera (+Z)
		_views.append(v)
	_cam = Camera3D.new()
	add_child(_cam)
	_cam.current = true
	_cam.fov = 50.0
	var mid: Vector3 = SPOT + Vector3(0, 0.9, 0)
	_look(mid + Vector3(0, 0.3, 4.6), mid)
	await _shot("front")
	_look(mid + Vector3(3.2, 0.8, 3.4), mid)
	await _shot("angle")
	_look(mid + Vector3(-3.6, 0.2, -2.6), mid)
	await _shot("back")
	# Mid-stride: walking toward the camera.
	for v: RobotView in _views:
		var at: Vector3 = v.global_position
		for i: int in 8:
			v.push(0.1 * i, at + Vector3(0, 0, 0.35 * i), PI, Robot.Move.WALK)
		for i: int in 4:
			v.show_at(0.1 * i + 0.05)
	_look(mid + Vector3(2.6, 0.2, 5.2), mid + Vector3(0, 0, 1.0))
	await _shot("walk")
	_finish()


func _look(from: Vector3, to: Vector3) -> void:
	_cam.global_position = from
	_cam.look_at(to)


func _shot(label: String) -> void:
	for i: int in 10:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var path: String = "%s/%s.png" % [_out, label]
	get_viewport().get_texture().get_image().save_png(path)
	print("shot ", path)
