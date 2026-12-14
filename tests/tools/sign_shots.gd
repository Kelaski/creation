extends Node3D
## Screenshots of sign carriers on a test wall, by day and by night (their own lamps lit), three to
## a picture. Needs a window: tools/run_background.sh res://tests/tools/sign_shots.tscn -- --out=<dir>
## --styles=a,b,c picks carriers (default: every facade carrier).
## --buildings=a,b,c instead photographs each building scene's own sign in place (day and night).

const FACADE: PackedStringArray = [
	"frieze", "pediment", "brass", "marquee", "arch", "channel", "cast", "tile", "letterboard",
	"hatch", "banner", "fin", "scoreboard", "enamel", "pixel",
]
const PER_SHOT: int = 2
const SPACING: float = 7.6
const SIGN_Y: float = 3.0
const PAINTS: Array[Color] = [Color(0.2, 0.32, 0.42), Color(0.5, 0.16, 0.14), Color(0.78, 0.66, 0.3), Color(0.22, 0.36, 0.26), Color(0.3, 0.3, 0.33)]

var _out: String = "user://sign_shots"
var _styles: PackedStringArray = FACADE
var _buildings: PackedStringArray = []


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
		elif a.begins_with("--styles="):
			_styles = a.trim_prefix("--styles=").split(",")
		elif a.begins_with("--buildings="):
			_buildings = a.trim_prefix("--buildings=").split(",")
	DirAccess.make_dir_recursive_absolute(_out)
	get_tree().root.size = Vector2i(1920, 620)
	var env: Environment = Environment.new()
	env.background_mode = Environment.BG_SKY
	var sky: Sky = Sky.new()
	sky.sky_material = ProceduralSkyMaterial.new()
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.glow_enabled = true
	env.glow_hdr_threshold = 1.0
	env.glow_bloom = 0.0
	var we: WorldEnvironment = WorldEnvironment.new()
	we.environment = env
	add_child(we)
	var sun: DirectionalLight3D = DirectionalLight3D.new()
	sun.light_color = Color(1.0, 0.95, 0.85)
	sun.shadow_enabled = true
	sun.rotation_degrees = Vector3(-48.0, 150.0, 0.0)
	add_child(sun)
	if not _buildings.is_empty():
		await _building_shots(env, sun)
		get_tree().quit(0)
		return
	var wall: MeshInstance3D = MeshInstance3D.new()
	var bm: BoxMesh = BoxMesh.new()
	bm.size = Vector3(SPACING * float(_styles.size()) + 8.0, 9.0, 1.0)
	var wm: StandardMaterial3D = StandardMaterial3D.new()
	wm.albedo_color = Color(0.56, 0.5, 0.44)
	bm.material = wm
	wall.mesh = bm
	wall.position = Vector3(SPACING * float(_styles.size() - 1) * 0.5, 4.5, 0.5)
	add_child(wall)
	var carriers: Array[SignCarrier] = []
	for i: int in _styles.size():
		var c: SignCarrier = (load(Building.SIGN_DIR + _styles[i] + ".tscn") as PackedScene).instantiate() as SignCarrier
		c.position = Vector3(SPACING * float(i), SIGN_Y, 0.0)
		add_child(c)
		c.paint(PAINTS[i % PAINTS.size()])
		_label(c, _styles[i].to_upper() + " SIGN")
		carriers.append(c)
	var cam: Camera3D = Camera3D.new()
	cam.fov = 25.0
	add_child(cam)
	cam.current = true
	for tod: String in ["day", "night"]:
		var night: bool = tod == "night"
		sun.light_energy = 0.03 if night else 1.2
		env.ambient_light_energy = 0.08 if night else 1.0
		env.background_energy_multiplier = 0.03 if night else 1.0
		for c: SignCarrier in carriers:
			for l: Light3D in c.lamps():
				l.visible = night
		for s: int in range(0, _styles.size(), PER_SHOT):
			var mid: float = SPACING * (float(s) + float(PER_SHOT - 1) * 0.5)
			cam.look_at_from_position(Vector3(mid - 1.5, SIGN_Y - 0.5, -11.5), Vector3(mid, SIGN_Y + 0.15, 0.0))
			for f: int in 8:
				await get_tree().process_frame
			var name_: String = "%s_%s" % [tod, "_".join(_styles.slice(s, s + PER_SHOT))]
			get_viewport().get_texture().get_image().save_png(_out.path_join(name_ + ".png"))
			print("shot ", name_)
	get_tree().quit(0)


func _label(c: SignCarrier, text: String) -> void:
	var size: Vector2 = c.face_size()
	var l: Label3D = Label3D.new()
	l.text = text
	l.font_size = 96
	l.outline_size = 0
	l.modulate = Color(0.95, 0.92, 0.84)
	var font: Font = l.font if l.font != null else ThemeDB.fallback_font
	var px: Vector2 = font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 96)
	l.pixel_size = minf(size.x * 0.9 / px.x, size.y * 0.9 / px.y)
	l.rotation_degrees = Vector3(0.0, 180.0, 0.0)
	l.position = Vector3(0.0, 0.0, -0.01)
	c.face().add_child(l)


func _building_shots(env: Environment, sun: DirectionalLight3D) -> void:
	get_tree().root.size = Vector2i(960, 600)
	var cam: Camera3D = Camera3D.new()
	cam.fov = 40.0
	add_child(cam)
	cam.current = true
	for b_name: String in _buildings:
		var b: Building = (load("res://props/buildings/%s.tscn" % b_name) as PackedScene).instantiate() as Building
		add_child(b)
		await get_tree().process_frame
		var marker: Node3D = b.find_child("Sign", true, false) as Node3D
		var c: SignCarrier = marker.get_node_or_null(^"SignCarrier") as SignCarrier if marker != null else null
		if c == null:
			print("no carrier: ", b_name)
			b.free()
			continue
		var f: Transform3D = c.face().global_transform
		var out_dir: Vector3 = -f.basis.z.normalized()
		sun.rotation = Vector3.ZERO
		sun.look_at_from_position(Vector3.ZERO, -(out_dir + Vector3(0.5, 1.1, 0.0).rotated(Vector3.UP, atan2(out_dir.x, out_dir.z))).normalized())
		cam.look_at_from_position(f.origin + out_dir * 13.0 + Vector3(0.0, -2.0, 0.0) + f.basis.x.normalized() * 2.5, f.origin)
		for tod: String in ["day", "night"]:
			var night: bool = tod == "night"
			sun.light_energy = 0.03 if night else 1.2
			env.ambient_light_energy = 0.08 if night else 1.0
			env.background_energy_multiplier = 0.03 if night else 1.0
			for l: Node in get_tree().get_nodes_in_group(SignCarrier.LAMP_GROUP):
				(l as Light3D).visible = night
			for i: int in 8:
				await get_tree().process_frame
			get_viewport().get_texture().get_image().save_png(_out.path_join("%s_%s.png" % [b_name, tod]))
		print("shot ", b_name)
		remove_child(b)
		b.free()
