extends Node
## Doors (task GPF, decision "no object may block a doorway"): in every arena, every door opening
## of every building -- interior and exterior -- has a clear walkable corridor through it.
## - The doors: the detailed buildings' records (assets/source/buildings/proud/<model>.json
##   "openings", kind "door", written by detail.doorway: face axis, plane, out, a0, a1, y0, y1,
##   wall thickness), placed by the Building's transform; and the greybox buildings' DoorCutout
##   CSG boxes (medium, large).
## - Solid: a player capsule (radius 0.334, height 1.584, Motor's movement mask less the sky) swept
##   straight through the middle of the opening, from DEPTH out of one face to DEPTH past the
##   other, its foot LIFT over the door's sill (a 6 cm step or a curb rides under it). Any
##   collision in the way fails: furniture, clutter, props, ramps, walls.
## - Seen: no visible mesh (with or without collision) inside the same corridor -- a player-wide
##   box, LIFT .. LIFT + 1.584 m over the sill, DEPTH either side of the wall -- since a visual-only
##   piece standing in a doorway still reads as a blocked door.
## Selftests: a crate (collision) and a visual-only card dropped in a door are both caught.
##   tests/tools/run_headless.sh door_clearance_check
## With the cmdline user arg "list" it prints every door and its blockers without failing.

const ARENAS: PackedStringArray = ["res://maps/arena_small_01.tscn", "res://maps/arena_medium_01.tscn", "res://maps/arena_large_01.tscn"]
const PROUD_DIR: String = "res://assets/source/buildings/proud/"
const RADIUS: float = 0.334  ## player.tscn capsule
const HEIGHT: float = 1.584
const DEPTH: float = 1.5  ## clear corridor each side of the wall
const LIFT: float = 0.2  ## the capsule's foot over the sill: steps (6 cm) and curbs (15 cm) pass
const MASK: int = 1 | 2 | 8 | 16  ## Motor.MASK_FULL less L_SKY: floors, walls, doors, solid ground
const SHRINK: float = 0.02  ## the seen box is this much inside the capsule's sweep each way
const ANKLE: float = 0.15  ## the seen slab's foot is this much over the walked capsule's (0.35 m over a flat floor)
const WALKABLE: int = 1 | 16  ## Motor.L_FLOOR | L_SOLID: floors, stairs, ramps and the ground
const WALK_NORMAL_Y: float = 0.7  ## a contact this steep or flatter is walked up (Motor's 45 degree floor)
## GPF fix round 1: a walkable surface is climbed only like a stair. No single riser (the rise
## gained before the capsule moves on) may exceed MoveTuning.slide_step_max, and the whole sweep
## (and the lift of a start pose out of a floor) may rise at most RISE_CAP over the sill: a leaned
## slab, a rubble heap or a ramp in a doorway fails, a stair foot 1 m in passes.
const RISE_CAP: float = 0.6
const TUNING: String = "res://player/motor/move_tuning.tres"

var _failed: int = 0
var _list: bool = false
var _step_max: float = 0.65  ## MoveTuning.slide_step_max, read in _ready
## Per MeshInstance3D: its faces (PackedVector3Array), cached across doors.
var _faces: Dictionary = {}
var _last_tri: Array = []  ## the last triangle _mesh_in_box found (world), for the "list" report


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):  # PASS lines only on request: printing is slow
		print(("PASS " if ok else "FAIL ") + what)
	if not ok:
		_failed += 1


func _ready() -> void:
	_list = OS.get_cmdline_user_args().has("list")
	var tuning: Resource = load(TUNING)
	if tuning != null and tuning.get("slide_step_max") != null:
		_step_max = float(tuning.get("slide_step_max"))
	_check(_step_max > 0.0, "riser cap from %s: slide_step_max %.2f m" % [TUNING, _step_max])
	for path: String in ARENAS:
		await _check_arena(path)
	if _list:
		print("TEST PASS")
		get_tree().quit(0)
		return
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(0 if _failed == 0 else 1)


