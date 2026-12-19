@tool
class_name Building
extends Node3D
## A modeled building (a .glb instance with collision bodies and Stair / RoofAccess / Sign markers,
## see assets/models/buildings/building_post_import.gd). Places the sign carrier for sign_style at
## the Sign marker and the name Label3D on the carrier's face (both built at runtime, never saved
## into the scene) and answers the arena tests: footprint, roof height, stair route.

## Motor's layers, copied rather than preloaded: this @tool script runs whenever a building scene
## loads in the editor (headless and --script included), where player/motor/motor.gd does not
## compile (no NetworkTime autoload). tests/headless/interior_props_check.gd asserts they match.
const L_FLOOR: int = 1  ## Motor.L_FLOOR
const L_SOLID: int = 16  ## Motor.L_SOLID
const L_SHOT: int = 2048  ## Motor.L_SHOT: what bullets hit, no part of the building's shape
const L_OPEN_FLOOR: int = 8192  ## Motor.L_OPEN_FLOOR
const CLUTTER_COL: String = "ClutterCol_"  ## building_post_import.CLUTTER_COL
const FLOOR_CLUTTER_COL: String = "FloorClutterCol_"  ## its walkable kind (heaps)
## A clutter piece this far or more over the surface under it is overhead (player height 1.8 m plus
## headroom): out of the footprint.
const OVERHEAD_CLEAR: float = 2.2
const SIGN_NAME: StringName = &"SignLabel"
## Sign carrier scenes, one per style: SIGN_DIR + "<style>.tscn" (a SignCarrier).
const SIGN_DIR: String = "res://props/buildings/signs/"
const SIGN_STYLES: Array[StringName] = [
	&"panel", &"wall", &"roof_letters", &"blade", &"yard", &"mailbox", &"monument", &"pole", &"awning",
	# Facade carriers, one per medium / large building (signs_facade.py).
	&"frieze", &"pediment", &"brass", &"marquee", &"arch", &"channel", &"cast", &"tile",
	&"letterboard", &"hatch", &"banner", &"fin", &"scoreboard", &"enamel", &"pixel",
	# Themed carriers, one per building of the rebuilt small map (signs_small.py).
	&"firehouse", &"vacancy", &"coffee", &"wrench", &"bubbles", &"rialto",
]
const CARRIER_NAME: StringName = &"SignCarrier"
## The label renders at this font size; pixel_size scales it to the carrier's face.
const SIGN_FONT_PX: int = 96
## The label fills at most this share of the face, both ways.
const SIGN_FILL: float = 0.9
## Without a carrier (an unknown style), the label gets a face this big on the bare marker.
const SIGN_FALLBACK_FACE: Vector2 = Vector2(8.0, 1.5)
## The label floats this far in front of the face: clear of the carrier's peel, crack and dropping
## decals, which stand up to ~1.5 cm proud of it (no z-fighting, ruling R17).
const SIGN_PROUD: float = 0.025

@export var building_type: StringName = &"test_block"
## Which carrier holds the name: one of SIGN_STYLES.
@export var sign_style: StringName = &"wall":
	set(v):
		sign_style = v
		_apply_sign()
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
## Whether walkable heaps (FloorClutterCol_*) widen footprint() and footprint_parts(). Off on the
## rebuilt small map, where rubble spills out of blown walls and is only kept off the pavement.
@export var heaps_in_footprint: bool = true
## Interior furniture (every GeometryInstance3D under the Furniture node) is drawn out to this
## distance (m); 0 = always. Set it past the furthest spot the furniture can be seen from through
## a window or doorway (tests/headless/furniture_view_check measures it), so it never pops out in
## sight: then no fade is needed, and a fade would cost (a fading instance leaves the batched
## opaque pass). furniture_view_margin is the hysteresis past the end, so it doesn't flicker.
@export var furniture_view_end: float = 0.0
@export var furniture_view_margin: float = 8.0


