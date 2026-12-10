extends Node
## Bakes each arena's ground wear mask (task GPF): res://maps/ground/<arena>_wear.png, a gray mask
## over the square round the Floor (WEAR_PX meters a pixel) that arena_ground.gdshader reads as
## "where people walk" -- 0 lawn, ~0.3 trampled grass, 0.6+ bare earth. Rerun it whenever streets,
## buildings, doors or props move:
##   Godot --headless --path . res://tests/tools/ground_wear_bake.tscn
## It prints each mask's wear_rect (x, z, width, depth), which the arena's ground material
## (maps/ground/<arena>_ground.tres) must carry; time_of_day_check asserts they match.
## Sources, each a soft stamp (max-combined), then two box-blur passes:
## - curbs: a band along every sidewalk's edge on the lawn side;
## - park paths: a band along both edges;
## - doors (door_clearance_check.doors_of): a fan of bare earth outside each ground-floor door and a
##   desire line from it to the nearest pavement;
## - the foot of every building wall (drip line, mower can't reach);
## - clutter and props on the ground: trampled round and under them;
## - spawns and team zones: scuffed patches; the border: a worn strip along the fence;
## - a few seeded bald patches out in the open lawn.
## Zones: an arena with a GroundZones holder also gets res://maps/ground/<arena>_zones.png over
## the same square (the material's zone_rect equals its wear_rect): each child Node3D is a
## rounded patch (its scale x, z the half sizes, turned by its yaw) named Gravel*, Hardpan* or
## Meadow*, painted into R, G or B with a soft ZONE_SOFT m edge; nothing is painted on roads,
## sidewalks or paved pads, or inside buildings.

const ARENAS: PackedStringArray = ["res://maps/arena_small_01.tscn", "res://maps/arena_medium_01.tscn", "res://maps/arena_large_01.tscn"]
const OUT_DIR: String = "res://maps/ground/"
const WEAR_PX: float = 0.15  ## meters per mask pixel
const MARGIN: float = 3.0  ## the mask runs this far past the Floor's radius
const ZONE_KINDS: PackedStringArray = ["Gravel", "Hardpan", "Meadow"]
const ZONE_SOFT: float = 3.0  ## meters over which a zone fades out at its edge
const DOORS: Script = preload("res://tests/headless/door_clearance_check.gd")

var _n: int = 0
var _origin: Vector2 = Vector2.ZERO
var _buf: PackedFloat32Array = PackedFloat32Array()


func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
	for path: String in ARENAS:
		await _bake(path)
	print("TEST PASS")
	get_tree().quit(0)