func _check_arena(path: String) -> void:
	var arena: Node3D = (load(path) as PackedScene).instantiate() as Node3D
	DoorSystem.strip(arena)  # a working door's leaf is not a blocker: players open it (door_check)
	add_child(arena)
	for i: int in 3:
		await get_tree().physics_frame
	var size: String = path.get_file().get_basename()
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	var meshes: Array[MeshInstance3D] = []
	for n: Node in arena.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = n as MeshInstance3D
		if mi.mesh != null and mi.is_visible_in_tree():
			meshes.append(mi)
	var doors: Array[Dictionary] = doors_of(arena)
	_check(not doors.is_empty(), "%s: has doors (%d)" % [size, doors.size()])
	var blocked: int = 0
	for d: Dictionary in doors:
		var why: PackedStringArray = door_blockers(space, meshes, d)
		if _list:
			print("DOOR %s %s: %s" % [size, d["name"], "clear" if why.is_empty() else "; ".join(why)])
		elif not why.is_empty():
			print("BLOCKED %s %s: %s" % [size, d["name"], "; ".join(why)])
		if not why.is_empty():
			blocked += 1
	_check(blocked == 0, "%s: every door clear (%d of %d blocked)" % [size, blocked, doors.size()])
	if path == ARENAS[0] and not doors.is_empty():
		await _selftest(arena, space, meshes, doors[0])
	remove_child(arena)
	arena.free()
	_faces.clear()


## The selftests, on the first door: a solid crate and a visual-only card standing in it.
func _selftest(arena: Node3D, space: PhysicsDirectSpaceState3D, meshes: Array[MeshInstance3D], d: Dictionary) -> void:
	var at: Vector3 = (d["center"] as Vector3) + (d["out"] as Vector3) * ((d["t"] as float) * 0.5 + 0.8) + Vector3(0.0, (d["y0"] as float) + 0.5, 0.0)
	var crate: StaticBody3D = StaticBody3D.new()
	crate.collision_layer = 2
	var cs: CollisionShape3D = CollisionShape3D.new()
	var box: BoxShape3D = BoxShape3D.new()
	box.size = Vector3(0.6, 0.6, 0.6)
	cs.shape = box
	crate.add_child(cs)
	arena.add_child(crate)
	crate.global_position = at
	await get_tree().physics_frame
	await get_tree().physics_frame
	var why: PackedStringArray = door_blockers(space, [] as Array[MeshInstance3D], d)
	_check(not why.is_empty(), "selftest: a crate in %s is caught (%s)" % [d["name"], "; ".join(why)])
	crate.free()
	var card: MeshInstance3D = MeshInstance3D.new()
	var bm: BoxMesh = BoxMesh.new()
	bm.size = Vector3(0.5, 1.0, 0.04)
	card.mesh = bm
	arena.add_child(card)
	card.global_position = at
	await get_tree().physics_frame
	var why2: PackedStringArray = door_blockers(space, [card] as Array[MeshInstance3D], d)
	_check(why2.size() == 1 and why2[0].begins_with("seen"), "selftest: a visual-only card in %s is caught (%s)" % [d["name"], "; ".join(why2)])
	card.free()
	# GPF fix round 1: walkable junk is no stair. A slab leaned across the doorway (a 35-degree
	# ramp up to 1.2 m) and a rubble heap (0.8 m, 42-degree sides), both on L_FLOOR, must fail.
	var n: Vector3 = d["out"] as Vector3
	var across: Vector3 = d["across"] as Vector3
	var sill: Vector3 = Vector3((d["center"] as Vector3).x, d["y0"] as float, (d["center"] as Vector3).z) + n * ((d["t"] as float) * 0.5 + 0.9)
	var slab: StaticBody3D = _junk(arena, ConvexPolygonShape3D.new())
	var slab_pts: PackedVector3Array = PackedVector3Array()
	for s: float in [-1.0, 1.0]:
		for e: Array in [[-0.85, 0.0], [0.85, 1.2], [0.85, 1.1], [-0.85, -0.1]]:
			slab_pts.append(across * (s * 1.1) + n * (e[0] as float) + Vector3.UP * (e[1] as float))
	((slab.get_child(0) as CollisionShape3D).shape as ConvexPolygonShape3D).points = slab_pts
	slab.global_position = sill
	await get_tree().physics_frame
	await get_tree().physics_frame
	var why3: PackedStringArray = door_blockers(space, [] as Array[MeshInstance3D], d)
	_check(not why3.is_empty(), "selftest: a slab leaned across %s is caught (%s)" % [d["name"], "; ".join(why3)])
	slab.free()
	var heap: StaticBody3D = _junk(arena, ConvexPolygonShape3D.new())
	var heap_pts: PackedVector3Array = PackedVector3Array()
	for k: int in 8:
		var ang: float = TAU * k / 8.0
		heap_pts.append(Vector3(cos(ang) * 1.2, 0.0, sin(ang) * 1.2))
		heap_pts.append(Vector3(cos(ang) * 0.3, 0.8, sin(ang) * 0.3))
	((heap.get_child(0) as CollisionShape3D).shape as ConvexPolygonShape3D).points = heap_pts
	heap.global_position = sill
	await get_tree().physics_frame
	await get_tree().physics_frame
	var why4: PackedStringArray = door_blockers(space, [] as Array[MeshInstance3D], d)
	_check(not why4.is_empty(), "selftest: a rubble heap in %s is caught (%s)" % [d["name"], "; ".join(why4)])
	heap.free()


