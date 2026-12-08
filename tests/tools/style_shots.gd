extends Node3D
## Screenshots of the style kit sample sheet (res://assets/models/style/style_sample.glb) in the real
## renderer: daylight sun, sky ambient, a gray ground. One PNG per shot into --out=<dir> (default
## user://style_shots). Needs a window (not --headless):
##   <godot> --path . res://tests/tools/style_shots.tscn -- --out=<dir>

const SAMPLE: String = "res://assets/models/style/style_sample.glb"
## name -> [camera position, look-at]
const SHOTS: Dictionary = {
	"overview": [Vector3(6.5, 7.0, 12.0), Vector3(5.5, 0.5, -1.5)],
	"swatches": [Vector3(4.5, 3.2, 3.2), Vector3(4.5, 0.2, -3.5)],
	"columns": [Vector3(1.6, 1.9, 7.4), Vector3(1.6, 1.7, 3.0)],
	"railings": [Vector3(9.0, 2.0, 8.0), Vector3(5.7, 0.4, 4.4)],
	"wall": [Vector3(11.4, 2.2, 9.5), Vector3(11.4, 2.2, 3.1)],
	"block_close": [Vector3(1.2, 0.9, 1.1), Vector3(0.0, 0.3, 0.0)],
}

var _out: String = "user://style_shots"
var _cam: Camera3D


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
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
	sun.light_energy = 1.2
	sun.shadow_enabled = true
	sun.rotation_degrees = Vector3(-50.0, -35.0, 0.0)
	add_child(sun)
	var ground: MeshInstance3D = MeshInstance3D.new()
	var pm: PlaneMesh = PlaneMesh.new()
	pm.size = Vector2(60.0, 60.0)
	var gm: StandardMaterial3D = StandardMaterial3D.new()
	gm.albedo_color = Color(0.45, 0.45, 0.44)
	pm.material = gm
	ground.mesh = pm
	ground.position = Vector3(6.0, -0.002, 0.0)
	add_child(ground)
	add_child((load(SAMPLE) as PackedScene).instantiate())
	_cam = Camera3D.new()
	_cam.fov = 60.0
	add_child(_cam)
	_cam.current = true
	for k: String in SHOTS:
		var s: Array = SHOTS[k]
		_cam.look_at_from_position(s[0], s[1])
		for i: int in 8:
			await get_tree().process_frame
		var img: Image = get_viewport().get_texture().get_image()
		img.save_png(_out.path_join(k + ".png"))
		print("shot ", k)
	get_tree().quit(0)