func _bake(path: String) -> void:
	var arena: Node3D = (load(path) as PackedScene).instantiate() as Node3D
	add_child(arena)
	for i: int in 3:
		await get_tree().physics_frame
	var floor_cyl: CSGCylinder3D = arena.get_node(^"Floor") as CSGCylinder3D
	var radius: float = floor_cyl.radius
	var size: float = 2.0 * (radius + MARGIN)
	_n = ceili(size / WEAR_PX)
	size = _n * WEAR_PX
	_origin = Vector2(-size * 0.5, -size * 0.5)
	_buf = PackedFloat32Array()
	_buf.resize(_n * _n)
	var streets: CityStreets = arena.get_node_or_null(^"Streets") as CityStreets
	var pave: Array[Rect2] = []
	if streets != null:
		pave.append_array(streets.sidewalk_rects())
		pave.append_array(streets.road_rects())
		# Curbs: people step off the pavement onto the lawn all along it.
		for r: Rect2 in streets.sidewalk_rects():
			_rect(r, 1.7, func(d: float) -> float: return 0.4 * (1.0 - smoothstep(0.25, 1.7, d)))
		for lamp: Node3D in streets.lamps():
			var p: Vector2 = Vector2(lamp.global_position.x, lamp.global_position.z)
			_disc(p, 1.0, func(d: float) -> float: return 0.45 * (1.0 - smoothstep(0.3, 1.0, d)))
	# Park paths: both edges trodden.
	for n: Node in arena.find_children("Path*", "CSGBox3D", true, false):
		var r2: Rect2 = _box_rect(n as CSGBox3D)
		_rect(r2, 1.2, func(d: float) -> float: return 0.68 * (1.0 - smoothstep(0.1, 1.1, d)))
	# Doors: a fan of bare earth and a desire line to the nearest pavement, on the side out of
	# every building (interior doors have none).
	var parts: Array[PackedVector2Array] = []
	for b: Node in arena.find_children("*", "Building", true, false):
		parts.append_array((b as Building).footprint_parts())
	for n: Node in arena.find_children("Shell", "CSGBox3D", true, false):
		var sr: Rect2 = _box_rect(n as CSGBox3D)
		parts.append(PackedVector2Array([sr.position, Vector2(sr.end.x, sr.position.y), sr.end, Vector2(sr.position.x, sr.end.y), sr.position]))
	for d: Dictionary in DOORS.doors_of(arena):
		if absf(d["y0"] as float) > 0.5:
			continue
		var at: Vector2 = Vector2.INF
		for side: float in [1.0, -1.0]:
			var c: Vector3 = (d["center"] as Vector3) + (d["out"] as Vector3) * side * ((d["t"] as float) * 0.5 + 0.9)
			var p0: Vector2 = Vector2(c.x, c.z)
			var free: bool = true
			for part: PackedVector2Array in parts:
				free = free and not Geometry2D.is_point_in_polygon(p0, part)
			if free:
				at = p0
				break
		if at == Vector2.INF:
			continue
		_disc(at, 2.4, func(dd: float) -> float: return 1.0 * (1.0 - smoothstep(0.6, 2.4, dd)))
		var near: Vector2 = _nearest_on(pave, at)
		if near != Vector2.INF and near.distance_to(at) < 30.0:
			_segment(at, near, 1.1, func(dd: float) -> float: return 0.8 * (1.0 - smoothstep(0.3, 1.1, dd)))
	# The foot of building walls.
	for b: Node in arena.find_children("*", "Building", true, false):
		for part: PackedVector2Array in (b as Building).footprint_parts():
			_poly_band(part, 0.8, func(d: float) -> float: return 0.42 * (1.0 - smoothstep(0.05, 0.8, d)))
	for n: Node in arena.find_children("Shell", "CSGBox3D", true, false):
		_rect(_box_rect(n as CSGBox3D), 0.8, func(d: float) -> float: return 0.42 * (1.0 - smoothstep(0.05, 0.8, d)))
	# Clutter and props on the ground (collision under 0.6 m): trampled round and under.
	for holder: String in ["Props", "Park", "Rim"]:
		var h: Node = arena.get_node_or_null(NodePath(holder))
		if h == null:
			continue
		for s: Node in h.find_children("*", "CollisionShape3D", true, false):
			if _in_building(s):
				continue  # a rim building's own walls: their feet are done above
			var box: AABB = _shape_box(s as CollisionShape3D)
			if box.size == Vector3.ZERO or box.position.y > 0.6:
				continue
			var r3: Rect2 = Rect2(box.position.x, box.position.z, box.size.x, box.size.z)
			_rect(r3, 1.3, func(d: float) -> float: return 0.66 * (1.0 - smoothstep(0.0, 1.3, d)))
	# Spawns and team zones.
	for holder2: String in ["Spawns", "TeamZones"]:
		var h2: Node = arena.get_node_or_null(NodePath(holder2))
		if h2 == null:
			continue
		for m: Node in h2.get_children():
			var p2: Vector3 = (m as Node3D).global_position
			_disc(Vector2(p2.x, p2.z), 2.6, func(d: float) -> float: return 0.55 * (1.0 - smoothstep(0.4, 2.6, d)))
	# The border: a worn strip along the fence.
	_ring(radius, 1.8, func(d: float) -> float: return 0.4 * (1.0 - smoothstep(0.2, 1.8, d)))
	# Bald patches out in the open, seeded per arena.
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = hash(path)
	var count: int = int(PI * radius * radius / 160.0)
	for k: int in count:
		var a: float = rng.randf() * TAU
		var rr: float = sqrt(rng.randf()) * (radius - 2.0)
		var rad: float = rng.randf_range(0.8, 2.2)
		var peak: float = rng.randf_range(0.32, 0.7)
		_disc(Vector2(cos(a), sin(a)) * rr, rad, func(d: float) -> float: return peak * (1.0 - smoothstep(rad * 0.3, rad, d)))
	_blur(2)
	_blur(2)
	var img: Image = Image.create(_n, _n, false, Image.FORMAT_L8)
	for y: int in _n:
		for x: int in _n:
			var v: float = clampf(_buf[y * _n + x], 0.0, 1.0)
			img.set_pixel(x, y, Color(v, v, v))
	var name: String = path.get_file().get_basename()
	var out: String = OUT_DIR + name + "_wear.png"
	img.save_png(out)
	_bake_zones(arena, name, pave, parts)
	print("BAKED %s %dx%d wear_rect (%.3f, %.3f, %.3f, %.3f)" % [out, _n, _n, _origin.x, _origin.y, _n * WEAR_PX, _n * WEAR_PX])
	remove_child(arena)
	arena.free()


