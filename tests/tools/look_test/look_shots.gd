extends Node3D
## Look test (docs/decisions/2026-12-13-art-direction.md): one building and one gun, each drawn as
## it is now, with a cartoon shader, with painted wear, and with both, plus a sheet comparing
## today's lighting with a punchier one by day and at dusk. Writes three 2x2 sheets. Needs a window:
##   tools/run_background.sh res://tests/tools/look_test/look_shots.tscn -- --out=<dir> [--building=cinema]
## Nothing here is used by the game: the materials are swapped on the loaded copies only.

const W: int = 1600
const H: int = 900
const SURFACE: Shader = preload("res://tests/tools/look_test/look_surface.gdshader")
const LIGHT_INJECT: String = "\nuniform float toon = 1.0;\n#include \"res://tests/tools/look_test/look_light.gdshaderinc\"\n"
const GUN_AT: Vector3 = Vector3(-7.0, 1.6, -20.0)

var _out: String = "user://look_shots"
var _building: String = "cinema"
var _b_cam: Vector3 = Vector3(-7.5, 3.0, -15.0)
var _b_aim: Vector3 = Vector3(-1.5, 4.6, -6.0)
var _env: Environment
var _sky: ProceduralSkyMaterial
var _sun: DirectionalLight3D
var _cam: Camera3D
var _label: Label
var _gun: Node3D
var _town: Node3D
var _accents: Array[OmniLight3D] = []
var _originals: Dictionary = {}  ## MeshInstance3D -> Array[Material] (per surface)
var _light_energy: Dictionary = {}  ## Light3D -> float
var _cache: Dictionary = {}  ## "<material id>|<look>" -> Material
var _injected: Dictionary = {}  ## Shader -> Shader with the cartoon light()


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
		elif a.begins_with("--building="):
			_building = a.trim_prefix("--building=")
		elif a.begins_with("--cam="):
			_b_cam = _vec(a.trim_prefix("--cam="))
		elif a.begins_with("--aim="):
			_b_aim = _vec(a.trim_prefix("--aim="))
	DirAccess.make_dir_recursive_absolute(_out)
	get_tree().root.size = Vector2i(W, H)
	_build()
	await _sheet("building", ["now", "shader", "wear", "both"], false)
	await _sheet("weapon", ["now", "shader", "wear", "both"], true)
	await _lighting_sheet()
	get_tree().quit(0)


func _build() -> void:
	_env = Environment.new()
	_env.background_mode = Environment.BG_SKY
	var sky: Sky = Sky.new()
	_sky = ProceduralSkyMaterial.new()
	sky.sky_material = _sky
	_env.sky = sky
	_env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	_env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var we: WorldEnvironment = WorldEnvironment.new()
	we.environment = _env
	add_child(we)
	_sun = DirectionalLight3D.new()
	_sun.shadow_enabled = true
	_sun.rotation_degrees = Vector3(-42.0, 205.0, 0.0)
	add_child(_sun)
	var ground: MeshInstance3D = MeshInstance3D.new()
	var pm: PlaneMesh = PlaneMesh.new()
	pm.size = Vector2(120.0, 120.0)
	var gm: StandardMaterial3D = StandardMaterial3D.new()
	gm.albedo_color = Color(0.33, 0.33, 0.32)
	pm.material = gm
	ground.mesh = pm
	ground.position = Vector3(0.0, -0.002, 0.0)
	add_child(ground)
	_town = (load("res://props/buildings/%s.tscn" % _building) as PackedScene).instantiate() as Node3D
	add_child(_town)
	_gun = (load("res://assets/models/weapons/ar.glb") as PackedScene).instantiate() as Node3D
	_gun.position = GUN_AT
	add_child(_gun)
	for n: Node in _town.find_children("*", "Light3D", true, false):
		_light_energy[n] = (n as Light3D).light_energy
	for spec: Array in [[Color(1.0, 0.18, 0.62), Vector3(-5.0, 4.0, -9.5)], [Color(0.1, 0.9, 1.0), Vector3(4.0, 3.0, -9.5)]]:
		var o: OmniLight3D = OmniLight3D.new()
		o.light_color = spec[0]
		o.light_energy = 5.0
		o.omni_range = 11.0
		o.position = spec[1]
		o.visible = false
		add_child(o)
		_accents.append(o)
	for root: Node3D in [_town, _gun]:
		for n: Node in root.find_children("*", "MeshInstance3D", true, false):
			var mi: MeshInstance3D = n as MeshInstance3D
			var mats: Array[Material] = []
			for s: int in mi.get_surface_override_material_count():
				mats.append(mi.get_active_material(s))
			_originals[mi] = mats
	_cam = Camera3D.new()
	_cam.fov = 55.0
	add_child(_cam)
	_cam.current = true
	var layer: CanvasLayer = CanvasLayer.new()
	add_child(layer)
	_label = Label.new()
	_label.position = Vector2(28.0, 18.0)
	_label.add_theme_font_size_override(&"font_size", 46)
	_label.add_theme_color_override(&"font_outline_color", Color.BLACK)
	_label.add_theme_constant_override(&"outline_size", 12)
	layer.add_child(_label)


