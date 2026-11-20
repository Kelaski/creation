@tool
extends EditorScenePostImport
## Buildings: the importer-generated StaticBody3Ds (from the -col / -convcol meshes) get a layer by
## name prefix -- Floor* / Roof* = Motor.L_FLOOR, Ground* = Motor.L_SOLID, anything else = Motor.L_WALL
## -- and collide with nothing (mask 0). Solid roof and yard clutter bodies (ClutterCol_* /
## FloorClutterCol_*, task CC) also get the street props' no_wallrun size rule. Blender empties
## (Stair0..N, RoofAccess, Sign) come in as plain Node3Ds and become Marker3Ds with the same name
## and transform. The detailed models' city_*
## materials (Blender placeholders) are swapped for the shared res://assets/materials/city/*.tres,
## named the way the furniture kit's import names them (InteriorImport.city_key).

## Motor's layers, copied rather than preloaded: player/motor/motor.gd does not compile in --script /
## headless import mode (no NetworkTime autoload), and a failed preload once left an import cache
## without the no_wallrun meta. tests/headless/interior_props_check.gd asserts they still match.
const L_FLOOR: int = 1  ## Motor.L_FLOOR
const L_WALL: int = 2  ## Motor.L_WALL
const L_SOLID: int = 16  ## Motor.L_SOLID
const NO_WALLRUN_META: StringName = &"no_wallrun"  ## MotorProbe.NO_WALLRUN_META
const WALLRUN_MIN_HEIGHT: float = 3.0
const WALLRUN_MIN_WIDTH: float = 2.0
## Solid clutter bodies (ClutterCol_* on L_WALL, FloorClutterCol_* rubble mounds on L_FLOOR).
const CLUTTER_COL: String = "ClutterCol_"
const CITY_PREFIX: String = "city_"
const CITY_DIR: String = "res://assets/materials/city/"
## The detailed models' flat painted colours, merged in Blender into one material carrying them as
## vertex colours (detail.py flatten_colors): it becomes this shared vertex-colour material.
const FLAT_NAME: String = "vcol_flat"
const FLAT_MATERIAL: String = "res://assets/materials/buildings/vcol_flat.tres"
## The furniture kit's import script: its static city_key() names the shared material.
const InteriorImport: GDScript = preload("res://assets/models/interior/interior_post_import.gd")


func _post_import(scene: Node) -> Object:
	_fix(scene, scene)
	return scene


func _fix(n: Node, root: Node) -> void:
	if n is MeshInstance3D:
		_city_materials(n as MeshInstance3D)
	if n is StaticBody3D:
		var body: StaticBody3D = n as StaticBody3D
		# The importer leaves the -col mesh as the visible mesh and hangs a body named "StaticBody3D"
		# under it: the mesh's name (Floor2, WallFront...) is the one that carries the prefix.
		if n.get_parent() is MeshInstance3D:
			body.name = n.get_parent().name
		body.collision_layer = _layer_for(String(body.name))
		body.collision_mask = 0
		# Solid roof and yard clutter (task CC, detail.py clutter(col=...)): the street props'
		# no_wallrun size rule. The building's own walls and floors keep wall runs.
		if String(body.name).contains(CLUTTER_COL) and needs_no_wallrun(_shape_aabb(body)):
			body.set_meta(NO_WALLRUN_META, true)
	# Children first: replacing a marker mutates the child list.
	for c: Node in n.get_children():
		_fix(c, root)
	for c: Node in n.get_children():
		if _is_empty(c):
			_to_marker(c, n, root)


## A plain Node3D with no children, no script: what the glTF importer makes of a Blender empty.
func _is_empty(n: Node) -> bool:
	return n.get_class() == "Node3D" and n.get_child_count() == 0


func _to_marker(old: Node, parent: Node, root: Node) -> void:
	var m: Marker3D = Marker3D.new()
	m.transform = (old as Node3D).transform
	var old_name: String = String(old.name)
	var idx: int = old.get_index()
	parent.remove_child(old)
	old.free()
	m.name = old_name
	parent.add_child(m)
	parent.move_child(m, idx)
	m.owner = root


## Detailed models (Tasks 5-7): surfaces whose glTF material is named city_<name> get the shared
## res://assets/materials/city/<name>.tres (the .glb carries no images), the furniture kit's rule.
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
		var path: String = CITY_DIR + InteriorImport.city_key(cur.resource_name) + ".tres"
		if ResourceLoader.exists(path):
			mesh.surface_set_material(i, load(path) as Material)
		else:
			push_warning("building_post_import: %s has no shared material %s" % [mi.name, path])


## The street props' rule: wall runs never start off collision under 3 m tall or 2 m wide.
static func needs_no_wallrun(box: AABB) -> bool:
	return box.size.y < WALLRUN_MIN_HEIGHT or maxf(box.size.x, box.size.z) < WALLRUN_MIN_WIDTH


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


static func _layer_for(body_name: String) -> int:
	if body_name.begins_with("Floor") or body_name.begins_with("Roof"):
		return L_FLOOR
	if body_name.begins_with("Ground"):
		return L_SOLID
	return L_WALL
