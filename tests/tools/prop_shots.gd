extends Node3D
## Close-up review pictures of single prop scenes on a plain lot: each prop from four sides at eye
## height, from above and (below=1) from underneath. Needs a window:
##   tools/run_background.sh res://tests/tools/prop_shots.tscn -- --out=<dir> --props=bus_wreck,dumpster
## --dir=res://props/street/ picks the folder (default); --scenes=a.tscn,b.tscn takes full paths.
## --views=front,right,back,left,top,under,near picks views (default the first five).

var _out: String = "user://prop_shots"
var _props: PackedStringArray = []
var _dir: String = "res://props/street/"
var _views: PackedStringArray = ["front", "right", "back", "left", "top"]


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
		elif a.begins_with("--props="):
			_props = a.trim_prefix("--props=").split(",")
		elif a.begins_with("--dir="):
			_dir = a.trim_prefix("--dir=")
		elif a.begins_with("--views="):
			_views = a.trim_prefix("--views=").split(",")
	DirAccess.make_dir_recursive_absolute(_out)
	get_tree().root.size = Vector2i(1600, 900)
	var env: Environment = Environment.new()
	env.background_mode = Environment.BG_SKY
	var sky: Sky = Sky.new()
	sky.sky_material = ProceduralSkyMaterial.new()
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var we: WorldEnvironment = WorldEnvironment.new()
	we.environment = env
	add_child(we)
	var sun: DirectionalLight3D = DirectionalLight3D.new()
	sun.light_color = Color(1.0, 0.95, 0.85)
	sun.shadow_enabled = true
	sun.rotation_degrees = Vector3(-48.0, 150.0, 0.0)
	add_child(sun)
	var ground: MeshInstance3D = MeshInstance3D.new()
	var pm: PlaneMesh = PlaneMesh.new()
	pm.size = Vector2(120.0, 120.0)
	var gm: StandardMaterial3D = StandardMaterial3D.new()
	gm.albedo_color = Color(0.42, 0.44, 0.4)
	pm.material = gm
	ground.mesh = pm
	add_child(ground)
	var cam: Camera3D = Camera3D.new()
	cam.fov = 45.0
	add_child(cam)
	cam.current = true
	for p: String in _props:
		var path: String = p if p.begins_with("res://") else _dir + p + ".tscn"
		var scene: PackedScene = load(path) as PackedScene
		if scene == null:
			push_error("prop_shots: no scene %s" % path)
			continue
		var prop: Node3D = scene.instantiate() as Node3D
		add_child(prop)
		await get_tree().process_frame
		var box: AABB = _bounds(prop)
		ground.visible = true
		ground.position.y = minf(box.position.y, 0.0) - 0.001 if box.position.y < -0.05 else 0.0
		var c: Vector3 = box.get_center()
		var r: float = maxf(box.size.length() * 0.5, 0.4)
		var d: float = r / tan(deg_to_rad(cam.fov * 0.5)) * (0.68 if r > 1.6 else 1.15)   # small props: the whole thing in frame
		var eye_y: float = clampf(c.y + r * 0.25, minf(0.9, c.y + r * 0.6), 1.7 + r * 0.5)
		for v: String in _views:
			var from: Vector3
			match v:
				"front": from = c + Vector3(d * 0.45, 0.0, -d * 0.9)
				"back": from = c + Vector3(-d * 0.45, 0.0, d * 0.9)
				"right": from = c + Vector3(d * 0.95, 0.0, d * 0.3)
				"left": from = c + Vector3(-d * 0.95, 0.0, -d * 0.3)
				"top": from = c + Vector3(d * 0.25, d * 0.95, d * 0.3)
				"under": from = c + Vector3(d * 0.7, -c.y + 0.12, d * 0.7)
				"near": from = c + Vector3(d * 0.4, 0.0, -d * 0.4)
				_: continue
			if v not in ["top", "under"]:
				from.y = eye_y
			cam.position = from
			cam.look_at(c + (Vector3(0, -c.y * 0.5, 0) if v == "under" else Vector3.ZERO))
			for i: int in 4:
				await get_tree().process_frame
			get_viewport().get_texture().get_image().save_jpg(_out.path_join("%s_%s.jpg" % [p.get_file().get_basename(), v]), 0.9)
		prop.queue_free()
		await get_tree().process_frame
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
