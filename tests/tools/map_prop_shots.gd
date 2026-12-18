extends Node3D
## Close-ups of things standing on a map, in the map's real light: each named node from the sides you
## ask for, at each time of day. For checking one model where players see it, and that its lights sit
## in their fixtures and glow right by day and at night. Needs a window:
##   tools/run_background.sh res://tests/tools/map_prop_shots.tscn -- --out=<dir> --nodes=CarWreckEast,LampN1 --tods=day,night
## --views=front,right,back,left,high picks sides (the node's own front is -Z); --zoom=1.4 moves in;
## --size=1600x900; --map=medium. Writes <node>_<tod>_<view>.jpg.

const MAPS: Dictionary[String, String] = {"small": "res://maps/arena_small_01.tscn", "medium": "res://maps/arena_medium_01.tscn", "large": "res://maps/arena_large_01.tscn"}
const SIDES: Dictionary[String, Vector3] = {
	"front": Vector3(0.45, 0.28, -0.9), "back": Vector3(-0.45, 0.28, 0.9), "right": Vector3(0.95, 0.28, 0.3),
	"left": Vector3(-0.95, 0.28, -0.3), "high": Vector3(0.6, 0.9, -0.6), "face": Vector3(0.0, 0.1, -1.0),
}

var _opts: Dictionary[String, String] = {"out": "user://map_prop_shots", "nodes": "", "tods": "day,night", "views": "front,back", "zoom": "1.0", "size": "1600x900", "map": "small"}


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--"):
			_opts[a.get_slice("=", 0).trim_prefix("--")] = a.get_slice("=", 1)
	DirAccess.make_dir_recursive_absolute(_opts["out"])
	get_tree().root.size = Vector2i(int(_opts["size"].get_slice("x", 0)), int(_opts["size"].get_slice("x", 1)))
	var arena: Node3D = (load(MAPS[_opts["map"]]) as PackedScene).instantiate() as Node3D
	add_child(arena)
	var clock: ArenaTimeOfDay = arena.get_node(^"TimeOfDay") as ArenaTimeOfDay
	var cam: Camera3D = Camera3D.new()
	cam.fov = 50.0
	add_child(cam)
	cam.current = true
	for tod: String in _opts["tods"].split(","):
		clock.use_preset(tod)
		for nname: String in _opts["nodes"].split(","):
			var n: Node3D = arena.find_child(nname, true, false) as Node3D
			if n == null:
				push_error("map_prop_shots: no node %s" % nname)
				continue
			var box: AABB = _bounds(n)
			var c: Vector3 = box.get_center()
			var r: float = maxf(box.size.length() * 0.5, 0.4)
			var d: float = r / tan(deg_to_rad(cam.fov * 0.5)) / float(_opts["zoom"])
			for v: String in _opts["views"].split(","):
				cam.position = c + n.global_basis.orthonormalized() * SIDES[v].normalized() * d
				cam.position.y = maxf(cam.position.y, 0.3)
				cam.look_at(c)
				for i: int in 30:   # shadows and adaptive exposure settle
					await get_tree().process_frame
				await RenderingServer.frame_post_draw
				get_viewport().get_texture().get_image().save_jpg("%s/%s_%s_%s.jpg" % [_opts["out"], nname, tod, v], 0.92)
	get_tree().quit(0)


func _bounds(root: Node3D) -> AABB:
	var out: AABB = AABB()
	var any: bool = false
	for n: Node in root.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = n as MeshInstance3D
		if not mi.visible or mi.mesh == null:
			continue
		var b: AABB = mi.global_transform * mi.get_aabb()
		out = out.merge(b) if any else b
		any = true
	return out
