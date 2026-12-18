class_name StreetMeshes
extends RefCounted
## Mesh and collision-face builders for a StreetLayout: the road surface, the raised sidewalk
## height field (beveled on every edge, mitred at corners) and the painted markings.
## Triangles wind clockwise seen from above (Godot's front face), so they face up.

const ROAD_TOP: float = 0.01  ## just above the Floor top (y = 0), so the two never z-fight
const PAINT_Y: float = 0.02
const STRIPE_W: float = 0.5  ## crosswalk stripe width; gaps are the same
const CROSSWALK_MARGIN: float = 0.3
const RING_CLEAR: float = 0.5  ## a roundabout's crosswalks stand this far back from its ring
const RING_LINE_GAP: float = 0.25  ## the island's edge line runs this far outside the island
const RING_LINE_W: float = 0.12
const YIELD_W: float = 0.4  ## a yield line's blocks: this wide across the lane, YIELD_LEN along it
const YIELD_LEN: float = 0.25
const YIELD_PITCH: float = 0.7
const DASH_LEN: float = 2.0
const DASH_GAP: float = 2.0
const DASH_W: float = 0.15
const CLIP_TOL: float = 0.00001
const MIN_AREA: float = 0.000001


## Road surface from the road cells (no overlaps at junctions).
static func road_mesh(l: StreetLayout, mat: Material) -> ArrayMesh:
	var st: SurfaceTool = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var quads: int = 0
	for i: int in l.xs.size() - 1:
		for j: int in l.zs.size() - 1:
			if l.cell(i, j) == StreetLayout.Cell.ROAD:
				_flat_quad(st, l.xs[i], l.zs[j], l.xs[i + 1], l.zs[j + 1], ROAD_TOP)
				quads += 1
	# A roundabout's ring road where it runs over the sidewalk cells (the old corners).
	for part: PackedVector2Array in ring_parts(l):
		for t: int in range(1, part.size() - 1):
			for p: Vector2 in [part[0], part[t], part[t + 1]]:
				st.set_normal(Vector3.UP)
				st.set_uv(p)
				st.add_vertex(Vector3(p.x, ROAD_TOP, p.y))
		quads += 1
	return _commit(st, mat) if quads > 0 else ArrayMesh.new()


## The convex pieces of every roundabout's ring road that lie over sidewalk cells (each the cell
## cut by StreetLayout.ring_poly, wound like _flat_quad's corners): the road mesh fills them and
## CityStreets gives each a collision prism.
static func ring_parts(l: StreetLayout) -> Array[PackedVector2Array]:
	var out: Array[PackedVector2Array] = []
	for k: int in l.roundabouts.size():
		var ring: PackedVector2Array = l.ring_poly(k)
		var c: Vector2 = l.roundabouts[k]
		var reach: float = l.roundabout_radius
		for i: int in l.xs.size() - 1:
			for j: int in l.zs.size() - 1:
				if l.cell(i, j) != StreetLayout.Cell.SIDEWALK:
					continue
				var x0: float = l.xs[i]
				var x1: float = l.xs[i + 1]
				var z0: float = l.zs[j]
				var z1: float = l.zs[j + 1]
				if clampf(c.x, x0, x1) - c.x > reach or c.x - clampf(c.x, x0, x1) > reach or absf(clampf(c.y, z0, z1) - c.y) > reach:
					continue
				var rect: PackedVector2Array = PackedVector2Array([Vector2(x0, z0), Vector2(x1, z0), Vector2(x1, z1), Vector2(x0, z1)])
				for part: PackedVector2Array in Geometry2D.intersect_polygons(rect, ring):
					if part.size() >= 3 and absf(_area(part)) > MIN_AREA:
						if _area(part) < 0.0:
							part.reverse()
						out.append(part)
	return out


## One flat quad per rect at road height (CityStreetSpec's paved lots), in world XZ like the road
## mesh, so the textures run on from the street's.
static func pads_mesh(rects: Array[Rect2], mat: Material) -> ArrayMesh:
	var st: SurfaceTool = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for r: Rect2 in rects:
		_flat_quad(st, r.position.x, r.position.y, r.end.x, r.end.y, ROAD_TOP)
	return _commit(st, mat) if not rects.is_empty() else ArrayMesh.new()


