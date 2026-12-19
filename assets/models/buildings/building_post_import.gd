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
const L_SHOT: int = 2048  ## Motor.L_SHOT
const L_OPEN: int = 4096  ## Motor.L_OPEN
const L_OPEN_FLOOR: int = 8192  ## Motor.L_OPEN_FLOOR
const SHOT: String = "Shot"  ## the generators' bullet surface (assets/source/style/shot_shapes.py)
const OPEN_MARK: String = "_OPEN"  ## ...and the mark on a body that lets shots by
const NO_WALLRUN_META: StringName = &"no_wallrun"  ## MotorProbe.NO_WALLRUN_META
const WALLRUN_MIN_HEIGHT: float = 3.0
const WALLRUN_MIN_WIDTH: float = 2.0
## Solid clutter bodies (ClutterCol_* on L_WALL, FloorClutterCol_* rubble mounds on L_FLOOR).
const CLUTTER_COL: String = "ClutterCol_"
const CITY_PREFIX: String = "city_"
const CITY_DIR: String = "res://assets/materials/city/"
## The detailed models' flat painted colors, merged in Blender into one material carrying them as
## vertex colors (detail.py flatten_colors): it becomes this shared vertex-color material.
const FLAT_NAME: String = "vcol_flat"
## The detailed models' glass mesh (panes and shards, detail.py finish_detail): Glass_<model>.
const GLASS_PREFIX: String = "Glass_"
## V2 interior lights (detail.py fixture_light): Light_<kind>_<n> empties become OmniLight3Ds (a
## desk lamp, kind "lamp", a SpotLight3D pointing down).
const LIGHT_PREFIX: String = "Light_"
## Dressing doors (detail.py deco_door): DecoDoor<n> empties become the working door's leaf (Door.dressing).
const DECO_DOOR_PREFIX: String = "DecoDoor"
const DoorScript: GDScript = preload("res://world/doors/door.gd")
## Labeled rooms and windows (preloaded: this runs at import).
const Labels: GDScript = preload("res://props/buildings/building_labels.gd")
## Per kind: color, energy, range (m). Warm: a fluorescent's warm white, a bulb's and a desk
## lamp's tungsten.
const LIGHT_KINDS: Dictionary = {
	"tube": [Color(1.0, 0.92, 0.8), 1.1, 5.5],
	"bulb": [Color(1.0, 0.72, 0.42), 1.0, 4.5],
	"lamp": [Color(1.0, 0.75, 0.46), 0.7, 2.2],
}
## A desk lamp's cone (half angle, degrees): wide enough to light the desk under its shade.
const LAMP_CONE_ANGLE: float = 60.0
const LIGHT_FADE_BEGIN: float = 45.0
const LIGHT_FADE_LENGTH: float = 10.0
## TimeOfDay.GROUP_INTERIOR / GROUP_SHOP, copied (this runs at import, TimeOfDay need not load).
const GROUP_INTERIOR: StringName = &"tod_interior"
const GROUP_SHOP: StringName = &"tod_shop"
const FLICKER_SCRIPT: String = "res://props/buildings/flicker_light.gd"
const BLINK_SCRIPT: String = "res://props/buildings/blink_light.gd"
const FLAT_MATERIAL: String = "res://assets/materials/buildings/vcol_flat.tres"
## The furniture kit's import script: its static city_key() names the shared material.
const Parts: GDScript = preload("res://assets/models/import_parts.gd")
const InteriorImport: GDScript = preload("res://assets/models/interior/interior_post_import.gd")


func _post_import(scene: Node) -> Object:
	Parts.merge(scene)
	_fix(scene, scene)
	# Labeled rooms and windows (BuildingLabels): every collision body of a building that has them
	# says so, and the motor then trusts the labels there over its shape guesses.
	var rooms: bool = not scene.find_children(Labels.ROOM_PREFIX + "*", "Area3D", true, false).is_empty()
	var windows: bool = not scene.find_children(Labels.WINDOW_PREFIX + "*", "Area3D", true, false).is_empty()
	for b: Node in scene.find_children("*", "StaticBody3D", true, false):
		if rooms:
			b.set_meta(Labels.META_ROOMS, true)
		if windows:
			b.set_meta(Labels.META_WINDOWS, true)
	return scene


