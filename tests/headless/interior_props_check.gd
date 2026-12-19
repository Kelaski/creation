extends Node
## Interior furniture kit + shared city textures (Task 4 of the small-arena buildings pass).
## Every res://props/interior/<name>.tscn loads; solid pieces carry StaticBody3Ds on L_WALL / mask 0
## with real shapes, flagged no_wallrun by the street-prop size rule (under 3 m tall or under 2 m
## wide); clutter (school_desk) has no collision; the model sits on y=0, centered in XZ, at the brief's
## size; each piece wears at least one shared city material; glowing pieces carry a cheap light
## (shadows off, small range). The city textures are tiling squares <= 1024 px with a matching
## StandardMaterial3D, or (V3) a dirty-wall ShaderMaterial that mixes the dirt_walls variants over
## them; the V3 textures by object type are worn by their materials; the import scripts never preload motor.gd (it fails in --script / headless
## import mode, which once dropped the no_wallrun meta from the import cache).
##   godot --headless --path . res://tests/headless/interior_props_check.tscn

const DIR: String = "res://props/interior/"
const TEX_DIR: String = "res://assets/textures/city/"
const MAT_DIR: String = "res://assets/materials/city/"
## The painted vertex colors: the hand-shaped furniture (interior/hand_py) wears only these.
const FLAT_MATERIAL: String = "res://assets/materials/buildings/vcol_flat.tres"
## Q2 adds the furniture woods: oak and walnut grain, painted-and-chipped boards, plywood.
const TEXTURES: Array[String] = ["brick", "plaster", "boards", "concrete", "grime", "cracks", "oak", "walnut", "paintwood", "plywood"]
## V3 (visual pass): textures by object type, each with the city material(s) that wear it.
const V3_TEXTURES: Dictionary = {
	"siding": ["plaster_rust", "plaster_lime"], "stone": ["stone"], "stucco": ["stucco"],
	"roof_felt": ["roof_tar"], "shingle": ["shingle_red", "shingle_blue"], "metal": ["metal_paint"],
	"enamel": ["enamel"], "tile": ["tile_cream", "tile_teal", "tile_black"], "lino": ["lino", "ceiling_tile"],
	"carpet": ["carpet_purple", "carpet_blue"], "fabric": ["fabric", "velvet"], "asphalt": ["asphalt"], "paving": ["paving"],
	"grass": [], "dirt": ["dirt"], "gravel": [], "marble": ["marble", "marble_green"], "steel": ["vault_steel", "panel_teal", "panel_orange", "panel_white", "panel_gray", "panel_dark", "panel_purple", "panel_blue", "panel_yellow", "panel_pink"],
}
## V3: walls wear the dirty-wall shader: the city texture plus one of the hand-painted dirt variants
## picked per wall (a Texture2DArray of at least four 1024 px or smaller slices).
const WALL_SHADER: String = "res://assets/materials/city/city_wall.gdshader"
const DIRT_WALLS: String = "res://assets/textures/city/dirt_walls.png"
const DIRT_VARIANTS_MIN: int = 4
## Scripts that run at import or in the editor (@tool) and copy Motor's layer constants instead of
## preloading motor.gd: each copied constant must still equal Motor's.
const LAYER_SCRIPTS: Array[String] = [
	"res://assets/models/street/street_post_import.gd",
	"res://assets/models/interior/interior_post_import.gd",
	"res://assets/models/buildings/building_post_import.gd",
	"res://props/buildings/blockout_box.gd",
	"res://props/buildings/building.gd",
	"res://props/buildings/building_labels.gd",
]
const INTERIOR_IMPORT: String = "res://assets/models/interior/interior_post_import.gd"
## No script under these folders may preload motor.gd (import scripts and @tool props).
const NO_MOTOR_DIRS: Array[String] = ["res://assets/", "res://props/"]
const MOTOR_PRELOAD: String = "preload(\"res://player/motor/motor.gd\")"
const MOTOR_LAYERS: Dictionary = {
	"L_FLOOR": Motor.L_FLOOR, "L_WALL": Motor.L_WALL, "L_SOLID": Motor.L_SOLID,
	"L_INTERIOR": Motor.L_INTERIOR, "L_WINDOW": Motor.L_WINDOW,
	"L_SHOT": Motor.L_SHOT, "L_OPEN": Motor.L_OPEN, "L_OPEN_FLOOR": Motor.L_OPEN_FLOOR,
}
const NO_WALLRUN_META: StringName = &"no_wallrun"
const WALLRUN_MIN_HEIGHT: float = 3.0
const WALLRUN_MIN_WIDTH: float = 2.0
const LIGHT_MAX_RANGE: float = 3.0

