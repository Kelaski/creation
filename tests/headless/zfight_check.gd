extends Node
## Z-fighting check (ruling R17). For each arena, every visible MeshInstance3D and root CSG shape
## (building .glbs, street props, Streets-built geometry, rim pieces, sign carriers, the Floor) is
## walked in world space; two triangles from different meshes or different surfaces fight when
## they are coplanar (normals within ANGLE_DEG, facing the same way, each one's centroid within
## PLANE_EPS of the other's plane) and overlap by more than AREA_MIN. A visible Label3D fights when
## a same-facing mesh face lies within LABEL_EPS of its plane under it (overlap > AREA_MIN).
## Triangles are bucketed by a coarse normal and a PLANE_EPS plane offset, then by a CELL m grid
## in their plane, so only near neighbours are compared.
## Small is gated (no hit allowed). Medium and large are listed as INFO only: their CSG greybox
## buildings are pre-existing and out of scope (the known-issues allowance there is "any", see the
## Task 3Q report).
##   tests/tools/run_headless.sh zfight_check

const ARENAS: Array[Array] = [
	["small", "res://maps/arena_small_01.tscn", true],
	["medium", "res://maps/arena_medium_01.tscn", false],
	["large", "res://maps/arena_large_01.tscn", false],
	# The interior furniture kit and the shared city materials, laid out side by side (gated).
	["interior_kit", "res://props/interior/kit_lineup.tscn", true],
]
const ANGLE_DEG: float = 2.0
const PLANE_EPS: float = 0.005
const AREA_MIN: float = 0.0001  ## 1 cm^2
const LABEL_EPS: float = 0.005
const CELL: float = 2.0
const NORMAL_QUANT: float = 4.0
## Groups printed per arena (by hit count); the rest are summarised in one line (ZFIGHT_ALL=1 in the
## environment prints every group).
const MAX_GROUPS: int = 40

var _failed: int = 0
# Per arena: the triangle soup in world space.
var _a: PackedVector3Array
var _b: PackedVector3Array
var _c: PackedVector3Array
var _n: PackedVector3Array
var _d: PackedFloat32Array
var _owner: PackedInt32Array
var _owners: Array[String] = []
var _buckets: Dictionary = {}


