class_name Door
extends Node3D
## One working door leaf (decision 2026-12-01), built by DoorSystem at a building's DoorSlot marker:
## the hinge at the marker, the leaf along local +X, closed across the doorway at mid-wall. It swings
## on its hinge by a signed open fraction: +1 is 90 degrees open onto the local +Z side, -1 onto -Z.
## Its body is on Motor.L_DOOR (blocks players and shots, Phantom phases through). Nothing here
## keeps state: DoorSystem owns the fractions (rolled back by netfox) and calls set_frac.
## The leaf is door.glb's mesh built for exactly its size (door_py/door_set.py: one mesh per doorway
## size, stiles, knob and hinges at their real sizes), never a stretched one. It fills its share of
## the opening: HINGE_GAP at the hinge, LATCH_GAP at the latch (a double door's leaves meet
## 2 x LATCH_GAP apart). It turns about its hinge-edge corner on the side it opens to, so a leaf
## that fills the opening still swings clear of the jamb.

const L_DOOR: int = 8  ## Motor.L_DOOR (copied: no dependency on the motor)
const LEAF_SCENE: PackedScene = preload("res://assets/models/interior/door.glb")
## The leaf every size falls back to (scaled, with a warning) when door.glb has none of its size.
const DEFAULT_KEY: String = "Door_w1000_h2200"
const DEFAULT_W: float = 1.0
const DEFAULT_H: float = 2.2
const THICK: float = 0.045
const MAX_DEG: float = 90.0
## Clearances round a closed leaf (detail.py DOOR_HINGE_GAP / DOOR_LATCH_GAP, which name the leaf
## sizes door_set.py builds).
const HINGE_GAP: float = 0.003
const LATCH_GAP: float = 0.002
const PAINT_DIR: String = "res://assets/materials/city/"

var index: int = -1
var style: int = 0  ## which of door.glb's leaves it wears
var width: float = 1.0  ## the leaf (its slot less HINGE_GAP and LATCH_GAP)
var height: float = 2.1
## The furthest fraction it can open each way before meeting a wall or furniture: [-Z side, +Z side].
var max_open: PackedFloat32Array = PackedFloat32Array([1.0, 1.0])
var body: StaticBody3D
var shape: BoxShape3D
var _pivot: Node3D


## Builds the leaf for a doorway slot `w` wide and `h` tall, painted with city material `paint`, in
## one of door.glb's styles (door_set.py: 0 raised panels, 1 lying panels, 2 steel, 3 porthole).
func build(w: float, h: float, paint: String, leaf_style: int = 0) -> void:
	width = maxf(0.2, w - HINGE_GAP - LATCH_GAP)
	height = h
	style = leaf_style
	_pivot = Node3D.new()
	_pivot.name = "Hinge"
	add_child(_pivot)
	# The slot's paint names the plank family (paintwood, _red, _green); a leaf wears the smooth
	# door paint of the same tint (doorpaint*.tres: no plank seams across the door).
	var leaf: MeshInstance3D = leaf_instance(width, height, paint.replace("paintwood", "doorpaint"), 0, style)
	leaf.name = "Leaf"
	_pivot.add_child(leaf)
	body = StaticBody3D.new()
	body.name = "Body"
	body.collision_layer = L_DOOR
	body.collision_mask = 0
	body.set_meta(&"door", self)
	var cs := CollisionShape3D.new()
	shape = BoxShape3D.new()
	shape.size = Vector3(width, height, THICK)
	cs.shape = shape
	cs.position = Vector3(width * 0.5, height * 0.5, 0.0)
	body.add_child(cs)
	_pivot.add_child(body)
	set_frac(0.0)


## Swings the leaf to open fraction f (-1..1).
func set_frac(f: float) -> void:
	_pivot.transform = leaf_transform(f)