## Sidewalk triangles as a flat PackedVector3Array (three points per triangle), exact to the
## height field: in each sidewalk cell the clearance d(p) is the lower envelope of b (flat top)
## and, for every non-sidewalk cell within reach, max(dx, dz) with dx / dz linear. Clipping the
## cell along each crease (dx = dz mitres, and d = plane) leaves convex pieces that are each one
## plane: flat, or a single-axis bevel of exactly atan(curb_height / bevel_run).
static func sidewalk_faces(l: StreetLayout) -> PackedVector3Array:
	var out: PackedVector3Array = PackedVector3Array()
	var k: float = l.curb_height / l.bevel_run
	for i: int in l.xs.size() - 1:
		for j: int in l.zs.size() - 1:
			if l.cell(i, j) != StreetLayout.Cell.SIDEWALK:
				continue
			var x0: float = l.xs[i]
			var x1: float = l.xs[i + 1]
			var z0: float = l.zs[j]
			var z1: float = l.zs[j + 1]
			var polys: Array[PackedVector2Array] = [PackedVector2Array([Vector2(x0, z0), Vector2(x1, z0), Vector2(x1, z1), Vector2(x0, z1)])]
			var planes: Array[Vector3] = [Vector3(0.0, 0.0, l.bevel_run)]  # d = a*x + c*z + e
			for g: Vector2i in l.ground_near(Rect2(x0, z0, x1 - x0, z1 - z0)):
				var lx: Vector3 = _axis_dist(x0, x1, l.xs[g.x], l.xs[g.x + 1], true)
				var lz: Vector3 = _axis_dist(z0, z1, l.zs[g.y], l.zs[g.y + 1], false)
				var next_polys: Array[PackedVector2Array] = []
				var next_planes: Array[Vector3] = []
				for m: int in polys.size():
					for pick: int in 2:
						var f: Vector3 = lx if pick == 0 else lz
						var other: Vector3 = lz if pick == 0 else lx
						var region: PackedVector2Array = _clip(polys[m], f - other)
						if region.is_empty():
							continue
						var lower: PackedVector2Array = _clip(region, planes[m] - f)
						if not lower.is_empty():
							next_polys.append(lower)
							next_planes.append(f)
						var keep: PackedVector2Array = _clip(region, f - planes[m])
						if not keep.is_empty():
							next_polys.append(keep)
							next_planes.append(planes[m])
				polys = next_polys
				planes = next_planes
			# A roundabout: nothing of the sidewalk inside the ring road, and the curb follows
			# the ring (one facet of the ring's polygon per wedge, bevelled like any other edge).
			for c: Vector2 in l.roundabouts:
				var near: bool = false
				for corner: Vector2 in polys[0] if polys.size() == 1 else [Vector2(x0, z0), Vector2(x1, z0), Vector2(x1, z1), Vector2(x0, z1)]:
					near = near or corner.distance_to(c) < l.roundabout_radius + l.bevel_run + StreetLayout.EPS
				near = near or Vector2(clampf(c.x, x0, x1), clampf(c.y, z0, z1)).distance_to(c) < l.roundabout_radius + l.bevel_run
				if not near:
					continue
				var step: float = TAU / float(StreetLayout.RING_SIDES)
				var apothem: float = l.roundabout_radius * cos(step * 0.5)
				var cut_polys: Array[PackedVector2Array] = []
				var cut_planes: Array[Vector3] = []
				for m: int in polys.size():
					for sgm: int in StreetLayout.RING_SIDES:
						var d0: Vector2 = Vector2(cos(step * sgm), sin(step * sgm))
						var d1: Vector2 = Vector2(cos(step * (sgm + 1)), sin(step * (sgm + 1)))
						var n: Vector2 = Vector2(cos(step * (sgm + 0.5)), sin(step * (sgm + 0.5)))
						# the wedge between the two spokes, then the part outside this facet
						var region: PackedVector2Array = _clip(polys[m], Vector3(-d0.y, d0.x, d0.y * c.x - d0.x * c.y))
						if region.is_empty():
							continue
						region = _clip(region, Vector3(d1.y, -d1.x, -d1.y * c.x + d1.x * c.y))
						if region.is_empty():
							continue
						var f: Vector3 = Vector3(n.x, n.y, -n.dot(c) - apothem)
						region = _clip(region, f)
						if region.is_empty():
							continue
						var lower: PackedVector2Array = _clip(region, planes[m] - f)
						if not lower.is_empty():
							cut_polys.append(lower)
							cut_planes.append(f)
						var keep: PackedVector2Array = _clip(region, f - planes[m])
						if not keep.is_empty():
							cut_polys.append(keep)
							cut_planes.append(planes[m])
				polys = cut_polys
				planes = cut_planes
			for m: int in polys.size():
				var poly: PackedVector2Array = polys[m]
				var pl: Vector3 = planes[m]
				var v: PackedVector3Array = PackedVector3Array()
				for p: Vector2 in poly:
					v.append(Vector3(p.x, k * clampf(pl.x * p.x + pl.y * p.y + pl.z, 0.0, l.bevel_run), p.y))
				for t: int in range(1, v.size() - 1):
					out.append_array([v[0], v[t], v[t + 1]])
	return out


