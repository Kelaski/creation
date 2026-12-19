extends Node
## Openings and glass (visual pass V2): every arena's detailed buildings. The generator records every opening it made
## (assets/source/buildings/proud/<model>.json "openings": kind, axis, plane, out, a0, a1, y0, y1,
## wall thickness; detail.py glass_record):
## - "hole" (a damage hole) and "open" (a broken window) are real: of a GRID x GRID lattice of
##   rays straight in through the opening's rect, at least MIN_CLEAR of them get through the wall
##   AND on into the room -- their first hit, collision or any visible mesh of the building (its
##   model, furniture and glass), lies REACH or more past the inner face, or nothing is hit for
##   ROOM_DEPTH; or what it first meets is solid (collision there) and past the inner face (a
##   floor's edge, a partition's end, furniture, the far wall); a visual-only piece first (trim, a
##   picture, a card) counts only REACH into the room, or as furniture. A hole is recorded as its collision rects (the ragged
##   rows), not their bounding rect. (Fix round 1: one clear ray of 25, through the wall thickness
##   only, passed a hole that a picture hung across.)
## - "glass" (a pane): see-through and solid -- the wall's visible mesh is cut there (a ray through
##   the pane's middle meets none of it), the Glass_<model> mesh has the pane there, its material is
##   transparent, the Glass_ mesh casts no shadow, and the ray meets collision inside the wall.
## - "boarded" (planks over a broken window, 2026-12-19-hitboxes): the wall's visible mesh is cut there,
##   no body gets in (Motor.MASK_FULL is solid across it), and some shots (Combat.MASK_WALLS) pass
##   between the boards while some meet one.
## Every enterable building has panes; every small-map building has holes (its blown walls).
##   tests/tools/run_headless.sh openings_check

const SMALL: String = "res://maps/arena_small_01.tscn"
const MEDIUM: String = "res://maps/arena_medium_01.tscn"
const LARGE: String = "res://maps/arena_large_01.tscn"
const PROUD_DIR: String = "res://assets/source/buildings/proud/"
## The enterable (detailed) buildings, by model name, and the ones that must have holes.
const MODELS: PackedStringArray = ["fire_station", "motel", "diner", "gas_station", "laundromat", "cinema"]
## Medium's buildings that have had their detail pass (the rest are still blockouts).
const MEDIUM_MODELS: PackedStringArray = ["bank", "library_roman", "theater", "mall", "nightclub", "arcade_modern", "parking_garage"]
const LARGE_MODELS: PackedStringArray = [
	"office_tower", "casino", "courthouse", "school_brutal", "housing_slab", "stepped_block", "library_grand",
	"nightclub_bunker", "museum", "sports_hall", "arcade_tilt",
]
const MUST_HOLE: PackedStringArray = ["fire_station", "motel", "diner", "gas_station", "laundromat", "cinema", "bank", "theater"]
## Every window is an open way through in the blockout (glass would change its collision), or there are no windows.
const NO_GLASS: PackedStringArray = ["theater", "parking_garage", "nightclub_bunker"]
## The through-wall test segment starts this far out of the outer face and stops this far short of
## the inner one: clear of the trim on either face (board ends 9 mm out, torn plaster 0..6 mm in).
const FACE_CLEAR: float = 0.005
const GRID: int = 5
## Share of an opening's rays that must reach the room. A hole's record is its bounding rect: its
## ragged rows step in at the corners, and its studs stand in it (5 cm every 0.4 m).
const MIN_CLEAR: float = 0.6
## A ray reaches the room when its first hit is this far past the inner face (a floor, furniture,
## the far wall), or it hits nothing for ROOM_DEPTH.
const REACH: float = 0.25
const ROOM_DEPTH: float = 3.0
## A solid hit (collision, and seen there) at or past the inner face (this tolerance) is in the
## room: the floor, a partition's end, furniture, the far wall. Not the hole's own wall or a stud
## standing in the hole (both inside the wall's thickness).
const INSIDE: float = -0.01
const L_FLOOR: int = Motor.FLOORS  ## building floors and stairs
const MASK: int = 0xFFFF

