extends Node
## Screenshots of an arena from fixed cameras, for showing a map pass (needs a real renderer: run
## it on a PC with a GPU, not headless).
##   godot --path . res://tests/tools/arena_shots.tscn -- arena=medium out=C:/some/folder
## Writes <out>/<arena>_<shot>.jpg for every camera in SHOTS[arena] and quits.

const ARENAS: Dictionary = {"small": "res://maps/arena_small_01.tscn", "medium": "res://maps/arena_medium_01.tscn", "large": "res://maps/arena_large_01.tscn"}
## Per arena: shot name -> [camera position, look-at target, fov].
const SHOTS: Dictionary = {
	"medium": {
		"overview_south": [Vector3(0, 75, -95), Vector3(0, 0, -5), 55.0],
		"overview_north": [Vector3(0, 75, 95), Vector3(0, 0, 5), 55.0],
		"top": [Vector3(0, 150, 0.1), Vector3(0, 0, 0), 40.0],
		"mall_front": [Vector3(-9, 2.2, -3), Vector3(7, 8, -16), 75.0],
		"mall_atrium": [Vector3(7, 1.7, -17), Vector3(6, 9, -30), 85.0],
		"theater": [Vector3(-2, 1.8, -9), Vector3(6, 5, 3), 75.0],
		"nightclub_slide": [Vector3(20, 1.8, -5), Vector3(27, 4, -22), 75.0],
		"nightclub_roof": [Vector3(30.5, 9.7, -26.5), Vector3(25, 2, -8), 80.0],
		"library": [Vector3(33.5, 1.8, 37.5), Vector3(28, 4.5, 31), 80.0],
		"bank": [Vector3(-9, 1.8, -27), Vector3(-21, 4.5, -33), 75.0],
		"arcade": [Vector3(21, 1.8, -8), Vector3(26, 4.5, 2), 75.0],
		"garage": [Vector3(-13, 1.8, 26), Vector3(0, 5, 32), 75.0],
		"garage_ramp": [Vector3(15.5, 1.7, 37.5), Vector3(2, 3.5, 40.6), 80.0],
		"edge_wall": [Vector3(-28.5, 1.8, -40.2), Vector3(-23.3, 4, -44.5), 80.0],
		"edge_containers": [Vector3(-36, 1.8, 22), Vector3(-44, 3.5, 23.5), 70.0],
		"edge_substation": [Vector3(-40, 1.8, -8), Vector3(-48, 3.5, -15.5), 70.0],
	},
}
const SETTLE_FRAMES: int = 20


func _ready() -> void:
	var which: String = "medium"
	var out: String = "user://arena_shots"
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("arena="):
			which = a.trim_prefix("arena=")
		elif a.begins_with("out="):
			out = a.trim_prefix("out=")
	DirAccess.make_dir_recursive_absolute(out)
	get_window().size = Vector2i(1920, 1080)
	var arena: Node3D = (load(String(ARENAS[which])) as PackedScene).instantiate() as Node3D
	add_child(arena)
	var cam: Camera3D = Camera3D.new()
	cam.far = 600.0
	add_child(cam)
	cam.make_current()
	var shots: Dictionary = SHOTS.get(which, {}) as Dictionary
	for shot: String in shots:
		var spec: Array = shots[shot] as Array
		cam.fov = float(spec[2])
		cam.look_at_from_position(spec[0] as Vector3, spec[1] as Vector3, Vector3.UP)
		for i: int in SETTLE_FRAMES:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var img: Image = get_viewport().get_texture().get_image()
		var path: String = "%s/%s_%s.jpg" % [out, which, shot]
		img.save_jpg(path, 0.88)
		print("wrote ", path)
	get_tree().quit()
