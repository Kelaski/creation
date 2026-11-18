@tool
class_name Building
extends Node3D
## A modelled building (a .glb instance with collision bodies and Stair / RoofAccess / Sign markers,
## see assets/models/buildings/building_post_import.gd). Builds the sign Label3D on the Sign marker
## (never saved into the scene) and answers the arena tests: footprint, roof height, stair route.

const MOTOR: Script = preload("res://player/motor/motor.gd")
const SIGN_NAME: StringName = &"SignLabel"
const SIGN_PIXEL_SIZE: float = 0.01
## Average uppercase glyph width as a share of the font size (default font), erring wide.
const GLYPH_EM: float = 0.62
const SIGN_MAX_WIDTH_M: float = 8.0
const SIGN_MAX_PX: int = 150
const SIGN_MIN_PX: int = 40

@export var building_type: StringName = &"test_block"
@export var sign_text: String = "TEST BLOCK":
	set(v):
		sign_text = v
		_apply_sign()
@export var sign_color: Color = Color(0.15, 0.30, 0.55):
	set(v):
		sign_color = v
		_apply_sign()
@export var text_color: Color = Color(1.0, 0.96, 0.8):
	set(v):
		text_color = v
		_apply_sign()
@export var floors: int = 2
@export var roof_access: bool = false


func _ready() -> void:
	_apply_sign()


## The sign's Label3D (built on first use); null when the model has no Sign marker.
func sign_label() -> Label3D:
	return _apply_sign()


## World XZ convex outline of the collision, counter-clockwise from above. Ground (L_SOLID) bodies
## are left out: a wider footing must not widen the footprint used for spacing.
func footprint() -> PackedVector2Array:
	var pts: PackedVector2Array = PackedVector2Array()
	for s: CollisionShape3D in _shapes():
		if (s.get_parent() as StaticBody3D).collision_layer & MOTOR.L_SOLID != 0:
			continue
		var xf: Transform3D = s.global_transform
		for v: Vector3 in _shape_points(s.shape):
			var w: Vector3 = xf * v
			pts.append(Vector2(w.x, w.z))
	return Geometry2D.convex_hull(pts)


## One world XZ convex outline per collision body (counter-clockwise), Ground (L_SOLID) bodies
## skipped as in footprint(). Unlike the hull, the parts of an L-shaped building leave its notch
## empty: use them for "inside the building" and for the gap between two buildings.
func footprint_parts() -> Array[PackedVector2Array]:
	var by_body: Dictionary = {}
	for s: CollisionShape3D in _shapes():
		var body: StaticBody3D = s.get_parent() as StaticBody3D
		if body.collision_layer & MOTOR.L_SOLID != 0:
			continue
		var pts: PackedVector2Array = by_body.get(body, PackedVector2Array()) as PackedVector2Array
		var xf: Transform3D = s.global_transform
		for v: Vector3 in _shape_points(s.shape):
			var w: Vector3 = xf * v
			pts.append(Vector2(w.x, w.z))
		by_body[body] = pts
	var out: Array[PackedVector2Array] = []
	for body: Variant in by_body:
		var hull: PackedVector2Array = Geometry2D.convex_hull(by_body[body] as PackedVector2Array)
		if hull.size() >= 4:  # convex_hull closes the loop (first point repeated)
			out.append(hull)
	return out


## Highest standable top in world y: the top of the floor / roof bodies (the whole collision when
## there are none).
func roof_height() -> float:
	var best: float = -INF
	for s: CollisionShape3D in _shapes():
		var body: StaticBody3D = s.get_parent() as StaticBody3D
		if body.collision_layer & MOTOR.L_FLOOR == 0:
			continue
		best = maxf(best, _top(s))
	if best == -INF:
		for s: CollisionShape3D in _shapes():
			best = maxf(best, _top(s))
	return best


## World positions of Stair0..StairN, in order (stops at the first gap in the numbering).
func stair_route() -> PackedVector3Array:
	var out: PackedVector3Array = PackedVector3Array()
	var i: int = 0
	while true:
		var m: Node3D = find_child("Stair%d" % i, true, false) as Node3D
		if m == null:
			break
		out.append(m.global_position)
		i += 1
	return out


## The roof exit marker's world position, or Vector3.INF without one.
func roof_exit() -> Vector3:
	var m: Node3D = find_child("RoofAccess", true, false) as Node3D
	return m.global_position if m != null else Vector3.INF


# --- internals -------------------------------------------------------------------------------------

func _shapes() -> Array[CollisionShape3D]:
	var out: Array[CollisionShape3D] = []
	for n: Node in find_children("*", "CollisionShape3D", true, false):
		var s: CollisionShape3D = n as CollisionShape3D
		if s.shape != null and s.get_parent() is StaticBody3D:
			out.append(s)
	return out


func _shape_points(shape: Shape3D) -> PackedVector3Array:
	if shape is ConvexPolygonShape3D:
		return (shape as ConvexPolygonShape3D).points
	if shape is ConcavePolygonShape3D:
		return (shape as ConcavePolygonShape3D).get_faces()
	# Primitive shape: the corners of its bounds.
	var box: AABB = shape.get_debug_mesh().get_aabb()
	var out: PackedVector3Array = PackedVector3Array()
	for i: int in 8:
		out.append(box.get_endpoint(i))
	return out


func _top(s: CollisionShape3D) -> float:
	var top: float = -INF
	var xf: Transform3D = s.global_transform
	for v: Vector3 in _shape_points(s.shape):
		top = maxf(top, (xf * v).y)
	return top


func _apply_sign() -> Label3D:
	if not is_node_ready():
		return null
	var marker: Node3D = find_child("Sign", true, false) as Node3D
	if marker == null:
		return null
	var l: Label3D = marker.get_node_or_null(NodePath(SIGN_NAME)) as Label3D
	if l == null:
		l = Label3D.new()
		l.name = SIGN_NAME
		marker.add_child(l)  # no owner: never saved into the scene
	l.text = sign_text
	l.font_size = clampi(int(SIGN_MAX_WIDTH_M / (GLYPH_EM * SIGN_PIXEL_SIZE * maxi(sign_text.length(), 1))), SIGN_MIN_PX, SIGN_MAX_PX)
	l.pixel_size = SIGN_PIXEL_SIZE
	l.outline_size = maxi(l.font_size / 10, 4)
	l.modulate = text_color
	l.outline_modulate = sign_color.darkened(0.55)
	l.shaded = false
	l.double_sided = false
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.width = SIGN_MAX_WIDTH_M / SIGN_PIXEL_SIZE
	# Label3D's readable side is +Z; turn it to face the marker's -Z, where the street is.
	l.rotation_degrees = Vector3(0.0, 180.0, 0.0)
	return l