## name -> {solid, size (W x H x D, meters), lights (minimum OmniLight3D count)}.
## Origin at the base center, front towards -Z. Sizes follow the blockout's BlockoutBoxes.
const PIECES: Dictionary = {
	"lockers": {"solid": true, "size": Vector3(2.4, 1.9, 0.5)},
	"lockers_b": {"solid": true, "size": Vector3(2.4, 1.9, 0.5), "collision_as": "lockers"},
	"bleachers": {"solid": true, "size": Vector3(4.0, 2.2, 2.2)},
	"vending_machine_b": {"solid": true, "size": Vector3(1.0, 1.92, 0.8), "lights": 1, "collision_as": "vending_machine"},
	"counter_b": {"solid": true, "size": Vector3(2.0, 1.0, 0.8), "collision_as": "counter"},
	"shelf_looted_b": {"solid": true, "size": Vector3(1.7, 1.8, 0.6), "collision_as": "shelf"},
	"bookcase_b": {"solid": true, "size": Vector3(1.5, 1.8, 0.6), "collision_as": "bookcase"},
	"teacher_desk": {"solid": true, "size": Vector3(1.6, 0.8, 0.8)},
	"school_desk": {"solid": false, "size": Vector3(0.7, 0.85, 1.1)},
	"arcade_cabinet": {"solid": true, "size": Vector3(0.8, 1.9, 0.8), "lights": 1},
	"shelf": {"solid": true, "size": Vector3(1.7, 1.8, 0.6)},
	# The looted variant (Task 6 fix round 1): the same frame and collision, stripped of stock.
	"shelf_looted": {"solid": true, "size": Vector3(1.7, 1.8, 0.6), "collision_as": "shelf"},
	"counter": {"solid": true, "size": Vector3(2.0, 1.0, 0.8)},
	"sofa": {"solid": true, "size": Vector3(2.0, 0.9, 0.9)},
	"sofa_b": {"solid": true, "size": Vector3(2.0, 0.9, 0.9), "collision_as": "sofa"},
	"sofa_c": {"solid": true, "size": Vector3(2.0, 0.9, 0.9), "collision_as": "sofa"},
	"fridge": {"solid": true, "size": Vector3(0.8, 1.8, 0.7), "lights": 1},
	"fridge_b": {"solid": true, "size": Vector3(0.8, 1.8, 0.7), "lights": 1},
	"fridge_c": {"solid": true, "size": Vector3(0.8, 1.8, 0.7)},
	"wardrobe": {"solid": true, "size": Vector3(1.6, 2.0, 0.6)},
	"bookcase": {"solid": true, "size": Vector3(1.5, 1.8, 0.6)},
	"kitchen_counter": {"solid": true, "size": Vector3(2.6, 0.95, 0.7)},
	"wardrobe_b": {"solid": true, "size": Vector3(1.6, 2.0, 0.6), "collision_as": "wardrobe"},
	"wardrobe_c": {"solid": true, "size": Vector3(1.6, 2.0, 0.6), "collision_as": "wardrobe"},
	"kitchen_counter_b": {"solid": true, "size": Vector3(2.6, 0.95, 0.7)},
	"kitchen_counter_c": {"solid": true, "size": Vector3(2.6, 0.95, 0.7)},
	"teller_counter": {"solid": true, "size": Vector3(2.0, 2.1, 0.8)},
	"vault_shelf": {"solid": true, "size": Vector3(1.7, 1.8, 0.5)},
	"reading_table": {"solid": true, "size": Vector3(2.0, 0.9, 1.8)},
	"card_catalog": {"solid": true, "size": Vector3(1.5, 1.6, 0.6)},
	"theater_seats": {"solid": true, "size": Vector3(2.3, 1.0, 0.7)},
	"ticket_booth": {"solid": true, "size": Vector3(1.6, 2.4, 1.2), "lights": 1},
	"popcorn_counter": {"solid": true, "size": Vector3(2.0, 1.9, 0.8), "lights": 3},
	"mall_kiosk": {"solid": true, "size": Vector3(1.9, 2.4, 1.25), "lights": 1},
	"mall_bench": {"solid": true, "size": Vector3(1.9, 0.9, 0.6)},
	"mall_planter": {"solid": true, "size": Vector3(2.0, 2.8, 2.0)},
	"food_table": {"solid": true, "size": Vector3(1.4, 0.9, 1.4)},
	"clothes_rack": {"solid": true, "size": Vector3(1.65, 1.75, 0.6)},
	"club_bar": {"solid": true, "size": Vector3(2.0, 1.55, 1.36), "lights": 1},
	"dj_booth": {"solid": true, "size": Vector3(2.48, 1.28, 1.14), "lights": 1},
	"club_speaker": {"solid": true, "size": Vector3(1.03, 2.36, 0.84)},
	"club_booth": {"solid": true, "size": Vector3(2.0, 1.15, 0.82)},
	"club_table": {"solid": true, "size": Vector3(0.82, 1.33, 0.82), "lights": 1},
	"candy_cab": {"solid": true, "size": Vector3(0.8, 1.66, 1.4), "lights": 1},
	"candy_cab_pink": {"solid": true, "size": Vector3(0.8, 1.66, 1.4), "lights": 1},
	"candy_cab_yellow": {"solid": true, "size": Vector3(0.8, 1.66, 1.4), "lights": 1},
	"racer_cab": {"solid": true, "size": Vector3(1.12, 1.92, 1.72), "lights": 1},
	"claw_machine": {"solid": true, "size": Vector3(1.06, 2.6, 1.16), "lights": 1},
	"air_hockey": {"solid": true, "size": Vector3(2.4, 2.0, 1.44)},
	"prize_counter": {"solid": true, "size": Vector3(2.04, 1.36, 0.74), "lights": 1},
	"pay_station": {"solid": true, "size": Vector3(0.84, 1.96, 0.6), "lights": 1},
	"barrier_gate": {"solid": true, "size": Vector3(0.52, 2.72, 0.62), "lights": 1},
	# The large arena's (interior_py/city.py).
	"cubicle": {"solid": true, "size": Vector3(2.04, 1.42, 1.7)},
	"server_rack": {"solid": true, "size": Vector3(0.82, 2.01, 0.9), "lights": 1},
	"vending_machine": {"solid": true, "size": Vector3(1.0, 1.92, 0.8), "lights": 1},
	"slot_machine": {"solid": true, "size": Vector3(0.82, 1.8, 1.2), "lights": 1},
	"card_table": {"solid": true, "size": Vector3(2.3, 1.03, 1.5)},
	"court_pew": {"solid": true, "size": Vector3(2.48, 1.03, 0.62)},
	"judge_bench": {"solid": true, "size": Vector3(3.2, 1.69, 1.0), "lights": 1},
	"display_case": {"solid": true, "size": Vector3(1.2, 2.0, 0.84), "lights": 1},
	"sculpture": {"solid": true, "size": Vector3(1.28, 2.6, 1.28)},
	"bed": {"solid": true, "size": Vector3(1.1, 1.0, 2.04)},
	"bed_b": {"solid": true, "size": Vector3(1.1, 1.0, 2.04), "collision_as": "bed"},
	"bed_c": {"solid": true, "size": Vector3(1.1, 1.0, 2.04), "collision_as": "bed"},
	"weight_bench": {"solid": true, "size": Vector3(2.1, 1.24, 1.64)},
}

