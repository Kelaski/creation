@tool
class_name ArenaBorder
extends Node3D
## The arena's edge: one wall-rideable collision ring, on Motor.L_BORDER, from below the Floor up
## to the sky ceiling, its inner face exactly at the Floor radius. Players' movement doesn't
## collide with the ring (their mask leaves L_BORDER out): Motor keeps them inside the true circle
## of `radius` round this node instead (Motor._border_clip / _border_hold), so running along the
## edge never catches on a facet seam. Everything else (shots, grenades, hooks, warps, the wall-run
## rays) still hits the ring. Once built, the border registers itself (ArenaBorder.for_world) so
## each Motor finds it without searching the tree. Built at _ready
## (editor and game) from the sibling `Floor` (CSGCylinder3D: radius, bottom) and
## `SkyBarrier/Ceiling` (CollisionShape3D with a CylinderShape3D: top); everything built lives
## under one owner-less "Generated" child, so it is never saved into the scene. Deterministic: the
## same arena always builds the same ring (net prediction runs wall runs against it). A flush
## floor skirt fills the strip between the Floor polygon's edges and the ring (see _build_skirt).
## The visible border is built here too (visual only, no collision of its own): GPF, a solid
## brick wall at the old fence's height -- fence_post (brick piers) / fence_panel (wall panels)
## instances round the ring, each panel showing one of its three dressings (DRESSINGS, picked by
## a fixed hash of its index, so the same arena always dresses alike), with a closed solid gate
## wherever a sibling `Streets` (CityStreets) road runs through the border (CityStreets.gates()).
## Every part of it stays at or outside the ring's inner face (FENCE_CLEAR beyond it), so nothing
## visual pokes into the playable area -- a near-vertical face just inside the ring would end
## wall-runs along it.

signal border_built

const PANEL_SCENE: PackedScene = preload("res://props/street/fence_panel.tscn")
const POST_SCENE: PackedScene = preload("res://props/street/fence_post.tscn")
const GATE_SCENE: PackedScene = preload("res://props/street/gate.tscn")
const PANEL_WIDTH: float = 4.0  ## post pitch fence_panel is made for (scaled per panel to its post-to-post chord); the mesh is 3.8 m, its ends inside the posts
const PANEL_DEPTH: float = 0.2
## fence_panel's alternative dressings (meshes of its model): one is shown per panel.
const DRESSINGS: Array[StringName] = [&"DressA", &"DressB", &"DressC"]
const POST_SIZE: float = 0.4
const GATE_WIDTH: float = 12.0  ## gate's width (local X), scaled per gate to its road's chord
const GATE_DEPTH: float = 0.5
const FENCE_CLEAR: float = 0.02  ## every fence part's inner face sits at least this far outside the ring's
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
var _posts: Array[Node3D] = []
var _panels: Array[Node3D] = []
var _gates: Array[Node3D] = []

## Built borders in the tree (game only, not the editor), in the order they registered; `serial`
## changes whenever one joins or leaves, so a Motor re-resolves its cached border only then.
static var _live: Array[ArenaBorder] = []
static var serial: int = 0


func _ready() -> void:
	rebuild()


func _enter_tree() -> void:
	if radius > 0.0:
		_register()  # back in the tree after a build (reparented)


func _exit_tree() -> void:
	if _live.has(self):
		_live.erase(self)
		serial += 1


## The border that keeps players in, in world `w`: the latest built one there, or null (test
## scenes without an arena).
static func for_world(w: World3D) -> ArenaBorder:
	for i: int in range(_live.size() - 1, -1, -1):
		var b: ArenaBorder = _live[i]
		if is_instance_valid(b) and b.is_inside_tree() and b.get_world_3d() == w:
			return b
	return null


func _register() -> void:
	if Engine.is_editor_hint() or not is_inside_tree():
		return
	if not _live.has(self):
		_live.append(self)
	serial += 1  # also on a rebuild: the radius may have changed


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
	if segments != StreetLayout.BORDER_SIDES:
		push_warning("ArenaBorder: segments (%d) differ from StreetLayout.BORDER_SIDES (%d); the street border polygon will not match the ring" % [segments, StreetLayout.BORDER_SIDES])
	_gen = Node3D.new()
	_gen.name = GENERATED_NAME
	add_child(_gen)  # owner stays null: never saved
	_build_collision()
	_build_skirt()
	_build_fence()
	_register()
	border_built.emit()


## Fence posts, panels and gates of the last build (empty before one).
func fence_posts() -> Array[Node3D]:
	return _posts.duplicate()


func fence_panels() -> Array[Node3D]:
	return _panels.duplicate()


func gates() -> Array[Node3D]:
	return _gates.duplicate()


