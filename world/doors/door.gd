class_name Door
extends Node3D
## One working door leaf (decision 2026-12-01), built by DoorSystem at a building's DoorSlot marker:
## the hinge at the marker, the leaf along local +X, closed across the doorway at mid-wall. It swings
## on its hinge by a signed open fraction: +1 is 90 degrees open onto the local +Z side, -1 onto -Z.
## Its body is on Motor.L_DOOR (blocks players and shots, Phantom phases through). Nothing here
## keeps state: DoorSystem owns the fractions (rolled back by netfox) and calls set_frac.

const L_DOOR: int = 8  ## Motor.L_DOOR (copied: no dependency on the motor)
const LEAF_SCENE: PackedScene = preload("res://assets/models/interior/door.glb")
const LEAF_W: float = 1.0  ## the leaf model's size (kit.py door())
const LEAF_H: float = 2.2
const THICK: float = 0.045
const MAX_DEG: float = 90.0
## The hinge sits this far in from the jamb, so an open leaf clears the jamb's face.
const HINGE_IN: float = 0.03
const PAINT_DIR: String = "res://assets/materials/city/"

var index: int = -1
var width: float = 1.0  ## the leaf (after HINGE_IN)
var height: float = 2.1
## The furthest fraction it can open each way before meeting a wall or furniture: [-Z side, +Z side].
var max_open: PackedFloat32Array = PackedFloat32Array([1.0, 1.0])
var body: StaticBody3D
var shape: BoxShape3D
var _pivot: Node3D


## Builds the leaf for a doorway slot `w` wide and `h` tall, painted with city material `paint`.
func build(w: float, h: float, paint: String) -> void:
	width = maxf(0.2, w - HINGE_IN)
	height = h
	_pivot = Node3D.new()
	_pivot.name = "Hinge"
	_pivot.position = Vector3(HINGE_IN, 0.0, 0.0)
	add_child(_pivot)
	var leaf: Node3D = LEAF_SCENE.instantiate() as Node3D
	leaf.name = "Leaf"
	leaf.scale = Vector3(width / LEAF_W, height / LEAF_H, 1.0)
	_pivot.add_child(leaf)
	# The slot's paint names the plank family (paintwood, _red, _green); a leaf wears the smooth
	# door paint of the same tint (doorpaint*.tres: no plank seams across the door).
	var tint: Material = paint_material(paint.replace("paintwood", "doorpaint"))
	if tint != null:
		_repaint(leaf, tint)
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


## Swings the leaf to open fraction f (-1..1).
func set_frac(f: float) -> void:
	_pivot.rotation.y = -f * deg_to_rad(MAX_DEG)


## The body's box centre transform (world) at open fraction f, shrunk boxes use it for queries.
func box_transform_at(f: float) -> Transform3D:
	var hinge: Transform3D = global_transform * Transform3D(Basis(Vector3.UP, -f * deg_to_rad(MAX_DEG)), Vector3(HINGE_IN, 0.0, 0.0))
	return hinge * Transform3D(Basis.IDENTITY, Vector3(width * 0.5, height * 0.5, 0.0))


## Which side of the closed leaf a point is on: +1 the local +Z side, -1 the -Z side.
func side_of(p: Vector3) -> int:
	return 1 if (global_transform.affine_inverse() * p).z >= 0.0 else -1


## The door paint `paint` (doorpaint, doorpaint_red, doorpaint_green) a leaf wears over the model's
## own, or null for the model's own (plain doorpaint, or a name with no material).
static func paint_material(paint: String) -> Material:
	if paint == "doorpaint" or not ResourceLoader.exists(PAINT_DIR + paint + ".tres"):
		return null
	return load(PAINT_DIR + paint + ".tres") as Material


## The leaf as plain meshes, no Door and no body: a door that is only dressing (open flat,
## hanging, leaning, fallen), which building_post_import puts in a building model at a DecoDoor
## empty (detail.py deco_door). The same model, scale and paint as a working leaf w x h, its hinge
## at the origin and the leaf along +X.
static func dressing(w: float, h: float, paint: String) -> Array[MeshInstance3D]:
	var src: Node3D = LEAF_SCENE.instantiate() as Node3D
	var scale: Transform3D = Transform3D(Basis.from_scale(Vector3(w / LEAF_W, h / LEAF_H, 1.0)), Vector3.ZERO)
	var tint: Material = paint_material(paint)
	var out: Array[MeshInstance3D] = []
	for n: Node in src.find_children("*", "MeshInstance3D", true, false):
		var s: MeshInstance3D = n as MeshInstance3D
		var xf: Transform3D = s.transform
		var p: Node = s.get_parent()
		while p != null:
			xf = (p as Node3D).transform * xf
			p = p.get_parent()
		var mi: MeshInstance3D = MeshInstance3D.new()
		mi.name = s.name
		mi.mesh = s.mesh
		mi.transform = scale * xf
		if tint != null:
			_repaint(mi, tint)
		out.append(mi)
	src.free()
	return out


static func _repaint(n: Node, m: Material) -> void:
	var mi := n as MeshInstance3D
	if mi != null and mi.mesh != null:
		for i: int in mi.mesh.get_surface_count():
			var cur: Material = mi.mesh.surface_get_material(i)
			if cur != null and cur.resource_path.get_file() == "doorpaint.tres":
				mi.set_surface_override_material(i, m)
	for c: Node in n.get_children():
		_repaint(c, m)
