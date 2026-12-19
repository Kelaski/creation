extends Node
## Art audit (2026-12-06, docs/decisions/2026-12-06-art-audit.md), small arena plus the guns and
## ability models:
##  materials:  every visible mesh surface draws with a material (no engine-default gray).
##  glass:      nothing meant as glass is flat paint: no bk_glass* surface in the arena outside the
##              cars and the domes (decided: painted), and no generator passes a flat glass key
##              ("glass", "glass_dirty", "glass_sh") where city_glass belongs (cars.py and the
##              Dome Depot are exempt, TV screens and puddles are paint).
##  skylights:  each skylight a generator recorded (assets/source/buildings/proud/<model>.json
##              "skylights": x0, x1, z0, z1, roof bottom, glass top) is real: straight down through
##              its middle no visible mesh of the building but its glass lies between the glass and
##              the room below; the Glass_ mesh has the pane there in a transparent material; the
##              collision roof is still there (solid, like a window); a tod_interior light lights the
##              room under it. The library and the school each have at least one; the medium arena's
##              are looked at there, where the arena puts the building.
##  smooth:     no faceted curve: per surface, triangles joined across "soft" edges (faces under
##              SOFT_DEG apart) whose normals are split (flat shaded) form groups; a group of
##              RING_MIN or more such edges is a curved piece left faceted (lib.py smooth_round).
##              The domes and the round drum keep their panelled look (exempt).
##  palette:    (2026-12-08 style kit) flat painted colors (vcol_flat vertex colors, bk_* and MAT_* albedos)
##              in the three arenas are on the shared style palette
##              (tests/headless/style_palette.gd). The guns and ability models keep their own accent
##              colors: theirs print a WARN line.
## Each section has a planted negative. ART_ALL=1 prints every failure line.
##   tests/tools/run_headless.sh art_audit_check

const ARENA: String = "res://maps/arena_small_01.tscn"
const MEDIUM: String = "res://maps/arena_medium_01.tscn"
const LARGE: String = "res://maps/arena_large_01.tscn"
const PROUD_DIR: String = "res://assets/source/buildings/proud/"
const SOURCE_DIRS: Array[String] = [
	"res://assets/source/buildings/blockout_py/", "res://assets/source/street/street_py/",
	"res://assets/source/interior/interior_py/", "res://assets/source/weapons/weapons_py/",
	"res://assets/source/abilities/abilities_py/",
]
const GUNS: Array[String] = ["ar", "shotgun", "sniper", "gl", "bat", "grenade"]
const ABILITIES: Array[String] = ["uav", "magnet", "hook", "rocket_pack"]
## Painted glass is allowed here (decided): the cars' windows and the domes.
const PAINTED_GLASS_OK: Array[String] = ["Props/Car", "Rim/LotW/Wreck", "Rim/DomeDepot", "Rim/Planetarium"]
const FLAT_GLASS_FILES_OK: Array[String] = ["cars.py", "dome_depot_detail.py"]
const FLAT_GLASS_LINES_OK: Array[String] = ["TVScreen", "Puddle", "kinds=", "glass_record("]
## Panelled on purpose: the two domes and the Round Bun's polygon drum; the street-built sidewalk.
const FACET_OK: Array[String] = ["SM_planetarium_dome", "SM_dome_depot", "SM_round_bun", "Streets/Generated"]
const SKYLIGHT_BUILDINGS: Array[String] = []  # the rebuilt small map has caved roofs, no skylights
## Recorded skylights of buildings that stand in no arena since the small map was rebuilt.
const RETIRED_SKYLIGHT_BUILDINGS: Array[String] = ["school", "library"]
const MEDIUM_SKYLIGHT_BUILDINGS: Array[String] = ["library_roman", "mall"]
const LARGE_SKYLIGHT_BUILDINGS: Array[String] = ["museum"]
const SOFT_DEG: float = 40.0
const SPLIT_DEG: float = 2.0
const SLIVER: float = 2e-7  ## twice the area (m^2) under which a triangle is too thin to be seen as a facet
const RING_MIN: int = 6
const LIGHT_REACH: float = 9.0
const Q: float = 1000.0
const StylePalette: GDScript = preload("res://tests/headless/style_palette.gd")

