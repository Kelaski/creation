class_name BuildingOccluders
extends RefCounted
## What hides things behind a building from the renderer (occlusion culling,
## docs/decisions/2026-12-18-occlusion-culling.md). The generators already split every solid wall,
## floor and flat roof into boxes round its doors, windows and breaches (lib.py wall_x / wall_z /
## slab). Those boxes are the blockers, thinned so they stay inside what you see and cut down to where
## the visible walls really close them: a boarded window is solid to walk into but not to look through.
## Render-only.

const PREFIXES: PackedStringArray = ["Wall", "Floor", "Roof", "Tower"]
## Pieces you can see past, or whose shape is not the shape you see.
const SKIP: PackedStringArray = ["Clutter", "Rail", "Stair", "Ramp", "Rubble", "Awning", "Canopy", "Column", "Post", "Stud", "Cap", "Balcony", "Marquee"]
const MIN_SIDE: float = 0.8  ## smaller than this in its second longest side hides nothing worth the cost
const THIN: float = 0.35  ## how much of its thickness a blocker keeps
const EDGE: float = 0.01  ## m off each other side: neighbors must not open a gap
const CELL: float = 0.1  ## m between the lines that test whether the visible wall is closed
const REACH: float = 0.15  ## m those lines go past the box on both sides
const SLANT: float = 0.35  ## how far the slanted ones lean to each side, per m of their length
const MIN_PART: float = 0.5  ## m, the smallest side of a part left round a see-through spot
const FACES: PackedInt32Array = [0, 1, 3, 0, 3, 2, 4, 6, 7, 4, 7, 5, 0, 4, 5, 0, 5, 1, 2, 3, 7, 2, 7, 6, 0, 2, 6, 0, 6, 4, 1, 5, 7, 1, 7, 3]


## One occluder for the whole building, in its root's space; null when it has no usable piece.
static func build(root: Node3D) -> OccluderInstance3D:
	var verts: PackedVector3Array = PackedVector3Array()
	var idx: PackedInt32Array = PackedInt32Array()
	var seen: TriangleMesh = _visible(root)
	if seen == null:
		return null
	for b: Node in root.find_children("*", "StaticBody3D", true, false):
		if not _usable(String(b.name)):
			continue
		for c: Node in b.get_children():
			var cs: CollisionShape3D = c as CollisionShape3D
			if cs == null or not cs.shape is ConvexPolygonShape3D:
				continue
			var box: AABB = _box(_to_root(cs, root), (cs.shape as ConvexPolygonShape3D).points)
			if box.size == Vector3.ZERO:
				continue
			for part: AABB in _closed_parts(box, seen):
				var at: int = verts.size()
				for i: int in 8:
					verts.append(part.position + part.size * Vector3(i & 1, (i >> 1) & 1, (i >> 2) & 1))
				for f: int in FACES:
					idx.append(at + f)
	if verts.is_empty():
		return null
	var occ: ArrayOccluder3D = ArrayOccluder3D.new()
	occ.set_arrays(verts, idx)
	var o: OccluderInstance3D = OccluderInstance3D.new()
	o.name = &"Occluder"
	o.occluder = occ
	return o


static func _usable(body: String) -> bool:
	for s: String in SKIP:
		if body.contains(s):
			return false
	for p: String in PREFIXES:
		if body.begins_with(p):
			return true
	return false


static func _to_root(n: Node3D, root: Node3D) -> Transform3D:
	var xf: Transform3D = Transform3D.IDENTITY
	var at: Node = n
	while at != root and at is Node3D:
		xf = (at as Node3D).transform * xf
		at = at.get_parent()
	return xf


## The thinned box of a hull that is an upright box and big enough; an empty one otherwise.
static func _box(xf: Transform3D, pts: PackedVector3Array) -> AABB:
	if pts.is_empty():
		return AABB()
	var box: AABB = AABB(xf * pts[0], Vector3.ZERO)
	for p: Vector3 in pts:
		box = box.expand(xf * p)
	for p: Vector3 in pts:  # a slope or a dome has points off the box's corners
		var q: Vector3 = ((xf * p) - box.get_center()).abs() - box.size * 0.5
		if q.abs()[q.abs().max_axis_index()] > 0.02:
			return AABB()
	var sides: Array[float] = [box.size.x, box.size.y, box.size.z]
	sides.sort()
	if sides[1] < MIN_SIDE:
		return AABB()
	var thin: int = box.size.min_axis_index()
	for k: int in 3:
		if k != thin:
			box.position[k] += EDGE
			box.size[k] -= EDGE * 2.0
	return box


