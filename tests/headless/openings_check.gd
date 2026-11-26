extends Node
## Openings and glass (visual pass V2), small arena. The generator records every opening it made
## (assets/source/buildings/proud/<model>.json "openings": kind, axis, plane, out, a0, a1, y0, y1,
## wall thickness; detail.py glass_record):
## - "hole" (a damage hole) and "open" (a broken window) are real: across the opening, at least one
##   ray straight through the wall is clear of collision AND of the model's visible mesh -- no
##   black void card, no fake depth, the room shows behind it;
## - "glass" (a pane): see-through and solid -- the wall's visible mesh is cut there (a ray through
##   the pane's middle meets none of it), the Glass_<model> mesh has the pane there, its material is
##   transparent, the Glass_ mesh casts no shadow, and the ray meets collision inside the wall.
## Every enterable building has panes; the north house has holes.
##   tests/tools/run_headless.sh openings_check

const SMALL: String = "res://maps/arena_small_01.tscn"
const PROUD_DIR: String = "res://assets/source/buildings/proud/"
## The enterable (detailed) buildings, by model name, and the ones that must have holes.
const MODELS: PackedStringArray = ["school", "arcade", "house_north", "corner_store", "library", "bungalow"]
const MUST_HOLE: PackedStringArray = ["house_north"]
## The through-wall test segment starts this far out of the outer face and stops this far short of
## the inner one: clear of the trim on either face (board ends 9 mm out, torn plaster 0..6 mm in).
const FACE_CLEAR: float = 0.005
const GRID: int = 5
const MASK: int = 0xFFFF

var _failed: int = 0


func _check(ok: bool, what: String) -> void:
	print(("PASS " if ok else "FAIL ") + what)
	if not ok:
		_failed += 1


func _ready() -> void:
	var arena: Node3D = (load(SMALL) as PackedScene).instantiate() as Node3D
	add_child(arena)
	for i: int in 3:
		await get_tree().physics_frame
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	var models: Dictionary[String, Node3D] = {}
	for b: Node in arena.find_children("*", "Building", true, false):
		models[String((b as Building).building_type)] = b as Node3D
	for name: String in MODELS:
		var b: Node3D = models.get(name, null)
		_check(b != null, "%s: in the small arena" % name)
		if b == null:
			continue
		var f: FileAccess = FileAccess.open(PROUD_DIR + name + ".json", FileAccess.READ)
		var data: Dictionary = JSON.parse_string(f.get_as_text()) as Dictionary
		var openings: Array = data.get("openings", []) as Array
		var tris: Array[Array] = _meshes(b)  # [[TriangleMesh, Transform3D inverse, is_glass, MeshInstance3D]]
		var counts: Dictionary[String, int] = {"hole": 0, "open": 0, "glass": 0}
		var bad: PackedStringArray = []
		for o: Array in openings:
			var kind: String = o[0] as String
			counts[kind] = counts.get(kind, 0) + 1
			var why: String = _check_glass(space, tris, o) if kind == "glass" else _check_open(space, tris, o)
			if why != "":
				bad.append("%s %s a %.2f..%.2f y %.2f..%.2f: %s" % [kind, _face(o), o[4], o[5], o[6], o[7], why])
		for s: String in bad:
			print("HIT %s: %s" % [name, s])
		_check(bad.is_empty(), "%s: %d glass panes, %d holes, %d broken windows all as built (%d faults)" % [name, counts["glass"], counts["hole"], counts["open"], bad.size()])
		_check(counts["glass"] > 0, "%s: has glass panes (%d)" % [name, counts["glass"]])
		if name in MUST_HOLE:
			_check(counts["hole"] > 0, "%s: has real damage holes (%d)" % [name, counts["hole"]])
		if name == "house_north":
			# Negatives: a patch of the solid south wall (clapboard over studs, no opening) read as a
			# hole or a pane is caught.
			var solid: Array = ["hole", "x", 24.0, -1, 0.5, 1.0, 0.6, 0.95, 0.3]
			_check(_check_open(space, tris, solid) != "", "selftest: a solid wall patch read as a hole is caught")
			_check(_check_glass(space, tris, solid) != "", "selftest: a solid wall patch read as glass is caught")
		var glass: MeshInstance3D = b.find_child("Glass_" + name, true, false) as MeshInstance3D
		_check(glass != null and glass.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF and _all_transparent(glass),
				"%s: a Glass_ mesh, every surface transparent, casting no shadow" % name)
	print("TEST %s (%d failed)" % ["PASS" if _failed == 0 else "FAIL", _failed])
	get_tree().quit(0 if _failed == 0 else 1)


