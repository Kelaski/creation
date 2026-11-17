@tool
class_name ArenaBorder
extends Node3D
## The arena's edge: one smooth wall-rideable collision ring, on Motor.L_SOLID, from below the
## Floor up to the sky ceiling, its inner face exactly at the Floor radius. Built at _ready
## (editor and game) from the sibling `Floor` (CSGCylinder3D: radius, bottom) and
## `SkyBarrier/Ceiling` (CollisionShape3D with a CylinderShape3D: top); everything built lives
## under one owner-less "Generated" child, so it is never saved into the scene. Deterministic: the
## same arena always builds the same ring (net prediction runs wall runs against it). A flush
## floor skirt fills the strip between the Floor polygon's edges and the ring (see _build_skirt).
## The visible fence and gates (Task 3) are built here too, next to _build_collision.

signal border_built

const GENERATED_NAME: String = "Generated"
const SEAM_OVERLAP: float = 0.05  ## each box this much wider than its facet, so seams overlap (behind the faces)
const SKIRT_INSET: float = 0.1  ## the floor skirt starts this far inside the Floor's edge (overlapping it)

## Facets round the ring (each one box); 96 keeps every facet under 3.75 degrees.
@export_range(24, 512, 1) var segments: int = 96:
	set(v):
		segments = v
		if Engine.is_editor_hint() and is_inside_tree():
			rebuild.call_deferred()
## How thick the wall is, outward from the inner face (m).
@export_range(0.2, 5.0, 0.05) var thickness: float = 1.0:
	set(v):
		thickness = v
		if Engine.is_editor_hint() and is_inside_tree():
			rebuild.call_deferred()

## Of the last build: inner face radius (the Floor's), and the ring's bottom and top (local y).
var radius: float = 0.0
var bottom_y: float = 0.0
var top_y: float = 0.0
## ...the Floor's top (local y) and the radius of its polygon's edge middles (its apothem).
var floor_top_y: float = 0.0
var floor_edge: float = 0.0

var _gen: Node3D
var _body: StaticBody3D
var _skirt: StaticBody3D


func _ready() -> void:
	rebuild()


## Frees the generated children and builds them again from the Floor and the ceiling.
func rebuild() -> void:
	_clear()
	var floor_cyl: CSGCylinder3D = get_parent().get_node_or_null(^"Floor") as CSGCylinder3D if get_parent() != null else null
	if floor_cyl == null:
		push_error("ArenaBorder: no sibling Floor CSGCylinder3D")
		return
	radius = floor_cyl.radius
	bottom_y = floor_cyl.position.y - floor_cyl.height * 0.5
	floor_top_y = floor_cyl.position.y + floor_cyl.height * 0.5
	floor_edge = floor_cyl.radius * cos(PI / float(floor_cyl.sides))
	top_y = _ceiling_top(floor_top_y)
	_gen = Node3D.new()
	_gen.name = GENERATED_NAME
	add_child(_gen)  # owner stays null: never saved
	_build_collision()
	_build_skirt()
	border_built.emit()


## The collision ring of the last build (null before one).
func body() -> StaticBody3D:
	return _body if _body != null and is_instance_valid(_body) else null


## The ceiling's top (so the ring and the ceiling overlap, no gap between them), or the floor top
## plus 60 m without one.
func _ceiling_top(floor_top: float) -> float:
	var ceiling: CollisionShape3D = get_parent().get_node_or_null(^"SkyBarrier/Ceiling") as CollisionShape3D
	if ceiling == null or not (ceiling.shape is CylinderShape3D):
		push_warning("ArenaBorder: no SkyBarrier/Ceiling cylinder; the ring stops 60 m up")
		return floor_top + 60.0
	var sky: Node3D = ceiling.get_parent() as Node3D
	var y: float = (sky.transform * ceiling.transform).origin.y
	return y + (ceiling.shape as CylinderShape3D).height * 0.5


func _build_collision() -> void:
	_body = StaticBody3D.new()
	_body.name = "Collision"
	_body.collision_layer = Motor.L_SOLID
	_body.collision_mask = 0
	_gen.add_child(_body)
	var step: float = TAU / float(segments)
	var box: BoxShape3D = BoxShape3D.new()
	box.size = Vector3(thickness, top_y - bottom_y, 2.0 * radius * tan(step * 0.5) + SEAM_OVERLAP)
	var mid_y: float = (top_y + bottom_y) * 0.5
	for i: int in segments:
		var a: float = step * float(i)
		var out: Vector3 = Vector3(cos(a), 0.0, sin(a))
		var cs: CollisionShape3D = CollisionShape3D.new()
		cs.name = "Segment%d" % i
		cs.shape = box
		# Local +X points outward, so the box's -X face (the inner face) sits at `radius`.
		cs.transform = Transform3D(Basis(Vector3.UP, -a), out * (radius + thickness * 0.5) + Vector3(0, mid_y, 0))
		_body.add_child(cs)


## The Floor is a polygon whose edge middles (floor_edge) fall short of the ring's inner face at
## `radius`; this fills that strip flush with the Floor's top, from just inside floor_edge out to
## the ring, so a player beside the ring (landing from a wall run) never drops into it and catches
## on the Floor's side. Its own body (L_SOLID, like the Floor), one box per ring segment.
func _build_skirt() -> void:
	_skirt = StaticBody3D.new()
	_skirt.name = "Skirt"
	_skirt.collision_layer = Motor.L_SOLID
	_skirt.collision_mask = 0
	_gen.add_child(_skirt)
	var step: float = TAU / float(segments)
	var r_in: float = floor_edge - SKIRT_INSET
	var box: BoxShape3D = BoxShape3D.new()
	box.size = Vector3(radius - r_in, floor_top_y - bottom_y, 2.0 * radius * tan(step * 0.5) + SEAM_OVERLAP)
	for i: int in segments:
		var a: float = step * float(i)
		var cs: CollisionShape3D = CollisionShape3D.new()
		cs.name = "Skirt%d" % i
		cs.shape = box
		cs.transform = Transform3D(Basis(Vector3.UP, -a), Vector3(cos(a), 0.0, sin(a)) * (r_in + radius) * 0.5 + Vector3(0, (floor_top_y + bottom_y) * 0.5, 0))
		_skirt.add_child(cs)


## The floor skirt of the last build (null before one).
func skirt() -> StaticBody3D:
	return _skirt if _skirt != null and is_instance_valid(_skirt) else null


func _clear() -> void:
	_body = null
	_skirt = null
	# Also catches a Generated child left over from before a script reload in the editor.
	var old: Node = get_node_or_null(GENERATED_NAME)
	if old != null and old.owner == null:
		remove_child(old)
		old.free()
	if _gen != null and is_instance_valid(_gen):
		remove_child(_gen)
		_gen.free()
	_gen = null