## The part of `faces` (three points per triangle) on the playable side of l's border (every
## facet half-plane of l.border_poly), each triangle clipped against the facets its corners
## cross (heights follow the triangle's plane). Without a border, the faces unchanged.
static func faces_inside_border(faces: PackedVector3Array, l: StreetLayout) -> PackedVector3Array:
	if l.border_radius <= 0.0:
		return faces
	var out: PackedVector3Array = PackedVector3Array()
	var step: float = TAU / float(StreetLayout.BORDER_SIDES)
	for k: int in range(0, faces.size(), 3):
		var poly: Array[Vector3] = [faces[k], faces[k + 1], faces[k + 2]]
		for i: int in StreetLayout.BORDER_SIDES:
			var n: Vector2 = Vector2(cos(step * i), sin(step * i))
			var crosses: bool = false
			for p: Vector3 in poly:
				if n.x * p.x + n.y * p.z > l.border_radius + CLIP_TOL:
					crosses = true
					break
			if crosses:
				poly = _clip_halfspace(poly, n, l.border_radius)
				if poly.size() < 3:
					break
		for t: int in range(1, poly.size() - 1):
			if (poly[t] - poly[0]).cross(poly[t + 1] - poly[0]).length() * 0.5 > MIN_AREA:
				out.append_array([poly[0], poly[t], poly[t + 1]])
	return out


## Sutherland-Hodgman: the part of the planar polygon `poly` where n . (x, z) <= d, same winding.
static func _clip_halfspace(poly: Array[Vector3], n: Vector2, d: float) -> Array[Vector3]:
	var out: Array[Vector3] = []
	for idx: int in poly.size():
		var a: Vector3 = poly[idx]
		var b: Vector3 = poly[(idx + 1) % poly.size()]
		var ga: float = d - (n.x * a.x + n.y * a.z)
		var gb: float = d - (n.x * b.x + n.y * b.z)
		if ga >= -CLIP_TOL:
			out.append(a)
		if (ga > CLIP_TOL and gb < -CLIP_TOL) or (ga < -CLIP_TOL and gb > CLIP_TOL):
			out.append(a.lerp(b, ga / (ga - gb)))
	return out


## A flat ring (annulus) at height y from r_in to r_out, `sides` quads round, facing up.
static func ring_mesh(r_in: float, r_out: float, y: float, sides: int, mat: Material) -> ArrayMesh:
	var st: SurfaceTool = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var step: float = TAU / float(sides)
	for i: int in sides:
		var d0: Vector3 = Vector3(cos(step * i), 0.0, sin(step * i))
		var d1: Vector3 = Vector3(cos(step * (i + 1)), 0.0, sin(step * (i + 1)))
		var up: Vector3 = Vector3(0.0, y, 0.0)
		var a: Vector3 = d0 * r_in + up
		var b: Vector3 = d0 * r_out + up
		var c: Vector3 = d1 * r_out + up
		var e: Vector3 = d1 * r_in + up
		for tri: Array in [[a, b, c], [a, c, e]]:
			var p0: Vector3 = tri[0] as Vector3
			var p1: Vector3 = tri[1] as Vector3
			var p2: Vector3 = tri[2] as Vector3
			if (p2 - p0).cross(p1 - p0).y < 0.0:  # wind so the face points up (see _flat_quad)
				var swap: Vector3 = p1
				p1 = p2
				p2 = swap
			for p: Vector3 in [p0, p1, p2]:
				st.set_normal(Vector3.UP)
				st.set_uv(Vector2(p.x, p.z))
				st.add_vertex(p)
	return _commit(st, mat)