func _check(ok: bool, what: String) -> void:
	print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _ready() -> void:
	get_tree().create_timer(900.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	for e: Array in ARENAS:
		await _check_arena(String(e[0]), String(e[1]), bool(e[2]))
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func _check_arena(size_name: String, path: String, gated: bool) -> void:
	var arena: Node3D = (load(path) as PackedScene).instantiate() as Node3D
	add_child(arena)
	for i: int in 4:
		await get_tree().process_frame
		await get_tree().physics_frame
	_reset()
	for n: Node in arena.find_children("*", "", true, false):
		if n is MeshInstance3D:
			var mi: MeshInstance3D = n as MeshInstance3D
			if mi.mesh != null and mi.is_visible_in_tree():
				_add_mesh(mi.mesh, mi.global_transform, String(arena.get_path_to(mi)))
		elif n is CSGShape3D:
			var csg: CSGShape3D = n as CSGShape3D
			if csg.is_root_shape() and csg.is_visible_in_tree():
				var parts: Array = csg.get_meshes()
				if parts.size() >= 2 and parts[1] is Mesh:
					_add_mesh(parts[1] as Mesh, csg.global_transform * (parts[0] as Transform3D), String(arena.get_path_to(csg)))
	print("INFO %s: %d triangles from %d mesh surfaces" % [size_name, _a.size(), _owners.size()])
	var groups: Dictionary = {}
	_coplanar(groups)
	_labels(arena, groups)
	var total: int = 0
	for k: String in groups:
		total += int((groups[k] as Dictionary)["count"])
	var keys: Array = groups.keys()
	keys.sort_custom(func(x: String, y: String) -> bool: return int(groups[x]["count"]) > int(groups[y]["count"]))
	var cap: int = keys.size() if OS.get_environment("ZFIGHT_ALL") == "1" else MAX_GROUPS
	for i: int in mini(keys.size(), cap):
		var g: Dictionary = groups[keys[i]]
		print("%s %s: z-fight %s (%d triangle pairs, %.0f cm^2, near %s)" % ["HIT" if gated else "INFO", size_name, keys[i], int(g["count"]), float(g["area"]) * 10000.0, g["pos"]])
	if keys.size() > cap:
		print("%s %s: ... and %d more groups (ZFIGHT_ALL=1 lists them all)" % ["HIT" if gated else "INFO", size_name, keys.size() - cap])
	if gated:
		_check(groups.is_empty(), "%s: no z-fighting (%d groups, %d triangle pairs)" % [size_name, groups.size(), total])
	else:
		print("INFO %s: %d z-fight groups, %d triangle pairs (listed, not gated)" % [size_name, groups.size(), total])
	arena.queue_free()
	await get_tree().process_frame


func _reset() -> void:
	_a = PackedVector3Array()
	_b = PackedVector3Array()
	_c = PackedVector3Array()
	_n = PackedVector3Array()
	_d = PackedFloat32Array()
	_owner = PackedInt32Array()
	_owners = []
	_buckets = {}


func _add_mesh(mesh: Mesh, xf: Transform3D, label: String) -> void:
	for s: int in mesh.get_surface_count():
		var arrays: Array = mesh.surface_get_arrays(s)
		if arrays.is_empty():
			continue
		var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array
		var idx: PackedInt32Array = PackedInt32Array()
		if arrays[Mesh.ARRAY_INDEX] != null:
			idx = arrays[Mesh.ARRAY_INDEX] as PackedInt32Array
		var oid: int = _owners.size()
		_owners.append("%s#%d" % [label, s] if mesh.get_surface_count() > 1 else label)
		var count: int = idx.size() if not idx.is_empty() else verts.size()
		for t: int in range(0, count - 2, 3):
			var p0: Vector3 = xf * verts[idx[t] if not idx.is_empty() else t]
			var p1: Vector3 = xf * verts[idx[t + 1] if not idx.is_empty() else t + 1]
			var p2: Vector3 = xf * verts[idx[t + 2] if not idx.is_empty() else t + 2]
			var cr: Vector3 = (p1 - p0).cross(p2 - p0)
			if cr.length_squared() < 1e-12:
				continue
			var nrm: Vector3 = cr.normalized()
			var i: int = _a.size()
			_a.append(p0)
			_b.append(p1)
			_c.append(p2)
			_n.append(nrm)
			_d.append(nrm.dot(p0))
			_owner.append(oid)
			var key: Vector4i = _key(nrm, nrm.dot(p0))
			if not _buckets.has(key):
				_buckets[key] = PackedInt32Array()
			var arr: PackedInt32Array = _buckets[key]
			arr.append(i)
			_buckets[key] = arr


func _key(nrm: Vector3, d: float) -> Vector4i:
	return Vector4i(roundi(nrm.x * NORMAL_QUANT), roundi(nrm.y * NORMAL_QUANT), roundi(nrm.z * NORMAL_QUANT), floori(d / PLANE_EPS))


## Coplanar same-facing overlapping pairs: each bucket against itself and its next plane offset.
func _coplanar(groups: Dictionary) -> void:
	var cos_max: float = cos(deg_to_rad(ANGLE_DEG))
	for key: Vector4i in _buckets:
		var own: PackedInt32Array = _buckets[key]
		var nxt: PackedInt32Array = _buckets.get(Vector4i(key.x, key.y, key.z, key.w + 1), PackedInt32Array()) as PackedInt32Array
		if own.size() + nxt.size() < 2:
			continue
		var all: PackedInt32Array = own.duplicate()
		all.append_array(nxt)
		var first_next: int = own.size()
		var axis: int = _dominant(_n[own[0]])
		var cells: Dictionary = {}
		for li: int in all.size():
			var t: int = all[li]
			var lo: Vector2 = _proj(_a[t], axis).min(_proj(_b[t], axis)).min(_proj(_c[t], axis))
			var hi: Vector2 = _proj(_a[t], axis).max(_proj(_b[t], axis)).max(_proj(_c[t], axis))
			for cx: int in range(floori(lo.x / CELL), floori(hi.x / CELL) + 1):
				for cy: int in range(floori(lo.y / CELL), floori(hi.y / CELL) + 1):
					var ck: Vector2i = Vector2i(cx, cy)
					if not cells.has(ck):
						cells[ck] = PackedInt32Array()
					var arr: PackedInt32Array = cells[ck]
					arr.append(li)
					cells[ck] = arr
		var seen: Dictionary = {}
		for ck: Vector2i in cells:
			var list: PackedInt32Array = cells[ck]
			for x: int in list.size():
				for y: int in range(x + 1, list.size()):
					var li: int = list[x]
					var lj: int = list[y]
					if li >= first_next and lj >= first_next:
						continue
					var i: int = all[li]
					var j: int = all[lj]
					if _owner[i] == _owner[j]:
						continue
					var pk: int = mini(i, j) * 4194304 + maxi(i, j)
					if seen.has(pk):
						continue
					seen[pk] = true
					if _n[i].dot(_n[j]) < cos_max:
						continue
					var ci: Vector3 = (_a[i] + _b[i] + _c[i]) / 3.0
					var cj: Vector3 = (_a[j] + _b[j] + _c[j]) / 3.0
					if absf(_n[i].dot(cj) - _d[i]) >= PLANE_EPS or absf(_n[j].dot(ci) - _d[j]) >= PLANE_EPS:
						continue
					var area: float = _overlap(i, _tri2(j, _dominant(_n[i])))
					if area > AREA_MIN:
						_group(groups, _owners[_owner[i]], _owners[_owner[j]], (ci + cj) * 0.5, area)


## Labels sitting on (within LABEL_EPS of) a same-facing face they lie over.
func _labels(arena: Node, groups: Dictionary) -> void:
	var cos_max: float = cos(deg_to_rad(ANGLE_DEG))
	for n: Node in arena.find_children("*", "Label3D", true, false):
		var l: Label3D = n as Label3D
		if not l.is_visible_in_tree() or l.text.is_empty():
			continue
		var box: AABB = l.get_aabb()
		var nrm: Vector3 = l.global_basis.z.normalized()
		var d: float = nrm.dot(l.global_position)
		var axis: int = _dominant(nrm)
		var rect: PackedVector2Array = PackedVector2Array()
		for corner: Vector2 in [Vector2(box.position.x, box.position.y), Vector2(box.end.x, box.position.y), Vector2(box.end.x, box.end.y), Vector2(box.position.x, box.end.y)]:
			rect.append(_proj(l.global_transform * Vector3(corner.x, corner.y, 0.0), axis))
		var base: Vector4i = _key(nrm, d)
		for dw: int in [-1, 0, 1]:
			for t: int in _buckets.get(Vector4i(base.x, base.y, base.z, base.w + dw), PackedInt32Array()) as PackedInt32Array:
				if _n[t].dot(nrm) < cos_max:
					continue
				var ct: Vector3 = (_a[t] + _b[t] + _c[t]) / 3.0
				if absf(nrm.dot(ct) - d) >= LABEL_EPS:
					continue
				var area: float = _poly_area(Geometry2D.intersect_polygons(rect, _tri2(t, axis))) / maxf(absf(nrm[axis]), 1e-6)
				if area > AREA_MIN:
					_group(groups, String(arena.get_path_to(l)) + " (Label3D)", _owners[_owner[t]], ct, area)


func _group(groups: Dictionary, a: String, b: String, pos: Vector3, area: float) -> void:
	var k: String = "%s / %s" % [a, b] if a < b else "%s / %s" % [b, a]
	if not groups.has(k):
		groups[k] = {"count": 0, "area": 0.0, "pos": pos.snapped(Vector3(0.01, 0.01, 0.01))}
	var g: Dictionary = groups[k]
	g["count"] = int(g["count"]) + 1
	g["area"] = float(g["area"]) + area


func _dominant(v: Vector3) -> int:
	var a: Vector3 = v.abs()
	return 0 if a.x >= a.y and a.x >= a.z else (1 if a.y >= a.z else 2)


func _proj(p: Vector3, axis: int) -> Vector2:
	return Vector2(p.y, p.z) if axis == 0 else (Vector2(p.x, p.z) if axis == 1 else Vector2(p.x, p.y))


func _tri2(t: int, axis: int) -> PackedVector2Array:
	return PackedVector2Array([_proj(_a[t], axis), _proj(_b[t], axis), _proj(_c[t], axis)])


## True overlap area (m^2) of triangle i with q (another triangle projected on i's dominant axis).
func _overlap(i: int, q: PackedVector2Array) -> float:
	var axis: int = _dominant(_n[i])
	return _poly_area(Geometry2D.intersect_polygons(_tri2(i, axis), q)) / maxf(absf(_n[i][axis]), 1e-6)


func _poly_area(polys: Array[PackedVector2Array]) -> float:
	var total: float = 0.0
	for poly: PackedVector2Array in polys:
		var s: float = 0.0
		for k: int in poly.size():
			s += poly[k].cross(poly[(k + 1) % poly.size()])
		total += absf(s) * 0.5
	return total
