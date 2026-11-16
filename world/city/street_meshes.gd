class_name StreetMeshes
extends RefCounted
## Mesh and collision-face builders for a StreetLayout: the road surface, the raised sidewalk
## height field (beveled on every edge, mitred at corners) and the painted markings.
## Triangles wind clockwise seen from above (Godot's front face), so they face up.

const ROAD_TOP: float = 0.01  ## just above the Floor top (y = 0), so the two never z-fight
const PAINT_Y: float = 0.02
const STRIPE_W: float = 0.5  ## crosswalk stripe width; gaps are the same
const CROSSWALK_MARGIN: float = 0.3
const DASH_LEN: float = 2.0
const DASH_GAP: float = 2.0
const DASH_W: float = 0.15


## Road surface from the road cells (no overlaps at intersections).
static func road_mesh(l: StreetLayout, mat: Material) -> ArrayMesh:
	var st: SurfaceTool = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i: int in l.xs.size() - 1:
		for j: int in l.zs.size() - 1:
			if l.cell(i, j) == StreetLayout.Cell.ROAD:
				_flat_quad(st, l.xs[i], l.zs[j], l.xs[i + 1], l.zs[j + 1], ROAD_TOP)
	return _commit(st, mat)


## Sidewalk triangles as a flat PackedVector3Array (three points per triangle). Each sidewalk
## cell is cut on every grid line and every line one bevel_run either side of one, so each
## piece of the L-infinity height field is a plane (or a mitred pair split on the diagonal).
static func sidewalk_faces(l: StreetLayout) -> PackedVector3Array:
	var lines_x: Array[float] = []
	var lines_z: Array[float] = []
	for v: float in l.xs:
		lines_x.append_array([v - l.bevel_run, v, v + l.bevel_run])
	for v: float in l.zs:
		lines_z.append_array([v - l.bevel_run, v, v + l.bevel_run])
	var gx: Array[float] = StreetLayout.unique_sorted(lines_x)
	var gz: Array[float] = StreetLayout.unique_sorted(lines_z)
	var heights: Dictionary = {}  ## Vector2i(gx index, gz index) -> float
	var out: PackedVector3Array = PackedVector3Array()
	for i: int in l.xs.size() - 1:
		var a0: int = gx.bsearch(l.xs[i])
		var a1: int = gx.bsearch(l.xs[i + 1])
		for j: int in l.zs.size() - 1:
			if l.cell(i, j) != StreetLayout.Cell.SIDEWALK:
				continue
			var b0: int = gz.bsearch(l.zs[j])
			var b1: int = gz.bsearch(l.zs[j + 1])
			for u: int in range(a0, a1):
				for v: int in range(b0, b1):
					var p00: Vector3 = _vert(l, gx, gz, heights, u, v)
					var p10: Vector3 = _vert(l, gx, gz, heights, u + 1, v)
					var p11: Vector3 = _vert(l, gx, gz, heights, u + 1, v + 1)
					var p01: Vector3 = _vert(l, gx, gz, heights, u, v + 1)
					_quad_faces(out, p00, p10, p11, p01)
	return out


static func _vert(l: StreetLayout, gx: Array[float], gz: Array[float], heights: Dictionary, u: int, v: int) -> Vector3:
	var key: Vector2i = Vector2i(u, v)
	if not heights.has(key):
		heights[key] = l.sidewalk_height(Vector2(gx[u], gz[v]))
	return Vector3(gx[u], heights[key] as float, gz[v])


## Two triangles for quad p00 p10 p11 p01 (x then z increasing). When one corner differs from
## the other three it is a mitred corner: split on the diagonal through that corner.
static func _quad_faces(out: PackedVector3Array, p00: Vector3, p10: Vector3, p11: Vector3, p01: Vector3) -> void:
	var odd_on_10_01: bool = false
	if is_equal_approx(p00.y, p11.y) and is_equal_approx(p00.y, p01.y) and not is_equal_approx(p00.y, p10.y):
		odd_on_10_01 = true
	elif is_equal_approx(p00.y, p10.y) and is_equal_approx(p00.y, p11.y) and not is_equal_approx(p00.y, p01.y):
		odd_on_10_01 = true
	if odd_on_10_01:
		out.append_array([p00, p10, p01, p10, p11, p01])
	else:
		out.append_array([p00, p10, p11, p00, p11, p01])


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


## Crosswalk stripes on every leg of every intersection, and dashed centre lines along each
## sidewalk segment. Paint only: no collision.
static func markings_mesh(l: StreetLayout, white: Material, yellow: Material) -> ArrayMesh:
	var hw: float = l.road_width * 0.5
	var s: float = l.sidewalk_width
	var st: SurfaceTool = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var count: int = maxi(int(l.road_width / (STRIPE_W * 2.0)), 1)
	var pitch: float = l.road_width / count
	var len_half: float = maxf(s * 0.5 - CROSSWALK_MARGIN, 0.1)
	for p: Vector2 in l.intersections:
		for side: float in [-1.0, 1.0]:
			var mid: float = side * (hw + s * 0.5)
			for k: int in count:
				var off: float = -hw + pitch * (k + 0.5)
				# North-south road (at p.x), legs north and south of the crossing.
				_flat_quad(st, p.x + off - STRIPE_W * 0.5, p.y + mid - len_half, p.x + off + STRIPE_W * 0.5, p.y + mid + len_half, PAINT_Y)
				# East-west road (at p.y), legs east and west.
				_flat_quad(st, p.x + mid - len_half, p.y + off - STRIPE_W * 0.5, p.x + mid + len_half, p.y + off + STRIPE_W * 0.5, PAINT_Y)
	var paint: ArrayMesh = _commit(st, white) if not l.intersections.is_empty() else ArrayMesh.new()
	var dash: SurfaceTool = SurfaceTool.new()
	dash.begin(Mesh.PRIMITIVE_TRIANGLES)
	var dashes: int = 0
	for seg: PackedFloat32Array in l.segments:
		var r: StreetLayout.Road = l.roads[int(seg[0])]
		var t: float = seg[1] + DASH_GAP * 0.5
		while t + DASH_LEN <= seg[2] - DASH_GAP * 0.5 + StreetLayout.EPS:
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


static func _flat_quad(st: SurfaceTool, x0: float, z0: float, x1: float, z1: float, y: float) -> void:
	for p: Vector3 in [Vector3(x0, y, z0), Vector3(x1, y, z0), Vector3(x1, y, z1), Vector3(x0, y, z0), Vector3(x1, y, z1), Vector3(x0, y, z1)]:
		st.set_normal(Vector3.UP)
		st.set_uv(Vector2(p.x, p.z))
		st.add_vertex(p)


static func _commit(st: SurfaceTool, mat: Material) -> ArrayMesh:
	st.set_material(mat)
	return st.commit()
