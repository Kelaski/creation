extends Node3D
## Sketch sheets of a gun for keter to pick from: one .glb per tile, each with a shader strength.
## Nothing here is used by the game. Needs a window:
##   tools/run_background.sh res://tests/tools/look_test/gun_sketch.tscn -- --out=<file.png>
##     [--move=<part>:<x,y,z m>:<x,y,z degrees>, repeat: shows a part moved, to check what is behind it]
##     --tile=<glb>|<look>|<label> (repeat, two per row) [--view=side|long|close|left|front|rifle|rifle_left|bat|bat_end|scope|brake|muzzle|under|hip]

const W: int = 1600
const H: int = 620
const SHADER: Shader = preload("res://tests/tools/look_test/gun_paint_sketch.gdshader")
const LOOKS: Dictionary = {
	"plain": {"toon": 0.0, "rim": 0.0},
	"soft": {"edge": 0.12, "at": 0.12, "rim": 0.35},
	"crisp": {"edge": 0.015, "at": 0.16, "hi_band": 0.26, "rim": 0.7, "shade_tint": 0.16, "gloss": 0.28, "gloss_at": 0.96, "sat": 1.08},
	"bold": {"edge": 0.045, "at": 0.14, "hi_band": 0.24, "rim": 1.3, "rim_pow": 2.6, "shade_tint": 0.34, "gloss": 0.6, "gloss_at": 0.95, "sat": 1.22},
}

var _out: String = "user://gun_sketch.png"
var _view: String = "side"
var _tiles: Array[PackedStringArray] = []
var _moves: Array[PackedStringArray] = []


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
		elif a.begins_with("--view="):
			_view = a.trim_prefix("--view=")
		elif a.begins_with("--move="):
			_moves.append(a.trim_prefix("--move=").split(":"))
		elif a.begins_with("--tile="):
			_tiles.append(a.trim_prefix("--tile=").split("|"))
	get_tree().root.size = Vector2i(W, H)
	get_viewport().msaa_3d = Viewport.MSAA_4X
	_light()
	var cam: Camera3D = Camera3D.new()
	add_child(cam)
	cam.current = true
	cam.near = 0.01
	match _view:
		"close":
			cam.fov = 21.0
			cam.look_at_from_position(Vector3(0.75, 0.30, -0.30), Vector3(0.0, -0.02, 0.1))
		"left":
			cam.fov = 21.0
			cam.look_at_from_position(Vector3(-0.75, 0.30, -0.30), Vector3(0.0, -0.02, 0.1))
		"front":
			cam.fov = 24.0
			cam.look_at_from_position(Vector3(0.2, 0.12, -1.15), Vector3(0.0, 0.0, -0.55))
		"long":  # a whole long gun, stock to muzzle
			cam.fov = 17.5
			cam.look_at_from_position(Vector3(1.85, 0.40, -0.75), Vector3(0.0, -0.01, -0.29))
		"rifle":  # a whole rifle from the right, then from the left
			cam.fov = 12.5
			cam.look_at_from_position(Vector3(1.85, 0.40, -0.65), Vector3(0.0, -0.03, -0.13))
		"rifle_left":
			cam.fov = 12.5
			cam.look_at_from_position(Vector3(-1.85, 0.40, -0.65), Vector3(0.0, -0.03, -0.13))
		"bat":  # a whole bat, knob to tip
			cam.fov = 12.0
			cam.look_at_from_position(Vector3(1.75, 0.55, -0.85), Vector3(0.0, 0.0, -0.37))
		"bat_end":
			cam.fov = 19.0
			cam.look_at_from_position(Vector3(0.62, 0.36, -1.28), Vector3(0.0, 0.0, -0.60))
		"scope":
			cam.fov = 9.0
			cam.look_at_from_position(Vector3(0.9, 0.35, -0.30), Vector3(0.0, 0.07, -0.07))
		"brake":
			cam.fov = 17.0
			cam.look_at_from_position(Vector3(0.36, 0.20, -1.50), Vector3(0.0, 0.015, -0.80))
		"muzzle":
			cam.fov = 15.0
			cam.look_at_from_position(Vector3(0.055, 0.045, -1.15), Vector3(0.0, 0.015, -0.6))
		"under":
			cam.fov = 26.0
			cam.look_at_from_position(Vector3(0.55, -0.55, -0.15), Vector3(0.0, -0.02, -0.05))
		"hip":
			cam.fov = 60.0
			cam.look_at_from_position(Vector3(-0.2, 0.22, 0.52), Vector3(-0.12, 0.02, -0.6))
		_:
			cam.fov = 14.5
			cam.look_at_from_position(Vector3(1.75, 0.42, -0.75), Vector3(0.0, -0.01, -0.12))
	var layer: CanvasLayer = CanvasLayer.new()
	add_child(layer)
	var label: Label = Label.new()
	label.position = Vector2(28.0, 14.0)
	label.add_theme_font_size_override(&"font_size", 46)
	label.add_theme_color_override(&"font_outline_color", Color.BLACK)
	label.add_theme_constant_override(&"outline_size", 12)
	layer.add_child(label)
	var rows: int = ceili(_tiles.size() / 2.0)
	var sheet: Image = Image.create(W * 2, H * rows, false, Image.FORMAT_RGB8)
	for i: int in _tiles.size():
		var gun: Node3D = _load(_tiles[i][0])
		for m: PackedStringArray in _moves:
			var part := gun.get_node_or_null(NodePath(m[0])) as Node3D
			if part != null:
				var by: PackedFloat64Array = m[1].split_floats(",")
				var turn: PackedFloat64Array = m[2].split_floats(",")
				part.position += Vector3(by[0], by[1], by[2])
				part.rotation_degrees += Vector3(turn[0], turn[1], turn[2])
		_paint(gun, _tiles[i][1])
		add_child(gun)
		label.text = _tiles[i][2]
		for k: int in 20:
			await get_tree().process_frame
		var im: Image = get_viewport().get_texture().get_image()
		im.convert(Image.FORMAT_RGB8)
		sheet.blit_rect(im, Rect2i(0, 0, W, H), Vector2i((i % 2) * W, (i / 2) * H))
		gun.free()
	sheet.save_png(_out)
	print("sheet ", _out)
	get_tree().quit(0)