var _failed: int = 0


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):  # PASS lines only on request: printing is slow
		print(("PASS " if ok else "FAIL ") + what)
	if not ok:
		_failed += 1


func _ready() -> void:
	await _check_arena(SMALL, "small", MODELS)
	await _check_arena(MEDIUM, "medium", MEDIUM_MODELS)
	await _check_arena(LARGE, "large", LARGE_MODELS)
	print("TEST %s (%d failed)" % ["PASS" if _failed == 0 else "FAIL", _failed])
	get_tree().quit(0 if _failed == 0 else 1)


func _check_arena(path: String, size: String, names: PackedStringArray) -> void:
	var arena: Node3D = (load(path) as PackedScene).instantiate() as Node3D
	add_child(arena)
	for i: int in 3:
		await get_tree().physics_frame
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	var models: Dictionary[String, Node3D] = {}
	for b: Node in arena.find_children("*", "Building", true, false):
		models[String((b as Building).building_type)] = b as Node3D
	for name: String in names:
		var b: Node3D = models.get(name, null)
		_check(b != null, "%s: in the %s arena" % [name, size])
		if b == null:
			continue
		var f: FileAccess = FileAccess.open(PROUD_DIR + name + ".json", FileAccess.READ)
		_check(f != null, "%s: has a detail record (proud/%s.json)" % [name, name])
		if f == null:
			continue
		var data: Dictionary = JSON.parse_string(f.get_as_text()) as Dictionary
		var openings: Array = data.get("openings", []) as Array
		var tris: Array[Array] = _meshes(b)  # [[TriangleMesh, Transform3D inverse, is_glass, MeshInstance3D]]
		var all_tris: Array[Array] = _meshes(b, true)
		var counts: Dictionary[String, int] = {"hole": 0, "open": 0, "glass": 0, "boarded": 0}
		var bad: PackedStringArray = []
		var origin: Array = data["origin"] as Array
		for rec: Array in openings:
			var o: Array = _placed(rec, Vector3(float(origin[0]), float(origin[1]), float(origin[2])), b.global_transform)
			var kind: String = o[0] as String
			if kind == "door":
				continue  # GPF: doors are door_clearance_check's (a player sweep, not rays)
			counts[kind] = counts.get(kind, 0) + 1
			var why: String = _check_glass(space, tris, o) if kind == "glass" else _check_boarded(space, o) if kind == "boarded" else _check_open(space, all_tris, o)
			if why != "":
				bad.append("%s %s a %.2f..%.2f y %.2f..%.2f: %s" % [kind, _face(o), o[4], o[5], o[6], o[7], why])
		for s: String in bad:
			print("HIT %s: %s" % [name, s])
		_check(bad.is_empty(), "%s: %d glass panes, %d boarded, %d holes, %d broken windows all as built (%d faults)" % [name, counts["glass"], counts["boarded"], counts["hole"], counts["open"], bad.size()])
		if name not in NO_GLASS:
			_check(counts["glass"] + counts["boarded"] > 0, "%s: has glass panes or boarded windows (%d, %d)" % [name, counts["glass"], counts["boarded"]])
		if name in MUST_HOLE:
			_check(counts["hole"] > 0, "%s: has real damage holes (%d)" % [name, counts["hole"]])
		if name == "house_north":
			# Negatives: a patch of the solid south wall (clapboard over studs, no opening) read as a
			# hole or a pane is caught.
			var solid: Array = ["hole", "x", 24.0, -1, 0.5, 1.0, 0.6, 0.95, 0.3]
			_check(_check_open(space, all_tris, solid) != "", "selftest: a solid wall patch read as a hole is caught")
			# A picture hung across a real hole (the fix round's bug): a card 3 cm inside the inner face.
			var hole: Array = []
			for o: Array in openings:
				if o[0] == "hole" and o[1] == "x":
					hole = o
					break
			if not hole.is_empty():
				var card: MeshInstance3D = MeshInstance3D.new()
				var bm: BoxMesh = BoxMesh.new()
				bm.size = Vector3(float(hole[5]) - float(hole[4]), float(hole[7]) - float(hole[6]), 0.02)
				card.mesh = bm
				b.add_child(card)
				card.global_position = _p(hole, (float(hole[4]) + float(hole[5])) * 0.5, (float(hole[6]) + float(hole[7])) * 0.5, -float(hole[8]) - 0.04)
				var with_card: Array[Array] = _meshes(b, true)
				_check(_check_open(space, with_card, hole) != "", "selftest: a card hung across a real hole, inside the room, is caught")
				card.free()
			_check(_check_glass(space, tris, solid) != "", "selftest: a solid wall patch read as glass is caught")
		if openings.all(func(o: Array) -> bool: return o[0] == "door"):
			continue  # no windows at all (the nightclub bunker): no glass mesh
		var glass: MeshInstance3D = b.find_child("Glass_" + name, true, false) as MeshInstance3D
		_check(glass != null and glass.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF and _all_transparent(glass),
				"%s: a Glass_ mesh, every surface transparent, casting no shadow" % name)
	arena.free()


