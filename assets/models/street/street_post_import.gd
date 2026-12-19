@tool
extends EditorScenePostImport
## Street props: the importer-generated StaticBody3D (from the -col / -convcol meshes) goes on
## Motor.L_WALL ("walls and furniture") and collides with nothing (mask 0). A prop whose collision
## is under WALLRUN_MIN_HEIGHT tall or WALLRUN_MIN_WIDTH wide (fountain, planter, cars, bus stop,
## lamp posts, benches...) is flagged no-wallrun: wall runs never start off it.

## Motor's layer, copied rather than preloaded: player/motor/motor.gd does not compile in --script /
## headless import mode (no NetworkTime autoload), and a failed preload once left an import cache
## without the no_wallrun meta. tests/headless/interior_props_check.gd asserts it still matches Motor.
const Parts: GDScript = preload("res://assets/models/import_parts.gd")
const L_WALL: int = 2  ## Motor.L_WALL
const L_SHOT: int = 2048  ## Motor.L_SHOT
const L_OPEN: int = 4096  ## Motor.L_OPEN
const SHOT: String = "Shot"  ## the generators' bullet surface (assets/source/style/shot_shapes.py)
const OPEN_MARK: String = "_OPEN"  ## ...and the mark on a body that lets shots by
const NO_WALLRUN_META: StringName = &"no_wallrun"  ## MotorProbe.NO_WALLRUN_META
const WALLRUN_MIN_HEIGHT: float = 3.0
const WALLRUN_MIN_WIDTH: float = 2.0


func _post_import(scene: Node) -> Object:
	Parts.merge(scene)
	_fix(scene)
	return scene


func _fix(n: Node) -> void:
	if n is MeshInstance3D:
		_flat_material(n as MeshInstance3D)
		_city_material(n as MeshInstance3D)
	if n is StaticBody3D:
		var body: StaticBody3D = n as StaticBody3D
		var key: String = String(body.name)
		var shot: bool = key.begins_with(SHOT)
		body.collision_layer = L_SHOT if shot else (L_OPEN if key.contains(OPEN_MARK) else L_WALL)
		body.collision_mask = 0
		if body.collision_layer == L_SHOT:
			_both_sides(body)
		if not shot:
			body.name = "Collision"
		var box: AABB = _shape_aabb(body)
		if box.size.y < WALLRUN_MIN_HEIGHT or maxf(box.size.x, box.size.z) < WALLRUN_MIN_WIDTH:
			body.set_meta(NO_WALLRUN_META, true)
	for c: Node in n.get_children():
		_fix(c)


## Flat painted colors merged in Blender into one material carrying them as vertex colors (the
## redone cars, assets/source/street/street_py/cars.py): it becomes the buildings' shared
## vertex-color material, so a car draws its paint, chrome, glass and rubber in one call.
const FLAT_NAME: String = "vcol_flat"
const FLAT_MATERIAL: String = "res://assets/materials/buildings/vcol_flat.tres"


func _flat_material(mi: MeshInstance3D) -> void:
	var mesh: Mesh = mi.mesh
	if mesh == null:
		return
	for i: int in mesh.get_surface_count():
		var cur: Material = mesh.surface_get_material(i)
		if cur != null and cur.resource_name.begins_with(FLAT_NAME):
			mesh.surface_set_material(i, load(FLAT_MATERIAL) as Material)


## Shared city materials (Q2: the redone props wear the furniture woods, brick and concrete):
## surfaces whose glTF material is named city_<name> get res://assets/materials/city/<name>.tres,
## as the interior and building imports do (the .glb carries no images).
const CITY_PREFIX: String = "city_"
const CITY_DIR: String = "res://assets/materials/city/"


func _city_material(mi: MeshInstance3D) -> void:
	var mesh: Mesh = mi.mesh
	if mesh == null:
		return
	for i: int in mesh.get_surface_count():
		var cur: Material = mesh.surface_get_material(i)
		if cur == null or not cur.resource_name.begins_with(CITY_PREFIX):
			continue
		var path: String = CITY_DIR + _city_key(cur.resource_name) + ".tres"
		if ResourceLoader.exists(path):
			mesh.surface_set_material(i, load(path) as Material)
		else:
			push_warning("street_post_import: %s has no shared material %s" % [mi.name, path])


## city_wood, city_wood.001 and city_wood_001 all mean "wood" (InteriorImport.city_key's rule,
## copied: an import script must not load another import script's class in --script mode).
static func _city_key(material_name: String) -> String:
	var key: String = material_name.trim_prefix(CITY_PREFIX).get_slice(".", 0)
	var tail: String = key.get_slice("_", key.get_slice_count("_") - 1)
	if key.get_slice_count("_") > 1 and tail.length() == 3 and tail.is_valid_int():
		key = key.trim_suffix("_" + tail)
	return key


## The body's collision shapes' bounds, in the body's parent space.
func _shape_aabb(body: StaticBody3D) -> AABB:
	var out: AABB = AABB()
	var first: bool = true
	for c: Node in body.get_children():
		var cs: CollisionShape3D = c as CollisionShape3D
		if cs == null or cs.shape == null:
			continue
		var bb: AABB = body.transform * cs.transform * cs.shape.get_debug_mesh().get_aabb()
		out = bb if first else out.merge(bb)
		first = false
	return out


## The bullet surface stops shots from both sides: thin sheets and cut-open shells have no inner face.
static func _both_sides(body: StaticBody3D) -> void:
	for c: Node in body.get_children():
		var cs: CollisionShape3D = c as CollisionShape3D
		if cs != null and cs.shape is ConcavePolygonShape3D:
			(cs.shape as ConcavePolygonShape3D).backface_collision = true