var _failed: int = 0
var _col_boxes: Dictionary = {}  ## piece -> its collision AABB (for "collision_as")


func _ready() -> void:
	get_tree().create_timer(60.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	_check_textures()
	_check_import_scripts()
	for pname: String in PIECES:
		_check_piece(pname, PIECES[pname] as Dictionary)
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):  # PASS lines only on request: printing is slow
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _check_textures() -> void:
	for t: String in TEXTURES:
		var tp: String = TEX_DIR + t + ".png"
		var tex: Texture2D = load(tp) as Texture2D if ResourceLoader.exists(tp) else null
		_check(tex != null, "texture %s loads" % t)
		if tex != null:
			var w: int = tex.get_width()
			var h: int = tex.get_height()
			_check(w == h and w <= 1024 and w >= 256 and (w & (w - 1)) == 0, "texture %s is a power-of-two square <= 1024 (%dx%d)" % [t, w, h])
		var mp: String = MAT_DIR + t + ".tres"
		var mat: Material = load(mp) as Material if ResourceLoader.exists(mp) else null
		_check(mat is StandardMaterial3D or _is_wall(mat), "material %s is a StandardMaterial3D or a dirty wall" % t)
		if mat != null and tex != null:
			_check(_albedo_path(mat) == tp, "material %s samples %s" % [t, tp])
	for t: String in V3_TEXTURES:
		var tp: String = TEX_DIR + t + ".png"
		var tex: Texture2D = load(tp) as Texture2D if ResourceLoader.exists(tp) else null
		_check(tex != null and tex.get_width() == tex.get_height() and tex.get_width() <= 1024 and tex.get_width() >= 256, "V3 texture %s is a square <= 1024 px" % t)
		for mn: String in V3_TEXTURES[t] as Array:
			var mat: Material = load(MAT_DIR + mn + ".tres") as Material
			_check(mat != null and _albedo_path(mat) == tp, "material %s samples %s (%s)" % [mn, t, _albedo_path(mat)])
	# The arenas' own ground patches (maps/streets): lawns, park paths, the rim lot.
	for c: Array in [["res://maps/streets/grass.tres", "grass"], ["res://maps/streets/park_path.tres", "gravel"], ["res://maps/streets/lot_asphalt.tres", "asphalt"]]:
		var gm: Material = load(String(c[0])) as Material
		_check(gm != null and _albedo_path(gm) == TEX_DIR + String(c[1]) + ".png", "%s samples %s" % [String(c[0]).get_file(), c[1]])
	var arr: TextureLayered = load(DIRT_WALLS) as TextureLayered if ResourceLoader.exists(DIRT_WALLS) else null
	_check(arr != null and arr.get_layers() >= DIRT_VARIANTS_MIN and arr.get_width() == arr.get_height() and arr.get_width() <= 1024, "dirt_walls: >= %d square variants <= 1024 px (%s)" % [DIRT_VARIANTS_MIN, "%d x %dpx" % [arr.get_layers(), arr.get_width()] if arr else "missing"])
	# Every wall material picks its dirt from that array.
	var walls: int = 0
	for f: String in DirAccess.get_files_at(MAT_DIR):
		var mat: Material = load(MAT_DIR + f) as Material if f.ends_with(".tres") else null
		if _is_wall(mat):
			walls += 1
			var sm: ShaderMaterial = mat as ShaderMaterial
			var dl: TextureLayered = sm.get_shader_parameter(&"dirt_layers") as TextureLayered
			_check(dl != null and dl.resource_path == DIRT_WALLS and float(sm.get_shader_parameter(&"dirt_strength")) > 0.0, "wall %s: dirt from dirt_walls" % f)
	_check(walls >= 13, "the brick, concrete, plaster, stucco and siding walls wear the dirty-wall shader (%d)" % walls)


