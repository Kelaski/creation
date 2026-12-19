extends Node
## Z-fighting check (ruling R17). For each arena, every visible MeshInstance3D and root CSG shape
## (building .glbs, street props, Streets-built geometry, rim pieces, sign carriers, the Floor) is
## walked in world space; two triangles from different meshes or different surfaces fight when
## they are coplanar (normals within ANGLE_DEG, facing the same way, each one's centroid within
## PLANE_EPS of the other's plane) and overlap by more than AREA_MIN. A visible Label3D fights when
## a same-facing mesh face lies within LABEL_EPS of its plane under it (overlap > AREA_MIN).
## Triangles are bucketed by a coarse normal and a PLANE_EPS plane offset, then by a CELL m grid
## in their plane, so only near neighbors are compared.
## Spot bands (Q1): the library sign's "z-fighting" was not geometry. Its two sign spots sat 0.6 m
## below the panel and lit it at 64 degrees off its normal: the clustered renderer culls a spot by
## a coarse cone, and a surface grazed near the cone's edge is lit in stepped screen-tile bands
## that crawl as the camera moves. A triangle test cannot see that, so every SpotLight3D's axis is
## cast against the same triangle soup: the surface it lands on must face it within SPOT_GRAZE
## (gated on small and the kit). One surface's own coincident faces in different paint (a joined
## SM_<name>) are compared too.
## Small is gated (no hit allowed). Medium and large are listed as INFO only: their CSG greybox
## buildings are pre-existing and out of scope (the known-issues allowance there is "any", see the
## Task 3Q report). They take most of the run, so they are scanned only with ZFIGHT_INFO=1.
##   tests/tools/run_headless.sh zfight_check
##   ZFIGHT_INFO=1 tests/tools/run_headless.sh zfight_check   # also list medium and large
##   CHECK_VERBOSE=1 ZFIGHT_LIST=1 tests/tools/run_headless.sh zfight_check   # every single pair (a group
##   holds all of a building's spots, its position is only the first one)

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
## An overlap narrower than this (m) is two pieces meeting along a long edge, rounded: a hair nobody sees.
const HAIR: float = 0.0002
const LABEL_EPS: float = 0.005
const CELL: float = 2.0
## A cell with more triangles than CROWDED is split SPLIT x SPLIT, down to about CELL_MIN.
const CROWDED: int = 48
const SPLIT: int = 4
const CELL_MIN: float = 0.05
## Summed RGB difference above which two coincident faces of one surface show as a fight.
const PAINT_EPS: float = 0.03