func _ready() -> void:
	_apply_sign()
	_apply_furniture_range()


## Sets furniture_view_end / furniture_view_margin (hysteresis, no fade) on every furniture mesh.
func _apply_furniture_range() -> void:
	var furniture: Node = get_node_or_null(^"Furniture")
	if furniture == null or furniture_view_end <= 0.0 or Engine.is_editor_hint():
		return  # the editor keeps every piece drawn
	for n: Node in furniture.find_children("*", "GeometryInstance3D", true, false):
		var g: GeometryInstance3D = n as GeometryInstance3D
		g.visibility_range_end = furniture_view_end
		g.visibility_range_end_margin = furniture_view_margin
		g.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED


## The sign's Label3D (built on first use); null when the model has no Sign marker.
func sign_label() -> Label3D:
	return _apply_sign()


## World XZ convex outline of the collision, counter-clockwise from above. Ground (L_SOLID) bodies
## are left out: a wider footing must not widen the footprint used for spacing.
func footprint() -> PackedVector2Array:
	var pts: PackedVector2Array = PackedVector2Array()
	for s: CollisionShape3D in _shapes():
		if (s.get_parent() as StaticBody3D).collision_layer & L_SOLID != 0 or _is_clutter(s) or _is_heap(s):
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
		if body.collision_layer & L_SOLID != 0 or _is_clutter(s) or _is_heap(s):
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
		if body.collision_layer & (L_FLOOR | L_OPEN_FLOOR) == 0:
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
		if s.shape != null and s.get_parent() is StaticBody3D and (s.get_parent() as StaticBody3D).collision_layer != L_SHOT and not _in_carrier(s):
			out.append(s)
	return out


## True for an overhead clutter piece's shape (task CC fix round 1): footprint() and
## footprint_parts() (spacing, "on the roads", "inside") leave it out. Ground-level clutter (bags,
## a tire, a can, a hose reel, rubble, the parapet urns) counts like any other collision.
func _is_clutter(s: CollisionShape3D) -> bool:
	return is_overhead_clutter(s.get_parent() as StaticBody3D)


## True for a walkable heap's shape (FloorClutterCol_*: rubble you run over, spilled out of a
## blown wall): like the ground under a building, it does not widen the outline used for spacing.
func _is_heap(s: CollisionShape3D) -> bool:
	return not heaps_in_footprint and String(s.get_parent().name).begins_with(FLOOR_CLUTTER_COL)


## True for a solid clutter body (ClutterCol_* / FloorClutterCol_*, building_post_import) hung
## overhead: its lowest point OVERHEAD_CLEAR or more over the surface under it (the highest top of
## this building's other collision under its x/z box and no higher than its bottom, else the
## building's ground). A wall AC or a chimney stack on a wall face is over the street, above a
## player's head: it is not the building's outline.
func is_overhead_clutter(body: StaticBody3D) -> bool:
	if body == null or not String(body.name).contains(CLUTTER_COL):
		return false
	var box: AABB = _body_box(body)
	return box.position.y - _surface_under(box, body) >= OVERHEAD_CLEAR


## World bounds of a body's shapes.
func _body_box(body: StaticBody3D) -> AABB:
	var out: AABB = AABB()
	var first: bool = true
	for c: Node in body.get_children():
		var s: CollisionShape3D = c as CollisionShape3D
		if s == null or s.shape == null:
			continue
		var sb: AABB = _shape_box(s)
		out = sb if first else out.merge(sb)
		first = false
	return out