## A walkable (L_FLOOR) static body carrying `shape`, added to the arena.
func _junk(arena: Node3D, shape: Shape3D) -> StaticBody3D:
	var body: StaticBody3D = StaticBody3D.new()
	body.collision_layer = 1
	var cs: CollisionShape3D = CollisionShape3D.new()
	cs.shape = shape
	body.add_child(cs)
	arena.add_child(body)
	return body


## Every door in the arena: {name, center (world, mid-wall at the sill), out (unit, horizontal,
## the record's outward face), across (unit, along the wall), half (half width), y0 (sill, world),
## h (opening height), t (wall thickness)}.
static func doors_of(arena: Node3D) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for n: Node in arena.find_children("*", "Building", true, false):
		var b: Node3D = n as Node3D
		var model: String = String(b.get(&"building_type"))
		var path: String = PROUD_DIR + model + ".json"
		if not FileAccess.file_exists(path):
			continue
		var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path)) as Dictionary
		var origin: Array = data.get("origin", [0.0, 0.0, 0.0]) as Array
		var o3: Vector3 = Vector3(float(origin[0]), float(origin[1]), float(origin[2]))
		var k: int = 0
		for o: Array in data.get("openings", []) as Array:
			if o[0] != "door":
				continue
			var t: float = float(o[8])
			var outward: float = float(o[3])
			var plane: float = float(o[2]) - outward * t * 0.5  # mid-wall
			var a: float = (float(o[4]) + float(o[5])) * 0.5
			var y0: float = float(o[6])
			var local: Vector3
			var nrm: Vector3
			var along: Vector3
			if o[1] == "x":
				local = Vector3(a, y0, plane)
				nrm = Vector3(0.0, 0.0, outward)
				along = Vector3(1.0, 0.0, 0.0)
			else:
				local = Vector3(plane, y0, a)
				nrm = Vector3(outward, 0.0, 0.0)
				along = Vector3(0.0, 0.0, 1.0)
			var xf: Transform3D = b.global_transform
			out.append({"name": "%s door %d (%s %.2f, %.2f..%.2f, y %.1f)" % [model, k, o[1], float(o[2]), float(o[4]), float(o[5]), y0],
				"center": xf * (local - o3), "out": (xf.basis * nrm).normalized(), "across": (xf.basis * along).normalized(),
				"half": (float(o[5]) - float(o[4])) * 0.5, "y0": (xf * (local - o3)).y, "h": float(o[7]) - y0, "t": t})
			k += 1
	# Greybox buildings: a DoorCutout CSG box (subtracting) cuts the door through the shell; its
	# thinnest horizontal axis is the wall's normal.
	for n: Node in arena.find_children("DoorCutout", "CSGBox3D", true, false):
		var c: CSGBox3D = n as CSGBox3D
		var xf2: Transform3D = c.global_transform
		var sx: Vector3 = xf2.basis.x * c.size.x
		var sz: Vector3 = xf2.basis.z * c.size.z
		var thin_x: bool = c.size.x < c.size.z
		var nrm2: Vector3 = Vector3(sx.x, 0.0, sx.z).normalized() if thin_x else Vector3(sz.x, 0.0, sz.z).normalized()
		var across2: Vector3 = Vector3(sz.x, 0.0, sz.z).normalized() if thin_x else Vector3(sx.x, 0.0, sx.z).normalized()
		var bottom: float = xf2.origin.y - c.size.y * 0.5
		var parent: Node = c.get_parent().get_parent()
		out.append({"name": "%s DoorCutout" % parent.name, "center": Vector3(xf2.origin.x, maxf(bottom, 0.0), xf2.origin.z),
			"out": nrm2, "across": across2, "half": (c.size.z if thin_x else c.size.x) * 0.5,
			"y0": maxf(bottom, 0.0), "h": c.size.y - maxf(0.0, -bottom), "t": minf(c.size.x, c.size.z)})
	return out