## The building's own opaque faces (glass and loose bodies' collision left out), in root's space.
static func _visible(root: Node3D) -> TriangleMesh:
	var faces: PackedVector3Array = PackedVector3Array()
	for n: Node in root.find_children("SM_*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = n as MeshInstance3D
		var xf: Transform3D = _to_root(mi, root)
		for s: int in mi.mesh.get_surface_count():
			var mat: BaseMaterial3D = mi.mesh.surface_get_material(s) as BaseMaterial3D
			if mat != null and mat.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
				continue
			var arr: Array = mi.mesh.surface_get_arrays(s)
			var v: PackedVector3Array = xf * (arr[Mesh.ARRAY_VERTEX] as PackedVector3Array)
			for i: int in arr[Mesh.ARRAY_INDEX] as PackedInt32Array:
				faces.append(v[i])
	if faces.is_empty():
		return null
	var tm: TriangleMesh = TriangleMesh.new()
	return tm if tm.create_from_faces(faces) else null


## The parts of box where every line through its thickness meets the visible building, one cell away
## from anything open, as thin boxes.
static func _closed_parts(box: AABB, seen: TriangleMesh) -> Array[AABB]:
	var t: int = box.size.min_axis_index()
	var u: int = (t + 1) % 3
	var v: int = (t + 2) % 3
	var nu: int = maxi(1, ceili(box.size[u] / CELL))
	var nv: int = maxi(1, ceili(box.size[v] / CELL))
	var open: PackedByteArray = PackedByteArray()
	open.resize(nu * nv)
	for j: int in nv:
		for i: int in nu:
			var a: Vector3 = box.position
			a[u] += box.size[u] * (i + 0.5) / nu
			a[v] += box.size[v] * (j + 0.5) / nv
			a[t] -= REACH
			var b: Vector3 = a
			b[t] += box.size[t] + REACH * 2.0
			if _see_through(seen, a, b, u, v):
				for y: int in range(maxi(j - 1, 0), mini(j + 2, nv)):
					for x: int in range(maxi(i - 1, 0), mini(i + 2, nu)):
						open[y * nu + x] = 1
	var out: Array[AABB] = []
	for j: int in nv:
		for i: int in nu:
			if open[j * nu + i] != 0:
				continue
			var w: int = 1
			while i + w < nu and open[j * nu + i + w] == 0:
				w += 1
			var h: int = 1
			while j + h < nv and _row_closed(open, (j + h) * nu + i, w):
				h += 1
			for y: int in h:
				for x: int in w:
					open[(j + y) * nu + i + x] = 2
			var part: AABB = box
			part.position[u] += box.size[u] * i / nu
			part.position[v] += box.size[v] * j / nv
			part.position[t] += box.size[t] * (1.0 - THIN) * 0.5
			part.size[u] = box.size[u] * w / nu
			part.size[v] = box.size[v] * h / nv
			part.size[t] = box.size[t] * THIN
			if minf(part.size[u], part.size[v]) >= minf(MIN_PART, minf(box.size[u], box.size[v])):
				out.append(part)
	return out


## Whether you can look past the building along a -> b, straight or at a slant (between two boards).
static func _see_through(seen: TriangleMesh, a: Vector3, b: Vector3, u: int, v: int) -> bool:
	if seen.intersect_segment(a, b).is_empty():
		return true
	var lean: float = a.distance_to(b) * SLANT
	for k: int in [u, v]:
		for way: float in [-lean, lean]:
			var off: Vector3 = Vector3.ZERO
			off[k] = way
			if seen.intersect_segment(a - off, b + off).is_empty():
				return true
	return false


static func _row_closed(open: PackedByteArray, from: int, w: int) -> bool:
	for x: int in w:
		if open[from + x] != 0:
			return false
	return true