## The surface under a piece: its foot is the x/z bounds of its collision points within 5 cm of its
## bottom (shrunk 1 cm: a face flush on a wall is not over it). Any of this building's other
## (non-clutter) collision whose bounds reach under that foot (their bottom no higher than the
## piece's) carries it, at its top or at the piece's bottom, whichever is lower: a chimney sunk
## into a pitched roof stands on the roof, a wall AC on brackets stands on nothing. Else the ground.
func _surface_under(box: AABB, piece: StaticBody3D) -> float:
	var lo: float = box.position.y
	var foot: Rect2 = Rect2()
	var foot_pts: PackedVector2Array = PackedVector2Array()
	var any: bool = false
	for c: Node in piece.get_children():
		var ps: CollisionShape3D = c as CollisionShape3D
		if ps == null or ps.shape == null:
			continue
		for v: Vector3 in _shape_points(ps.shape):
			var w: Vector3 = ps.global_transform * v
			if w.y <= lo + 0.05:
				var r: Rect2 = Rect2(w.x, w.z, 0.0, 0.0)
				foot = r if not any else foot.expand(Vector2(w.x, w.z))
				foot_pts.append(Vector2(w.x, w.z))
				any = true
	foot = foot.grow(-0.01)
	# The foot's own outline, shrunk 1 cm (Q3: a rim canopy hung on a round drum is a diagonal strip
	# whose bounds reach well inside the drum's; its outline only touches the drum's wall).
	var foot_poly: PackedVector2Array = PackedVector2Array()
	var hull: PackedVector2Array = Geometry2D.convex_hull(foot_pts)
	if hull.size() >= 4:
		var shrunk: Array[PackedVector2Array] = Geometry2D.offset_polygon(hull, -0.01)
		if not shrunk.is_empty():
			foot_poly = shrunk[0]
	var best: float = global_position.y
	for s: CollisionShape3D in _shapes():
		var body: StaticBody3D = s.get_parent() as StaticBody3D
		if body == piece or String(body.name).contains(CLUTTER_COL):
			continue
		var sb: AABB = _shape_box(s)
		var sr: Rect2 = Rect2(sb.position.x, sb.position.z, sb.size.x, sb.size.z)
		if foot.size.x > 0.0 and foot.size.y > 0.0:
			if not sr.intersects(foot):
				continue
			if not foot_poly.is_empty() and s.shape is ConvexPolygonShape3D and not _convex_reaches(s, foot_poly):
				continue
		elif not sr.has_point(foot.get_center()):
			continue
		if sb.position.y <= lo + 0.05:
			best = maxf(best, minf(sb.end.y, lo))
	return best


## True when a convex shape's outline seen from above overlaps the polygon (x, z) (Q3: its bounds
## alone call a canopy on a drum "over" the drum).
func _convex_reaches(s: CollisionShape3D, poly: PackedVector2Array) -> bool:
	var pts: PackedVector2Array = PackedVector2Array()
	var xf: Transform3D = s.global_transform
	for v: Vector3 in _shape_points(s.shape):
		var w: Vector3 = xf * v
		pts.append(Vector2(w.x, w.z))
	var outline: PackedVector2Array = Geometry2D.convex_hull(pts)
	if outline.size() < 4:
		return true
	return not Geometry2D.intersect_polygons(outline, poly).is_empty()


func _shape_box(s: CollisionShape3D) -> AABB:
	var out: AABB = AABB()
	var first: bool = true
	var xf: Transform3D = s.global_transform
	for v: Vector3 in _shape_points(s.shape):
		var w: Vector3 = xf * v
		if first:
			out = AABB(w, Vector3.ZERO)
			first = false
		else:
			out = out.expand(w)
	return out