## Distance along one axis from the cell [c0, c1] to a cell [k0, k1] in the grid, as a linear
## function (a, c, e) of (x, z): 0 when they share the column (row), else the gap.
static func _axis_dist(c0: float, c1: float, k0: float, k1: float, is_x: bool) -> Vector3:
	var a: float = 0.0
	var e: float = 0.0
	if k1 <= c0 + StreetLayout.SNAP:
		a = 1.0
		e = -k1
	elif k0 >= c1 - StreetLayout.SNAP:
		a = -1.0
		e = k0
	return Vector3(a, 0.0, e) if is_x else Vector3(0.0, a, e)


## Part of convex polygon `poly` where the linear g(p) = g.x*x + g.y*z + g.z >= 0. Empty when
## that part has no area. Keeps the winding.
static func _clip(poly: PackedVector2Array, g: Vector3) -> PackedVector2Array:
	var out: PackedVector2Array = PackedVector2Array()
	var n: int = poly.size()
	for idx: int in n:
		var a: Vector2 = poly[idx]
		var b: Vector2 = poly[(idx + 1) % n]
		var ga: float = g.x * a.x + g.y * a.y + g.z
		var gb: float = g.x * b.x + g.y * b.y + g.z
		if ga >= -CLIP_TOL:
			_push(out, a)
		if (ga > CLIP_TOL and gb < -CLIP_TOL) or (ga < -CLIP_TOL and gb > CLIP_TOL):
			_push(out, a.lerp(b, ga / (ga - gb)))
	if out.size() > 1 and out[0].distance_to(out[out.size() - 1]) < CLIP_TOL:
		out.remove_at(out.size() - 1)
	if out.size() < 3 or absf(_area(out)) < MIN_AREA:
		return PackedVector2Array()
	return out


static func _push(out: PackedVector2Array, p: Vector2) -> void:
	if out.is_empty() or out[out.size() - 1].distance_to(p) >= CLIP_TOL:
		out.append(p)


static func _area(poly: PackedVector2Array) -> float:
	var s: float = 0.0
	for idx: int in poly.size():
		var a: Vector2 = poly[idx]
		var b: Vector2 = poly[(idx + 1) % poly.size()]
		s += a.x * b.y - b.x * a.y
	return s * 0.5


static func faces_mesh(faces: PackedVector3Array, mat: Material) -> ArrayMesh:
	var st: SurfaceTool = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k: int in range(0, faces.size(), 3):
		var a: Vector3 = faces[k]
		var b: Vector3 = faces[k + 1]
		var c: Vector3 = faces[k + 2]
		var n: Vector3 = (c - a).cross(b - a).normalized()
		for p: Vector3 in [a, b, c]:
			st.set_normal(n)
			st.set_uv(Vector2(p.x, p.z))
			st.add_vertex(p)
	return _commit(st, mat)


## Crosswalk stripes on every leg of every junction that has pavement (a T has three), and dashed
## center lines along each pavement run. Paint only: no collision.
static func markings_mesh(l: StreetLayout, white: Material, yellow: Material) -> ArrayMesh:
	var hw: float = l.road_width * 0.5
	var s: float = l.sidewalk_width
	var st: SurfaceTool = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var count: int = maxi(int(l.road_width / (STRIPE_W * 2.0)), 1)
	var pitch: float = l.road_width / count
	var len_half: float = maxf(s * 0.5 - CROSSWALK_MARGIN, 0.1)
	var stripes: int = 0
	for p: Vector2 in l.intersections:
		var ring: bool = l.roundabouts.has(p)
		for side: float in [-1.0, 1.0]:
			# at a roundabout the crosswalks stand back from the ring, across each street
			var mid: float = side * ((l.roundabout_radius + RING_CLEAR + len_half) if ring else (hw + s * 0.5))
			var ns_leg: bool = l.is_on_road(Vector2(p.x, p.y + mid))  # north-south road, legs north / south
			var ew_leg: bool = l.is_on_road(Vector2(p.x + mid, p.y))
			for k: int in count:
				var off: float = -hw + pitch * (k + 0.5)
				if ns_leg:
					_flat_quad(st, p.x + off - STRIPE_W * 0.5, p.y + mid - len_half, p.x + off + STRIPE_W * 0.5, p.y + mid + len_half, PAINT_Y)
					stripes += 1
				if ew_leg:
					_flat_quad(st, p.x + mid - len_half, p.y + off - STRIPE_W * 0.5, p.x + mid + len_half, p.y + off + STRIPE_W * 0.5, PAINT_Y)
					stripes += 1
	var paint: ArrayMesh = _commit(st, white) if stripes > 0 else ArrayMesh.new()
	var dash: SurfaceTool = SurfaceTool.new()
	dash.begin(Mesh.PRIMITIVE_TRIANGLES)
	var dashes: int = 0
	for run: PackedFloat32Array in l.center_runs:
		var r: StreetLayout.Road = l.roads[int(run[0])]
		var t: float = run[1] + DASH_GAP * 0.5
		while t + DASH_LEN <= run[2] - DASH_GAP * 0.5 + StreetLayout.EPS:
			var in_ring: bool = false
			for c: Vector2 in l.roundabouts:
				var along: float = c.x if r.along_x else c.y
				var across: float = c.y if r.along_x else c.x
				var clear: float = l.roundabout_radius + RING_CLEAR * 2.0 + len_half * 2.0
				in_ring = in_ring or (absf(across - r.across) < hw and t < along + clear and t + DASH_LEN > along - clear)
			if in_ring:
				t += DASH_LEN + DASH_GAP
				continue
			if r.along_x:
				_flat_quad(dash, t, r.across - DASH_W * 0.5, t + DASH_LEN, r.across + DASH_W * 0.5, PAINT_Y)
			else:
				_flat_quad(dash, r.across - DASH_W * 0.5, t, r.across + DASH_W * 0.5, t + DASH_LEN, PAINT_Y)
			t += DASH_LEN + DASH_GAP
			dashes += 1
	if dashes == 0:
		return paint
	dash.set_material(yellow)
	return dash.commit(paint)