var _failed: int = 0
var _fails_in_section: int = 0


func _check(ok: bool, what: String) -> void:
	if not ok:
		_fails_in_section += 1
	if (not ok and (_fails_in_section <= 25 or OS.get_environment("ART_ALL") == "1")) or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _section(name: String) -> void:
	if _fails_in_section > 25:
		print("FAIL ... %d more failures (ART_ALL=1 prints them)" % (_fails_in_section - 25))
	_fails_in_section = 0
	print("INFO section %s" % name)


func _ready() -> void:
	get_tree().create_timer(600.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	var arena: Node3D = (load(ARENA) as PackedScene).instantiate() as Node3D
	add_child(arena)
	var models: Array[Node3D] = []
	for w: String in GUNS:
		models.append(_model("res://assets/models/weapons/%s.glb" % w))
	for a: String in ABILITIES:
		models.append(_model("res://assets/models/abilities/%s.glb" % a))
	for i: int in 4:
		await get_tree().process_frame
		await get_tree().physics_frame
	_section("materials")
	_materials(arena, models)
	_section("glass")
	_glass(arena)
	_section("skylights")
	_skylights(arena, SKYLIGHT_BUILDINGS, MEDIUM_SKYLIGHT_BUILDINGS + LARGE_SKYLIGHT_BUILDINGS + RETIRED_SKYLIGHT_BUILDINGS)
	_section("smooth")
	_smooth(arena, models)
	_section("palette")
	_palette(arena, true)
	for m: Node3D in models:
		_palette(m, false)
	arena.free()
	await _other_arena("medium", MEDIUM, MEDIUM_SKYLIGHT_BUILDINGS)
	await _other_arena("large", LARGE, LARGE_SKYLIGHT_BUILDINGS)
	_section("negatives")
	_negatives()
	_section("end")
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


## Medium and large: their skylights, and the palette.
func _other_arena(size: String, path: String, skylights: Array[String]) -> void:
	var arena: Node3D = (load(path) as PackedScene).instantiate() as Node3D
	add_child(arena)
	for i: int in 4:
		await get_tree().process_frame
		await get_tree().physics_frame
	_section("%s skylights" % size)
	_skylights(arena, skylights, [], true)
	_section("%s palette" % size)
	_palette(arena, true)
	arena.free()


func _model(path: String) -> Node3D:
	var n: Node3D = (load(path) as PackedScene).instantiate() as Node3D
	n.position = Vector3(0.0, -200.0, 0.0)  # out of the arena's way
	add_child(n)
	return n


func _meshes(root: Node) -> Array[MeshInstance3D]:
	var out: Array[MeshInstance3D] = []
	for n: Node in root.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = n as MeshInstance3D
		if mi.mesh != null and mi.is_visible_in_tree():
			out.append(mi)
	return out


func _label(root: Node, mi: Node) -> String:
	return "%s:%s" % [root.name, root.get_path_to(mi)]


# ---------------------------------------------------------------------------- materials
func _materials(arena: Node3D, models: Array[Node3D]) -> void:
	var roots: Array[Node] = [arena]
	roots.append_array(models)
	var bad: int = 0
	for root: Node in roots:
		for mi: MeshInstance3D in _meshes(root):
			for s: int in mi.mesh.get_surface_count():
				if mi.get_active_material(s) == null:
					bad += 1
					_check(false, "materials: %s surface %d has no material" % [_label(root, mi), s])
	_check(bad == 0, "materials: every surface has a material")


# ---------------------------------------------------------------------------- palette
## Flat colors off the style palette under root, each with the first mesh that draws it. An arena's
## fail; the guns' and ability models' (per-item accent colors, docs/art/style-kit.md) only warn.
func _palette(root: Node, must: bool) -> void:
	var seen: Dictionary = {}
	var off: Array[String] = off_palette(root, StylePalette.new() as RefCounted, seen)
	if must:
		for line: String in off:
			_check(false, "palette: %s: use a palette.json swatch" % line)
		_check(not seen.is_empty(), "palette: %s has flat colors to look at" % root.name)
		_check(off.is_empty(), "palette: %s: all %d distinct flat colors are on the style palette" % [root.name, seen.size()])
	elif not off.is_empty():
		print("WARN palette: %s: %d of %d distinct flat colors are off the style palette (first: %s)" % [root.name, off.size(), seen.size(), off[0]])


func off_palette(root: Node, pal: RefCounted, seen: Dictionary) -> Array[String]:
	var off: Array[String] = []
	var meshes: Array[MeshInstance3D] = _meshes(root)
	if root is MeshInstance3D:
		meshes.append(root as MeshInstance3D)
	var done: Dictionary = {}
	for mi: MeshInstance3D in meshes:
		for s: int in mi.mesh.get_surface_count():
			var m: BaseMaterial3D = mi.get_active_material(s) as BaseMaterial3D
			if m == null or done.has([mi.mesh, s, m]):
				continue
			done[[mi.mesh, s, m]] = true
			var cols: PackedColorArray = PackedColorArray()
			if m.albedo_texture == null and (m.resource_name.begins_with("bk_") or m.resource_name.begins_with("MAT_")):
				cols.append(m.albedo_color.srgb_to_linear())
			elif m.vertex_color_use_as_albedo:
				var vc: Variant = mi.mesh.surface_get_arrays(s)[Mesh.ARRAY_COLOR]
				if vc != null:
					cols = vc as PackedColorArray
			for c: Color in cols:
				var k: Vector3i = Vector3i(roundi(c.r * 200.0), roundi(c.g * 200.0), roundi(c.b * 200.0))
				if seen.has(k):
					continue
				seen[k] = true
				if not pal.call("on_palette", c):
					off.append("(%.2f, %.2f, %.2f) on %s (%s)" % [c.r, c.g, c.b, root.get_path_to(mi), m.resource_name])
	return off


# ---------------------------------------------------------------------------- glass
func _painted_glass(mat: Material) -> bool:
	return mat != null and mat.resource_name.begins_with("bk_glass")


func _glass(arena: Node3D) -> void:
	for mi: MeshInstance3D in _meshes(arena):
		var path: String = String(arena.get_path_to(mi))
		var ok_here: bool = PAINTED_GLASS_OK.any(func(p: String) -> bool: return path.begins_with(p))
		for s: int in mi.mesh.get_surface_count():
			if _painted_glass(mi.get_active_material(s)) and not ok_here:
				_check(false, "glass: %s surface %d is painted glass (%s): use city_glass" % [path, s, mi.get_active_material(s).resource_name])
	var hits: Array[String] = _flat_glass_in_sources()
	for h: String in hits:
		_check(false, "glass: flat glass key in a generator: %s" % h)
	_check(hits.is_empty(), "glass: generators pass city_glass for glass")


func _flat_glass_in_sources() -> Array[String]:
	var out: Array[String] = []
	var re: RegEx = RegEx.create_from_string(",\\s*\"(glass|glass_dirty|glass_sh)\"\\s*[,)]")
	for d: String in SOURCE_DIRS:
		for f: String in DirAccess.get_files_at(d):
			if not f.ends_with(".py") or f in FLAT_GLASS_FILES_OK:
				continue
			var lines: PackedStringArray = FileAccess.get_file_as_string(d + f).split("\n")
			for i: int in lines.size():
				var l: String = lines[i]
				if re.search(l) != null and not FLAT_GLASS_LINES_OK.any(func(k: String) -> bool: return l.contains(k)):
					out.append("%s:%d" % [f, i + 1])
	return out


# ---------------------------------------------------------------------------- skylights
## The recorded skylights of the buildings in this arena: `must` need at least one, `skip` stand in
## another arena. only_must looks at no building but those.
func _skylights(arena: Node3D, must: Array[String], skip: Array[String], only_must: bool = false) -> void:
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	var lights: Array[Vector3] = []
	for n: Node in arena.find_children("*", "Light3D", true, false):
		if n.is_in_group(&"tod_interior"):
			lights.append((n as Node3D).global_position)
	for f: String in DirAccess.get_files_at(PROUD_DIR):
		if not f.ends_with(".json"):
			continue
		var model: String = f.get_basename()
		if model in skip or (only_must and not model in must):
			continue
		var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(PROUD_DIR + f))
		var sky: Array = (data as Dictionary).get("skylights", []) as Array
		if model in must:
			_check(sky.size() >= 1, "skylights: %s has a skylight" % model)
		if sky.is_empty():
			continue
		var sm: Array[MeshInstance3D] = []
		var glass: Array[MeshInstance3D] = []
		for mi: MeshInstance3D in _meshes(arena):
			if String(mi.name) == "SM_" + model or String(mi.name).begins_with("ClutterSM_") and String(arena.get_path_to(mi)).contains(model.to_pascal_case()):
				sm.append(mi)
			elif String(mi.name) == "Glass_" + model:
				glass.append(mi)
		_check(not sm.is_empty() and not glass.is_empty(), "skylights: %s has its SM_ and Glass_ meshes in the arena" % model)
		if sm.is_empty() or glass.is_empty():
			continue
		# The record is in the generator's frame: move it to where the arena put the building.
		var place: Transform3D = Transform3D.IDENTITY
		if only_must:
			var o: Array = (data as Dictionary)["origin"] as Array
			for b: Node in arena.find_children("*", "Building", true, false):
				if String((b as Building).building_type) == model:
					place = (b as Node3D).global_transform * Transform3D(Basis.IDENTITY, -Vector3(float(o[0]), float(o[1]), float(o[2])))
		for e: Array in sky:
			var x0: float = float(e[0])
			var x1: float = float(e[1])
			var z0: float = float(e[2])
			var z1: float = float(e[3])
			var bottom: float = float(e[4])
			var top: float = float(e[5])
			var c: Vector3 = place * Vector3((x0 + x1) * 0.5, top, (z0 + z1) * 0.5)
			var tag: String = "%s skylight at (%.2f, %.2f)" % [model, c.x, c.z]
			_check(_skylight_open(sm, glass, c, bottom), "skylights: %s: see-through (no visible roof between the glass and the room)" % tag)
			var from: Vector3 = c + Vector3.UP * 1.0
			var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(from, Vector3(c.x, bottom - 0.5, c.z))
			var hit: Dictionary = space.intersect_ray(q)
			_check(not hit.is_empty() and float((hit["position"] as Vector3).y) > bottom - 0.05, "skylights: %s: solid (collision roof under the glass)" % tag)
			var room: Vector3 = Vector3(c.x, bottom - 1.5, c.z)
			var lit: bool = lights.any(func(p: Vector3) -> bool: return p.distance_to(room) < LIGHT_REACH and p.y < bottom)
			_check(lit, "skylights: %s: a tod_interior light in the room under it" % tag)