## The zone mask: one channel per ZONE_KINDS entry.
func _bake_zones(arena: Node3D, name: String, pave: Array[Rect2], parts: Array[PackedVector2Array]) -> void:
	var holder: Node = arena.get_node_or_null(^"GroundZones")
	if holder == null:
		return
	var streets: CityStreets = arena.get_node_or_null(^"Streets") as CityStreets
	var cover: Array[Rect2] = pave.duplicate()
	if streets != null:
		cover.append_array(streets.pad_rects())
	var img: Image = Image.create(_n, _n, false, Image.FORMAT_RGB8)
	img.fill(Color.BLACK)
	for z: Node in holder.get_children():
		var zone: Node3D = z as Node3D
		var kind: int = -1
		for k: int in ZONE_KINDS.size():
			if String(zone.name).begins_with(ZONE_KINDS[k]):
				kind = k
		if kind < 0:
			push_error("ground_wear_bake: zone %s is not one of %s" % [zone.name, ZONE_KINDS])
			continue
		var c: Vector2 = Vector2(zone.global_position.x, zone.global_position.z)
		var half: Vector2 = Vector2(zone.scale.x, zone.scale.z)
		var yaw: float = zone.global_rotation.y
		var reach: float = half.length() + ZONE_SOFT
		var x0: int = clampi(floori((c.x - reach - _origin.x) / WEAR_PX), 0, _n - 1)
		var x1: int = clampi(ceili((c.x + reach - _origin.x) / WEAR_PX), 0, _n - 1)
		var y0: int = clampi(floori((c.y - reach - _origin.y) / WEAR_PX), 0, _n - 1)
		var y1: int = clampi(ceili((c.y + reach - _origin.y) / WEAR_PX), 0, _n - 1)
		var corner: float = minf(half.x, half.y) * 0.6
		for y: int in range(y0, y1 + 1):
			for x: int in range(x0, x1 + 1):
				var p: Vector2 = _origin + Vector2(x + 0.5, y + 0.5) * WEAR_PX
				var q: Vector2 = (p - c).rotated(yaw)
				# signed distance to the rounded rectangle
				var d2: Vector2 = q.abs() - half + Vector2(corner, corner)
				var sd: float = Vector2(maxf(d2.x, 0.0), maxf(d2.y, 0.0)).length() + minf(maxf(d2.x, d2.y), 0.0) - corner
				var v: float = 1.0 - smoothstep(-ZONE_SOFT, 0.0, sd)
				if v <= 0.0:
					continue
				var px: Color = img.get_pixel(x, y)
				if v > px[kind]:
					px = Color(0.0, 0.0, 0.0)
					px[kind] = v
					img.set_pixel(x, y, px)
	# Nothing under pavement or buildings (the Floor does not show there, and a lot's edge should
	# not bleed across a curb).
	for y: int in _n:
		for x: int in _n:
			var px2: Color = img.get_pixel(x, y)
			if px2.r + px2.g + px2.b <= 0.0:
				continue
			var p2: Vector2 = _origin + Vector2(x + 0.5, y + 0.5) * WEAR_PX
			var covered: bool = streets != null and (streets.is_on_road(p2) or streets.is_on_sidewalk(p2))
			for r: Rect2 in cover:
				covered = covered or r.has_point(p2)
			for part: PackedVector2Array in parts:
				covered = covered or Geometry2D.is_point_in_polygon(p2, part)
			if covered:
				img.set_pixel(x, y, Color.BLACK)
	var out: String = OUT_DIR + name + "_zones.png"
	img.save_png(out)
	print("BAKED %s %dx%d" % [out, _n, _n])


# --- stamps (world x, z; max-combined) ---------------------------------------------------------

## Stamps f(distance) over the pixels within `reach` of the bounds lo..hi; dist(p) gives the
## distance of world point p from the feature.
func _stamp(lo: Vector2, hi: Vector2, reach: float, dist: Callable, f: Callable) -> void:
	var x0: int = clampi(floori((lo.x - reach - _origin.x) / WEAR_PX), 0, _n - 1)
	var x1: int = clampi(ceili((hi.x + reach - _origin.x) / WEAR_PX), 0, _n - 1)
	var y0: int = clampi(floori((lo.y - reach - _origin.y) / WEAR_PX), 0, _n - 1)
	var y1: int = clampi(ceili((hi.y + reach - _origin.y) / WEAR_PX), 0, _n - 1)
	for y: int in range(y0, y1 + 1):
		for x: int in range(x0, x1 + 1):
			var p: Vector2 = _origin + Vector2(x + 0.5, y + 0.5) * WEAR_PX
			var d: float = dist.call(p) as float
			if d > reach:
				continue
			var v: float = f.call(maxf(d, 0.0)) as float
			var i: int = y * _n + x
			if v > _buf[i]:
				_buf[i] = v


