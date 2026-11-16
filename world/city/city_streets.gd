@tool
class_name CityStreets
extends Node3D
## Builds an arena's streets from a CityStreetSpec: road slabs, raised sidewalks beveled on both
## sides and at every corner and end cap, crosswalk stripes and lane dashes, a TrafficSignal on
## each intersection corner and street lamps along the sidewalks. Rebuilt at _ready (editor and
## game) and when the spec changes in the editor; everything generated lives under one
## owner-less "Generated" child, so it is never saved into the scene.
## The query API (road_rects, sidewalk_rects, block_rect(s), intersections, is_on_road, ...)
## reads the spec directly, so arena tests can use it whether or not the build has run.
## Geometry lives in StreetLayout (data) and StreetMeshes (meshes / collision faces).

signal streets_built

const LAMP_SCENE: PackedScene = preload("res://props/street/street_lamp.tscn")
const SIGNAL_SCENE: PackedScene = preload("res://props/street/traffic_signal.tscn")
const GENERATED_NAME: String = "Generated"
const POLE_INSET: float = 0.8  ## signal and lamp poles stand this far in from the road edge, past the bevel
const MIN_LAMP_RUN: float = 2.0  ## no lamp on a sidewalk run shorter than this
const ROAD_COLOR: Color = Color(0.25, 0.25, 0.28)
const WALK_COLOR: Color = Color(0.66, 0.63, 0.58)
const PAINT_COLOR: Color = Color(0.93, 0.92, 0.86)
const DASH_COLOR: Color = Color(0.96, 0.76, 0.18)
const ROAD_SLAB: float = 0.2  ## road collision box depth, top at StreetMeshes.ROAD_TOP

@export var spec: CityStreetSpec:
	set(v):
		if spec == v:
			return
		if spec != null and spec.changed.is_connected(_on_spec_changed):
			spec.changed.disconnect(_on_spec_changed)
		spec = v
		if spec != null:
			spec.changed.connect(_on_spec_changed)
		_layout = null
		if Engine.is_editor_hint() and is_inside_tree():
			_queue_rebuild()

var _layout: StreetLayout
var _gen: Node3D
var _roads_body: StaticBody3D
var _walks_body: StaticBody3D
var _lamps: Array[Node3D] = []
var _rebuild_queued: bool = false


func _ready() -> void:
	rebuild()


## Frees the generated children and builds them again from the spec.
func rebuild() -> void:
	_rebuild_queued = false
	_clear()
	if spec == null:
		return
	var l: StreetLayout = layout()
	_gen = Node3D.new()
	_gen.name = GENERATED_NAME
	add_child(_gen)  # owner stays null: never saved
	_build_roads(l)
	_build_sidewalks(l)
	_build_markings(l)
	_build_signals(l)
	_build_lamps(l)
	streets_built.emit()


## The layout for the current spec (null without one).
func layout() -> StreetLayout:
	if _layout == null and spec != null:
		_layout = StreetLayout.new(spec)
	return _layout


# --- query API ---------------------------------------------------------------------------------

## XZ road surfaces after clipping, one per surviving road (they overlap at intersections).
func road_rects() -> Array[Rect2]:
	var l: StreetLayout = layout()
	return l.road_rects.duplicate() if l else [] as Array[Rect2]


## XZ sidewalk pieces (strips between crossings, corner squares, end caps), each sidewalk_width
## across; together they cover every sidewalk exactly once.
func sidewalk_rects() -> Array[Rect2]:
	var l: StreetLayout = layout()
	return l.sidewalk_rects.duplicate() if l else [] as Array[Rect2]


## Full grid lots (inside the sidewalks) that reach inside street_radius. Not clipped to the circle.
func block_rects() -> Array[Rect2]:
	var l: StreetLayout = layout()
	return l.block_rects() if l else [] as Array[Rect2]


## Lot (column, row) between consecutive x_roads / z_roads; outer blocks reach the
## street_radius bounding square. CityStreetSpec.park_block indexes this.
func block_rect(index: Vector2i) -> Rect2:
	var l: StreetLayout = layout()
	return l.block_rect(index) if l else Rect2()


## (x, z) of every crossing where both roads survive clipping.
func intersections() -> PackedVector2Array:
	var l: StreetLayout = layout()
	return l.intersections.duplicate() if l else PackedVector2Array()


func is_on_road(p: Vector2) -> bool:
	var l: StreetLayout = layout()
	return l != null and l.is_on_road(p)


func is_on_sidewalk(p: Vector2) -> bool:
	var l: StreetLayout = layout()
	return l != null and l.is_on_sidewalk(p)


## Height of the street surface at p: road top, the beveled sidewalk, or 0 (ground).
func surface_height(p: Vector2) -> float:
	var l: StreetLayout = layout()
	if l == null:
		return 0.0
	if l.is_on_road(p):
		return StreetMeshes.ROAD_TOP
	return l.sidewalk_height(p) if l.is_on_sidewalk(p) else 0.0


## The road and sidewalk StaticBody3Ds (Motor.L_SOLID) of the last build.
func surface_bodies() -> Array[StaticBody3D]:
	var out: Array[StaticBody3D] = []
	for b: StaticBody3D in [_roads_body, _walks_body]:
		if b != null and is_instance_valid(b):
			out.append(b)
	return out


## Street lamps placed by the last build.
func lamps() -> Array[Node3D]:
	return _lamps.duplicate()


# --- build -------------------------------------------------------------------------------------

func _on_spec_changed() -> void:
	_layout = null
	if Engine.is_editor_hint() and is_inside_tree():
		_queue_rebuild()


