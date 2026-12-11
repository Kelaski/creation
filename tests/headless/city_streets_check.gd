extends MoveTestBase
## Street builder. Fixture A ($Streets, in the scene): a 52 m Floor plus a 3x3 grid (+-22, radius
## 42, a 10 m rim) where all 9 crossings fit. Fixture B (built in code, off to the side): roads at
## x -26/0/26 and z -14/14, radius 40, where the z roads can't reach across the x = +-26 corner
## roads and end in T-junctions, while those corner roads run on to the rim; plus x roads at 36
## (inside the bounding square) and 45 (outside it) that clipping drops entirely. Fixture C (in
## code, the other side): +-24 at radius 42, where at the four outer corners neither road covers
## the other, so the z roads stop short with their own caps against the x roads' sidewalks.
## Checks the query API, network topology (caps only at the rim, no stranded voids), exact
## sidewalk face slopes, raised beveled sidewalks (rays + a real player walking over them),
## props, determinism, collision layers, and that nothing generated is saved into the scene.
##   godot --headless --path . res://tests/headless/city_streets_check.tscn

const EXPECTED_A: int = 9
const MAX_DEG: float = 20.0
const STEP: float = 0.1
const SAVE_PATH: String = "user://city_streets_check_saved.tscn"
const EPS: float = 0.001
const RAY_NUDGE: Vector2 = Vector2(0.0031, 0.0047)
const POLE_LINE: float = 3.8  ## lamp / signal poles stand road_width / 2 + 0.8 from the center line
const B_OFFSET: Vector3 = Vector3(300.0, 0.0, 0.0)
const C_OFFSET: Vector3 = Vector3(-300.0, 0.0, 0.0)
const D_OFFSET: Vector3 = Vector3(0.0, 0.0, 300.0)
const E_OFFSET: Vector3 = Vector3(0.0, 0.0, -300.0)
const F_OFFSET: Vector3 = Vector3(300.0, 0.0, 300.0)

@onready var _streets: CityStreets = $Streets

var _space: PhysicsDirectSpaceState3D
var _b: CityStreets
var _c: CityStreets
var _d: CityStreets
var _e: CityStreets
var _f: CityStreets


