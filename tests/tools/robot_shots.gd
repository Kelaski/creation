extends MoveTestBase
## Screenshots of the Scrapyard robots (assets/models/robots/, RobotView) on the small arena: the
## standard, runner and heavy standing, then mid-stride and climbing, from the front and at an
## angle; then each kind walking and climbing with the server's hit shapes drawn over it
## (RobotView.show_hit_shapes). One PNG per shot into --out=<dir> (default user://robot_shots). Needs a window:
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
			v.push(0.1 * i, at + Vector3(0, 0, 0.35 * i), PI, Robot.Move.WALK, Vector4(0.35 * i * RobotPose.STRIDE_PER_M, 0.7, 0.0, 0.0))
		for i: int in 4:
			v.show_at(0.1 * i + 0.05)
	_look(mid + Vector3(2.6, 0.2, 5.2), mid + Vector3(0, 0, 1.0))
	await _shot("walk")
	# Close-ups, one per kind, standing again.
	for i: int in _views.size():
		var v: RobotView = _views[i]
		var at: Vector3 = SPOT + Vector3((i - 1) * 4.0, 0, 0)
		v.free()
		v = RobotView.create(load("res://modes/scrapyard/%s.tres" % KINDS[i]) as RobotKind)
		add_child(v)
		v.global_position = at
		v.rotation.y = PI
		_views[i] = v
	for i: int in _views.size():
		var k: RobotKind = _views[i].kind
		var c: Vector3 = _views[i].global_position + Vector3(0, k.height * 0.55, 0)
		_look(c + Vector3(0.9, 0.15, 2.0) * k.height, c)
		await _shot("close_%s" % KINDS[i])
	# Sneaking (runner), revving up and dodging, side by side.
	var runner: RobotKind = load("res://modes/scrapyard/runner.tres") as RobotKind
	var acts: Array[RobotView] = []
	for pose: Vector4 in [Vector4(PI * 0.5, 0.7, -1.0, 0.0), Vector4(PI * 1.5, 0.6, -1.0, 0.0), Vector4(PI * 0.5, 0.7, 0.0, 1.0), Vector4.ZERO]:
		var v: RobotView = RobotView.create(runner)
		add_child(v)
		v.global_position = SPOT + Vector3((acts.size() - 1.5) * 1.5, 0, 4.0)
		v.rotation.y = PI * 0.75
		v.show_pose(pose)
		acts.append(v)
	var amid: Vector3 = SPOT + Vector3(0, 0.6, 4.0)
	_look(amid + Vector3(0, 0.6, 4.6), amid)
	await _shot("acts")
	for v: RobotView in acts:
		v.free()
	# Climbing: all three going up a wall, seen from the side and behind.
	var wall := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = Vector3(8.0, 6.0, 0.4)
	wall.mesh = box
	add_child(wall)
	wall.global_position = SPOT + Vector3(0, 3.0, 10.2)
	for i: int in _views.size():
		var v: RobotView = _views[i]
		var base: Vector3 = SPOT + Vector3((i - 1) * 2.2, 0.0, 10.0 - v.kind.radius)
		for t: int in 8:
			v.push(0.1 * t, base + Vector3(0, 0.6 + 0.25 * t, 0), PI, Robot.Move.CLIMB, Vector4(0.1 * t * RobotPose.CLIMB_RATE, 0.5, 1.0, 0.0))
		v.state = Robot.Move.CLIMB
		for t: int in 4:
			v.show_at(0.1 * t + 0.05)
	var wmid: Vector3 = SPOT + Vector3(0, 1.8, 9.0)
	_look(wmid + Vector3(4.5, 0.6, -4.8), wmid)
	await _shot("climb")
	wall.free()
	for v: RobotView in _views:
		v.free()
	_views.clear()
	# The hit shapes over the model, one kind at a time, mid-stride and climbing.
	for id: String in KINDS:
		var k: RobotKind = load("res://modes/scrapyard/%s.tres" % id) as RobotKind
		for climbing: bool in [false, true]:
			var v: RobotView = RobotView.create(k)
			add_child(v)
			v.global_position = SPOT
			v.rotation.y = PI
			v.show_pose(Vector4(PI * 0.5, 0.5, 1.0, 0.0) if climbing else Vector4(PI * 0.5, 0.7, 0.0, 0.0))
			v.show_hit_shapes(true)
			var c: Vector3 = SPOT + Vector3(0, k.height * (0.65 if climbing else 0.5), 0)
			_look(c + Vector3(1.0, 0.25, 1.7) * k.height * (1.15 if climbing else 0.9), c)
			await _shot("hits_%s_%s" % [id, "climb" if climbing else "walk"])
			v.free()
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