func _is_wall(m: Material) -> bool:
	return m is ShaderMaterial and (m as ShaderMaterial).shader != null and (m as ShaderMaterial).shader.resource_path == WALL_SHADER


## The city texture a material samples: a StandardMaterial3D's albedo, a wall's texture_albedo.
func _albedo_path(m: Material) -> String:
	var t: Texture2D = null
	if m is StandardMaterial3D:
		t = (m as StandardMaterial3D).albedo_texture
	elif _is_wall(m):
		t = (m as ShaderMaterial).get_shader_parameter(&"texture_albedo") as Texture2D
	return t.resource_path if t != null else ""


func _check_import_scripts() -> void:
	# Every copied layer constant still equals Motor's; each script copies at least one.
	for p: String in LAYER_SCRIPTS:
		_check(FileAccess.file_exists(p), "%s exists" % p)
		if not FileAccess.file_exists(p):
			continue
		var s: Script = load(p) as Script
		var consts: Dictionary = {} if s == null else s.get_script_constant_map()
		var copied: int = 0
		for k: String in MOTOR_LAYERS:
			if consts.has(k):
				copied += 1
				_check(consts[k] == MOTOR_LAYERS[k], "%s %s == Motor.%s (%s)" % [p.get_file(), k, k, consts[k]])
		_check(copied >= 1, "%s copies Motor's layer constants (%d)" % [p.get_file(), copied])
	# No import script or prop script preloads motor.gd (it fails in headless / --script imports).
	var scripts: Array[String] = []
	for d: String in NO_MOTOR_DIRS:
		_gd_files(d, scripts)
	var offenders: Array[String] = []
	for p: String in scripts:
		if FileAccess.get_file_as_string(p).contains(MOTOR_PRELOAD):
			offenders.append(p)
	_check(scripts.size() >= LAYER_SCRIPTS.size() and offenders.is_empty(), "no script under assets/ or props/ preloads motor.gd (%d scanned, offenders %s)" % [scripts.size(), offenders])
	# Every kit glb imports with the interior script.
	for pname: String in PIECES:
		var cfg: ConfigFile = ConfigFile.new()
		var ok: bool = cfg.load("res://assets/models/interior/%s.glb.import" % pname) == OK
		_check(ok and String(cfg.get_value("params", "import_script/path", "")) == INTERIOR_IMPORT, "%s.glb imports with interior_post_import.gd" % pname)
	# The importer's rules, both ways (the kit itself only exercises the no_wallrun == true side).
	var imp: Script = load(INTERIOR_IMPORT) as Script
	var cases: Array[Array] = [
		[Vector3(2.4, 1.9, 0.5), true], [Vector3(4.0, 3.5, 1.0), false], [Vector3(1.5, 4.0, 1.5), true],
		[Vector3(0.5, 3.2, 2.5), false], [Vector3(2.0, 3.0, 0.4), false], [Vector3(6.0, 2.99, 6.0), true],
	]
	for c: Array in cases:
		var got: bool = imp.call("needs_no_wallrun", AABB(Vector3.ZERO, c[0] as Vector3))
		_check(got == bool(c[1]), "no_wallrun rule: %s -> %s (got %s)" % [c[0], c[1], got])
	for c: Array in [["city_wood", "wood"], ["city_wood.001", "wood"], ["city_wood_001", "wood"], ["city_wood_dark", "wood_dark"], ["city_metal_paint_002", "metal_paint"]]:
		var key: String = imp.call("city_key", String(c[0]))
		_check(key == String(c[1]), "city material key: %s -> %s (got %s)" % [c[0], c[1], key])
	for c: Array in [["FloorDeck", Motor.L_FLOOR], ["RoofA", Motor.L_FLOOR], ["GroundSlab", Motor.L_SOLID], ["Collision", Motor.L_WALL],
			["Collision_OPEN", Motor.L_OPEN], ["FloorClutterCol_Rubble_1_OPEN", Motor.L_OPEN_FLOOR], ["Shot", Motor.L_SHOT]]:
		var layer: int = imp.call("layer_for", String(c[0]))
		_check(layer == int(c[1]), "layer by prefix: %s -> %d (got %d)" % [c[0], c[1], layer])
	# Every shared city material is object-space triplanar (it must tile on any mesh, UVs or not),
	# except the untextured transparent ones (V2: glass and water, kit.py PLAIN), which tile nothing.
	for f: String in DirAccess.get_files_at(MAT_DIR):
		if f.ends_with(".tres"):
			var wall: Material = load(MAT_DIR + f) as Material
			if _is_wall(wall):
				# The wall shader is object-space triplanar by construction (VERTEX, not world).
				_check(_albedo_path(wall).begins_with(TEX_DIR), "material %s: dirty wall on a city texture" % f)
				continue
			var m: StandardMaterial3D = load(MAT_DIR + f) as StandardMaterial3D
			if m != null and m.albedo_texture == null and m.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
				_check(true, "material %s: untextured and transparent (glass or water)" % f)
				continue
			_check(m != null and m.uv1_triplanar and not m.uv1_world_triplanar and m.albedo_texture != null and m.albedo_texture.resource_path.begins_with(TEX_DIR), "material %s: object-space triplanar on a city texture" % f)