func _fix(n: Node, root: Node) -> void:
	if n is MeshInstance3D:
		_city_materials(n as MeshInstance3D)
		# V2: a building's glass (detail.py finish_detail) casts no shadow: the sun and the
		# interior lights come through the panes.
		if String(n.name).begins_with(GLASS_PREFIX):
			(n as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if n is StaticBody3D:
		var body: StaticBody3D = n as StaticBody3D
		# The importer leaves the -col mesh as the visible mesh and hangs a body named "StaticBody3D"
		# under it: the mesh's name (Floor2, WallFront...) is the one that carries the prefix.
		if n.get_parent() is MeshInstance3D:
			body.name = n.get_parent().name
		body.collision_layer = _layer_for(String(body.name))
		body.collision_mask = 0
		if body.collision_layer == L_SHOT:
			_both_sides(body)
		# Solid roof and yard clutter (task CC, detail.py clutter(col=...)): the street props'
		# no_wallrun size rule. The building's own walls and floors keep wall runs.
		if String(body.name).contains(CLUTTER_COL) and needs_no_wallrun(_shape_aabb(body)):
			body.set_meta(NO_WALLRUN_META, true)
	# Children first: replacing a marker mutates the child list.
	for c: Node in n.get_children():
		_fix(c, root)
	for c: Node in n.get_children():
		if _is_empty(c):
			if String(c.name).begins_with(LIGHT_PREFIX):
				_to_light(c, n, root)
			elif String(c.name).begins_with(DECO_DOOR_PREFIX):
				_to_deco_door(c, n, root)
			elif String(c.name).begins_with(Labels.ROOM_PREFIX) or String(c.name).begins_with(Labels.WINDOW_PREFIX):
				_to_label(c, n, root)
			else:
				_to_marker(c, n, root)


## V2 interior lights: a Light_<kind>_<n> empty (detail.py fixture_light, in a fixture) becomes an
## OmniLight3D (a desk lamp: a SpotLight3D pointing down) in tod_interior (and tod_shop for a shop's fluorescents), set up by its kind, with
## FlickerLight or BlinkLight for a failing one. Its extras: kind, state, shop, shadow, and an
## optional energy and range.
func _to_light(old: Node, parent: Node, root: Node) -> void:
	var ex: Dictionary = old.get_meta(&"extras", {}) as Dictionary
	var kind: String = String(ex.get("kind", "bulb"))
	var spec: Array = LIGHT_KINDS.get(kind, LIGHT_KINDS["bulb"]) as Array
	# A desk lamp shines down out of its shade: a cone, not a ball of light.
	var l: Light3D = SpotLight3D.new() if kind == "lamp" else OmniLight3D.new()
	var state: String = String(ex.get("state", "on"))
	if state == "flicker":
		l.set_script(load(FLICKER_SCRIPT))
	elif state == "blink":
		l.set_script(load(BLINK_SCRIPT))
	l.transform = (old as Node3D).transform
	l.light_color = spec[0] as Color
	l.light_energy = float(ex.get("energy", spec[1]))
	var reach: float = float(ex.get("range", spec[2]))
	if l is SpotLight3D:
		var spot: SpotLight3D = l as SpotLight3D
		spot.rotate_object_local(Vector3.RIGHT, -PI / 2.0)  # -Z (the beam) straight down
		spot.spot_range = reach
		spot.spot_angle = LAMP_CONE_ANGLE
		spot.spot_attenuation = 1.2
	else:
		(l as OmniLight3D).omni_range = reach
		(l as OmniLight3D).omni_attenuation = 1.2
	l.shadow_enabled = int(ex.get("shadow", 0)) == 1
	# Seen through a window from far off it fades out (no cost there); never in a room you are in.
	l.distance_fade_enabled = true
	l.distance_fade_begin = LIGHT_FADE_BEGIN
	l.distance_fade_length = LIGHT_FADE_LENGTH
	var old_name: String = String(old.name)
	var idx: int = old.get_index()
	parent.remove_child(old)
	old.free()
	l.name = old_name
	parent.add_child(l)
	parent.move_child(l, idx)
	l.owner = root
	if state == "flicker":
		l.set(&"flicker_seed", old_name.hash() & 0xffff)
	elif state == "blink":
		var h: int = old_name.hash() & 0xffff
		l.set(&"on_time", 0.6 + float(h % 7) * 0.35)
		l.set(&"off_time", 0.08 + float(h % 5) * 0.05)
		l.set(&"phase", float(h % 11) * 0.1)
	l.add_to_group(GROUP_INTERIOR, true)
	if int(ex.get("shop", 0)) == 1:
		l.add_to_group(GROUP_SHOP, true)


## A DecoDoor<n> empty (detail.py deco_door): a door that is only dressing, the working door's own
## leaf (Door.dressing: door.glb's mesh built for its w x h and damage seed) at the empty's hinge,
## in its paint. Never opened: no Door, no
## DoorSystem slot. A solid one (extras solid 1: leaning, hanging) gets a box body round the leaf,
## ClutterCol_<name> on L_WALL like the other solid clutter (no "door" meta: Interact and slams
## pass it by).
func _to_deco_door(old: Node, parent: Node, root: Node) -> void:
	var ex: Dictionary = old.get_meta(&"extras", {}) as Dictionary
	var w: float = float(ex.get("w", 1.0))
	var h: float = float(ex.get("h", 2.1))
	var d: Node3D = Node3D.new()
	d.transform = (old as Node3D).transform
	var old_name: String = String(old.name)
	var idx: int = old.get_index()
	parent.remove_child(old)
	old.free()
	d.name = old_name
	parent.add_child(d)
	parent.move_child(d, idx)
	d.owner = root
	var leaf: MeshInstance3D = DoorScript.dressing(w, h, String(ex.get("paint", "doorpaint")), int(ex.get("damage", 0)))
	d.add_child(leaf)
	leaf.owner = root
	if int(ex.get("solid", 0)) == 1:
		var body: StaticBody3D = StaticBody3D.new()
		body.name = CLUTTER_COL + old_name
		body.collision_layer = L_WALL
		body.collision_mask = 0
		# One convex hull round the leaf, as the generator's clutter bodies are (building_contract_check).
		var cs: CollisionShape3D = CollisionShape3D.new()
		var hull: ConvexPolygonShape3D = ConvexPolygonShape3D.new()
		var t: float = DoorScript.THICK * 0.5
		var pts: PackedVector3Array = PackedVector3Array()
		for x: float in [0.0, w]:
			for y: float in [0.0, h]:
				for z: float in [-t, t]:
					pts.append(Vector3(x, y, z))
		hull.points = pts
		cs.shape = hull
		body.add_child(cs)
		d.add_child(body)
		body.owner = root
		cs.owner = root
		if needs_no_wallrun(_shape_aabb(body)):
			body.set_meta(NO_WALLRUN_META, true)


## A LabelRoom* / LabelWindow* empty (lib.py label_box) becomes its BuildingLabels Area3D. Extras:
## size [x, y, z] (local, meters) and, for a window, out [x, y, z] (its outward normal, local).
func _to_label(old: Node, parent: Node, root: Node) -> void:
	var ex: Dictionary = old.get_meta(&"extras", {}) as Dictionary
	var sz: Array = ex.get("size", [1.0, 1.0, 1.0]) as Array
	var window: bool = String(old.name).begins_with(Labels.WINDOW_PREFIX)
	var out: Vector3 = Vector3.ZERO
	if window:
		var o: Array = ex.get("out", [0.0, 0.0, 1.0]) as Array
		out = Vector3(float(o[0]), float(o[1]), float(o[2]))
	var a: Area3D = Labels.make_area(String(old.name), (old as Node3D).transform, Vector3(float(sz[0]), float(sz[1]), float(sz[2])),
			Labels.L_WINDOW if window else Labels.L_INTERIOR, out)
	var idx: int = old.get_index()
	parent.remove_child(old)
	old.free()
	parent.add_child(a)
	parent.move_child(a, idx)
	a.owner = root
	for c: Node in a.get_children():
		c.owner = root


## A plain Node3D with no children, no script: what the glTF importer makes of a Blender empty.
func _is_empty(n: Node) -> bool:
	return n.get_class() == "Node3D" and n.get_child_count() == 0


func _to_marker(old: Node, parent: Node, root: Node) -> void:
	var m: Marker3D = Marker3D.new()
	m.transform = (old as Node3D).transform
	# Its custom properties (a DoorSlot's leaf size and paint) stay with it.
	if old.has_meta(&"extras"):
		m.set_meta(&"extras", old.get_meta(&"extras"))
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
	if body_name.begins_with(SHOT):
		return L_SHOT
	if body_name.contains(OPEN_MARK):
		return L_OPEN_FLOOR if body_name.begins_with("Floor") or body_name.begins_with("Roof") else L_OPEN
	if body_name.begins_with("Floor") or body_name.begins_with("Roof"):
		return L_FLOOR
	if body_name.begins_with("Ground"):
		return L_SOLID
	return L_WALL


## The bullet surface stops shots from both sides: thin sheets and cut-open shells have no inner face.
static func _both_sides(body: StaticBody3D) -> void:
	for c: Node in body.get_children():
		var cs: CollisionShape3D = c as CollisionShape3D
		if cs != null and cs.shape is ConcavePolygonShape3D:
			(cs.shape as ConcavePolygonShape3D).backface_collision = true