static func _face(o: Array) -> String:
	return "%s=%.2f%s" % ["z" if o[1] == "x" else "x", o[2], "+" if float(o[3]) > 0.0 else "-"]


## An opening record (the generator's world frame, its building at `origin`) where the arena put the
## building: the same record, turned and moved (buildings stand at multiples of 90 degrees).
static func _placed(o: Array, origin: Vector3, xf: Transform3D) -> Array:
	var p0: Vector3 = xf * (_p(o, float(o[4]), float(o[6]), 0.0) - origin)
	var p1: Vector3 = xf * (_p(o, float(o[5]), float(o[7]), 0.0) - origin)
	var out: Vector3 = xf.basis * (Vector3(0, 0, float(o[3])) if o[1] == "x" else Vector3(float(o[3]), 0, 0))
	var along_x: bool = absf(out.z) > absf(out.x)
	var r: Array = o.duplicate()
	r[1] = "x" if along_x else "z"
	r[2] = p0.z if along_x else p0.x
	r[3] = signf(out.z if along_x else out.x)
	r[4] = minf(p0.x, p1.x) if along_x else minf(p0.z, p1.z)
	r[5] = maxf(p0.x, p1.x) if along_x else maxf(p0.z, p1.z)
	r[6] = p0.y
	r[7] = p1.y
	return r


## A point on the opening's face: a along the wall, y up, d out of the outer face.
static func _p(o: Array, a: float, y: float, d: float) -> Vector3:
	var plane: float = float(o[2]) + float(o[3]) * d
	return Vector3(a, y, plane) if o[1] == "x" else Vector3(plane, y, a)


func _check_open(space: PhysicsDirectSpaceState3D, tris: Array[Array], o: Array) -> String:
	var t: float = float(o[8])
	var clear: int = 0
	var blockers: Dictionary[String, int] = {}
	for i: int in GRID:
		for k: int in GRID:
			var a: float = lerpf(float(o[4]), float(o[5]), (i + 0.5) / GRID)
			var y: float = lerpf(float(o[6]), float(o[7]), (k + 0.5) / GRID)
			var from: Vector3 = _p(o, a, y, FACE_CLEAR)
			var to: Vector3 = _p(o, a, y, -t - ROOM_DEPTH)
			var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(from, to, MASK)
			q.hit_back_faces = true
			q.hit_from_inside = true
			var length: float = from.distance_to(to)
			var hit: Dictionary = space.intersect_ray(q)
			var solid_at: float = length if hit.is_empty() else from.distance_to(hit["position"] as Vector3)
			var seen: Array = _first_hit_owner(tris, from, to)
			var seen_at: float = seen[0] as float
			var inner: float = t + FACE_CLEAR
			if seen_at >= length - 0.001 and solid_at >= length - 0.001:
				clear += 1  # nothing for ROOM_DEPTH: open room
			elif seen_at < solid_at - 0.03:
				# A visible piece with no collision of its own first (trim, a picture, a card): the
				# room only when it lies well inside it, or it is furniture.
				if seen_at >= inner + REACH or _is_furniture(seen[1] as Node):
					clear += 1
				else:
					var key: String = "seen %s at %.2f" % [(seen[1] as Node).name, seen_at]
					blockers[key] = blockers.get(key, 0) + 1
			else:
				# Solid first: the room when it is past the inner face (the far wall, a partition's
				# end), or it is a floor (a storey's slab edge where the hole spans it) or furniture.
				var body: Node = hit.get("collider", null) as Node
				var floor_hit: bool = body is CollisionObject3D and ((body as CollisionObject3D).collision_layer & L_FLOOR) != 0
				if solid_at >= inner + INSIDE or floor_hit or _is_furniture(body):
					clear += 1
				else:
					var key2: String = "solid %s at %.2f" % [body.name if body != null else "?", solid_at]
					blockers[key2] = blockers.get(key2, 0) + 1
	var share: float = float(clear) / float(GRID * GRID)
	if share >= MIN_CLEAR:
		return ""
	return "only %d of %d rays reach the room (%.0f%%, want %.0f%%; stopped by %s)" % [clear, GRID * GRID, share * 100.0, MIN_CLEAR * 100.0, blockers]