## A roundabout's own paint: the edge line round the center island and a broken yield line across
## each entry lane (the right-hand half of each street as it meets the ring). Empty without one.
static func roundabout_paint(l: StreetLayout, white: Material) -> ArrayMesh:
	var st: SurfaceTool = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n: int = 0
	var hw: float = l.road_width * 0.5
	for c: Vector2 in l.roundabouts:
		if l.roundabout_island_radius > 0.0:
			var r0: float = l.roundabout_island_radius + RING_LINE_GAP
			var sides: int = StreetLayout.RING_SIDES
			for k: int in sides:
				var a0: float = TAU * k / sides
				var a1: float = TAU * (k + 1) / sides
				var p: Array[Vector2] = [Vector2(cos(a0), sin(a0)) * r0, Vector2(cos(a1), sin(a1)) * r0, Vector2(cos(a1), sin(a1)) * (r0 + RING_LINE_W), Vector2(cos(a0), sin(a0)) * (r0 + RING_LINE_W)]
				for idx: int in [0, 1, 2, 0, 2, 3]:
					st.set_normal(Vector3.UP)
					st.set_uv(c + p[idx])
					st.add_vertex(Vector3(c.x + p[idx].x, PAINT_Y, c.y + p[idx].y))
				n += 1
		for d: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
			var right: Vector2 = Vector2(d.y, -d.x)  # of a driver heading in to the ring
			var off: float = YIELD_PITCH * 0.5
			while off + YIELD_W * 0.5 < hw - 0.15:
				var reach: float = sqrt(maxf(l.roundabout_radius * l.roundabout_radius - off * off, 0.0)) + 0.1
				var m: Vector2 = c + d * (reach + YIELD_LEN * 0.5) + right * off
				var e: Vector2 = Vector2(absf(d.x) * YIELD_LEN + absf(right.x) * YIELD_W, absf(d.y) * YIELD_LEN + absf(right.y) * YIELD_W) * 0.5
				_flat_quad(st, m.x - e.x, m.y - e.y, m.x + e.x, m.y + e.y, PAINT_Y)
				n += 1
				off += YIELD_PITCH
	return _commit(st, white) if n > 0 else ArrayMesh.new()


static func _flat_quad(st: SurfaceTool, x0: float, z0: float, x1: float, z1: float, y: float) -> void:
	for p: Vector3 in [Vector3(x0, y, z0), Vector3(x1, y, z0), Vector3(x1, y, z1), Vector3(x0, y, z0), Vector3(x1, y, z1), Vector3(x0, y, z1)]:
		st.set_normal(Vector3.UP)
		st.set_uv(Vector2(p.x, p.z))
		st.add_vertex(p)


static func _commit(st: SurfaceTool, mat: Material) -> ArrayMesh:
	st.set_material(mat)
	return st.commit()