static func _face(o: Array) -> String:
	return "%s=%.2f%s" % ["z" if o[1] == "x" else "x", o[2], "+" if float(o[3]) > 0.0 else "-"]


## A point on the opening's face: a along the wall, y up, d out of the outer face.
static func _p(o: Array, a: float, y: float, d: float) -> Vector3:
	var plane: float = float(o[2]) + float(o[3]) * d
	return Vector3(a, y, plane) if o[1] == "x" else Vector3(plane, y, a)


func _check_open(space: PhysicsDirectSpaceState3D, tris: Array[Array], o: Array) -> String:
	var t: float = float(o[8])
	var clear: int = 0
	for i: int in GRID:
		for k: int in GRID:
			var a: float = lerpf(float(o[4]), float(o[5]), (i + 0.5) / GRID)
			var y: float = lerpf(float(o[6]), float(o[7]), (k + 0.5) / GRID)
			var from: Vector3 = _p(o, a, y, FACE_CLEAR)
			var to: Vector3 = _p(o, a, y, -t + FACE_CLEAR)
			var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(from, to, MASK)
			q.hit_back_faces = true
			q.hit_from_inside = true
			if space.intersect_ray(q).is_empty() and not _hits(tris, from, to, false):
				clear += 1
	return "" if clear > 0 else "no clear line through it (collision or a visible card in all %d)" % (GRID * GRID)


func _check_glass(space: PhysicsDirectSpaceState3D, tris: Array[Array], o: Array) -> String:
	var t: float = float(o[8])
	var a: float = (float(o[4]) + float(o[5])) * 0.5
	# Off the middle by a quarter: clear of a centre mullion and transom.
	var pts: Array[Vector2] = [Vector2(lerpf(o[4], o[5], 0.27), lerpf(o[6], o[7], 0.27)), Vector2(lerpf(o[4], o[5], 0.73), lerpf(o[6], o[7], 0.73))]
	var seen: int = 0
	var paned: int = 0
	for p: Vector2 in pts:
		var from: Vector3 = _p(o, p.x, p.y, FACE_CLEAR)
		var to: Vector3 = _p(o, p.x, p.y, -t + FACE_CLEAR)
		if not _hits(tris, from, to, false):
			seen += 1
		# The pane sits at the inner face: reach 2 cm into the room for it.
		if _hits(tris, from, _p(o, p.x, p.y, -t - 0.02), true):
			paned += 1
	var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(_p(o, a, (float(o[6]) + float(o[7])) * 0.5, 0.05), _p(o, a, (float(o[6]) + float(o[7])) * 0.5, -t - 0.05), MASK)
	var solid: bool = not space.intersect_ray(q).is_empty()
	var why: PackedStringArray = []
	if seen == 0:
		why.append("the wall's visible mesh is not cut there")
	if paned == 0:
		why.append("no pane in Glass_")
	if not solid:
		why.append("no collision")
	return ", ".join(why)


## Every MeshInstance3D of the building's model (the furniture apart) as a TriangleMesh.
func _meshes(b: Node3D) -> Array[Array]:
	var out: Array[Array] = []
	var model: Node = b.get_node_or_null(^"Model")
	for n: Node in (model if model != null else b).find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = n as MeshInstance3D
		if mi.mesh == null:
			continue
		out.append([mi.mesh.generate_triangle_mesh(), mi.global_transform.affine_inverse(), String(mi.name).begins_with("Glass_"), mi])
	return out


## Whether the segment meets a triangle of the glass meshes (glass) or of the others (not glass).
static func _hits(tris: Array[Array], from: Vector3, to: Vector3, glass: bool) -> bool:
	for e: Array in tris:
		if (e[2] as bool) != glass:
			continue
		var inv: Transform3D = e[1] as Transform3D
		var r: Dictionary = (e[0] as TriangleMesh).intersect_segment(inv * from, inv * to)
		if not r.is_empty():
			return true
	return false


static func _all_transparent(mi: MeshInstance3D) -> bool:
	if mi.mesh.get_surface_count() == 0:
		return false
	for i: int in mi.mesh.get_surface_count():
		var m: BaseMaterial3D = mi.mesh.surface_get_material(i) as BaseMaterial3D
		if m == null or m.transparency == BaseMaterial3D.TRANSPARENCY_DISABLED:
			return false
	return true