## True under a sign carrier: a monument or pole sign is street furniture, not the building.
func _in_carrier(n: Node) -> bool:
	var p: Node = n.get_parent()
	while p != null and p != self:
		if p is SignCarrier:
			return true
		p = p.get_parent()
	return false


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
	var carrier: SignCarrier = _sign_carrier(marker)
	var face: Node3D = carrier.face() if carrier != null else null
	var size: Vector2 = carrier.face_size() if carrier != null else Vector2.ZERO
	var host: Node3D = marker
	if face != null and size.x > 0.0 and size.y > 0.0:
		host = face
	else:
		size = SIGN_FALLBACK_FACE
	var l: Label3D = host.get_node_or_null(NodePath(SIGN_NAME)) as Label3D
	if l == null:
		var stale: Node = marker.get_node_or_null(NodePath(SIGN_NAME))
		if stale != null:
			stale.free()
		l = Label3D.new()
		l.name = SIGN_NAME
		host.add_child(l)  # no owner: never saved into the scene
	if carrier != null:
		carrier.paint(sign_color)
	l.text = sign_text
	l.modulate = text_color
	l.outline_modulate = sign_color.darkened(0.55)
	l.shaded = false
	l.double_sided = false
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_fit_label(l, size)
	# Label3D's readable side is +Z; turn it to face the face's (or marker's) -Z, SIGN_PROUD in front of it
	l.rotation_degrees = Vector3(0.0, 180.0, 0.0)
	l.position = Vector3(0.0, 0.0, -SIGN_PROUD)
	# Roof letters spell the name in tiles (ruling R18); the label stays, hidden, as the name's record.
	l.visible = carrier == null or not carrier.letter_tiles
	if carrier != null and carrier.letter_tiles:
		carrier.build_letters(sign_text, sign_color, l.font if l.font != null else ThemeDB.fallback_font)
	return l


## The carrier for sign_style under the marker, made (and an old style's freed) as needed; null
## when the style has no carrier scene.
func _sign_carrier(marker: Node3D) -> SignCarrier:
	var path: String = SIGN_DIR + String(sign_style) + ".tscn"
	var c: SignCarrier = marker.get_node_or_null(NodePath(CARRIER_NAME)) as SignCarrier
	if c != null and c.scene_file_path == path:
		return c
	if c != null:
		marker.remove_child(c)
		c.free()
	if not ResourceLoader.exists(path):
		push_warning("%s: no sign carrier for style %s (%s)" % [name, sign_style, path])
		return null
	c = (load(path) as PackedScene).instantiate() as SignCarrier
	if c == null:
		push_warning("%s: %s is not a SignCarrier" % [name, path])
		return null
	c.name = CARRIER_NAME
	marker.add_child(c)  # no owner: never saved into the scene
	return c


## Sizes the label to fill SIGN_FILL of a face `size` meters big: on one line, or on two (wrapped
## at the space nearest the middle) when that reads bigger.
func _fit_label(l: Label3D, size: Vector2) -> void:
	var font: Font = l.font if l.font != null else ThemeDB.fallback_font
	var px: int = SIGN_FONT_PX
	var outline: int = maxi(px / 10, 4)
	var pad: float = 2.0 * outline
	var line_h: float = font.get_height(px) + l.line_spacing
	var one: float = font.get_string_size(sign_text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	var fit: float = minf(size.x / (one + pad), size.y / (line_h + pad))
	var wrap_px: float = 0.0
	var cut: int = _middle_space(sign_text)
	if cut > 0:
		var a: float = font.get_string_size(sign_text.substr(0, cut), HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
		var b: float = font.get_string_size(sign_text.substr(cut + 1), HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
		var two: float = minf(size.x / (maxf(a, b) + pad), size.y / (2.0 * line_h + pad))
		if two > fit:
			fit = two
			# Room to spare (shaping and outline differ a little from get_string_size), never
			# enough for the whole text on one line.
			wrap_px = maxf(a, b) * 1.05 + pad
	l.font_size = px
	l.outline_size = outline
	l.pixel_size = fit * SIGN_FILL
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART if wrap_px > 0.0 else TextServer.AUTOWRAP_OFF
	l.width = wrap_px if wrap_px > 0.0 else 500.0


## Index of the space nearest the middle of t, or -1 without one.
static func _middle_space(t: String) -> int:
	var best: int = -1
	for i: int in t.length():
		if t[i] == " " and (best < 0 or absi(i * 2 - t.length()) < absi(best * 2 - t.length())):
			best = i
	return best