## One 2x2 sheet of the four looks under today's daylight.
func _sheet(shot: String, looks: Array, weapon: bool) -> void:
	var names: Dictionary = {"now": "1  As it is now", "shader": "2  Cartoon shader", "wear": "3  Painted wear", "both": "4  Shader + wear"}
	_lighting(false, false)
	_frame(weapon)
	var imgs: Array[Image] = []
	for look: String in looks:
		_apply(look, false)
		imgs.append(await _grab(names[look]))
	_save(shot + "_looks", imgs)


## Today's lighting against the punchier one, by day and at dusk (both with shader + wear).
func _lighting_sheet() -> void:
	_frame(false)
	var imgs: Array[Image] = []
	for spec: Array in [[false, false, "Day, lighting as now"], [false, true, "Day, punchier"], [true, false, "Dusk, lighting as now"], [true, true, "Dusk, punchier"]]:
		_lighting(spec[0], spec[1])
		_apply("both", spec[1])
		imgs.append(await _grab(spec[2]))
		if spec[1] and not spec[0]:  # a plain frame of the punchier day, the HUD mockups' backdrop
			_cam.look_at_from_position(Vector3(-3.0, 1.7, -24.0), Vector3(-1.0, 4.2, -6.0))
			(await _grab("")).save_png(_out.path_join("backdrop.png"))
			_frame(false)
	_save("lighting", imgs)


func _frame(weapon: bool) -> void:
	_gun.visible = weapon
	if weapon:
		_cam.fov = 40.0
		_cam.look_at_from_position(GUN_AT + Vector3(-0.72, 0.22, -0.62), GUN_AT + Vector3(0.0, 0.02, -0.12))
	else:
		_cam.fov = 55.0
		_cam.look_at_from_position(_b_cam, _b_aim)


func _lighting(dusk: bool, punch: bool) -> void:
	_env.ambient_light_energy = (0.2 if punch else 0.12) if dusk else 1.0
	_env.background_energy_multiplier = (0.3 if punch else 0.15) if dusk else 1.0
	_env.glow_enabled = punch
	_env.glow_intensity = 0.7
	_env.glow_bloom = 0.12
	_env.glow_hdr_threshold = 0.9
	_env.adjustment_enabled = punch
	_env.adjustment_saturation = 1.2
	_env.adjustment_contrast = 1.06
	var plain: ProceduralSkyMaterial = ProceduralSkyMaterial.new()
	_sky.sky_top_color = plain.sky_top_color
	_sky.sky_horizon_color = plain.sky_horizon_color
	_sky.ground_horizon_color = plain.ground_horizon_color
	_sun.light_color = Color(1.0, 0.95, 0.85)
	_sun.light_energy = 0.12 if dusk else 1.2
	if punch and dusk:
		_sky.sky_top_color = Color(0.2, 0.1, 0.42)
		_sky.sky_horizon_color = Color(1.0, 0.42, 0.3)
		_sky.ground_horizon_color = Color(0.9, 0.35, 0.3)
		_sun.light_color = Color(1.0, 0.5, 0.35)
		_sun.light_energy = 0.3
	elif punch:
		_sky.sky_top_color = Color(0.2, 0.45, 0.8)
		_sky.sky_horizon_color = Color(0.95, 0.84, 0.72)
		_sky.ground_horizon_color = Color(0.9, 0.8, 0.68)
		_sun.light_color = Color(1.0, 0.86, 0.66)
		_sun.light_energy = 1.45
	for l: Light3D in _light_energy:
		l.light_energy = float(_light_energy[l]) * (1.5 if punch else 1.0)
	for o: OmniLight3D in _accents:
		o.visible = punch and dusk
		o.light_energy = 2.5