var _list_pairs: bool = OS.get_environment("ZFIGHT_LIST") == "1"
## A spot's axis must land on a surface at most this far off the surface's normal.
const SPOT_GRAZE: float = 60.0
## The cone's rim may meet a surface more obliquely than its axis, but not nearly edge-on.
const SPOT_EDGE_GRAZE: float = 75.0
const NORMAL_QUANT: float = 4.0
## Groups printed per arena (by hit count); the rest are summarized in one line (ZFIGHT_ALL=1 in the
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
## Per triangle: its mean vertex color (white when its material doesn't draw one). Two triangles of one surface
## share its material, so they only show a fight where their colors differ (vcol_flat paint).
var _col: PackedColorArray
var _owners: Array[String] = []
var _buckets: Dictionary = {}
## Per triangle: its group (surface + exact paint), and surface -> rgba64 -> group id.
var _gid: PackedInt32Array
var _gids: Dictionary = {}
var _gid_count: int = 0
## Pairs of triangles already counted as a hit.
var _seen: Dictionary = {}


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):  # PASS lines only on request: printing is slow
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _ready() -> void:
	get_tree().create_timer(900.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	var with_info: bool = OS.get_environment("ZFIGHT_INFO") == "1"
	for e: Array in ARENAS:
		if not bool(e[2]) and not with_info:
			print("INFO %s: skipped (listed, not gated; ZFIGHT_INFO=1 scans it)" % String(e[0]))
			continue
		await _check_arena(String(e[0]), String(e[1]), bool(e[2]))
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func _check_arena(size_name: String, path: String, gated: bool) -> void:
	var arena: Node3D = (load(path) as PackedScene).instantiate() as Node3D
	add_child(arena)
	# Night: every tod_* light on (day hides street lamps and windows), so every light is checked.
	var tod := arena.get_node_or_null(^"TimeOfDay") as ArenaTimeOfDay
	if tod != null:
		tod.use_preset("night")
	for i: int in 4:
		await get_tree().process_frame
		await get_tree().physics_frame
	_reset()
	var t0: int = Time.get_ticks_msec()
	for n: Node in arena.find_children("*", "", true, false):
		if n is MeshInstance3D:
			var mi: MeshInstance3D = n as MeshInstance3D
			if mi.mesh != null and mi.is_visible_in_tree():
				_add_mesh(mi.mesh, mi.global_transform, String(arena.get_path_to(mi)), mi)
		elif n is CSGShape3D:
			var csg: CSGShape3D = n as CSGShape3D
			if csg.is_root_shape() and csg.is_visible_in_tree():
				var parts: Array = csg.get_meshes()
				if parts.size() >= 2 and parts[1] is Mesh:
					_add_mesh(parts[1] as Mesh, csg.global_transform * (parts[0] as Transform3D), String(arena.get_path_to(csg)))
	print("INFO %s: %d triangles from %d mesh surfaces" % [size_name, _a.size(), _owners.size()])
	var t1: int = Time.get_ticks_msec()
	var groups: Dictionary = {}
	_coplanar(groups)
	var t2: int = Time.get_ticks_msec()
	_labels(arena, groups)
	var t3: int = Time.get_ticks_msec()
	var total: int = 0
	for k: String in groups:
		total += int((groups[k] as Dictionary)["count"])
	var keys: Array = groups.keys()
	keys.sort_custom(func(x: String, y: String) -> bool: return int(groups[x]["count"]) > int(groups[y]["count"]))
	var cap: int = keys.size() if OS.get_environment("ZFIGHT_ALL") == "1" else MAX_GROUPS
	for i: int in mini(keys.size(), cap):
		var g: Dictionary = groups[keys[i]]
		print("%s %s: z-fight %s (%d triangle pairs, %.0f cm^2, near %s, %s)" % ["HIT" if gated else "INFO", size_name, keys[i], int(g["count"]), float(g["area"]) * 10000.0, g["pos"], g["what"]])
	if keys.size() > cap:
		print("%s %s: ... and %d more groups (ZFIGHT_ALL=1 lists them all)" % ["HIT" if gated else "INFO", size_name, keys.size() - cap])
	if gated:
		_check(groups.is_empty(), "%s: no z-fighting (%d groups, %d triangle pairs)" % [size_name, groups.size(), total])
		_spots(arena, size_name)
	else:
		print("INFO %s: %d z-fight groups, %d triangle pairs (listed, not gated)" % [size_name, groups.size(), total])
	print("INFO %s: soup %d ms, coplanar %d ms, labels %d ms, spots %d ms" % [size_name, t1 - t0, t2 - t1, t3 - t2, Time.get_ticks_msec() - t3])
	arena.queue_free()
	await get_tree().process_frame


func _reset() -> void:
	_a = PackedVector3Array()
	_b = PackedVector3Array()
	_c = PackedVector3Array()
	_n = PackedVector3Array()
	_d = PackedFloat32Array()
	_owner = PackedInt32Array()
	_col = PackedColorArray()
	_owners = []
	_buckets = {}
	_gid = PackedInt32Array()
	_gids = {}
	_gid_count = 0
	_seen = {}


## True when the material draws the vertex color. The textured city materials don't, so the shading
## baked into their surfaces is not visible and cannot fight.
func _draws_paint(mat: Material) -> bool:
	if mat is ShaderMaterial:
		var sh: Shader = (mat as ShaderMaterial).shader
		return sh != null and sh.code.contains("COLOR")
	return mat is BaseMaterial3D and (mat as BaseMaterial3D).vertex_color_use_as_albedo


func _add_mesh(mesh: Mesh, xf: Transform3D, label: String, mi: MeshInstance3D = null) -> void:
	for s: int in mesh.get_surface_count():
		var arrays: Array = mesh.surface_get_arrays(s)
		if arrays.is_empty():
			continue
		var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array
		var idx: PackedInt32Array = PackedInt32Array()
		if arrays[Mesh.ARRAY_INDEX] != null:
			idx = arrays[Mesh.ARRAY_INDEX] as PackedInt32Array
		var cols: PackedColorArray = PackedColorArray()
		var mat: Material = mi.get_active_material(s) if mi != null else mesh.surface_get_material(s)
		if arrays[Mesh.ARRAY_COLOR] != null and _draws_paint(mat):
			cols = arrays[Mesh.ARRAY_COLOR] as PackedColorArray
		var oid: int = _owners.size()
		_owners.append("%s#%d" % [label, s] if mesh.get_surface_count() > 1 else label)
		var count: int = idx.size() if not idx.is_empty() else verts.size()
		for t: int in range(0, count - 2, 3):
			var k0: int = idx[t] if not idx.is_empty() else t
			var k1: int = idx[t + 1] if not idx.is_empty() else t + 1
			var k2: int = idx[t + 2] if not idx.is_empty() else t + 2
			var p0: Vector3 = xf * verts[k0]
			var p1: Vector3 = xf * verts[k1]
			var p2: Vector3 = xf * verts[k2]
			var cr: Vector3 = (p1 - p0).cross(p2 - p0)
			if cr.length_squared() < 1e-12:
				continue
			var c: Color = (cols[k0] + cols[k1] + cols[k2]) / 3.0 if not cols.is_empty() else Color.WHITE
			_add_tri(p0, p1, p2, cr.normalized(), oid, c)


func _add_tri(p0: Vector3, p1: Vector3, p2: Vector3, nrm: Vector3, oid: int, c: Color) -> void:
	var i: int = _a.size()
	_a.append(p0)
	_b.append(p1)
	_c.append(p2)
	_n.append(nrm)
	_d.append(nrm.dot(p0))
	_owner.append(oid)
	_col.append(c)
	if not _gids.has(oid):
		_gids[oid] = {}
	var by_paint: Dictionary = _gids[oid]
	var pk: int = c.to_rgba64()
	if not by_paint.has(pk):
		by_paint[pk] = _gid_count
		_gid_count += 1
	_gid.append(by_paint[pk])
	var key: Vector4i = _key(nrm, nrm.dot(p0))
	if not _buckets.has(key):
		_buckets[key] = PackedInt32Array()
	var arr: PackedInt32Array = _buckets[key]
	arr.append(i)
	_buckets[key] = arr


func _key(nrm: Vector3, d: float) -> Vector4i:
	return Vector4i(roundi(nrm.x * NORMAL_QUANT), roundi(nrm.y * NORMAL_QUANT), roundi(nrm.z * NORMAL_QUANT), floori(d / PLANE_EPS))


## Coplanar same-facing overlapping pairs: each bucket against itself and its next plane offset.
## Within a cell of the plane a bucket's triangles are grouped by surface and exact paint, and only
## triangles of different groups are compared: one surface in one paint draws the same and never
## fights itself, and whether two groups' paint differs is decided once for the pair of groups.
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
		var single: bool = true
		var g0: int = _gid[all[0]]
		for t: int in all:
			if _gid[t] != g0:
				single = false
				break
		if single:
			continue  # one surface in one paint: nothing here can fight
		var lo: PackedVector2Array = PackedVector2Array()
		var hi: PackedVector2Array = PackedVector2Array()
		var members: PackedInt32Array = PackedInt32Array()
		for li: int in all.size():
			var t: int = all[li]
			var pa: Vector2 = _proj(_a[t], axis)
			var pb: Vector2 = _proj(_b[t], axis)
			var pc: Vector2 = _proj(_c[t], axis)
			lo.append(pa.min(pb).min(pc))
			hi.append(pa.max(pb).max(pc))
			members.append(li)
		_compare(groups, all, first_next, cos_max, lo, hi, members, CELL, Vector2i.ZERO, false)


## Sorts members (local indices into all) into cells of size, within the parent cell when there is
## one, and compares the triangles of each cell. A crowded cell (a finely modeled prop) is sorted
## again into cells a SPLIT-th as wide, so the work follows the number of real neighbors. A pair may
## meet in several cells: _seen counts its hit once.
func _compare(groups: Dictionary, all: PackedInt32Array, first_next: int, cos_max: float, lo: PackedVector2Array, hi: PackedVector2Array, members: PackedInt32Array, size: float, parent: Vector2i, nested: bool) -> void:
	# cell -> group id -> local indices
	var cells: Dictionary = {}
	var amin: Vector2i = parent * SPLIT
	var amax: Vector2i = amin + Vector2i(SPLIT - 1, SPLIT - 1)
	for li: int in members:
		var c0: Vector2i = Vector2i((lo[li] / size).floor())
		var c1: Vector2i = Vector2i((hi[li] / size).floor())
		if nested:
			c0 = c0.max(amin)
			c1 = c1.min(amax)
		var g: int = _gid[all[li]]
		for cx: int in range(c0.x, c1.x + 1):
			for cy: int in range(c0.y, c1.y + 1):
				var ck: Vector2i = Vector2i(cx, cy)
				if not cells.has(ck):
					cells[ck] = {}
				var byg: Dictionary = cells[ck]
				if not byg.has(g):
					byg[g] = PackedInt32Array()
				var arr: PackedInt32Array = byg[g]
				arr.append(li)
				byg[g] = arr
	for ck: Vector2i in cells:
		var byg: Dictionary = cells[ck]
		if byg.size() < 2:
			continue
		var gl: Array = byg.keys()
		var here: PackedInt32Array = PackedInt32Array()
		for g: int in gl:
			here.append_array(byg[g] as PackedInt32Array)
		if here.size() > CROWDED and size > CELL_MIN:
			_compare(groups, all, first_next, cos_max, lo, hi, here, size / SPLIT, ck, true)
			continue
		for ga: int in gl.size():
			var la: PackedInt32Array = byg[gl[ga]]
			for gb: int in range(ga + 1, gl.size()):
				var lb: PackedInt32Array = byg[gl[gb]]
				var ia: int = all[la[0]]
				var ib: int = all[lb[0]]
				# One surface (a building's joined SM_<name>: every detail piece of a material in
				# one mesh) fights with itself only where two of its pieces' faces coincide in
				# different paint (vertex color); same paint on one material draws the same.
				if _owner[ia] == _owner[ib] and not _paint_differs(ia, ib):
					continue
				for li: int in la:
					var lo_i: Vector2 = lo[li]
					var hi_i: Vector2 = hi[li]
					for lj: int in lb:
						if li >= first_next and lj >= first_next:
							continue
						if lo[lj].x >= hi_i.x or hi[lj].x <= lo_i.x or lo[lj].y >= hi_i.y or hi[lj].y <= lo_i.y:
							continue
						var i: int = all[li]
						var j: int = all[lj]
						if _n[i].dot(_n[j]) < cos_max:
							continue
						var ci: Vector3 = (_a[i] + _b[i] + _c[i]) / 3.0
						var cj: Vector3 = (_a[j] + _b[j] + _c[j]) / 3.0
						if absf(_n[i].dot(cj) - _d[i]) >= PLANE_EPS or absf(_n[j].dot(ci) - _d[j]) >= PLANE_EPS:
							continue
						var area: float = _overlap(i, _onto(j, i))
						var pair: Vector2i = Vector2i(mini(i, j), maxi(i, j))
						if area > AREA_MIN and not _seen.has(pair):
							_seen[pair] = true
							if _list_pairs:
								print("HIT PAIR %s / %s %.1f cm^2 %s over %s facing %s: %s %s %s | %s %s %s" % [_owners[_owner[i]], _owners[_owner[j]], area * 1e4, _col[i].to_html(false), _col[j].to_html(false), _n[i].snapped(Vector3(0.01, 0.01, 0.01)), _a[i], _b[i], _c[i], _a[j], _b[j], _c[j]])
							_group(groups, _owners[_owner[i]], _owners[_owner[j]], (ci + cj) * 0.5, area, "%s over %s facing %s" % [_col[i].to_html(false), _col[j].to_html(false), _n[i].snapped(Vector3(0.01, 0.01, 0.01))])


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


## Every visible SpotLight3D's axis, cast against the soup: the first surface it lands on within
## its range must face it within SPOT_GRAZE.
func _spots(arena: Node, size_name: String) -> void:
	var bad: PackedStringArray = []
	var n: int = 0
	for node: Node in arena.find_children("*", "SpotLight3D", true, false):
		var l: SpotLight3D = node as SpotLight3D
		if not l.is_visible_in_tree():
			continue
		n += 1
		var o: Vector3 = l.global_position
		var dir: Vector3 = -l.global_basis.z.normalized()
		var axis: Array = _cast(o, dir, l.spot_range)
		if axis.is_empty():
			continue
		var ang: float = rad_to_deg(acos(clampf(absf((axis[1] as Vector3).dot(dir)), 0.0, 1.0)))
		# The cone's edge too (Q1 review I6): the banding showed where the cone's rim swept a
		# surface it met nearly edge-on. Eight rays round the rim at spot_angle; one that lands
		# must meet its surface within SPOT_EDGE_GRAZE.
		var edge: float = 0.0
		var side: Vector3 = dir.cross(Vector3.UP if absf(dir.y) < 0.9 else Vector3.RIGHT).normalized()
		for k: int in 8:
			var rim: Vector3 = dir.rotated(side.rotated(dir, TAU * k / 8.0), deg_to_rad(l.spot_angle))
			var r: Array = _cast(o, rim, l.spot_range)
			if not r.is_empty():
				edge = maxf(edge, rad_to_deg(acos(clampf(absf((r[1] as Vector3).dot(rim)), 0.0, 1.0))))
		print("INFO %s: spot %s lands %.2f m out at %.0f deg off the surface normal, its rim at up to %.0f deg" % [size_name, arena.get_path_to(l), axis[0], ang, edge])
		if ang > SPOT_GRAZE or edge > SPOT_EDGE_GRAZE:
			bad.append("%s (axis %.0f deg, rim %.0f deg)" % [arena.get_path_to(l), ang, edge])
	_check(bad.is_empty(), "%s: every spot (%d) lands within %.0f deg of its surface's normal, its rim within %.0f deg (grazing: %s)" % [size_name, n, SPOT_GRAZE, SPOT_EDGE_GRAZE, ", ".join(bad)])


## The first triangle of the soup a ray from o along dir meets within reach: [distance, normal],
## or [] when it meets none.
func _cast(o: Vector3, dir: Vector3, reach: float) -> Array:
	var best: float = reach
	var hit_n: Vector3 = Vector3.ZERO
	var box: AABB = AABB(o, Vector3.ZERO).expand(o + dir * reach).grow(0.01)
	for t: int in _a.size():
		var tb: AABB = AABB(_a[t], Vector3.ZERO).expand(_b[t]).expand(_c[t])
		if not tb.intersects(box):
			continue
		var hit: Variant = Geometry3D.ray_intersects_triangle(o, dir, _a[t], _b[t], _c[t])
		if hit == null:
			hit = Geometry3D.ray_intersects_triangle(o, dir, _a[t], _c[t], _b[t])
		if hit != null:
			var d: float = o.distance_to(hit as Vector3)
			if d < best:
				best = d
				hit_n = _n[t]
	return [] if hit_n == Vector3.ZERO else [best, hit_n]


## True when two triangles' paint (vertex color) differs visibly.
func _paint_differs(i: int, j: int) -> bool:
	var a: Color = _col[i]
	var b: Color = _col[j]
	return absf(a.r - b.r) + absf(a.g - b.g) + absf(a.b - b.b) > PAINT_EPS


func _group(groups: Dictionary, a: String, b: String, pos: Vector3, area: float, what: String = "") -> void:
	var k: String = "%s / %s" % [a, b] if a < b else "%s / %s" % [b, a]
	if not groups.has(k):
		groups[k] = {"count": 0, "area": 0.0, "pos": pos.snapped(Vector3(0.01, 0.01, 0.01)), "what": what}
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


## Triangle t dropped straight onto triangle i's plane, then projected like i. Along the world axis
## alone, two pieces that only abut, one a few millimeters in front, would overlap by a sliver on any
## slanted or turned surface.
func _onto(t: int, i: int) -> PackedVector2Array:
	var axis: int = _dominant(_n[i])
	var out: PackedVector2Array = PackedVector2Array()
	for p: Vector3 in [_a[t], _b[t], _c[t]]:
		out.append(_proj(p - _n[i] * (_n[i].dot(p) - _d[i]), axis))
	return out


## True overlap area (m^2) of triangle i with q (another triangle projected on i's dominant axis).
func _overlap(i: int, q: PackedVector2Array) -> float:
	var axis: int = _dominant(_n[i])
	var wide: Array[PackedVector2Array] = []
	for poly: PackedVector2Array in Geometry2D.intersect_polygons(_tri2(i, axis), q):
		var reach: float = 0.0
		for p: Vector2 in poly:
			reach = maxf(reach, p.distance_to(poly[0]))
		if _poly_area([poly]) > reach * HAIR:
			wide.append(poly)
	return _poly_area(wide) / maxf(absf(_n[i][axis]), 1e-6)


func _poly_area(polys: Array[PackedVector2Array]) -> float:
	var total: float = 0.0
	for poly: PackedVector2Array in polys:
		var s: float = 0.0
		for k: int in poly.size():
			s += poly[k].cross(poly[(k + 1) % poly.size()])
		total += absf(s) * 0.5
	return total