func _gd_files(dir: String, out: Array[String]) -> void:
	for f: String in DirAccess.get_files_at(dir):
		if f.ends_with(".gd"):
			out.append(dir.path_join(f))
	for d: String in DirAccess.get_directories_at(dir):
		_gd_files(dir.path_join(d), out)


func _meshes(n: Node, out: Array[MeshInstance3D]) -> void:
	if n is MeshInstance3D:
		out.append(n as MeshInstance3D)
	for c: Node in n.get_children():
		_meshes(c, out)


func _bodies(n: Node, out: Array[CollisionObject3D]) -> void:
	if n is CollisionObject3D:
		out.append(n as CollisionObject3D)
	for c: Node in n.get_children():
		_bodies(c, out)


func _lights(n: Node, out: Array[Light3D]) -> void:
	if n is Light3D:
		out.append(n as Light3D)
	for c: Node in n.get_children():
		_lights(c, out)


## The variants of a piece block a player alike: each is fitted to its own drawn shape
## (shot_shapes.py fit_bodies), so their boxes may differ by a few centimeters.
const VARIANT_SLACK: float = 0.06


static func _near_box(a: AABB, b: AABB) -> bool:
	return a.grow(VARIANT_SLACK).encloses(b) and b.grow(VARIANT_SLACK).encloses(a)