## Down the middle of a pane: the Glass_ mesh has a transparent pane at the top, and no other
## visible face of the building lies between the glass and the roof bottom.
func _skylight_open(sm: Array[MeshInstance3D], glass: Array[MeshInstance3D], c: Vector3, bottom: float) -> bool:
	var a: Vector3 = c + Vector3.UP * 0.5
	var b: Vector3 = Vector3(c.x, bottom - 0.05, c.z)
	for mi: MeshInstance3D in sm:
		if _segment_hits(mi, a, b, false) >= 0:
			return false
	for mi: MeshInstance3D in glass:
		if _segment_hits(mi, a, Vector3(c.x, c.y - 0.1, c.z), true) >= 0:
			return true
	return false


## The first surface index a segment crosses (or -1); want_clear: only transparent surfaces count.
func _segment_hits(mi: MeshInstance3D, a: Vector3, b: Vector3, want_clear: bool) -> int:
	var inv: Transform3D = mi.global_transform.affine_inverse()
	var la: Vector3 = inv * a
	var lb: Vector3 = inv * b
	for s: int in mi.mesh.get_surface_count():
		var mat: Material = mi.get_active_material(s)
		if want_clear and not (mat is BaseMaterial3D and (mat as BaseMaterial3D).transparency != BaseMaterial3D.TRANSPARENCY_DISABLED):
			continue
		var arr: Array = mi.mesh.surface_get_arrays(s)
		var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
		var idx: PackedInt32Array = arr[Mesh.ARRAY_INDEX] if arr[Mesh.ARRAY_INDEX] != null else PackedInt32Array()
		for t: int in idx.size() / 3:
			if Geometry3D.segment_intersects_triangle(la, lb, v[idx[t * 3]], v[idx[t * 3 + 1]], v[idx[t * 3 + 2]]) != null:
				return s
	return -1