## What blocks door d: "solid <node path> ..." for collision stopping a player walked through it
## (either way), "seen <mesh path> ..." for a visible mesh in the space the walk passes through.
## Empty when clear.
func door_blockers(space: PhysicsDirectSpaceState3D, meshes: Array[MeshInstance3D], d: Dictionary) -> PackedStringArray:
	var why: PackedStringArray = []
	var c: Vector3 = d["center"] as Vector3
	var n: Vector3 = d["out"] as Vector3
	var reach: float = (d["t"] as float) * 0.5 + DEPTH
	var y: float = (d["y0"] as float) + LIFT + HEIGHT * 0.5
	var a: Vector3 = Vector3(c.x, y, c.z) + n * reach
	var b: Vector3 = Vector3(c.x, y, c.z) - n * reach
	var poses: PackedVector3Array = PackedVector3Array()
	for leg: Array in [[a, b, "outer"], [b, a, "inner"]]:
		var r: Array = _walk(space, leg[0] as Vector3, leg[1] as Vector3, y)
		poses.append_array(r[1] as PackedVector3Array)
		if r[0] != "":
			why.append("solid %s, from the %s end" % [r[0], leg[2]])
	# Seen: the capsule's box at every pose of the walk (door frame: x across, y up, z out), its foot
	# ANKLE higher: a step, a mat or a weed you walk over is not in the way.
	# A thin slab per pose (poses ~0.2 m apart): on a flight of stairs the treads of its own visible
	# steps poke over the walked ramp, never much over a slab this thin.
	var half: Vector3 = Vector3(RADIUS - SHRINK, (HEIGHT - ANKLE) * 0.5 - SHRINK, 0.11)
	var basis: Basis = Basis(d["across"] as Vector3, Vector3.UP, n)
	var world_box: AABB = AABB(Vector3(c.x, y, c.z) - Vector3.ONE * (reach + 2.0), Vector3.ONE * 2.0 * (reach + 2.0))
	var seen: Dictionary = {}
	for mi: MeshInstance3D in meshes:
		if not is_instance_valid(mi) or not mi.get_aabb().size.length() > 0.0:
			continue
		var mb: AABB = mi.global_transform * mi.get_aabb()
		if not mb.intersects(world_box):
			continue
		for p: Vector3 in poses:
			var inv: Transform3D = Transform3D(basis, p + Vector3(0.0, ANKLE * 0.5, 0.0)).affine_inverse()
			var hit: Vector3 = _mesh_in_box(mi, inv, half)
			if hit != Vector3.INF:
				if not seen.has(mi):
					seen[mi] = true
					why.append("seen %s near (%.2f, %.2f, %.2f)%s" % [_path(mi), hit.x, hit.y, hit.z, (" tri %s" % str(_last_tri)) if _list else ""])
				break
	return why


## Walks the player capsule from `from` to `to` (centers; `base_y` the lowest center height, LIFT
## over the sill): straight on, up any walkable floor it meets (a ramp, a flight of stairs: floors
## and ground with an up-facing contact) and down again to base_y after it. Returns [blocker
## ("" when it got through), the poses passed (every ~0.2 m)].
func _walk(space: PhysicsDirectSpaceState3D, from: Vector3, to: Vector3, base_y: float) -> Array:
	var shape: CapsuleShape3D = CapsuleShape3D.new()
	shape.radius = RADIUS
	shape.height = HEIGHT
	var q: PhysicsShapeQueryParameters3D = PhysicsShapeQueryParameters3D.new()
	q.shape = shape
	q.collision_mask = MASK
	var poses: PackedVector3Array = PackedVector3Array()
	var pos: Vector3 = from
	# Stand: lifted out of a floor it starts in (on a ramp), at most RISE_CAP.
	var lifted: float = 0.0
	while true:
		q.transform = Transform3D(Basis.IDENTITY, pos)
		q.motion = Vector3.ZERO
		var hits: Array[Dictionary] = space.intersect_shape(q, 8)
		if hits.is_empty():
			break
		var only_floor: bool = true
		for h: Dictionary in hits:
			var co: CollisionObject3D = h["collider"] as CollisionObject3D
			only_floor = only_floor and co != null and (co.collision_layer & WALKABLE) != 0
		if not only_floor or lifted >= RISE_CAP:
			return ["%s at the start%s" % [_path(hits[0]["collider"] as Node), "" if not only_floor else " (stands over %.2f m up)" % RISE_CAP], poses]
		pos.y += 0.05
		lifted += 0.05
	var dir: Vector3 = Vector3(to.x - from.x, 0.0, to.z - from.z)
	var total: float = dir.length()
	dir /= total
	var done: float = 0.0
	var last_pose: float = -1.0
	var riser: float = 0.0  # rise gained since the capsule last moved on
	for it: int in 400:
		if done - last_pose >= 0.2 or last_pose < 0.0:
			poses.append(pos)
			last_pose = done
		if done >= total - 0.001:
			return ["", poses]
		var step: float = minf(0.2, total - done)
		q.transform = Transform3D(Basis.IDENTITY, pos)
		q.motion = dir * step
		var f: PackedFloat32Array = space.cast_motion(q)
		pos += dir * step * f[0]
		done += step * f[0]
		if step * f[0] > 0.001:
			riser = 0.0
		if f[1] < 1.0:
			q.transform = Transform3D(Basis.IDENTITY, pos + dir * step * f[1])
			q.motion = Vector3.ZERO
			var info: Dictionary = space.get_rest_info(q)
			var co: CollisionObject3D = instance_from_id(int(info.get("collider_id", 0))) as CollisionObject3D if not info.is_empty() else null
			var nrm: Vector3 = info.get("normal", Vector3.ZERO) as Vector3
			if co != null and (co.collision_layer & WALKABLE) != 0 and nrm.y >= WALK_NORMAL_Y:
				if riser + 0.05 > _step_max + 0.001:
					return ["%s at %.2f m (a riser over slide_step_max %.2f)" % [_path(co), done, _step_max], poses]
				if pos.y + 0.05 - base_y > RISE_CAP + 0.001:
					return ["%s at %.2f m (climbs over %.2f m)" % [_path(co), done, RISE_CAP], poses]
				pos.y += 0.05  # up the slope
				riser += 0.05
				continue
			return ["%s at %.2f m" % [_path(co), done], poses]
		# Back down onto the ground (never below base_y).
		if pos.y > base_y + 0.001:
			q.transform = Transform3D(Basis.IDENTITY, pos)
			q.motion = Vector3(0.0, base_y - pos.y, 0.0)
			var g: PackedFloat32Array = space.cast_motion(q)
			pos.y += (base_y - pos.y) * g[0]
	return ["(walk did not finish)", poses]