func _check_glass(space: PhysicsDirectSpaceState3D, tris: Array[Array], o: Array) -> String:
	var t: float = float(o[8])
	var a: float = (float(o[4]) + float(o[5])) * 0.5
	# Off the middle by a quarter: clear of a center mullion and transom.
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


## Of a boarded window's points, how many may be open to a body: where a facade is torn open across
## the window's corner (the laundromat's front, 20 x 20 cm), far too small for a player.
const LEAKS_MAX: int = 4


func _check_boarded(space: PhysicsDirectSpaceState3D, o: Array) -> String:
	var t: float = float(o[8])
	var through: int = 0
	var leaks: int = 0
	for i: int in GRID * 2:
		for k: int in GRID * 2:
			var a: float = lerpf(float(o[4]), float(o[5]), (i + 0.5) / (GRID * 2))
			var y: float = lerpf(float(o[6]), float(o[7]), (k + 0.5) / (GRID * 2))
			var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(_p(o, a, y, 0.15), _p(o, a, y, -t - 0.05), Combat.MASK_WALLS)
			if space.intersect_ray(q).is_empty():
				through += 1
			q.collision_mask = Motor.MASK_FULL
			if space.intersect_ray(q).is_empty():
				leaks += 1
	if leaks > LEAKS_MAX:
		return "a body gets through at %d of %d points" % [leaks, GRID * GRID * 4]
	if through < GRID or through > GRID * GRID * 4 - GRID:
		return "%d of %d shots pass between the boards" % [through, GRID * GRID * 4]
	return ""


## Every MeshInstance3D of the building's model (the furniture apart; everything with `all`) as a
## TriangleMesh.
func _meshes(b: Node3D, all: bool = false) -> Array[Array]:
	var out: Array[Array] = []
	var model: Node = b.get_node_or_null(^"Model")
	for n: Node in (b if all or model == null else model).find_children("*", "MeshInstance3D", true, false):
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


## [distance, MeshInstance3D] of the first visible triangle along from -> to ([length, null] if none).
static func _first_hit_owner(tris: Array[Array], from: Vector3, to: Vector3) -> Array:
	var best: float = from.distance_to(to)
	var who: Node = null
	for e: Array in tris:
		var inv: Transform3D = e[1] as Transform3D
		var mi: MeshInstance3D = e[3] as MeshInstance3D
		var r: Dictionary = (e[0] as TriangleMesh).intersect_segment(inv * from, inv * to)
		if not r.is_empty():
			var d: float = from.distance_to(mi.global_transform * (r["position"] as Vector3))
			if d < best:
				best = d
				who = mi
	return [best, who]


static func _is_furniture(n: Node) -> bool:
	while n != null:
		if n.name == &"Furniture":
			return true
		n = n.get_parent()
	return false


static func _all_transparent(mi: MeshInstance3D) -> bool:
	if mi.mesh.get_surface_count() == 0:
		return false
	for i: int in mi.mesh.get_surface_count():
		var m: BaseMaterial3D = mi.mesh.surface_get_material(i) as BaseMaterial3D
		if m == null or m.transparency == BaseMaterial3D.TRANSPARENCY_DISABLED:
			return false
	return true