func _apply(look: String, punch: bool) -> void:
	var toon: float = 1.0 if look == "shader" or look == "both" else 0.0
	var wear: float = 1.0 if look == "wear" or look == "both" else 0.0
	for mi: MeshInstance3D in _originals:
		var scale: float = 14.0 if _gun.is_ancestor_of(mi) else 1.0
		var mats: Array[Material] = _originals[mi]
		for s: int in mats.size():
			mi.set_surface_override_material(s, _look_material(mats[s], look, toon, wear, scale, punch))


func _look_material(orig: Material, look: String, toon: float, wear: float, scale: float, punch: bool) -> Material:
	if orig == null or (look == "now" and not punch):
		return orig
	var key: String = "%d|%s|%s|%s" % [orig.get_instance_id(), look, scale, punch]
	if _cache.has(key):
		return _cache[key]
	var out: Material = orig
	if orig is BaseMaterial3D:
		var b: BaseMaterial3D = orig as BaseMaterial3D
		if b.transparency == BaseMaterial3D.TRANSPARENCY_DISABLED:
			var m: ShaderMaterial = ShaderMaterial.new()
			m.shader = SURFACE
			m.set_shader_parameter(&"albedo", b.albedo_color)
			if b.albedo_texture != null:
				m.set_shader_parameter(&"texture_albedo", b.albedo_texture)
			m.set_shader_parameter(&"use_vertex_color", b.vertex_color_use_as_albedo)
			m.set_shader_parameter(&"roughness", b.roughness)
			m.set_shader_parameter(&"metallic", b.metallic)
			if b.emission_enabled:
				m.set_shader_parameter(&"emission", b.emission)
				m.set_shader_parameter(&"emission_energy", b.emission_energy_multiplier * (1.6 if punch else 1.0))
			m.set_shader_parameter(&"toon", toon)
			m.set_shader_parameter(&"wear", 0.0 if b.emission_enabled else wear)
			m.set_shader_parameter(&"wear_scale", scale)
			out = m
	elif orig is ShaderMaterial and (orig as ShaderMaterial).shader != null:
		var sm: ShaderMaterial = orig as ShaderMaterial
		var m2: ShaderMaterial = sm.duplicate() as ShaderMaterial
		if toon > 0.0 and not sm.shader.code.contains("void light()") and sm.shader.code.contains("shader_type spatial"):
			if not _injected.has(sm.shader):
				var sh: Shader = Shader.new()
				sh.code = sm.shader.code + LIGHT_INJECT
				_injected[sm.shader] = sh
			m2.shader = _injected[sm.shader]
		if wear > 0.0:
			for p: StringName in [&"dirt_strength", &"grime_strength"]:
				var v: Variant = sm.get_shader_parameter(p)
				if v != null:
					m2.set_shader_parameter(p, minf(float(v) * 1.6, 1.8 if p == &"dirt_strength" else 0.6))
		out = m2
	_cache[key] = out
	return out


func _grab(text: String) -> Image:
	_label.text = text
	for i: int in 24:
		await get_tree().process_frame
	return get_viewport().get_texture().get_image()


func _save(name: String, imgs: Array[Image]) -> void:
	var sheet: Image = Image.create(W * 2, H * 2, false, Image.FORMAT_RGB8)
	for i: int in imgs.size():
		var im: Image = imgs[i]
		im.convert(Image.FORMAT_RGB8)
		sheet.blit_rect(im, Rect2i(0, 0, W, H), Vector2i((i % 2) * W, (i / 2) * H))
	sheet.save_png(_out.path_join("%s_%s.png" % [_building, name]))
	print("sheet ", name)


func _vec(s: String) -> Vector3:
	var p: PackedStringArray = s.split(",")
	return Vector3(p[0].to_float(), p[1].to_float(), p[2].to_float())