func _queue_rebuild() -> void:
	if _rebuild_queued:
		return
	_rebuild_queued = true
	rebuild.call_deferred()


func _clear() -> void:
	_lamps.clear()
	_roads_body = null
	_walks_body = null
	# Also catches a Generated child left over from before a script reload in the editor.
	var old: Node = get_node_or_null(GENERATED_NAME)
	if old != null and old.owner == null:
		remove_child(old)
		old.free()
	if _gen != null and is_instance_valid(_gen):
		remove_child(_gen)
		_gen.free()
	_gen = null


func _material(c: Color) -> StandardMaterial3D:
	var m: StandardMaterial3D = StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = 1.0
	return m


func _surface_body(body_name: String) -> StaticBody3D:
	var b: StaticBody3D = StaticBody3D.new()
	b.name = body_name
	b.collision_layer = Motor.L_SOLID
	b.collision_mask = 0
	_gen.add_child(b)
	return b


func _build_roads(l: StreetLayout) -> void:
	var mi: MeshInstance3D = MeshInstance3D.new()
	mi.name = "RoadMesh"
	mi.mesh = StreetMeshes.road_mesh(l, _material(ROAD_COLOR))
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_gen.add_child(mi)
	_roads_body = _surface_body("Roads")
	for k: int in l.road_rects.size():
		var r: Rect2 = l.road_rects[k]
		var box: BoxShape3D = BoxShape3D.new()
		box.size = Vector3(r.size.x, ROAD_SLAB, r.size.y)
		var cs: CollisionShape3D = CollisionShape3D.new()
		cs.name = "Road%d" % k
		cs.shape = box
		cs.position = Vector3(r.get_center().x, StreetMeshes.ROAD_TOP - ROAD_SLAB * 0.5, r.get_center().y)
		_roads_body.add_child(cs)


func _build_sidewalks(l: StreetLayout) -> void:
	_walks_body = _surface_body("Sidewalks")
	var faces: PackedVector3Array = StreetMeshes.sidewalk_faces(l)
	if faces.is_empty():
		return
	var mi: MeshInstance3D = MeshInstance3D.new()
	mi.name = "SidewalkMesh"
	mi.mesh = StreetMeshes.faces_mesh(faces, _material(WALK_COLOR))
	_gen.add_child(mi)
	var shape: ConcavePolygonShape3D = ConcavePolygonShape3D.new()
	shape.set_faces(faces)
	var cs: CollisionShape3D = CollisionShape3D.new()
	cs.name = "Surface"
	cs.shape = shape
	_walks_body.add_child(cs)


func _build_markings(l: StreetLayout) -> void:
	var mi: MeshInstance3D = MeshInstance3D.new()
	mi.name = "Markings"
	mi.mesh = StreetMeshes.markings_mesh(l, _material(PAINT_COLOR), _material(DASH_COLOR))
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_gen.add_child(mi)


## A signal on each corner of each intersection, arm reaching over the road it faces.
## North-south roads' signals run at phase 0, east-west ones half a cycle later.
func _build_signals(l: StreetLayout) -> void:
	var holder: Node3D = Node3D.new()
	holder.name = "Signals"
	_gen.add_child(holder)
	var d: float = l.road_width * 0.5 + POLE_INSET
	var k: int = 0
	for p: Vector2 in l.intersections:
		# (corner x side, corner z side, arm direction, controls the north-south road)
		var corners: Array[Array] = [
			[-1.0, 1.0, Vector2(1.0, 0.0), true],
			[1.0, -1.0, Vector2(-1.0, 0.0), true],
			[1.0, 1.0, Vector2(0.0, -1.0), false],
			[-1.0, -1.0, Vector2(0.0, 1.0), false],
		]
		for c: Array in corners:
			var sig: Node3D = SIGNAL_SCENE.instantiate() as Node3D
			sig.name = "Signal%d" % k
			k += 1
			var arm: Vector2 = c[2] as Vector2
			# Local +X is the arm: yaw so that +X points along arm.
			sig.rotation = Vector3(0.0, atan2(-arm.y, arm.x), 0.0)
			sig.position = Vector3(p.x + (c[0] as float) * d, l.curb_height, p.y + (c[1] as float) * d)
			var cycle: float = sig.get("cycle_s") as float
			sig.set("phase_offset", 0.0 if (c[3] as bool) else cycle * 0.5)
			holder.add_child(sig)


## Lamps along both sides of every sidewalk run, evenly spaced no more than lamp_spacing apart.
func _build_lamps(l: StreetLayout) -> void:
	if spec.lamp_spacing <= 0.0:
		return
	var holder: Node3D = Node3D.new()
	holder.name = "Lamps"
	_gen.add_child(holder)
	var off: float = l.road_width * 0.5 + POLE_INSET
	for seg: PackedFloat32Array in l.segments:
		var r: StreetLayout.Road = l.roads[int(seg[0])]
		var run: float = seg[2] - seg[1]
		if run < MIN_LAMP_RUN:
			continue
		var n: int = ceili(run / spec.lamp_spacing)
		for i: int in n:
			var t: float = seg[1] + (i + 0.5) * run / n
			for side: float in [-1.0, 1.0]:
				var lamp: Node3D = LAMP_SCENE.instantiate() as Node3D
				lamp.name = "Lamp%d" % _lamps.size()
				var a: float = r.across + side * off
				lamp.position = Vector3(t, l.curb_height, a) if r.along_x else Vector3(a, l.curb_height, t)
				holder.add_child(lamp)
				_lamps.append(lamp)