## A gate (centered on its road's chord, tangent, scaled to span it) at each CityStreets.gates()
## entry of the sibling Streets, a post on each side of it, and between gates (or all the way
## round, with none) arcs of posts no more than about PANEL_WIDTH apart -- the count rounded per
## arc, every panel scaled along X to its actual post-to-post chord, posts yawed radially, panels
## and gates facing inward (local -Z towards the center).
func _build_fence() -> void:
	var holder: Node3D = Node3D.new()
	holder.name = "Fence"
	_gen.add_child(holder)
	var streets: CityStreets = get_parent().get_node_or_null(^"Streets") as CityStreets
	var spans: Array[Vector2] = []  # (center angle, half angle) per gate
	if streets != null:
		for g: Dictionary in streets.gates():
			var half: float = asin(clampf((g["width"] as float) * 0.5 / radius, 0.0, 1.0))
			spans.append(Vector2(fposmod(g["angle"] as float, TAU), half))
	spans.sort_custom(func(a: Vector2, b: Vector2) -> bool: return a.x < b.x)
	var gate_r: float = radius + GATE_DEPTH * 0.5 + FENCE_CLEAR  # gate center: inner face at radius + clear
	var post_r: float = radius + POST_SIZE * 0.5 + FENCE_CLEAR
	for s: Vector2 in spans:
		var gate: Node3D = GATE_SCENE.instantiate() as Node3D
		gate.name = "Gate%d" % _gates.size()
		var width: float = 2.0 * gate_r * tan(s.y)  # spans the same angle as the road's band
		gate.transform = Transform3D(_radial_basis(s.x).scaled_local(Vector3(width / GATE_WIDTH, 1.0, 1.0)), _at(s.x, gate_r))
		holder.add_child(gate)
		_gates.append(gate)
	# Arcs to fence: (start angle, start radius, end angle, end radius); a gate's ends are posts.
	var arcs: Array[PackedFloat32Array] = []
	if spans.is_empty():
		arcs.append(PackedFloat32Array([0.0, post_r, TAU, post_r]))
	else:
		for i: int in spans.size():
			var a: Vector2 = spans[i]
			var b: Vector2 = spans[(i + 1) % spans.size()]
			var end: float = b.x - b.y + (TAU if i == spans.size() - 1 else 0.0)
			arcs.append(PackedFloat32Array([a.x + a.y, gate_r / cos(a.y), end, gate_r / cos(b.y)]))
	for arc: PackedFloat32Array in arcs:
		var sweep: float = arc[2] - arc[0]
		if sweep <= 0.0:
			continue  # touching gates: their shared end post is enough
		var n: int = maxi(1, roundi(sweep * post_r / PANEL_WIDTH))
		var pts: Array[Vector2] = []
		for k: int in n + 1:
			var ang: float = arc[0] + sweep * float(k) / float(n)
			var r: float = arc[1] if k == 0 else (arc[3] if k == n else post_r)
			pts.append(Vector2(cos(ang), sin(ang)) * r)
		for k: int in pts.size():
			if spans.is_empty() and k == pts.size() - 1:
				break  # the full ring's last point is its first
			_add_post(holder, pts[k])
		for k: int in n:
			_add_panel(holder, pts[k], pts[k + 1])


## Y up, local +Z pointing outward along `angle` (so -Z faces the center), local +X tangent.
func _radial_basis(angle: float) -> Basis:
	var z: Vector3 = Vector3(cos(angle), 0.0, sin(angle))
	return Basis(Vector3.UP.cross(z), Vector3.UP, z)


func _at(angle: float, r: float) -> Vector3:
	return Vector3(cos(angle) * r, floor_top_y, sin(angle) * r)


func _add_post(holder: Node3D, p: Vector2) -> void:
	var post: Node3D = POST_SCENE.instantiate() as Node3D
	post.name = "Post%d" % _posts.size()
	post.transform = Transform3D(_radial_basis(atan2(p.y, p.x)), Vector3(p.x, floor_top_y, p.y))
	holder.add_child(post)
	_posts.append(post)


## A panel from post p to post q: centered between them, X along the chord and scaled to its
## length, -Z facing the center, pushed outward if its inner face would cross radius + clear.
func _add_panel(holder: Node3D, p: Vector2, q: Vector2) -> void:
	var chord: float = p.distance_to(q)
	if chord < 0.01:
		return
	var dir: Vector2 = (q - p) / chord
	var mid: Vector2 = (p + q) * 0.5
	var out: Vector2 = Vector2(-dir.y, dir.x)  # with X = dir, a right-handed basis puts +Z here
	if out.dot(mid) < 0.0:
		dir = -dir
		out = -out
	mid += out * maxf(0.0, radius + FENCE_CLEAR - (mid.dot(out) - PANEL_DEPTH * 0.5))
	var x: Vector3 = Vector3(dir.x, 0.0, dir.y) * (chord / PANEL_WIDTH)
	var panel: Node3D = PANEL_SCENE.instantiate() as Node3D
	panel.name = "Panel%d" % _panels.size()
	panel.transform = Transform3D(Basis(x, Vector3.UP, Vector3(out.x, 0.0, out.y)), Vector3(mid.x, floor_top_y, mid.y))
	holder.add_child(panel)
	_dress(panel, _panels.size())
	_panels.append(panel)


## Shows one of the panel's dressings, by a fixed hash of its index (neighbors rarely match).
func _dress(panel: Node3D, index: int) -> void:
	var pick: int = (index * 7 + (index * index) % 5 + 1) % DRESSINGS.size()
	for k: int in DRESSINGS.size():
		var d: Node3D = panel.find_child(String(DRESSINGS[k]), true, false) as Node3D
		if d != null:
			d.visible = k == pick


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
	_body.collision_layer = Motor.L_BORDER  # not in players' movement mask: Motor holds them to the circle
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
	_posts.clear()
	_panels.clear()
	_gates.clear()
	# Also catches a Generated child left over from before a script reload in the editor.
	var old: Node = get_node_or_null(GENERATED_NAME)
	if old != null and old.owner == null:
		remove_child(old)
		old.free()
	if _gen != null and is_instance_valid(_gen):
		remove_child(_gen)
		_gen.free()
	_gen = null