# ---------------------------------------------------------------------------- smooth
func _smooth(arena: Node3D, models: Array[Node3D]) -> void:
	var roots: Array[Node] = [arena]
	roots.append_array(models)
	var bad: int = 0
	for root: Node in roots:
		for mi: MeshInstance3D in _meshes(root):
			var label: String = _label(root, mi)
			if FACET_OK.any(func(k: String) -> bool: return label.contains(k)):
				continue
			for s: int in mi.mesh.get_surface_count():
				var r: Dictionary = faceted_rings(mi.mesh.surface_get_arrays(s))
				if int(r["rings"]) > 0:
					bad += 1
					_check(false, "smooth: %s surface %d (%s): %d faceted curve(s), the largest %d edges, near %s" % [label, s, mi.get_active_material(s).resource_name if mi.get_active_material(s) != null else "?", int(r["rings"]), int(r["largest"]), mi.global_transform * (r["at"] as Vector3)])
	_check(bad == 0, "smooth: no faceted curved piece")


static func _k(v: Vector3) -> Vector3i:
	return Vector3i(roundi(v.x * Q), roundi(v.y * Q), roundi(v.z * Q))


## Groups of triangles joined across faceted soft edges; returns how many groups have RING_MIN or
## more such edges, the largest, and where one lies (local space).
static func faceted_rings(arr: Array) -> Dictionary:
	var verts: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var norms: PackedVector3Array = arr[Mesh.ARRAY_NORMAL] if arr[Mesh.ARRAY_NORMAL] != null else PackedVector3Array()
	var idx: PackedInt32Array = arr[Mesh.ARRAY_INDEX] if arr[Mesh.ARRAY_INDEX] != null else PackedInt32Array()
	if idx.is_empty():
		idx.resize(verts.size())
		for i: int in verts.size():
			idx[i] = i
	var out: Dictionary = {"rings": 0, "largest": 0, "at": Vector3.ZERO}
	if norms.is_empty():
		return out
	var tcount: int = idx.size() / 3
	var fn: Array[Vector3] = []
	var edges: Dictionary = {}
	for t: int in tcount:
		var a: int = idx[t * 3]
		var b: int = idx[t * 3 + 1]
		var c: int = idx[t * 3 + 2]
		var n: Vector3 = (verts[b] - verts[a]).cross(verts[c] - verts[a])
		fn.append(n.normalized() if n.length() > SLIVER else Vector3.ZERO)
		for e: Array in [[a, b], [b, c], [c, a]]:
			var ka: Vector3i = _k(verts[e[0]])
			var kb: Vector3i = _k(verts[e[1]])
			var key: Array = [ka, kb] if (ka.x < kb.x or (ka.x == kb.x and (ka.y < kb.y or (ka.y == kb.y and ka.z < kb.z)))) else [kb, ka]
			if not edges.has(key):
				edges[key] = []
			(edges[key] as Array).append([t, e[0], e[1]])
	var uf: PackedInt32Array = PackedInt32Array()
	uf.resize(tcount)
	for t: int in tcount:
		uf[t] = t
	var soft_edges: Array[int] = []
	for key: Array in edges:
		var l: Array = edges[key]
		if l.size() != 2:
			continue
		var f0: Vector3 = fn[int(l[0][0])]
		var f1: Vector3 = fn[int(l[1][0])]
		if f0 == Vector3.ZERO or f1 == Vector3.ZERO:
			continue
		var ang: float = rad_to_deg(f0.angle_to(f1))
		if ang < 3.0:
			_union(uf, int(l[0][0]), int(l[1][0]))  # one flat face's triangles: one group
			continue
		if ang > SOFT_DEG:
			continue
		var split: bool = false
		for va: int in [int(l[0][1]), int(l[0][2])]:
			for vb: int in [int(l[1][1]), int(l[1][2])]:
				if _k(verts[va]) == _k(verts[vb]) and rad_to_deg(norms[va].angle_to(norms[vb])) > SPLIT_DEG:
					split = true
		if split:
			_union(uf, int(l[0][0]), int(l[1][0]))
			soft_edges.append(int(l[0][0]))
	var count: Dictionary = {}
	for t: int in soft_edges:
		var r: int = _find(uf, t)
		count[r] = int(count.get(r, 0)) + 1
	for r: int in count:
		var n: int = int(count[r])
		if n >= RING_MIN:
			out["rings"] = int(out["rings"]) + 1
			if n > int(out["largest"]):
				out["largest"] = n
				out["at"] = verts[idx[r * 3]]
	return out


