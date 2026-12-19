@tool
extends EditorScenePostImport
## Interior furniture kit: the importer-generated StaticBody3Ds (from the -col / -convcol meshes) get
## a layer by mesh-name prefix -- Floor* / Roof* = Motor.L_FLOOR, Ground* = Motor.L_SOLID, anything
## else = Motor.L_WALL -- and collide with nothing (mask 0). A body whose collision is under
## WALLRUN_MIN_HEIGHT tall or WALLRUN_MIN_WIDTH wide is flagged no_wallrun (the street props' rule).
## Surfaces whose glTF material is named city_<name> are given the shared
## res://assets/materials/city/<name>.tres (the .glb carries no images; textures live once in
## res://assets/textures/city/). The flat painted colors come merged as vertex colors on one material,
## vcol_flat (style kit, use_kit.py flatten_colors): it becomes the shared vertex-color material.

## Motor's layers, copied rather than preloaded: player/motor/motor.gd does not compile in --script /
## headless import mode (no NetworkTime autoload), and a failed preload once left an import cache
## without the no_wallrun meta. tests/headless/interior_props_check.gd asserts they still match.
const L_FLOOR: int = 1  ## Motor.L_FLOOR
const L_WALL: int = 2  ## Motor.L_WALL
const L_SOLID: int = 16  ## Motor.L_SOLID
const L_SHOT: int = 2048  ## Motor.L_SHOT
const L_OPEN: int = 4096  ## Motor.L_OPEN
const L_OPEN_FLOOR: int = 8192  ## Motor.L_OPEN_FLOOR
const SHOT: String = "Shot"  ## the generators' bullet surface (assets/source/style/shot_shapes.py)
const OPEN_MARK: String = "_OPEN"  ## ...and the mark on a body that lets shots by
const NO_WALLRUN_META: StringName = &"no_wallrun"  ## MotorProbe.NO_WALLRUN_META
const WALLRUN_MIN_HEIGHT: float = 3.0
const WALLRUN_MIN_WIDTH: float = 2.0
const Parts: GDScript = preload("res://assets/models/import_parts.gd")
const CITY_PREFIX: String = "city_"
const CITY_DIR: String = "res://assets/materials/city/"
const FLAT_NAME: String = "vcol_flat"
const FLAT_MATERIAL: String = "res://assets/materials/buildings/vcol_flat.tres"


func _post_import(scene: Node) -> Object:
	Parts.merge(scene)
	_fix(scene)
	return scene


func _fix(n: Node) -> void:
	if n is MeshInstance3D:
		_city_materials(n as MeshInstance3D)
	if n is StaticBody3D:
		var body: StaticBody3D = n as StaticBody3D
		# A -col / -convcol mesh keeps its MeshInstance3D and gets a child body named "StaticBody3D":
		# the mesh's name carries the prefix. A -colonly / -convcolonly body keeps the object's name.
		var on_mesh: bool = n.get_parent() is MeshInstance3D
		var key: String = String(n.get_parent().name) if on_mesh else String(body.name)
		body.collision_layer = layer_for(key)
		body.collision_mask = 0
		if body.collision_layer == L_SHOT:
			_both_sides(body)
		if on_mesh:
			body.name = "Collision"
		if needs_no_wallrun(_shape_aabb(body)):
			body.set_meta(NO_WALLRUN_META, true)
	for c: Node in n.get_children():
		_fix(c)


## The street props' rule: wall runs never start off collision under 3 m tall or 2 m wide.
static func needs_no_wallrun(box: AABB) -> bool:
	return box.size.y < WALLRUN_MIN_HEIGHT or maxf(box.size.x, box.size.z) < WALLRUN_MIN_WIDTH


## city_wood, city_wood.001 and city_wood_001 (a glTF-renamed duplicate) all mean "wood".
static func city_key(material_name: String) -> String:
	var key: String = material_name.trim_prefix(CITY_PREFIX).get_slice(".", 0)
	var tail: String = key.get_slice("_", key.get_slice_count("_") - 1)
	if key.get_slice_count("_") > 1 and tail.length() == 3 and tail.is_valid_int():
		key = key.trim_suffix("_" + tail)
	return key


static func layer_for(mesh_name: String) -> int:
	if mesh_name.begins_with(SHOT):
		return L_SHOT
	if mesh_name.contains(OPEN_MARK):
		return L_OPEN_FLOOR if mesh_name.begins_with("Floor") or mesh_name.begins_with("Roof") else L_OPEN
	if mesh_name.begins_with("Floor") or mesh_name.begins_with("Roof"):
		return L_FLOOR
	if mesh_name.begins_with("Ground"):
		return L_SOLID
	return L_WALL


func _city_materials(mi: MeshInstance3D) -> void:
	var mesh: Mesh = mi.mesh
	if mesh == null:
		return
	for i: int in mesh.get_surface_count():
		var cur: Material = mesh.surface_get_material(i)
		if cur != null and cur.resource_name.begins_with(FLAT_NAME):
			mesh.surface_set_material(i, load(FLAT_MATERIAL) as Material)
			continue
		if cur == null or not cur.resource_name.begins_with(CITY_PREFIX):
			continue
		var path: String = CITY_DIR + city_key(cur.resource_name) + ".tres"
		if ResourceLoader.exists(path):
			mesh.surface_set_material(i, load(path) as Material)
		else:
			push_warning("interior_post_import: %s has no shared material %s" % [mi.name, path])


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