func _ready() -> void:
	get_tree().create_timer(170.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	for i: int in 3:
		await get_tree().physics_frame
	_space = _streets.get_world_3d().direct_space_state
	var spec: CityStreetSpec = _streets.spec
	_check(spec != null, "test spec assigned")
	if spec == null:
		_finish()
		return
	await _check_signal_and_determinism()
	print("-- fixture A: 3x3 grid")
	_check_roads(_streets, 6)
	_check_topology(_streets, 0, 0)
	_check_overlaps(_streets)
	_check_sidewalks(_streets)
	_check_faces(_streets)
	_check_intersections_a()
	_check_blocks_a(spec)
	_check_signals(_streets, 4 * EXPECTED_A)
	_check_lamps(_streets)
	_check_layers()
	await get_tree().physics_frame
	_check_bevels(spec)
	await _check_walks(spec)
	print("-- fixture B: T-junctions, corner roads to the rim, dropped roads")
	_b = _build_fixture(PackedFloat32Array([-26.0, 0.0, 26.0, 36.0, 45.0]), PackedFloat32Array([-14.0, 14.0]), 40.0, B_OFFSET)
	_check_roads(_b, 5)
	_check_topology(_b, 4, 0)
	_check_overlaps(_b)
	_check_sidewalks(_b)
	_check_faces(_b)
	_check_tees(_b)
	_check_blocks_b()
	_check_signals(_b, 2 * 4 + 4 * 3)
	_check_lamps(_b)
	print("-- fixture C: outer crossings where neither road covers the other")
	_c = _build_fixture(PackedFloat32Array([-24.0, 0.0, 24.0]), PackedFloat32Array([-24.0, 0.0, 24.0]), 42.0, C_OFFSET)
	_check_roads(_c, 6)
	_check_topology(_c, 0, 4)
	_check_overlaps(_c)
	_check_sidewalks(_c)
	_check_faces(_c)
	_check(_c.intersections().size() == 5 and _c.t_junctions().is_empty(), "fixture C: 5 crossings, no Ts (%d)" % _c.intersections().size())
	_check_signals(_c, 5 * 4)
	_check_lamps(_c)
	print("-- fixture D: a line past the square, a road dropped as too short, tight lamp spacing")
	_d = _build_fixture(PackedFloat32Array([-22.0, 0.0, 22.0, 45.0]), PackedFloat32Array([-22.0, 0.0, 22.0, 35.8]), 42.0, D_OFFSET, 10.0)
	_check_roads(_d, 6)
	_check_topology(_d, 0, 0)
	_check_overlaps(_d)
	_check_faces(_d)
	_check_blocks_d()
	_check_lamps(_d, 2.0 * _d.layout().band() + 1.0)
	print("-- fixtures E / F: B and C with a border (rim ends run through it and on past it)")
	_e = _build_fixture(PackedFloat32Array([-26.0, 0.0, 26.0, 36.0, 45.0]), PackedFloat32Array([-14.0, 14.0]), 40.0, E_OFFSET, 28.0, 50.0)
	_f = _build_fixture(PackedFloat32Array([-24.0, 0.0, 24.0]), PackedFloat32Array([-24.0, 0.0, 24.0]), 42.0, F_OFFSET, 28.0, 52.0)
	for i: int in 2:
		await get_tree().physics_frame
	_ray_hole_sweep(_b, "B")
	_ray_hole_sweep(_c, "C")
	_check_border_streets(_e, _b, "E")
	_check_border_streets(_f, _c, "F")
	_check_faces(_e)
	_check_signals(_e, 2 * 4 + 4 * 3)
	_ray_hole_sweep(_e, "E")
	_ray_hole_sweep(_f, "F")
	_check_saved_scene()
	_finish()


## A border fixture `st` against its twin without one (same roads): the network is unchanged (same
## junctions, Ts, short caps, settled extents); exactly the rim ends open -- no cap, pavement and
## sidewalks running through the border to border_radius + outer_length -- and gates() has one
## entry per open end, its chord on the road band's edges; T ends and short caps keep their old
## shape; the playable queries stop at the border; nothing past it collides or is a ray target;
## lamps keep BORDER_LAMP_CLEAR off the border, outer lamps have no collision; the outer ground
## ring reaches border_radius + outer_length + 10.
func _check_border_streets(st: CityStreets, twin: CityStreets, label: String) -> void:
	var l: StreetLayout = st.layout()
	var t: StreetLayout = twin.layout()
	var R: float = l.border_radius
	var s: float = l.sidewalk_width
	var same: bool = st.intersections() == twin.intersections() and st.t_junctions() == twin.t_junctions()
	var open_ok: bool = true
	var ends: int = 0
	var shorts: int = 0
	for i: int in l.roads.size():
		var a: StreetLayout.Road = l.roads[i]
		var b: StreetLayout.Road = t.roads[i]
		same = same and a.alive() == b.alive() and is_equal_approx(a.lo, b.lo) and is_equal_approx(a.hi, b.hi) and a.lo_junction == b.lo_junction and a.hi_junction == b.hi_junction and a.lo_short == b.lo_short and a.hi_short == b.hi_short
		if not a.alive():
			continue
		for end: int in 2:
			var rim: bool = a.lo_rim() if end == 0 else a.hi_rim()
			var opened: bool = a.lo_open if end == 0 else a.hi_open
			var sg: float = -1.0 if end == 0 else 1.0
			var settled: float = a.lo if end == 0 else a.hi
			var reach: float = absf(a.lo_end() if end == 0 else a.hi_end())
			if opened != rim:
				open_ok = false
				print("  fixture %s road %d end %d: open %s but rim %s" % [label, i, end, opened, rim])
			var cap: Vector2 = _road_point(a, settled + sg * s * 0.5, 0.0)
			if rim:
				ends += 1
				var want_reach: float = sqrt(pow(R + l.outer_length, 2.0) - a.across * a.across)
				# Just inside / 1 m past the border, on the center line and down the middle of the
				# outer sidewalk (x = across + 4.5): road / sidewalk inside, nothing playable past.
				var w: float = l.half_w() + s * 0.5
				var c_w: float = a.across + (w if absf(a.across + w) > absf(a.across - w) else -w)
				var inside: Vector2 = _road_point(a, sg * (sqrt(R * R - a.across * a.across) - 0.3), 0.0)
				var past: Vector2 = _road_point(a, sg * (sqrt(R * R - a.across * a.across) + 1.0), 0.0)
				var walk_in: Vector2 = _road_point(a, sg * (sqrt(R * R - c_w * c_w) - 0.3), c_w - a.across)
				var past_walk: Vector2 = _road_point(a, sg * (sqrt(R * R - c_w * c_w) + 1.0), c_w - a.across)
				if absf(reach - want_reach) > 0.01 or not st.is_on_road(cap) or twin.is_on_road(cap) or not twin.is_on_sidewalk(cap) or not st.is_on_road(inside) or st.is_on_road(past) or st.is_on_sidewalk(past_walk) or not st.is_on_sidewalk(walk_in):
					open_ok = false
					print("  fixture %s road %d end %d: reach %.2f (want %.2f), old cap now road %s, road inside %s, road / walk past %s / %s" % [label, i, end, reach, want_reach, st.is_on_road(cap), st.is_on_road(inside), st.is_on_road(past), st.is_on_sidewalk(past_walk)])
			elif (a.lo_short if end == 0 else a.hi_short):
				shorts += 1
				if not st.is_on_sidewalk(cap):
					open_ok = false
					print("  fixture %s road %d end %d: short cap lost" % [label, i, end])
	_check(same, "fixture %s: a border changes no junction, T, short cap or settled road extent" % label)
	_check(open_ok and ends > 0, "fixture %s: every rim end (%d) is open through the border to border + %.0f m with sidewalks, T ends unchanged, short caps (%d) kept" % [label, ends, l.outer_length, shorts])
	# gates(): one per open end, its chord ends on the band's edges at the border circle.
	var gates: Array[Dictionary] = st.gates()
	var gates_ok: bool = gates.size() == ends
	for g: Dictionary in gates:
		var r: StreetLayout.Road = l.roads[g["road"] as int]
		var half: float = asin((g["width"] as float) * 0.5 / R)
		for sg: float in [-1.0, 1.0]:
			var a: float = (g["angle"] as float) + sg * half
			var p: Vector2 = Vector2(cos(a), sin(a)) * R
			var across: float = p.y if r.along_x else p.x
			if absf(absf(across - r.across) - l.band()) > 0.02:
				gates_ok = false
				print("  fixture %s gate %s: chord end %s is %.3f off its road's band edge" % [label, g, p, absf(absf(across - r.across) - l.band())])
	_check(gates_ok, "fixture %s: gates() has one entry per open end (%d == %d), each chord on its road band's edges" % [label, gates.size(), ends])
	# Playable rects: each is the bounding rect of its piece inside the border, no more.
	var rect_ok: bool = true
	for r: Rect2 in st.road_rects() + st.sidewalk_rects():
		var bound: Rect2 = Rect2()
		var any: bool = false
		for poly: PackedVector2Array in Geometry2D.intersect_polygons(PackedVector2Array(_corners(r)), l.border_poly):
			for p: Vector2 in poly:
				bound = bound.expand(p) if any else Rect2(p, Vector2.ZERO)
				any = true
		if not any or not bound.grow(0.01).encloses(r):
			rect_ok = false
			print("  fixture %s: playable rect %s reaches past the border (inside part %s)" % [label, r, bound])
	_check(rect_ok, "fixture %s: road_rects / sidewalk_rects stop at the border" % label)
	# Collision: every shape point inside the border.
	var out_pts: int = 0
	var shapes: int = 0
	for n: Node in st.find_children("*", "CollisionShape3D", true, false):
		var cs: CollisionShape3D = n as CollisionShape3D
		shapes += 1
		for p: Vector3 in _shape_points(cs):
			var q: Vector3 = st.to_local(p)
			if not l.inside_border(Vector2(q.x, q.z) * (1.0 - 0.0002)):
				out_pts += 1
				if out_pts < 4:
					print("  fixture %s: %s reaches past the border at %s" % [label, st.get_path_to(cs), q])
	_check(out_pts == 0 and shapes > 0, "fixture %s: all %d street collision shapes stay inside the border (%d points past it)" % [label, shapes, out_pts])
	# Past the border: no ray target anywhere down the outer roads and sidewalks.
	var space: PhysicsDirectSpaceState3D = st.get_world_3d().direct_space_state
	var rays: int = 0
	var hits: int = 0
	for r: StreetLayout.Road in l.roads:
		if not r.alive():
			continue
		for end: int in 2:
			if not (r.lo_open if end == 0 else r.hi_open):
				continue
			var sg: float = -1.0 if end == 0 else 1.0
			var d: float = R + 0.5
			while d < R + l.outer_length:
				for off: float in [0.0, l.half_w() + s * 0.5, -(l.half_w() + s * 0.5)]:
					var c: float = r.across + off
					if d * d - c * c <= 0.0:
						continue
					var p: Vector2 = _road_point(r, sg * sqrt(d * d - c * c), off)
					if l.inside_border(p):
						continue
					var g3: Vector3 = st.to_global(Vector3(p.x, 0.0, p.y))
					rays += 1
					if not space.intersect_ray(PhysicsRayQueryParameters3D.create(g3 + Vector3.UP * 5.0, g3 + Vector3.DOWN * 5.0, Motor.MASK_FULL)).is_empty():
						hits += 1
				d += 2.0
	_check(rays > 0 and hits == 0, "fixture %s: rays down the outer roads and sidewalks hit nothing (%d of %d)" % [label, hits, rays])
	# Lamps: none within BORDER_LAMP_CLEAR of the border; outer ones have no collision.
	var lamps_ok: bool = true
	for lamp: Node3D in st.lamps():
		var p: Vector2 = Vector2(lamp.position.x, lamp.position.z)
		if not l.inside_border(p) or p.length() > R - CityStreets.BORDER_LAMP_CLEAR + 0.05:
			lamps_ok = false
			print("  fixture %s: lamp at %s within %.1f m of the border" % [label, p, CityStreets.BORDER_LAMP_CLEAR])
	for lamp: Node3D in st.outer_lamps():
		var p: Vector2 = Vector2(lamp.position.x, lamp.position.z)
		if p.length() < R + CityStreets.BORDER_LAMP_CLEAR or not lamp.find_children("*", "CollisionObject3D", true, false).is_empty():
			lamps_ok = false
			print("  fixture %s: outer lamp at %s (%.1f m out) collides or stands by the border" % [label, p, p.length() - R])
	_check(lamps_ok and st.outer_lamps().size() >= ends * 2, "fixture %s: lamps clear of the border, %d outer lamps along the open ends, none with collision" % [label, st.outer_lamps().size()])
	var ground: MeshInstance3D = st.get_node_or_null(^"Generated/OuterGround") as MeshInstance3D
	var g_ok: bool = ground != null and ground.mesh.get_aabb().size.x * 0.5 >= (R + l.outer_length + 10.0) * cos(PI / StreetLayout.BORDER_SIDES) - 0.01 and ground.find_children("*", "CollisionObject3D", true, false).is_empty()
	_check(g_ok, "fixture %s: a visual outer ground ring reaches border + outer_length + 10 m, no collision" % label)


## Point at `t` along road r and `off` across it (x, z).
func _road_point(r: StreetLayout.Road, t: float, off: float) -> Vector2:
	return Vector2(t, r.across + off) if r.along_x else Vector2(r.across + off, t)


## Global points of a collision shape: a box's 8 corners, a convex shape's points, a concave
## shape's face vertices.
func _shape_points(cs: CollisionShape3D) -> PackedVector3Array:
	var out: PackedVector3Array = PackedVector3Array()
	var xf: Transform3D = cs.global_transform
	if cs.shape is BoxShape3D:
		var h: Vector3 = (cs.shape as BoxShape3D).size * 0.5
		for k: int in 8:
			out.append(xf * Vector3(h.x * (1 if k & 1 else -1), h.y * (1 if k & 2 else -1), h.z * (1 if k & 4 else -1)))
	elif cs.shape is ConvexPolygonShape3D:
		for p: Vector3 in (cs.shape as ConvexPolygonShape3D).points:
			out.append(xf * p)
	elif cs.shape is ConcavePolygonShape3D:
		for p: Vector3 in (cs.shape as ConcavePolygonShape3D).get_faces():
			out.append(xf * p)
	return out


## streets_built fires on a fresh instance's _ready, and a second build from the same spec
## puts every collider in exactly the same place with the same shape.
func _check_signal_and_determinism() -> void:
	var twin: CityStreets = CityStreets.new()
	twin.spec = _streets.spec
	var count: Array[int] = [0]
	twin.streets_built.connect(func() -> void: count[0] += 1)
	add_child(twin)
	_check(count[0] == 1, "streets_built emitted once on _ready (%d)" % count[0])
	var a: Array[String] = _collider_signature(_streets)
	var b: Array[String] = _collider_signature(twin)
	_check(a.size() > 0, "colliders generated (%d)" % a.size())
	_check(a == b, "two builds from one spec give identical collider transforms and shapes")
	remove_child(twin)
	twin.free()
	await get_tree().physics_frame


func _collider_signature(root: Node) -> Array[String]:
	var out: Array[String] = []
	for n: Node in root.find_children("*", "CollisionShape3D", true, false):
		var cs: CollisionShape3D = n as CollisionShape3D
		var body: CollisionObject3D = cs.get_parent() as CollisionObject3D
		var sig: String = "%s|%s|%d" % [root.get_path_to(cs), cs.global_transform, body.collision_layer if body else -1]
		if cs.shape is BoxShape3D:
			sig += "|box%s" % (cs.shape as BoxShape3D).size
		elif cs.shape is ConcavePolygonShape3D:
			sig += "|tri%d" % hash((cs.shape as ConcavePolygonShape3D).get_faces())
		elif cs.shape != null:
			sig += "|" + cs.shape.get_class()
		out.append(sig)
	return out


## A CityStreets built from a spec made in code, under a holder offset well away from fixture A.
func _build_fixture(x_roads: PackedFloat32Array, z_roads: PackedFloat32Array, radius: float, offset: Vector3, lamp_spacing: float = 28.0, border_radius: float = 0.0) -> CityStreets:
	var spec: CityStreetSpec = CityStreetSpec.new()
	spec.x_roads = x_roads
	spec.z_roads = z_roads
	spec.street_radius = radius
	spec.lamp_spacing = lamp_spacing
	spec.border_radius = border_radius
	var holder: Node3D = Node3D.new()
	holder.position = offset
	add_child(holder)
	var st: CityStreets = CityStreets.new()
	st.spec = spec
	holder.add_child(st)
	return st


## Pavements overlap only where two roads really cross, and no sidewalk overlaps any pavement.
func _check_overlaps(st: CityStreets) -> void:
	var roads: Array[Rect2] = st.road_rects()
	var xs: PackedVector2Array = st.intersections()
	var ok: bool = true
	for a: int in roads.size():
		for b: int in range(a + 1, roads.size()):
			var inter: Rect2 = roads[a].intersection(roads[b])
			if inter.get_area() <= EPS:
				continue
			var crossing: bool = false
			for p: Vector2 in xs:
				if inter.grow(EPS).has_point(p):
					crossing = true
			if not crossing:
				ok = false
				print("  roads %s and %s overlap away from a crossing" % [roads[a], roads[b]])
	for w: Rect2 in st.sidewalk_rects():
		for r: Rect2 in roads:
			if w.intersection(r).get_area() > EPS:
				ok = false
				print("  sidewalk %s overlaps road %s" % [w, r])
	_check(ok, "pavements overlap only at crossings; no sidewalk overlaps a pavement")


## Rays straight down every 0.25 m over every road and sidewalk rect find the street surface at
## surface_height(): no hole in the colliders (new T corner squares and short caps included).
func _ray_hole_sweep(st: CityStreets, label: String) -> void:
	var space: PhysicsDirectSpaceState3D = st.get_world_3d().direct_space_state
	var rays: int = 0
	var holes: int = 0
	var rects: Array[Rect2] = st.road_rects() + st.sidewalk_rects()
	for r: Rect2 in rects:
		var x: float = r.position.x + 0.02
		while x < r.end.x - 0.02:
			var z: float = r.position.y + 0.02
			while z < r.end.y - 0.02:
				var p: Vector2 = Vector2(x, z) + RAY_NUDGE
				if not st.inside_border(p):  # a playable rect's corner past the border: nothing there
					z += 0.25
					continue
				var g: Vector3 = st.to_global(Vector3(p.x, 0.0, p.y))
				var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(g + Vector3.UP * 5.0, g + Vector3.DOWN, Motor.L_SOLID)
				var hit: Dictionary = space.intersect_ray(q)
				rays += 1
				var want: float = st.surface_height(p)
				if hit.is_empty() or absf(st.to_local(hit["position"] as Vector3).y - want) > 0.01:
					holes += 1
					if holes < 5:
						print("  fixture %s: no street surface at %s (want y %.3f, hit %s)" % [label, p, want, hit.get("position", "nothing")])
				z += 0.25
			x += 0.25
	_check(holes == 0 and rays > 0, "fixture %s ray-hole sweep: street surface under all %d rays (%d holes)" % [label, rays, holes])


# --- roads, topology, sidewalks ----------------------------------------------------------------

func _along_x(r: Rect2) -> bool:
	return r.size.x > r.size.y


func _check_roads(st: CityStreets, expected: int) -> void:
	var spec: CityStreetSpec = st.spec
	var roads: Array[Rect2] = st.road_rects()
	_check(roads.size() == expected, "%d roads survive clipping (%d)" % [expected, roads.size()])
	var widths_ok: bool = true
	var inside_ok: bool = true
	for r: Rect2 in roads:
		if absf(minf(r.size.x, r.size.y) - spec.road_width) > EPS:
			widths_ok = false
			print("  road %s is not %.1f m wide" % [r, spec.road_width])
		for c: Vector2 in _corners(r):
			if c.length() > spec.street_radius + EPS:
				inside_ok = false
				print("  road %s corner %s past street_radius %.1f" % [r, c, spec.street_radius])
	_check(widths_ok, "every road rect is %.1f m wide" % spec.road_width)
	_check(inside_ok, "no road rect extends past street_radius")


## Every road end either touches a cross road's pavement (a T) or is a sidewalk-capped rim end
## within road_width / 2 + sidewalk of street_radius. No pavement-adjacent void anywhere inside
## street_radius, and every other point well inside it is road, sidewalk or a block lot.
## (Only exception: a road that meets a crossing road where neither spans the other stops short
## with a cap whose far edge meets the other road's sidewalk; expected_short_caps counts those.)
func _check_topology(st: CityStreets, expected_tee_ends: int, expected_short_caps: int) -> void:
	var spec: CityStreetSpec = st.spec
	var hw: float = spec.road_width * 0.5
	var reach: float = hw + spec.sidewalk_width
	var tee_ends: int = 0
	var short_caps: int = 0
	var ends_ok: bool = true
	for r: Rect2 in st.road_rects():
		var mid: Vector2 = r.get_center()
		var dir: Vector2 = Vector2(1.0, 0.0) if _along_x(r) else Vector2(0.0, 1.0)
		var half: float = (r.size.x if _along_x(r) else r.size.y) * 0.5
		for sgn: float in [-1.0, 1.0]:
			var end: Vector2 = mid + dir * sgn * half
			var beyond: Vector2 = end + dir * sgn * 0.05
			if st.is_on_road(beyond):
				tee_ends += 1
				continue
			var cap_mid: Vector2 = end + dir * sgn * spec.sidewalk_width * 0.5
			var cap_out: Vector2 = end + dir * sgn * spec.sidewalk_width
			if not st.is_on_sidewalk(cap_mid):
				ends_ok = false
				print("  road %s end %s is neither a T nor capped" % [r, end])
			elif cap_out.length() < spec.street_radius - reach - EPS:
				# Short cap: allowed only flush against a crossing road's sidewalk, with no pavement
				# beyond it.
				var past: Vector2 = cap_out + dir * sgn * 0.05
				if st.is_on_sidewalk(past) and not st.is_on_road(past):
					short_caps += 1
				else:
					ends_ok = false
					print("  road %s cap at %s is %.1f m inside the rim" % [r, cap_out, spec.street_radius - cap_out.length()])
	_check(ends_ok, "every road end is a T, a sidewalk cap at the rim, or a cap against a crossing road's sidewalk")
	_check(tee_ends == expected_tee_ends and short_caps == expected_short_caps, "T ends %d == %d, short caps %d == %d" % [tee_ends, expected_tee_ends, short_caps, expected_short_caps])
	var voids: int = 0
	for r: Rect2 in st.road_rects():
		var mid: Vector2 = r.get_center()
		var ax: bool = _along_x(r)
		var lo: float = r.position.x if ax else r.position.y
		var hi: float = r.end.x if ax else r.end.y
		var t: float = lo + 0.1
		while t < hi:
			var off: float = -spec.road_width + 0.05
			while off < spec.road_width:
				var p: Vector2 = Vector2(t, mid.y + off) if ax else Vector2(mid.x + off, t)
				if p.length() < spec.street_radius and not st.is_on_road(p) and not st.is_on_sidewalk(p):
					voids += 1
					if voids < 5:
						print("  void beside road %s at %s" % [r, p])
				off += 0.5
			t += 0.5
	_check(voids == 0, "no void within road_width of any road center line (%d)" % voids)
	# Beyond a rim cap the road's band runs on to the circle as rim ground, not a lot: skip it.
	var shadows: Array[Rect2] = []
	for r: Rect2 in st.road_rects():
		var ax: bool = _along_x(r)
		var far: float = spec.street_radius * 2.0
		var s: float = spec.sidewalk_width
		var lat: Rect2 = r.grow_individual(0.0, s, 0.0, s) if ax else r.grow_individual(s, 0.0, s, 0.0)
		if ax:
			if not st.is_on_road(Vector2(r.position.x - 0.05, r.get_center().y)):
				shadows.append(Rect2(r.position.x - s - far, lat.position.y, far, lat.size.y))
			if not st.is_on_road(Vector2(r.end.x + 0.05, r.get_center().y)):
				shadows.append(Rect2(r.end.x + s, lat.position.y, far, lat.size.y))
		else:
			if not st.is_on_road(Vector2(r.get_center().x, r.position.y - 0.05)):
				shadows.append(Rect2(lat.position.x, r.position.y - s - far, lat.size.x, far))
			if not st.is_on_road(Vector2(r.get_center().x, r.end.y + 0.05)):
				shadows.append(Rect2(lat.position.x, r.end.y + s, lat.size.x, far))
	var blocks: Array[Rect2] = st.block_rects() + shadows
	var uncovered: int = 0
	var lim: float = spec.street_radius - reach
	var x: float = -lim
	while x <= lim:
		var z: float = -lim
		while z <= lim:
			var p: Vector2 = Vector2(x, z)
			if p.length() < lim and not st.is_on_road(p) and not st.is_on_sidewalk(p):
				var inside: bool = false
				for b: Rect2 in blocks:
					if b.grow(EPS).has_point(p):
						inside = true
				if not inside:
					uncovered += 1
					if uncovered < 5:
						print("  %s is in no road, sidewalk or block" % p)
			z += 1.0
		x += 1.0
	_check(uncovered == 0, "every point within street_radius - %.0f m is road, sidewalk, a block or rim beyond a cap (%d stray)" % [reach, uncovered])


## Sidewalk rects are 3 m wide and off the road; along every road, away from junctions, both
## sides are sidewalk for exactly 3 m (only the far side of a T may continue).
func _check_sidewalks(st: CityStreets) -> void:
	var spec: CityStreetSpec = st.spec
	var rects: Array[Rect2] = st.sidewalk_rects()
	var narrow_ok: bool = rects.size() > 0
	for r: Rect2 in rects:
		# Strips, corner squares and caps are all one sidewalk deep across (a strip between a
		# crossing and a rim cap may be shorter than that along the road).
		if absf(r.size.x - spec.sidewalk_width) > EPS and absf(r.size.y - spec.sidewalk_width) > EPS:
			narrow_ok = false
			print("  sidewalk %s is not %.1f m wide" % [r, spec.sidewalk_width])
		if st.is_on_road(r.get_center()) or not st.is_on_sidewalk(r.get_center()):
			narrow_ok = false
			print("  sidewalk %s overlaps a road" % r)
	_check(narrow_ok, "every sidewalk rect is %.1f m wide and off the road (%d rects)" % [spec.sidewalk_width, rects.size()])
	var hw: float = spec.road_width * 0.5
	var outer: float = hw + spec.sidewalk_width
	var sides_ok: bool = true
	var stations: int = 0
	var junctions: PackedVector2Array = st.intersections()
	for r: Rect2 in st.road_rects():
		var ax: bool = _along_x(r)
		var mid: Vector2 = r.get_center()
		var lo: float = r.position.x if ax else r.position.y
		var hi: float = r.end.x if ax else r.end.y
		var t: float = lo + 0.25
		while t < hi:
			var near: bool = false
			for j: Vector2 in junctions:
				var on_this: bool = is_equal_approx(j.y, mid.y) if ax else is_equal_approx(j.x, mid.x)
				var jt: float = j.x if ax else j.y
				if on_this and absf(t - jt) < outer + 0.5:
					near = true
			# Also beside a crossing road's line: a short cap may meet this road's sidewalk there.
			for o: Rect2 in st.road_rects():
				if _along_x(o) != ax and absf(t - (o.get_center().x if ax else o.get_center().y)) < outer + 0.5:
					near = true
			if absf(t - lo) < outer + 0.5 or absf(t - hi) < outer + 0.5:
				near = true  # a T end or a cap
			if not near:
				stations += 1
				for side: float in [-1.0, 1.0]:
					for off: float in [hw + 0.05, hw + spec.sidewalk_width * 0.5, outer - 0.05]:
						var p: Vector2 = Vector2(t, mid.y + side * off) if ax else Vector2(mid.x + side * off, t)
						if not st.is_on_sidewalk(p):
							sides_ok = false
							print("  %s should be sidewalk (road %s)" % [p, r])
					var q: Vector2 = Vector2(t, mid.y + side * (outer + 0.05)) if ax else Vector2(mid.x + side * (outer + 0.05), t)
					if st.is_on_sidewalk(q) or st.is_on_road(q):
						sides_ok = false
						print("  %s should be lot (road %s)" % [q, r])
			t += 0.5
	_check(sides_ok and stations > 0, "sidewalks exactly %.1f m wide on both sides of every road (%d stations)" % [spec.sidewalk_width, stations])


## Every sidewalk triangle the builder makes (render mesh and collider alike) is within 20 deg
## of flat, and the bevels really exist.
func _check_faces(st: CityStreets) -> void:
	var faces: PackedVector3Array = StreetMeshes.sidewalk_faces(st.layout())
	var worst: float = 0.0
	var bad: int = 0
	var sloped: int = 0
	var min_y: float = INF
	for k: int in range(0, faces.size(), 3):
		var c: Vector3 = (faces[k + 2] - faces[k]).cross(faces[k + 1] - faces[k])
		if c.length() < 1e-9:
			bad += 1
			continue
		var n: Vector3 = c.normalized()
		min_y = minf(min_y, minf(faces[k].y, minf(faces[k + 1].y, faces[k + 2].y)))
		if n.y <= 0.0:
			bad += 1
			continue
		var deg: float = rad_to_deg(acos(clampf(n.y, -1.0, 1.0)))
		worst = maxf(worst, deg)
		if deg > 1.0:
			sloped += 1
	_check(faces.size() > 0 and bad == 0, "sidewalk faces all up-facing, none degenerate (%d tris, %d bad)" % [faces.size() / 3, bad])
	_check(worst <= MAX_DEG and sloped > 0 and min_y < EPS, "every sidewalk face within %.0f deg of up (worst %.2f deg over %d bevel faces)" % [MAX_DEG, worst, sloped])


func _check_intersections_a() -> void:
	var xs: PackedVector2Array = _streets.intersections()
	_check(xs.size() == EXPECTED_A and _streets.t_junctions().is_empty(), "fixture A: all %d crossings fit, no Ts (%d)" % [EXPECTED_A, xs.size()])
	var all_on_road: bool = true
	for p: Vector2 in xs:
		if not _streets.is_on_road(p):
			all_on_road = false
	_check(all_on_road and xs.has(Vector2(22.0, 22.0)), "every intersection is on a road, outer corners included")


func _check_blocks_a(spec: CityStreetSpec) -> void:
	var blocks: Array[Rect2] = _streets.block_rects()
	_check(blocks.size() == 16, "16 blocks between 3x3 roads (%d)" % blocks.size())
	var clear: bool = true
	for b: Rect2 in blocks:
		for p: Vector2 in [b.get_center(), b.position + Vector2(0.05, 0.05), b.end - Vector2(0.05, 0.05)]:
			if _streets.is_on_road(p) or _streets.is_on_sidewalk(p):
				clear = false
				print("  block %s point %s is on a road or sidewalk" % [b, p])
	_check(clear, "block rects stay off roads and sidewalks")
	var center: Rect2 = _streets.block_rect(Vector2i(1, 1))
	_check(center.position.is_equal_approx(Vector2(-16.0, -16.0)) and center.size.is_equal_approx(Vector2(10.0, 10.0)), "block_rect(1,1) is the lot inside the sidewalks (%s)" % center)
	var corner: Rect2 = _streets.block_rect(Vector2i(0, 0))
	_check(is_equal_approx(corner.position.x, -spec.street_radius) and is_equal_approx(corner.end.x, -28.0), "outer block_rect(0,0) reaches the street_radius square (%s)" % corner)


## Fixture B's T-junctions: the z roads end flush with the x = +-26 pavement (no cap), that
## road's sidewalk opens on the T side with two corner squares and carries on along the far side.
func _check_tees(st: CityStreets) -> void:
	var tees: PackedVector2Array = st.t_junctions()
	_check(tees.size() == 4 and st.intersections().size() == 6, "fixture B: 2 crossings + 4 T-junctions (%d Ts, %d total)" % [tees.size(), st.intersections().size()])
	var ok: bool = true
	for t: Vector2 in tees:
		var side: float = -signf(t.x)  # the z road arrives from the center side
		var probes: Dictionary = {
			"terminator pavement up to the through road": st.is_on_road(t + Vector2(side * 3.05, 0.0)),
			"through road's T-side sidewalk opened": st.is_on_road(t + Vector2(side * 4.5, 0.0)),
			"corner square +z": st.is_on_sidewalk(t + Vector2(side * 4.5, 4.5)),
			"corner square -z": st.is_on_sidewalk(t + Vector2(side * 4.5, -4.5)),
			"far-side sidewalk continues": st.is_on_sidewalk(t + Vector2(-side * 4.5, 0.0)),
			"no cap on the T end": not st.is_on_sidewalk(t + Vector2(side * 3.5, 0.0)),
		}
		for what: String in probes:
			if not (probes[what] as bool):
				ok = false
				print("  T at %s: %s failed" % [t, what])
	_check(ok, "T-junctions join flush, open the through sidewalk and keep the far side")


## Fixture B: the dropped x = 36 (inside the bounding square) and x = 45 (outside it) lines
## split nothing, so east of x = 26 is one continuous lot out to the rim; and the x = +-26 corner
## roads' outer columns are single tall blocks because the terminated z roads never reach them.
func _check_blocks_b() -> void:
	var outer_w: Rect2 = _b.block_rect(Vector2i(0, 0))
	var merged_w: bool = outer_w == _b.block_rect(Vector2i(0, 1)) and outer_w == _b.block_rect(Vector2i(0, 2))
	var east: Rect2 = _b.block_rect(Vector2i(3, 1))
	var merged_e: bool = true
	for j: int in 3:
		# Columns 3 and 4 (either side of the dropped x = 36) are one block; column 5, past
		# x = 45 and outside the square, belongs to none.
		for i: int in range(3, 5):
			if _b.block_rect(Vector2i(i, j)) != east:
				merged_e = false
		if _b.block_rect(Vector2i(5, j)).has_area():
			merged_e = false
	var split_mid: bool = _b.block_rect(Vector2i(1, 0)) != _b.block_rect(Vector2i(1, 1)) and _b.block_rect(Vector2i(1, 1)) != _b.block_rect(Vector2i(2, 1))
	_check(merged_w and merged_e and split_mid, "blocks follow the surviving network (W %s, E %s, mid %s)" % [merged_w, merged_e, split_mid])
	_check(outer_w.is_equal_approx(Rect2(-40.0, -40.0, 8.0, 80.0)), "west column block spans every row (%s)" % outer_w)
	_check(east.is_equal_approx(Rect2(32.0, -40.0, 8.0, 80.0)), "east block runs from x = 26's sidewalk across the dropped x = 36 line to the rim, inside the square (%s)" % east)
	_check(_b.block_rects().size() == 8, "8 distinct blocks in fixture B (%d)" % _b.block_rects().size())


## Fixture D: column 3 (x 28..42) borders the empty column past x = 45, which must not join
## its rows round the z = 0 road; no block rect covers any pavement; the z = 35.8 road (raw
## length 2.2 m, cut through at the x = 0 road) is dropped and its line splits nothing.
func _check_blocks_d() -> void:
	var below: Rect2 = _d.block_rect(Vector2i(3, 1))
	var above: Rect2 = _d.block_rect(Vector2i(3, 2))
	_check(below != above and below.has_area() and above.has_area(), "column 3 is split by the z = 0 road (%s / %s)" % [below, above])
	_check(not _d.block_rect(Vector2i(4, 1)).has_area(), "the cell past x = 45 (outside the square) is in no block")
	var ok: bool = true
	for b: Rect2 in _d.block_rects():
		for r: Rect2 in _d.road_rects():
			if b.intersection(r).get_area() > EPS:
				ok = false
				print("  block %s covers road %s" % [b, r])
	_check(ok, "no block rect intersects any road pavement (%d blocks)" % _d.block_rects().size())
	var dropped: bool = true
	for r: Rect2 in _d.road_rects():
		if r.has_point(Vector2(0.0, 35.8)) and _along_x(r):
			dropped = false
	var top: Rect2 = _d.block_rect(Vector2i(1, 3))
	_check(dropped and top == _d.block_rect(Vector2i(1, 4)) and is_equal_approx(top.end.y, 42.0), "too-short z = 35.8 road dropped; its line splits nothing (%s)" % top)


# --- props -------------------------------------------------------------------------------------

## Signals stand on sidewalks with the 3 m arm over a road; arms along x reach over north-south
## roads and run at phase 0, arms along z (east-west roads) half a cycle later.
func _check_signals(st: CityStreets, expected: int) -> void:
	var signals: Array[Node] = st.find_children("*", "TrafficSignal", true, false)
	_check(signals.size() == expected, "%d traffic signals (%d)" % [expected, signals.size()])
	var placed: bool = true
	var phased: bool = true
	for n: Node in signals:
		var s: TrafficSignal = n as TrafficSignal
		var pole: Vector3 = st.to_local(s.global_position)
		var tip: Vector3 = st.to_local(s.global_transform * Vector3(3.0, 0.0, 0.0))
		if not st.is_on_sidewalk(Vector2(pole.x, pole.z)) or not st.is_on_road(Vector2(tip.x, tip.z)):
			placed = false
			print("  signal at %s (arm tip %s) is not sidewalk -> road" % [pole, tip])
		var over_ns: bool = absf(tip.x - pole.x) > absf(tip.z - pole.z)
		var want: float = 0.0 if over_ns else s.cycle_s * 0.5
		if not is_equal_approx(s.phase_offset, want):
			phased = false
			print("  signal at %s phase %.2f, want %.2f" % [pole, s.phase_offset, want])
	_check(placed, "signals stand on sidewalks with the arm over a road")
	_check(phased, "north-south-road signals at phase 0, east-west-road signals half a cycle later")


## Lamps stand on sidewalks; along each side of each road (across junctions too) consecutive
## lamps are no more than max_gap apart (default lamp_spacing; a spacing too tight for a
## junction is clamped to junction band + two minimum margins, with a warning).
func _check_lamps(st: CityStreets, max_gap: float = -1.0) -> void:
	var spec: CityStreetSpec = st.spec
	var allowed: float = spec.lamp_spacing if max_gap < 0.0 else max_gap
	var lamps: Array[Node3D] = st.lamps()
	var on_walk: bool = lamps.size() > 0
	for l: Node3D in lamps:
		var p: Vector3 = st.to_local(l.global_position)
		if not st.is_on_sidewalk(Vector2(p.x, p.z)):
			on_walk = false
			print("  lamp at %s is not on a sidewalk" % p)
	_check(on_walk, "street lamps placed on sidewalks (%d)" % lamps.size())
	var worst: float = 0.0
	for r: Rect2 in st.road_rects():
		var ax: bool = _along_x(r)
		var mid: Vector2 = r.get_center()
		for side: float in [-1.0, 1.0]:
			var line: float = (mid.y if ax else mid.x) + side * POLE_LINE
			var ts: Array[float] = []
			for l: Node3D in lamps:
				var p: Vector3 = st.to_local(l.global_position)
				var across: float = p.z if ax else p.x
				var along: float = p.x if ax else p.z
				var lo: float = r.position.x if ax else r.position.y
				var hi: float = r.end.x if ax else r.end.y
				if absf(across - line) < 0.01 and along > lo - 0.1 and along < hi + 0.1:
					ts.append(along)
			ts.sort()
			for k: int in range(1, ts.size()):
				worst = maxf(worst, ts[k] - ts[k - 1])
	_check(worst <= allowed + 0.01 and worst > 0.0, "lamps at most %.0f m apart along every road side, across junctions too (widest %.2f m)" % [allowed, worst])


func _check_layers() -> void:
	var bodies: Array[StaticBody3D] = _streets.surface_bodies()
	var ok: bool = bodies.size() == 2
	for b: StaticBody3D in bodies:
		if b.collision_layer != Motor.L_SOLID or b.collision_mask != 0:
			ok = false
			print("  %s layer %d mask %d" % [b.name, b.collision_layer, b.collision_mask])
	_check(ok, "road and sidewalk bodies on layer %d, mask 0 (%d bodies)" % [Motor.L_SOLID, bodies.size()])


# --- physics: rays and a walking player (fixture A) --------------------------------------------

## Ground height under p. The sample is nudged a few millimeters (RAY_NUDGE) because the grids
## below land exactly on mesh edges, where a Jolt ray can slip between two triangles that share
## the edge and report the Floor underneath; a capsule never does.
func _height(p: Vector2) -> float:
	p += RAY_NUDGE
	var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(Vector3(p.x, 5.0, p.y), Vector3(p.x, -1.0, p.y), Motor.L_SOLID)
	var hit: Dictionary = _space.intersect_ray(q)
	return NAN if hit.is_empty() else (hit["position"] as Vector3).y


## 0.1 m ray grids across every sidewalk edge (a section every meter) and over every corner
## (a 1.6 m patch): the collider really is raised curb_height and no neighboring pair of
## samples differs by more than a 20 degree step.
func _check_bevels(spec: CityStreetSpec) -> void:
	var worst: float = 0.0
	var worst_at: Vector2 = Vector2.ZERO
	var rays: int = 0
	var missed: int = 0
	var max_dh: float = tan(deg_to_rad(MAX_DEG)) * STEP
	var raised_ok: bool = true
	for r: Rect2 in _streets.sidewalk_rects():
		var top: float = _height(r.get_center())
		if absf(top - spec.curb_height) > 0.005:
			raised_ok = false
			print("  sidewalk %s top at %.3f, not %.3f" % [r, top, spec.curb_height])
		var c: Array[Vector2] = _corners(r)
		for e: int in 4:
			var a: Vector2 = c[e]
			var b: Vector2 = c[(e + 1) % 4]
			var edge_len: float = a.distance_to(b)
			var dir: Vector2 = (b - a) / edge_len
			var nrm: Vector2 = Vector2(-dir.y, dir.x)
			var t: float = 0.5
			while t < edge_len:
				var prev: float = NAN
				for k: int in range(-7, 8):
					var p: Vector2 = a + dir * t + nrm * (k * STEP)
					var h: float = _height(p)
					rays += 1
					if is_nan(h):
						missed += 1
					elif not is_nan(prev) and absf(h - prev) > worst:
						worst = absf(h - prev)
						worst_at = p
					prev = h
				t += 1.0
		for corner: Vector2 in c:
			var n: int = 17
			var grid: PackedFloat32Array = PackedFloat32Array()
			grid.resize(n * n)
			for i: int in n:
				for j: int in n:
					grid[i * n + j] = _height(corner + Vector2((i - 8) * STEP, (j - 8) * STEP))
					rays += 1
					if is_nan(grid[i * n + j]):
						missed += 1
			for i: int in n:
				for j: int in n:
					var h: float = grid[i * n + j]
					if i + 1 < n and absf(grid[(i + 1) * n + j] - h) > worst:
						worst = absf(grid[(i + 1) * n + j] - h)
						worst_at = corner + Vector2((i - 8) * STEP, (j - 8) * STEP)
					if j + 1 < n and absf(grid[i * n + j + 1] - h) > worst:
						worst = absf(grid[i * n + j + 1] - h)
						worst_at = corner + Vector2((i - 8) * STEP, (j - 8) * STEP)
	_check(raised_ok, "sidewalk tops are raised %.2f m" % spec.curb_height)
	_check(missed == 0, "every ray hits ground (%d missed of %d)" % [missed, rays])
	_check(worst <= max_dh, "no 0.1 m ray step steeper than %.0f deg over %d rays (worst %.1f deg at %s)" % [MAX_DEG, rays, rad_to_deg(atan(worst / STEP)), worst_at])


## A real player strafing at walk speed (5 m/s) straight over a sidewalk keeps > 80% of its
## horizontal speed: road -> sidewalk -> lot, back again, diagonally over a corner, and off a
## road's end cap onto the rim. Paths are picked clear of lamp poles.
func _check_walks(spec: CityStreetSpec) -> void:
	_p = PLAYER_SCENE.instantiate() as Player
	add_child(_p)
	await get_tree().physics_frame
	var hw: float = spec.road_width * 0.5
	var outer: float = hw + spec.sidewalk_width
	# Center north-south road (x = 0), between the z = 0 and z = 22 crossings.
	var z: float = 8.0
	for cand: float in [8.0, 7.0, 9.0, 13.0, 14.0]:
		var clear: bool = true
		for l: Node3D in _streets.lamps():
			if absf(l.position.x) < 10.0 and absf(l.position.z - cand) < 1.5:
				clear = false
		if clear:
			z = cand
			break
	await _walk(Vector3(-1.0, 0.05, z), 0.0, 1.0, outer + 2.5, "road -> lot across a sidewalk")
	await _walk(Vector3(outer + 3.0, 0.05, z), 0.0, -1.0, outer + 2.5, "lot -> road across a sidewalk")
	# Diagonally over the (0, 0) crossing's +x+z corner square, 1 m clear of its signal pole.
	await _walk(Vector3(1.0, 0.05, -0.5), -PI * 0.25, 1.0, 8.0, "road -> lot diagonally over a corner")
	var end_z: float = 0.0
	for r: Rect2 in _streets.road_rects():
		if r.has_point(Vector2(0.0, z)):
			end_z = r.end.y
	await _walk(Vector3(0.0, 0.05, end_z - 2.0), -PI * 0.5, 1.0, spec.sidewalk_width + 3.5, "road end -> rim across the cap")
	remove_child(_p)
	_p.free()


func _walk(from: Vector3, yaw: float, dir: float, dist: float, what: String) -> void:
	await _place(from, Vector3.ZERO, yaw)
	var walk: float = _p.motor.tuning.walk
	var start: Vector3 = _p.global_position
	var min_speed: float = INF
	var ticks: int = 0
	while Vector2(_p.global_position.x - start.x, _p.global_position.z - start.z).length() < dist and ticks < 240:
		_set_input(Vector2(dir, 0.0), yaw)  # strafe (a sprint, like forward): at least walk pace
		await _step()
		ticks += 1
		if ticks > 30:  # up to speed after half a second
			min_speed = minf(min_speed, _hspeed())
	var moved: float = Vector2(_p.global_position.x - start.x, _p.global_position.z - start.z).length()
	_check(moved >= dist and min_speed > 0.8 * walk, "%s keeps speed (min %.2f of %.1f m/s, moved %.1f m)" % [what, min_speed, walk, moved])


func _check_saved_scene() -> void:
	var packed: PackedScene = PackedScene.new()
	var err: Error = packed.pack(self)
	_check(err == OK, "scene packs after a build")
	if err != OK:
		return
	err = ResourceSaver.save(packed, SAVE_PATH)
	_check(err == OK, "scene saves after a build")
	var text: String = FileAccess.get_file_as_string(SAVE_PATH)
	var clean: bool = text.contains("Streets") and not text.contains("StaticBody3D") and not text.contains("MeshInstance3D") and not text.contains("traffic_signal") and not text.contains("street_lamp") and not text.contains("ConcavePolygonShape3D")
	_check(clean, "saved scene holds the Streets node but no generated nodes")


func _corners(r: Rect2) -> Array[Vector2]:
	return [r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]