static func _find(uf: PackedInt32Array, x: int) -> int:
	while uf[x] != x:
		uf[x] = uf[uf[x]]
		x = uf[x]
	return x


static func _union(uf: PackedInt32Array, a: int, b: int) -> void:
	var ra: int = _find(uf, a)
	var rb: int = _find(uf, b)
	if ra != rb:
		uf[ra] = rb


# ---------------------------------------------------------------------------- negatives
func _negatives() -> void:
	# smooth: a flat-shaded 12-sided tube is a faceted curve; the same tube smooth is not.
	var flat: Array = _tube_arrays(false)
	var round: Array = _tube_arrays(true)
	_check(int(faceted_rings(flat)["rings"]) == 1, "negative: a flat-shaded tube is caught as a faceted curve")
	_check(int(faceted_rings(round)["rings"]) == 0, "negative: a smooth-shaded tube passes")
	# glass: a painted glass material is caught; city glass is not.
	var bad: StandardMaterial3D = StandardMaterial3D.new()
	bad.resource_name = "bk_glass"
	_check(_painted_glass(bad), "negative: bk_glass counts as painted glass")
	_check(not _painted_glass(load("res://assets/materials/city/glass.tres") as Material), "negative: city glass is real glass")
	# glass sources: the regex finds a flat key in a call and skips a dict entry.
	var re: RegEx = RegEx.create_from_string(",\\s*\"(glass|glass_dirty|glass_sh)\"\\s*[,)]")
	_check(re.search("    box(\"Pane\", 0, 1, 0, 1, 0, 1, \"glass_dirty\", collide=False)") != null, "negative: a flat glass key in a call is caught")
	_check(re.search("    \"glass\": (0.30, 0.42, 0.48), \"chrome\": (0.7, 0.7, 0.7),") == null, "negative: a COLORS entry is not a use")


## A 12-sided open tube (no caps), flat or smooth shaded.
func _tube_arrays(smooth: bool) -> Array:
	var st: SurfaceTool = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n: int = 12
	for i: int in n:
		var t0: float = TAU * i / n
		var t1: float = TAU * (i + 1) / n
		var p: Array[Vector3] = [Vector3(cos(t0), 0, sin(t0)), Vector3(cos(t1), 0, sin(t1)), Vector3(cos(t1), 1, sin(t1)), Vector3(cos(t0), 1, sin(t0))]
		var fnorm: Vector3 = Vector3(cos((t0 + t1) * 0.5), 0, sin((t0 + t1) * 0.5))
		for k: int in [0, 2, 1, 0, 3, 2]:
			st.set_normal(Vector3(p[k].x, 0, p[k].z).normalized() if smooth else fnorm)
			st.add_vertex(p[k])
	st.index()
	return st.commit_to_arrays()
