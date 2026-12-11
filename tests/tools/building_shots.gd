extends Node3D
## Screenshots of one building scene on a gray ground in the real renderer, by day or at dusk
## (its own lights show). Needs a window:
##   tools/run_background.sh res://tests/tools/building_shots.tscn -- --building=fire_station --out=<dir>
## --shots="front:0,6,-22:0,6,0;hall:1,1.6,2:4,1.4,0" (name:camera:target, building-local meters)
## replaces the default four outside views. --dusk dims the sun and sky.

var _out: String = "user://building_shots"
var _building: String = ""
var _shots: Dictionary = {}
var _dusk: bool = false


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
		elif a.begins_with("--building="):
			_building = a.trim_prefix("--building=")
		elif a == "--dusk":
			_dusk = true
		elif a.begins_with("--shots="):
			for part: String in a.trim_prefix("--shots=").split(";", false):
				var f: PackedStringArray = part.split(":")
				_shots[f[0]] = [_vec(f[1]), _vec(f[2])]
	if _shots.is_empty():
		_shots = {
			"front": [Vector3(-9.0, 7.0, -24.0), Vector3(0.0, 6.5, 0.0)],
			"back": [Vector3(11.0, 8.0, 24.0), Vector3(0.0, 6.0, 0.0)],
			"east": [Vector3(26.0, 7.0, -6.0), Vector3(0.0, 6.0, 0.0)],
			"top": [Vector3(-14.0, 26.0, 14.0), Vector3(0.0, 8.0, 0.0)],
		}
	DirAccess.make_dir_recursive_absolute(_out)
	get_tree().root.size = Vector2i(1600, 900)
	var env: Environment = Environment.new()
	env.background_mode = Environment.BG_SKY
	var sky: Sky = Sky.new()
	sky.sky_material = ProceduralSkyMaterial.new()
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.12 if _dusk else 1.0
	env.background_energy_multiplier = 0.15 if _dusk else 1.0
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var we: WorldEnvironment = WorldEnvironment.new()
	we.environment = env
	add_child(we)
	var sun: DirectionalLight3D = DirectionalLight3D.new()
	sun.light_color = Color(1.0, 0.95, 0.85)
	sun.light_energy = 0.12 if _dusk else 1.2
	sun.shadow_enabled = true
	sun.rotation_degrees = Vector3(-50.0, 150.0, 0.0)
	add_child(sun)
	var ground: MeshInstance3D = MeshInstance3D.new()
	var pm: PlaneMesh = PlaneMesh.new()
	pm.size = Vector2(90.0, 90.0)
	var gm: StandardMaterial3D = StandardMaterial3D.new()
	gm.albedo_color = Color(0.4, 0.4, 0.39)
	pm.material = gm
	ground.mesh = pm
	ground.position = Vector3(0.0, -0.002, 0.0)
	add_child(ground)
	add_child((load("res://props/buildings/%s.tscn" % _building) as PackedScene).instantiate())
	var cam: Camera3D = Camera3D.new()
	cam.fov = 60.0
	add_child(cam)
	cam.current = true
	for k: String in _shots:
		var s: Array = _shots[k]
		cam.look_at_from_position(s[0], s[1])
		for i: int in 10:
			await get_tree().process_frame
		var img: Image = get_viewport().get_texture().get_image()
		img.save_png(_out.path_join("%s_%s%s.png" % [_building, k, "_dusk" if _dusk else ""]))
		print("shot ", k)
	get_tree().quit(0)


func _vec(s: String) -> Vector3:
	var p: PackedStringArray = s.split(",")
	return Vector3(p[0].to_float(), p[1].to_float(), p[2].to_float())