## The world center of the first triangle of mi lying (partly) inside the box of half extents
## `half` centered at the origin of the frame `inv` maps world points into; Vector3.INF if none.
func _mesh_in_box(mi: MeshInstance3D, inv: Transform3D, half: Vector3) -> Vector3:
	var faces: PackedVector3Array
	if _faces.has(mi):
		faces = _faces[mi] as PackedVector3Array
	else:
		faces = mi.mesh.get_faces()
		_faces[mi] = faces
	var to_box: Transform3D = inv * mi.global_transform
	# The box's bounds in the mesh's own space: a cheap per-triangle reject first.
	var back: Transform3D = to_box.affine_inverse()
	var lb: AABB = AABB(back * (-half), Vector3.ZERO)
	for i: int in 8:
		lb = lb.expand(back * (AABB(-half, half * 2.0).get_endpoint(i)))
	lb = lb.grow(0.001)
	var box: AABB = AABB(-half, half * 2.0)
	for i: int in range(0, faces.size(), 3):
		var p0: Vector3 = faces[i]
		var p1: Vector3 = faces[i + 1]
		var p2: Vector3 = faces[i + 2]
		var tb: AABB = AABB(p0, Vector3.ZERO).expand(p1).expand(p2)
		if not tb.intersects(lb):
			continue
		if tri_box(to_box * p0, to_box * p1, to_box * p2, box):
			_last_tri = [mi.global_transform * p0, mi.global_transform * p1, mi.global_transform * p2]
			return mi.global_transform * ((p0 + p1 + p2) / 3.0)
	return Vector3.INF


## Triangle vs axis-aligned box: a corner inside, an edge through the box, or a box edge through
## the triangle.
static func tri_box(p0: Vector3, p1: Vector3, p2: Vector3, box: AABB) -> bool:
	if box.has_point(p0) or box.has_point(p1) or box.has_point(p2):
		return true
	for e: Array in [[p0, p1], [p1, p2], [p2, p0]]:
		if box.intersects_segment(e[0] as Vector3, e[1] as Vector3):
			return true
	var edges: Array[Array] = [[0, 1], [0, 2], [0, 4], [1, 3], [1, 5], [2, 3], [2, 6], [3, 7], [4, 5], [4, 6], [5, 7], [6, 7]]
	for e: Array in edges:
		var a: Vector3 = box.get_endpoint(e[0] as int)
		var b: Vector3 = box.get_endpoint(e[1] as int)
		if Geometry3D.segment_intersects_triangle(a, b, p0, p1, p2) != null:
			return true
	return false


static func _path(n: Node) -> String:
	if n == null:
		return "?"
	var parts: PackedStringArray = []
	var p: Node = n
	while p != null and not (p.get_parent() is Window) and parts.size() < 5:
		parts.insert(0, String(p.name))
		p = p.get_parent()
	return "/".join(parts)