## Union of the body's shape bounds in world space; shapes counts non-null shapes.
func _collision_aabb(body: CollisionObject3D) -> Dictionary:
	var box: AABB = AABB()
	var found: int = 0
	for s: Node in body.get_children():
		var cs: CollisionShape3D = s as CollisionShape3D
		if cs == null or cs.shape == null:
			continue
		var b: AABB = cs.global_transform * cs.shape.get_debug_mesh().get_aabb()
		box = b if found == 0 else box.merge(b)
		found += 1
	return {"aabb": box, "shapes": found}


func _check_piece(pname: String, spec: Dictionary) -> void:
	var path: String = DIR + pname + ".tscn"
	if not ResourceLoader.exists(path):
		_check(false, "%s: scene exists" % pname)
		return
	var root: Node3D = (load(path) as PackedScene).instantiate() as Node3D
	add_child(root)
	_check(root.name == pname, "%s: root named after the piece (%s)" % [pname, root.name])

	var meshes: Array[MeshInstance3D] = []
	_meshes(root, meshes)
	var box: AABB = AABB()
	var first: bool = true
	var tris: int = 0
	var city: int = 0
	for m: MeshInstance3D in meshes:
		var b: AABB = m.global_transform * m.get_aabb()
		box = b if first else box.merge(b)
		first = false
		tris += m.mesh.get_faces().size() / 3
		for i: int in m.mesh.get_surface_count():
			var mat: Material = m.get_active_material(i)
			if mat != null and (mat.resource_path.begins_with(MAT_DIR) or mat.resource_path == FLAT_MATERIAL):
				city += 1
	_check(not first, "%s: has visible meshes (%d)" % [pname, meshes.size()])
	if first:
		root.queue_free()
		return
	_check(city >= 1, "%s: wears a shared material (%d surfaces)" % [pname, city])
	if spec.has("max_tris"):
		_check(tris <= int(spec["max_tris"]), "%s: %d triangles <= %d" % [pname, tris, int(spec["max_tris"])])
	_check(absf(box.position.y) <= 0.02, "%s: base on y=0 (%.3f)" % [pname, box.position.y])
	var c: Vector3 = box.get_center()
	_check(absf(c.x) <= 0.1 and absf(c.z) <= 0.1, "%s: centered in XZ (%.3f, %.3f)" % [pname, c.x, c.z])
	var want: Vector3 = spec["size"]
	for i: int in 3:
		var tol: float = maxf(want[i] * 0.3, 0.15)
		_check(absf(box.size[i] - want[i]) <= tol, "%s: size axis %d %.2f vs %.2f" % [pname, i, box.size[i], want[i]])

	var bodies: Array[CollisionObject3D] = []
	_bodies(root, bodies)
	# What bullets hit (the drawn surface, when a simple shape covers gaps) is its own body.
	var shots: int = bodies.filter(func(b: CollisionObject3D) -> bool: return b.collision_layer == Motor.L_SHOT).size()
	bodies = bodies.filter(func(b: CollisionObject3D) -> bool: return b.collision_layer != Motor.L_SHOT)
	var open: int = bodies.filter(func(b: CollisionObject3D) -> bool: return b.collision_layer == Motor.L_OPEN).size()
	_check(shots == (1 if open > 0 else 0), "%s: one L_SHOT body if a body is L_OPEN, else none (%d open, %d shot)" % [pname, open, shots])
	if spec["solid"]:
		_check(not bodies.is_empty(), "%s: has a collision body" % pname)
		var all_box: AABB = AABB()
		for bi: int in bodies.size():
			var body: CollisionObject3D = bodies[bi]
			_check(body is StaticBody3D, "%s: body %d is a StaticBody3D" % [pname, bi])
			_check(body.collision_layer == Motor.L_WALL or body.collision_layer == Motor.L_OPEN, "%s: body %d layer == L_WALL or L_OPEN (%d)" % [pname, bi, body.collision_layer])
			_check(body.collision_mask == 0, "%s: body %d mask == 0 (%d)" % [pname, bi, body.collision_mask])
			var col: Dictionary = _collision_aabb(body)
			_check(int(col["shapes"]) >= 1, "%s: body %d has a shape" % [pname, bi])
			var cb: AABB = col["aabb"]
			all_box = cb if bi == 0 else all_box.merge(cb)
			var expect: bool = cb.size.y < WALLRUN_MIN_HEIGHT or maxf(cb.size.x, cb.size.z) < WALLRUN_MIN_WIDTH
			_check(body.has_meta(NO_WALLRUN_META) == expect, "%s: body %d no_wallrun == %s (%.2f x %.2f x %.2f)" % [pname, bi, expect, cb.size.x, cb.size.y, cb.size.z])
		if not bodies.is_empty():
			_col_boxes[pname] = all_box
			if spec.has("collision_as") and _col_boxes.has(String(spec["collision_as"])):
				var other: AABB = _col_boxes[String(spec["collision_as"])]
				_check(_near_box(other, all_box), "%s: the same collision as %s (%s vs %s)" % [pname, spec["collision_as"], all_box, other])
			_check(box.grow(0.1).encloses(all_box), "%s: collision sits inside the visual bounds" % pname)
			for i: int in 3:
				_check(all_box.size[i] >= box.size[i] * 0.6, "%s: collision axis %d covers the piece (%.2f vs %.2f)" % [pname, i, all_box.size[i], box.size[i]])
	else:
		_check(bodies.is_empty(), "%s: clutter, no collision object (%d)" % [pname, bodies.size()])

	var lights: Array[Light3D] = []
	_lights(root, lights)
	_check(lights.size() >= int(spec.get("lights", 0)), "%s: at least %d light(s) (%d)" % [pname, int(spec.get("lights", 0)), lights.size()])
	for l: Light3D in lights:
		_check(not l.shadow_enabled, "%s: light %s casts no shadow" % [pname, l.name])
		var omni: OmniLight3D = l as OmniLight3D
		_check(omni == null or omni.omni_range <= LIGHT_MAX_RANGE, "%s: light %s range <= %.1f m" % [pname, l.name, LIGHT_MAX_RANGE])
	print("INFO %s: %d tris, %d lights, %d bodies" % [pname, tris, lights.size(), bodies.size()])
	root.queue_free()
