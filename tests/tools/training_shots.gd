extends MoveTestBase
## Screenshots of Training's target dummy (modes/training/training_dummy.gd) on the small arena:
## standing from three sides, close up, and knocked down. Needs a window:
##   tools/run_background.sh res://tests/tools/training_shots.tscn -- --out=<dir>

const SPOT: Vector3 = Vector3(50, 0.05, 80)

var _out: String = "user://training_shots"
var _cam: Camera3D


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
	DirAccess.make_dir_recursive_absolute(_out)
	await _setup(120.0)
	get_tree().root.size = Vector2i(1920, 1080)
	_p.global_position = SPOT + Vector3(0, 0, 40)  # the test base's player, out of the way
	var floor_y: float = _floor_y(SPOT)
	var d: TrainingDummy = TrainingDummy.make(1, 100.0)
	d.position = Vector3(SPOT.x, floor_y, SPOT.z)
	d.rotation.y = PI  # face the camera (+Z)
	add_child(d)
	_cam = Camera3D.new()
	add_child(_cam)
	_cam.current = true
	_cam.fov = 50.0
	var mid: Vector3 = d.position + Vector3(0, 0.85, 0)
	await _shot("front", mid + Vector3(0.4, 0.3, 2.6), mid)
	await _shot("side", mid + Vector3(2.6, 0.3, -0.1), mid)
	await _shot("back", mid + Vector3(1.3, 0.5, -2.1), mid)
	await _shot("foot", mid + Vector3(1.0, 0.1, -1.2), mid + Vector3(0, -0.7, -0.2))
	await _shot("clamps", mid + Vector3(0.8, 0.5, -0.8), mid + Vector3(0, 0.2, -0.1))
	d.take(1000.0)
	await get_tree().create_timer(0.8).timeout
	await _shot("down", mid + Vector3(2.4, 1.0, 1.6), mid + Vector3(0, -0.6, -0.5))
	print("RESULT: PASS")
	get_tree().quit(0)


func _floor_y(at: Vector3) -> float:
	var q := PhysicsRayQueryParameters3D.create(at + Vector3.UP * 2.0, at + Vector3.DOWN * 3.0, Motor.L_FLOOR | Motor.L_WALL | Motor.L_SOLID)
	var hit: Dictionary = _p.get_world_3d().direct_space_state.intersect_ray(q)
	return (hit["position"] as Vector3).y if not hit.is_empty() else at.y


func _shot(what: String, from: Vector3, to: Vector3) -> void:
	_cam.look_at_from_position(from, to)
	for i: int in 8:
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png(_out.path_join("dummy_%s.png" % what))