## The punchier daylight keter picked (look_shots.gd), plus a neon sign's wash from behind.
func _light() -> void:
	var env: Environment = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.42, 0.45, 0.47)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.62, 0.72, 0.9)
	env.ambient_light_energy = 0.3
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.adjustment_enabled = true
	env.adjustment_saturation = 1.1
	env.adjustment_contrast = 1.06
	var we: WorldEnvironment = WorldEnvironment.new()
	we.environment = env
	add_child(we)
	var sun: DirectionalLight3D = DirectionalLight3D.new()
	sun.light_color = Color(1.0, 0.86, 0.66)
	sun.light_energy = 0.8
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 6.0
	sun.rotation_degrees = Vector3(-52.0, 60.0, 0.0)
	add_child(sun)


func _load(path: String) -> Node3D:
	if path.begins_with("game:"):  # game:shotgun as you hold it, game:shotgun:world as others see it
		var parts: PackedStringArray = path.split(":")
		var own: bool = parts.size() < 3
		var gun: Node3D = WeaponModel.build(parts[1], own)
		for n: Node in gun.find_children("*", "MeshInstance3D", true, false) if own else ([] as Array[Node]):
			for i: int in (n as MeshInstance3D).mesh.get_surface_count():
				(n as MeshInstance3D).set_surface_override_material(i, WeaponModel.paint((n as MeshInstance3D).mesh.surface_get_material(i)))
		return gun
	if path.begins_with("res://"):
		return (load(path) as PackedScene).instantiate() as Node3D
	var doc: GLTFDocument = GLTFDocument.new()
	var state: GLTFState = GLTFState.new()
	doc.append_from_file(path, state)
	return doc.generate_scene(state) as Node3D


## `look` "asis" keeps the model's own materials (an older, flat-colored gun).
func _paint(gun: Node3D, look: String) -> void:
	for n: Node in gun.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = n as MeshInstance3D
		if mi.name in [&"Shell", &"Round"]:
			mi.visible = false
		if look == "asis":
			continue
		for s: int in mi.mesh.get_surface_count():
			var src: BaseMaterial3D = mi.mesh.surface_get_material(s) as BaseMaterial3D
			var m: ShaderMaterial = ShaderMaterial.new()
			m.shader = SHADER
			m.set_shader_parameter(&"roughness", src.roughness)
			m.set_shader_parameter(&"metal", 1.0 if src.metallic > 0.0 else 0.0)
			for k: String in LOOKS[look]:
				m.set_shader_parameter(StringName(k), LOOKS[look][k])
			mi.set_surface_override_material(s, m)