func _rect(r: Rect2, reach: float, f: Callable) -> void:
	_stamp(r.position, r.end, reach, func(p: Vector2) -> float:
		var dx: float = maxf(maxf(r.position.x - p.x, p.x - r.end.x), 0.0)
		var dy: float = maxf(maxf(r.position.y - p.y, p.y - r.end.y), 0.0)
		return Vector2(dx, dy).length(), f)


func _disc(c: Vector2, reach: float, f: Callable) -> void:
	_stamp(c, c, reach, func(p: Vector2) -> float: return p.distance_to(c), f)


func _segment(a: Vector2, b: Vector2, reach: float, f: Callable) -> void:
	_stamp(Vector2(minf(a.x, b.x), minf(a.y, b.y)), Vector2(maxf(a.x, b.x), maxf(a.y, b.y)), reach,
		func(p: Vector2) -> float: return p.distance_to(Geometry2D.get_closest_point_to_segment(p, a, b)), f)


## A band outside a convex outline (closed: first point repeated); inside counts as 0.
func _poly_band(poly: PackedVector2Array, reach: float, f: Callable) -> void:
	var lo: Vector2 = poly[0]
	var hi: Vector2 = poly[0]
	for p: Vector2 in poly:
		lo = Vector2(minf(lo.x, p.x), minf(lo.y, p.y))
		hi = Vector2(maxf(hi.x, p.x), maxf(hi.y, p.y))
	_stamp(lo, hi, reach, func(p: Vector2) -> float:
		if Geometry2D.is_point_in_polygon(p, poly):
			return 0.0
		var best: float = INF
		for i: int in poly.size() - 1:
			best = minf(best, p.distance_to(Geometry2D.get_closest_point_to_segment(p, poly[i], poly[i + 1])))
		return best, f)


## A band inside the circle of radius r round the origin.
func _ring(r: float, reach: float, f: Callable) -> void:
	_stamp(Vector2(-r, -r), Vector2(r, r), r, func(p: Vector2) -> float:
		var d: float = r - p.length()
		return d if d >= 0.0 else INF, f)


func _blur(rad: int) -> void:
	var tmp: PackedFloat32Array = PackedFloat32Array()
	tmp.resize(_n * _n)
	var w: float = 1.0 / float(2 * rad + 1)
	for y: int in _n:
		for x: int in _n:
			var s: float = 0.0
			for k: int in range(-rad, rad + 1):
				s += _buf[y * _n + clampi(x + k, 0, _n - 1)]
			tmp[y * _n + x] = s * w
	for y: int in _n:
		for x: int in _n:
			var s2: float = 0.0
			for k: int in range(-rad, rad + 1):
				s2 += tmp[clampi(y + k, 0, _n - 1) * _n + x]
			_buf[y * _n + x] = s2 * w


# --- helpers ------------------------------------------------------------------------------------

static func _in_building(n: Node) -> bool:
	var p: Node = n.get_parent()
	while p != null:
		if p is Building:
			return true
		p = p.get_parent()
	return false


func _box_rect(b: CSGBox3D) -> Rect2:
	var xf: Transform3D = b.global_transform
	var lo: Vector2 = Vector2(INF, INF)
	var hi: Vector2 = Vector2(-INF, -INF)
	for sx: float in [-0.5, 0.5]:
		for sz: float in [-0.5, 0.5]:
			var w: Vector3 = xf * Vector3(b.size.x * sx, 0.0, b.size.z * sz)
			lo = Vector2(minf(lo.x, w.x), minf(lo.y, w.z))
			hi = Vector2(maxf(hi.x, w.x), maxf(hi.y, w.z))
	return Rect2(lo, hi - lo)


func _shape_box(s: CollisionShape3D) -> AABB:
	if s.shape == null or s.disabled:
		return AABB()
	var local: AABB = s.shape.get_debug_mesh().get_aabb()
	return s.global_transform * local


## The point of the rects (pavements) nearest p, or Vector2.INF without any.
static func _nearest_on(rects: Array[Rect2], p: Vector2) -> Vector2:
	var best: Vector2 = Vector2.INF
	var bd: float = INF
	for r: Rect2 in rects:
		var q: Vector2 = Vector2(clampf(p.x, r.position.x, r.end.x), clampf(p.y, r.position.y, r.end.y))
		var d: float = q.distance_to(p)
		if d < bd:
			bd = d
			best = q
	return best