## The leaf's frame (hinge edge, mid-thickness, at its foot) in the door's frame at open fraction f:
## turned about the hinge-edge corner on the side it opens to (shut, both corners agree).
func leaf_transform(f: float) -> Transform3D:
	var q: Vector3 = Vector3(0.0, 0.0, (THICK * 0.5) if f > 0.0 else (-THICK * 0.5))
	var turn: Transform3D = Transform3D(Basis(Vector3.UP, -f * deg_to_rad(MAX_DEG)), Vector3.ZERO)
	return Transform3D(Basis.IDENTITY, Vector3(HINGE_GAP, 0.0, 0.0) + q) * turn * Transform3D(Basis.IDENTITY, -q)


## The body's box center transform (world) at open fraction f, shrunk boxes use it for queries.
func box_transform_at(f: float) -> Transform3D:
	return global_transform * leaf_transform(f) * Transform3D(Basis.IDENTITY, Vector3(width * 0.5, height * 0.5, 0.0))


## Which side of the closed leaf a point is on: +1 the local +Z side, -1 the -Z side.
func side_of(p: Vector3) -> int:
	return 1 if (global_transform.affine_inverse() * p).z >= 0.0 else -1


## door.glb's node name for a w x h leaf with damage seed `damage`, in style `style` (door_set.py door_key).
static func leaf_key(w: float, h: float, damage: int, style: int = 0) -> String:
	return "Door_w%04d_h%04d" % [roundi(w * 1000.0), roundi(h * 1000.0)] + ("_d%d" % damage if damage != 0 else "") + ("_s%d" % style if style != 0 else "")


## True when door.glb has a leaf built for exactly this size and damage.
static func has_leaf(w: float, h: float, damage: int, style: int = 0) -> bool:
	var src: Node = LEAF_SCENE.instantiate()
	var ok: bool = src.find_child(leaf_key(w, h, damage, style), true, false) is MeshInstance3D
	src.free()
	return ok


## The w x h leaf (hinge edge on x = 0, the leaf along +X, centered on z = 0) as a MeshInstance3D in
## door paint `paint` (doorpaint, doorpaint_red, doorpaint_green): door.glb's mesh of that size and
## damage, or the default leaf scaled to it when door.glb has none (rebuild it: door_set.py).
static func leaf_instance(w: float, h: float, paint: String, damage: int, style: int = 0) -> MeshInstance3D:
	var src: Node = LEAF_SCENE.instantiate()
	var key: String = leaf_key(w, h, damage, style)
	var found: MeshInstance3D = src.find_child(key, true, false) as MeshInstance3D
	var mi: MeshInstance3D = MeshInstance3D.new()
	if found != null:
		mi.mesh = found.mesh
	else:
		push_warning("door.glb has no %s: the default leaf is stretched to it (rebuild it: door_set.py)" % key)
		mi.mesh = (src.find_child(DEFAULT_KEY, true, false) as MeshInstance3D).mesh
		mi.scale = Vector3(w / DEFAULT_W, h / DEFAULT_H, 1.0)
	src.free()
	var tint: Material = paint_material(paint)
	if tint != null:
		_repaint(mi, tint)
	return mi


## The door paint `paint` (doorpaint, doorpaint_red, doorpaint_green) a leaf wears over the model's
## own, or null for the model's own (plain doorpaint, or a name with no material).
static func paint_material(paint: String) -> Material:
	if paint == "doorpaint" or not ResourceLoader.exists(PAINT_DIR + paint + ".tres"):
		return null
	return load(PAINT_DIR + paint + ".tres") as Material


## The leaf as a plain mesh, no Door and no body: a door that is only dressing (open flat,
## hanging, leaning, fallen, damaged by seed `damage`), which building_post_import puts in a
## building model at a DecoDoor empty (detail.py deco_door). Hinge at the origin, leaf along +X.
static func dressing(w: float, h: float, paint: String, damage: int) -> MeshInstance3D:
	var mi: MeshInstance3D = leaf_instance(w, h, paint, damage)
	mi.name = "Leaf"
	return mi


static func _repaint(mi: MeshInstance3D, m: Material) -> void:
	if mi.mesh == null:
		return
	for i: int in mi.mesh.get_surface_count():
		var cur: Material = mi.mesh.surface_get_material(i)
		if cur != null and cur.resource_path.get_file() == "doorpaint.tres":
			mi.set_surface_override_material(i, m)
