extends Node
## Quality audit of every building, rim piece, sign carrier, furniture kit piece and street prop in
## the small arena (quality pass Q1). Every visible mesh is split into its pieces (islands of
## triangles joined by shared vertices: one box, plank, lamp or tuft each), so a floating plank
## inside a building's joined SM_<name> is found like a floating street prop.
##  grounding:   every piece rests on, or is attached to, something that is itself held up: a
##               support graph whose roots touch the arena's collision (floors, ground, walls,
##               furniture boxes); a piece is joined to another it touches within CONTACT (3 cm).
##               Anything not reached from a root floats.
##  solid_look:  every panel a player would read as solid (a slab at most PANEL_THICK thick, over
##               PANEL_LONG long and PANEL_WIDE wide, low enough to walk into) has collision under
##               it, or lies flat against collision (an open door swung back to its wall, a fallen
##               one on the floor). Panels overhead are listed (INFO).
##  resting:     no thin piece lies flat in mid-air (a board, a book, a page with its big face level):
##               grounding joins pieces touching in any direction, so a heap of boards laid over a
##               stairwell passed, held by the stair rail they brushed sideways. Collision holds a
##               flat piece when it is within CONTACT straight under or over it, touches it (a part
##               built into a wall), or is under RESTING_DROP below (a door leaf on its knob). Else
##               pieces must hold it (under, over, or through it, not brushing its edge) about its
##               middle (_balanced: a long board on one end of a stringer tips off), and those
##               pieces must stand themselves: boards stacked on a floating board fall with it.
##  light_source: every Omni/Spot light sits within FIXTURE_NEAR of a fixture piece (emissive, or
##               a lamp, bulb, neon, tube, screen or sign mesh), inside it or on the side it faces,
##               not inside collision, except a lamp post's light in its own lantern (spots
##               grazing their surface: zfight_check).
##  facing:      props and carriers with a front (mailbox, yard sign, monument, bus stop, bench,
##               news box; local -Z) face the nearest road, sidewalk or park path.
## Each section carries a negative (a planted fault it must catch). AUDIT_ONLY=<section> in the
## environment runs one section; AUDIT_ALL=1 prints every failure line; AUDIT_AT=x,y,z prints the
## pieces whose bounds hold that point and what each touches (a debugging aid). AUDIT_ARENA=<res
## path> audits another copy of the small arena (an earlier commit's scene, to bisect a change).
##   tests/tools/run_headless.sh prop_audit_check

const ARENA: String = "res://maps/arena_small_01.tscn"
const L_FLOOR: int = 1
const L_WALL: int = 2
const L_SOLID: int = 16
const L_DOOR: int = 8  ## working doors (DoorSystem): solid leaves
const COLLISION: int = L_FLOOR | L_WALL | L_DOOR | L_SOLID | Motor.L_OPEN | Motor.L_OPEN_FLOOR
## Private layer for the audit's own per-piece bodies.
const L_PIECE: int = 1 << 19
const WELD: float = 1000.0  ## vertices within 1 mm are one
const CONTACT: float = 0.03
## Panels (doors, boards, table tops) are up to PANEL_THICK; blocks (counters, crates, beds) up to
## BLOCK_THICK are held to the same test (Q1 review I4); thicker is building mass, left to grounding.
const PANEL_THICK: float = 0.15
const BLOCK_THICK: float = 1.0
const PANEL_LONG: float = 0.5
const PANEL_WIDE: float = 0.3
## A panel or slab whose bottom is this high over the floor under it is overhead (listed, not gated).
const PANEL_REACH: float = 2.0
## A sample point is backed by collision met along the panel's normal within this past either of
## its faces (coplanar with it or flat behind it); a panel needs BACKED_SHARE of its points backed.
const BACKED_NEAR: float = 0.05
const BACKED_SHARE: float = 0.6
const FIXTURE_NEAR: float = 0.3
const FACING_DEG: float = 60.0
const FIXTURE_WORDS: PackedStringArray = ["lamp", "bulb", "light", "neon", "tube", "glow", "fixture", "sconce", "lantern", "screen", "exit", "globe", "shade", "marquee", "lit", "flame", "candle", "led", "lens", "fridge", "tv"]
## Props with a front, by scene: the local axis their front looks along (the bus stop's open side
## is +Z; the others' fronts, the carriers' readable sides and the mailbox's door, are -Z).
const FRONTED: Dictionary = {
	"res://props/street/bench.tscn": Vector3(0, 0, -1),
	"res://props/street/bench_b.tscn": Vector3(0, 0, -1),
	"res://props/street/bus_stop.tscn": Vector3(0, 0, 1),
	"res://props/street/news_box.tscn": Vector3(0, 0, -1),
	"res://props/buildings/signs/mailbox.tscn": Vector3(0, 0, -1),
	"res://props/buildings/signs/yard.tscn": Vector3(0, 0, -1),
	"res://props/buildings/signs/monument.tscn": Vector3(0, 0, -1),
}

var _failed: int = 0
var _all: bool = OS.get_environment("AUDIT_ALL") == "1"
var _only: String = OS.get_environment("AUDIT_ONLY")
var _arena: Node3D
var _space: PhysicsDirectSpaceState3D
# Pieces: per piece its owner label, world triangles (flat, 3 per tri), vertices, bounds, materials.
var _owner: PackedStringArray = []
var _node: Array[Node] = []
var _tris: Array[PackedVector3Array] = []
var _verts: Array[PackedVector3Array] = []
var _box: Array[AABB] = []
var _mat: Array[Material] = []
var _bodies: Array[RID] = []  # one per batch of pieces (Jolt caps the body count)
var _shapes: Array[RID] = []  # one per piece
var _piece_of: Dictionary = {}  # body RID -> first piece index in that body (shape k = piece first + k)
## Contact queries (_touching) whose piece result filled its cap (GPF fix round 2): a truncated result can drop a
## real neighbor and report a false float, so any is a failure, never a silent miss.
var _capped: int = 0
const COLLISION_CAP: int = 64
## The first ask is small: Godot sizes a result buffer to the cap on every query, so a big first
## cap cost most of the audit's time; a full result is retried at 4x (same hits, found complete).
const PIECE_CAP: int = 256
const PIECE_CAP_MAX: int = 1 << 21  ## a full query is retried at 4x up to this


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):  # PASS lines only on request: printing is slow
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _ready() -> void:
	get_tree().create_timer(600.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	_arena = (load(OS.get_environment("AUDIT_ARENA") if OS.get_environment("AUDIT_ARENA") != "" else ARENA) as PackedScene).instantiate() as Node3D
	add_child(_arena)
	# Night: every tod_* light on (day hides street lamps and windows), so every light is checked.
	var tod := _arena.get_node_or_null(^"TimeOfDay") as ArenaTimeOfDay
	if tod != null:
		tod.use_preset("night")
	for i: int in 4:
		await get_tree().process_frame
		await get_tree().physics_frame
	var t0: int = Time.get_ticks_msec()
	_collect(_arena)
	var meshes: Dictionary = {}
	for n: Node in _node:
		meshes[n] = true
	print("INFO %d pieces from %d meshes (%d ms)" % [_tris.size(), meshes.size(), Time.get_ticks_msec() - t0])
	_make_bodies(0)
	await get_tree().physics_frame
	await get_tree().physics_frame
	_space = _arena.get_world_3d().direct_space_state
	print("INFO bodies ready (%d ms)" % (Time.get_ticks_msec() - t0))
	if OS.get_environment("AUDIT_AT") != "":
		var f: PackedFloat64Array = OS.get_environment("AUDIT_AT").split_floats(",")
		var at: Vector3 = Vector3(f[0], f[1], f[2])
		for i: int in _tris.size():
			if _box[i].grow(0.01).has_point(at):
				var hits: Array = []
				for r: Dictionary in _touching(i, 0.05, L_PIECE | COLLISION):
					hits.append(_hit_piece(r))
				print("AT %d %s box %s verts %d tris %d hits %s" % [i, _owner[i], _box[i], _verts[i].size(), _tris[i].size() / 3, hits])
	if _only == "" or _only == "grounding":
		_grounding()
		await _grounding_negative()
	if _only == "" or _only == "resting":
		_resting()
		await _resting_negative()
	if _only == "" or _only == "solid_look":
		_solid_look()
		await _solid_negative()
	if _only == "" or _only == "light_source":
		_light_source()
		await _light_negative()
	if _only == "" or _only == "facing":
		_facing()
		_facing_negative()
	print("INFO done (%d ms)" % (Time.get_ticks_msec() - t0))
	_check(_capped == 0, "no contact query hit its result cap (%d did)" % _capped)
	_free_bodies()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


# --- pieces ------------------------------------------------------------------------------------

## Every visible mesh (MeshInstance3D, root CSG shape) under root, split into pieces.
func _collect(root: Node) -> void:
	# The horizon ground (ArenaTimeOfDay) is scenery out to the horizon, under the outer ground's
	# edge, with nothing on it: not a prop.
	var tod: Node = root.get_node_or_null(^"TimeOfDay")
	for n: Node in root.find_children("*", "", true, false):
		if tod != null and tod.is_ancestor_of(n):
			continue
		if n is MeshInstance3D:
			var mi: MeshInstance3D = n as MeshInstance3D
			if mi.mesh != null and mi.is_visible_in_tree():
				var mats: Array[Material] = []
				for s: int in mi.mesh.get_surface_count():
					mats.append(mi.get_active_material(s))
				_add_mesh(mi.mesh, mi.global_transform, mi, mats)
		elif n is CSGShape3D:
			var csg: CSGShape3D = n as CSGShape3D
			if csg.is_root_shape() and csg.is_visible_in_tree():
				var parts: Array = csg.get_meshes()
				if parts.size() >= 2 and parts[1] is Mesh:
					var cm: Mesh = parts[1] as Mesh
					var mats: Array[Material] = []
					for s: int in cm.get_surface_count():
						mats.append(cm.surface_get_material(s))
					_add_mesh(cm, csg.global_transform * (parts[0] as Transform3D), csg, mats)


func _label(n: Node) -> String:
	return String(_arena.get_path_to(n)) if _arena.is_ancestor_of(n) else String(n.name)


## Splits a mesh (all surfaces together) into islands of triangles sharing welded vertices.
func _add_mesh(mesh: Mesh, xf: Transform3D, node: Node, mats: Array[Material]) -> void:
	var pos: PackedVector3Array = PackedVector3Array()
	var tri_v: PackedInt32Array = PackedInt32Array()  # welded vertex ids, 3 per triangle
	var tri_s: PackedInt32Array = PackedInt32Array()  # surface per triangle
	var weld: Dictionary = {}
	for s: int in mesh.get_surface_count():
		var arrays: Array = mesh.surface_get_arrays(s)
		if arrays.is_empty():
			continue
		var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array
		var idx: PackedInt32Array = arrays[Mesh.ARRAY_INDEX] as PackedInt32Array if arrays[Mesh.ARRAY_INDEX] != null else PackedInt32Array()
		var ids: PackedInt32Array = PackedInt32Array()
		ids.resize(verts.size())
		for k: int in verts.size():
			var w: Vector3 = xf * verts[k]
			var key: Vector3i = Vector3i(roundi(w.x * WELD), roundi(w.y * WELD), roundi(w.z * WELD))
			var id: int = int(weld.get(key, -1))
			if id < 0:
				id = pos.size()
				weld[key] = id
				pos.append(w)
			ids[k] = id
		var count: int = idx.size() if not idx.is_empty() else verts.size()
		for t: int in range(0, count - 2, 3):
			var a: int = ids[idx[t] if not idx.is_empty() else t]
			var b: int = ids[idx[t + 1] if not idx.is_empty() else t + 1]
			var c: int = ids[idx[t + 2] if not idx.is_empty() else t + 2]
			if a == b or b == c or a == c:
				continue
			tri_v.append_array([a, b, c])
			tri_s.append(s)
	# Union-find over welded vertices.
	var parent: PackedInt32Array = PackedInt32Array()
	parent.resize(pos.size())
	for k: int in pos.size():
		parent[k] = k
	for t: int in range(0, tri_v.size(), 3):
		_union(parent, tri_v[t], tri_v[t + 1])
		_union(parent, tri_v[t], tri_v[t + 2])
	var island_of: Dictionary = {}
	for t: int in range(0, tri_v.size(), 3):
		var r: int = _find(parent, tri_v[t])
		var pi: int = int(island_of.get(r, -1))
		if pi < 0:
			pi = _tris.size()
			island_of[r] = pi
			_owner.append(_label(node))
			_node.append(node)
			_tris.append(PackedVector3Array())
			_verts.append(PackedVector3Array())
			_box.append(AABB(pos[tri_v[t]], Vector3.ZERO))
			var s: int = tri_s[t / 3]
			_mat.append(mats[s] if s < mats.size() else null)
		# An island can mix materials (a lit recess welded to its frame): an emissive one names
		# the piece, so the light behind it finds its fixture.
		var ms: int = tri_s[t / 3]
		if ms < mats.size() and mats[ms] is BaseMaterial3D and (mats[ms] as BaseMaterial3D).emission_enabled:
			_mat[pi] = mats[ms]
		var tl: PackedVector3Array = _tris[pi]
		for k: int in 3:
			var p: Vector3 = pos[tri_v[t + k]]
			tl.append(p)
			_box[pi] = _box[pi].expand(p)
		_tris[pi] = tl
	# Unique vertices per island.
	var seen: Dictionary = {}
	for k: int in pos.size():
		var r: int = _find(parent, k)
		if island_of.has(r):
			var pi: int = int(island_of[r])
			var vl: PackedVector3Array = _verts[pi]
			vl.append(pos[k])
			_verts[pi] = vl
	seen.clear()


func _find(parent: PackedInt32Array, k: int) -> int:
	var r: int = k
	while parent[r] != r:
		r = parent[r]
	var c: int = k
	while parent[c] != r:
		var nx: int = parent[c]
		parent[c] = r
		c = nx
	return r


func _union(parent: PackedInt32Array, a: int, b: int) -> void:
	var ra: int = _find(parent, a)
	var rb: int = _find(parent, b)
	if ra != rb:
		parent[ra] = rb


## Static trimesh shapes for the pieces from index `from` on, PIECES_PER_BODY to a body, on
## L_PIECE only.
const PIECES_PER_BODY: int = 64


func _make_bodies(from: int) -> void:
	_forget_pieces()
	var space: RID = _arena.get_world_3d().space
	var body: RID = RID()
	for i: int in range(from, _tris.size()):
		var shape: RID = PhysicsServer3D.concave_polygon_shape_create()
		PhysicsServer3D.shape_set_data(shape, {"faces": _tris[i], "backface_collision": true})
		_shapes.append(shape)
		if not body.is_valid() or (i - from) % PIECES_PER_BODY == 0:
			body = PhysicsServer3D.body_create()
			PhysicsServer3D.body_set_mode(body, PhysicsServer3D.BODY_MODE_STATIC)
			PhysicsServer3D.body_set_collision_layer(body, L_PIECE)
			PhysicsServer3D.body_set_collision_mask(body, 0)
			PhysicsServer3D.body_set_space(body, space)
			_bodies.append(body)
			_piece_of[body] = i
		PhysicsServer3D.body_add_shape(body, shape)


## The piece a query hit stands for, or -1 for a real collision body.
func _hit_piece(r: Dictionary) -> int:
	var rid: RID = r["rid"] as RID
	if not _piece_of.has(rid):
		return -1
	return int(_piece_of[rid]) + int(r["shape"])


func _free_bodies() -> void:
	for b: RID in _bodies:
		PhysicsServer3D.free_rid(b)
	for s: RID in _shapes:
		PhysicsServer3D.free_rid(s)
	_bodies.clear()
	_shapes.clear()


## A convex query shape round a piece's vertices (flat pieces padded 1 mm both ways).
func _query_shape(i: int) -> ConvexPolygonShape3D:
	var pts: PackedVector3Array = _verts[i].duplicate()
	var b: AABB = _box[i]
	if b.size.x < 0.002 or b.size.y < 0.002 or b.size.z < 0.002 or pts.size() < 4:
		var n: Vector3 = _normal(i)
		var extra: PackedVector3Array = PackedVector3Array()
		for p: Vector3 in pts:
			extra.append(p + n * 0.001)
			extra.append(p - n * 0.001)
		pts = extra
	var sh: ConvexPolygonShape3D = ConvexPolygonShape3D.new()
	sh.points = pts
	sh.margin = 0.0
	return sh


## The piece's largest triangle's normal (front side, Godot's clockwise winding).
func _normal(i: int) -> Vector3:
	var t: PackedVector3Array = _tris[i]
	var best: float = -1.0
	var n: Vector3 = Vector3.UP
	for k: int in range(0, t.size(), 3):
		var cr: Vector3 = (t[k + 1] - t[k]).cross(t[k + 2] - t[k])
		if cr.length() > best:
			best = cr.length()
			n = -cr.normalized()
	return n


## Pieces (indices) and whether any collision body is within `gap` of piece i.
func _touching(i: int, gap: float, mask: int) -> Array:
	var q: PhysicsShapeQueryParameters3D = PhysicsShapeQueryParameters3D.new()
	q.shape = _query_shape(i)
	q.margin = gap
	q.collide_with_areas = false
	# Jolt reports a hit per triangle of a trimesh: one big neighboring piece can fill any result
	# cap. Real collision is asked apart (never starved by the pieces), and the pieces with a cap
	# far over any piece's triangle count, then one hit kept per piece.
	var out: Array = []
	if mask & COLLISION:
		q.collision_mask = mask & COLLISION
		# (Truncation is harmless here: any one collision hit is all a caller reads.)
		out.append_array(_space.intersect_shape(q, COLLISION_CAP))
	if mask & L_PIECE:
		q.collision_mask = L_PIECE
		var seen: Dictionary = {}
		# (GPF fix round 1: 8192 starved the arcade's window boards -- three joined neighbors of
		# about 3000 triangles each -- once the broadphase order shifted.)
		var cap: int = PIECE_CAP
		var hits: Array[Dictionary] = _space.intersect_shape(q, cap)
		while hits.size() >= cap and cap < PIECE_CAP_MAX:  # a full result may be truncated: ask again, wider
			cap *= 4
			hits = _space.intersect_shape(q, cap)
		if hits.size() >= cap and gap <= 0.05:  # a contact query (_gap's wider report brackets only word the report)
			_capped += 1
			print("FAIL contact query for piece %d (%s) filled its piece cap %d: result truncated" % [i, _owner[i], cap])
		for r: Dictionary in hits:
			var j: int = _hit_piece(r)
			if not seen.has(j):
				seen[j] = true
				out.append(r)
	return out


# --- grounding ---------------------------------------------------------------------------------

func _grounding() -> void:
	var t0: int = Time.get_ticks_msec()
	var n: int = _tris.size()
	var grounded: PackedByteArray = PackedByteArray()
	grounded.resize(n)
	var links: Array[PackedInt32Array] = []
	links.resize(n)
	var queue: PackedInt32Array = PackedInt32Array()
	var roots: int = 0
	for i: int in n:
		var lk: PackedInt32Array = PackedInt32Array()
		var on_col: bool = false
		for r: Dictionary in _touching(i, CONTACT, L_PIECE | COLLISION):
			var j: int = _hit_piece(r)
			if j >= 0:
				if j != i:
					lk.append(j)
			else:
				on_col = true
		links[i] = lk
		# A root is a piece that IS the visible face of collision (a floor, a wall shell, a prop
		# drawn over its own hull), not one that merely touches some: invisible collision (a
		# clutter box, a hull bigger than its mesh) holds nothing up by itself (Q1 review I2).
		if on_col and _hugs(i):
			grounded[i] = 1
			queue.append(i)
			roots += 1
	# Contact is symmetric: join both ways, then spread from the roots.
	var back: Array[PackedInt32Array] = []
	back.resize(n)
	for i: int in n:
		back[i] = PackedInt32Array()
	for i: int in n:
		for j: int in links[i]:
			back[j].append(i)
	var head: int = 0
	while head < queue.size():
		var i: int = queue[head]
		head += 1
		for lst: PackedInt32Array in [links[i], back[i]]:
			for j: int in lst:
				if grounded[j] == 0:
					grounded[j] = 1
					queue.append(j)
	var floating: Array[int] = []
	for i: int in n:
		if grounded[i] == 0 and not _is_leaf(i):
			floating.append(i)
	_grounded = grounded
	print("INFO grounding: %d pieces, %d roots on collision, %d held up (%d ms)" % [n, roots, n - floating.size(), Time.get_ticks_msec() - t0])
	_report("grounding", floating, func(i: int) -> String:
		return "%s piece at %s (%s, %s) floats: touches nothing held up within %.0f cm (nearest held-up thing %s)" % [_owner[i], _box[i].get_center().snapped(Vector3(0.01, 0.01, 0.01)), _box[i].size.snapped(Vector3(0.01, 0.01, 0.01)), _mat_name(i), CONTACT * 100.0, _gap(i, grounded)])


## Per piece, 1 when _grounding found it held up.
var _grounded: PackedByteArray = PackedByteArray()
## Up to this many of a piece's vertices are sampled by _hugs.
const HUG_SAMPLES: int = 24
## Share of the sampled vertices that must lie on (within CONTACT of) collision.
const HUG_SHARE: float = 0.9


## True when piece i lies on collision all over (its sampled vertices within CONTACT of it): the
## visible surface of that collision.
func _hugs(i: int) -> bool:
	var vs: PackedVector3Array = _verts[i]
	var step: int = maxi(1, vs.size() / HUG_SAMPLES)
	var sphere: SphereShape3D = SphereShape3D.new()
	sphere.radius = CONTACT
	var q: PhysicsShapeQueryParameters3D = PhysicsShapeQueryParameters3D.new()
	q.shape = sphere
	q.collision_mask = COLLISION
	var on: int = 0
	var all: int = 0
	for k: int in range(0, vs.size(), step):
		all += 1
		q.transform = Transform3D(Basis.IDENTITY, vs[k])
		if not _space.intersect_shape(q, 1).is_empty():
			on += 1
	return all > 0 and float(on) >= HUG_SHARE * float(all)


func _mat_name(i: int) -> String:
	var m: Material = _mat[i]
	if m == null:
		return "no material"
	return m.resource_path.get_file() if m.resource_path != "" else m.resource_name


## How far piece i is from the nearest held-up piece or collision: a bracket, for the report.
func _gap(i: int, grounded: PackedByteArray) -> String:
	for g: float in [0.06, 0.1, 0.2, 0.5, 1.0, 3.0]:
		for r: Dictionary in _touching(i, g, L_PIECE | COLLISION):
			var j: int = _hit_piece(r)
			if j < 0 or (j != i and j < grounded.size() and grounded[j] == 1):
				return "within %.2f m" % g
	return "over 3 m"


## Prints the failures grouped by owner (one line per owner unless AUDIT_ALL), then the gate.
func _report(section: String, bad: Array[int], line: Callable) -> void:
	var by_owner: Dictionary = {}
	for i: int in bad:
		var k: String = _owner[i]
		if not by_owner.has(k):
			by_owner[k] = []
		(by_owner[k] as Array).append(i)
	for k: String in by_owner:
		var lst: Array = by_owner[k]
		if _all:
			for i: int in lst:
				print("HIT %s: %s" % [section, line.call(i)])
		else:
			print("HIT %s: %s%s" % [section, line.call(int(lst[0])), "" if lst.size() == 1 else " (+%d more on this mesh)" % (lst.size() - 1)])
	_check(bad.is_empty(), "%s: %d failing pieces on %d meshes" % [section, bad.size(), by_owner.size()])


## A piece this thin, at least this long, its big face within RESTING_LEVEL of level, lies flat.
const RESTING_THICK: float = 0.06
const RESTING_LONG: float = 0.15
const RESTING_WIDE: float = 0.1  ## narrower is a bar or rail (fixed at its ends), not a board laid down
const RESTING_LEVEL: float = 0.95
## A flat piece with nothing under it fails only this far over the collision below it.
const RESTING_DROP: float = 0.25
## A holding piece's vertex must lie at least this far inside the flat piece's footprint.
const RESTING_RIM: float = 0.02
## Holds must reach a flat piece's middle, or both sides of it, within this share of its half size.
const RESTING_BALANCE: float = 0.25
## A flat piece this many times longer than wide must be held about its middle along its length.
const RESTING_LONGISH: float = 1.5
## Flaps of open cardboard boxes stick out level from the fold that holds them, and the boxes have no
## collision (small props). Grounding still checks that they touch something held up.
const FLAPPED: PackedStringArray = ["SM_cardboard_pile"]


func _resting() -> void:
	var ids: Array[int] = []
	for i: int in _tris.size():
		if _lies_flat(i):
			ids.append(i)
	var air: Dictionary = _in_air(ids)
	var bad: Array[int] = []
	for i: int in air:
		bad.append(i)
	bad.sort()
	print("INFO resting: %d flat pieces checked" % ids.size())
	_report("resting", bad, func(i: int) -> String:
		return "%s piece at %s (%s, %s) lies flat in mid-air: no collision under, over or touching it, and what holds it holds one side only or is itself in mid-air, %.2f m over the collision below" % [_owner[i], _box[i].get_center().snapped(Vector3(0.01, 0.01, 0.01)), _box[i].size.snapped(Vector3(0.01, 0.01, 0.01)), _mat_name(i), _drop_below(i)])


func _lies_flat(i: int) -> bool:
	if _is_leaf(i) or FLAPPED.has(_owner[i].get_file()):
		return false
	var d: Array = _dims(i)
	return absf((d[3] as Vector3).y) >= RESTING_LEVEL and float(d[0]) <= RESTING_THICK and float(d[1]) >= RESTING_LONG and float(d[2]) >= RESTING_WIDE


## Which of the flat pieces ids lie in mid-air. Collision holds a piece outright (see _supports);
## a piece that is not flat (a desk's legs, a bracket, a stair stringer) counts as standing. From
## those, a flat piece stands when the holds of standing pieces balance it (_balanced), and so on
## until nothing changes: boards stacked on a floating board, or holding each other up, all fall.
func _in_air(ids: Array[int]) -> Dictionary:
	var flat: Dictionary = {}
	for i: int in ids:
		flat[i] = true
	var held: Dictionary = {}
	var sup: Dictionary = {}
	for i: int in ids:
		var s: Dictionary = _supports(i)
		if s.has(-1):
			held[i] = true
		else:
			sup[i] = s
	var changed: bool = true
	while changed:
		changed = false
		for i: int in sup:
			if held.has(i):
				continue
			var spots: PackedVector2Array = PackedVector2Array()
			for j: int in sup[i] as Dictionary:
				if not flat.has(j) or held.has(j):
					spots.append_array((sup[i] as Dictionary)[j] as PackedVector2Array)
			if _balanced(i, spots):
				held[i] = true
				changed = true
	var air: Dictionary = {}
	for i: int in ids:
		if not held.has(i):
			air[i] = true
	return air


## True when holds at spots (in piece i's frame, see _footprint) keep it up: they reach its middle,
## or lie on both sides of it, within RESTING_BALANCE of its half size, along its length when it is
## long (RESTING_LONGISH times its width: a board on a post at one end, or across a stair stringer
## at one end, tips off; a catwalk held along its back edge does not), else along either axis (a
## seat on its frame, a nest on a sign).
func _balanced(i: int, spots: PackedVector2Array) -> bool:
	if spots.is_empty():
		return false
	var fp: Array = _footprint(i)
	var lo: Vector2 = fp[2]
	var hi: Vector2 = fp[3]
	var mid: Vector2 = (lo + hi) * 0.5
	var tol: Vector2 = (hi - lo) * 0.5 * RESTING_BALANCE
	var a: Vector2 = Vector2(INF, INF)
	var b: Vector2 = -a
	for q: Vector2 in spots:
		a = a.min(q - mid)
		b = b.max(q - mid)
	var on_x: bool = a.x <= tol.x and b.x >= -tol.x
	var on_y: bool = a.y <= tol.y and b.y >= -tol.y
	var size: Vector2 = hi - lo
	if size.x >= size.y * RESTING_LONGISH:
		return on_x
	if size.y >= size.x * RESTING_LONGISH:
		return on_y
	return on_x or on_y


## [u, v, lo, hi]: flat piece i's two face axes and the corners of its footprint along them.
func _footprint(i: int) -> Array:
	var fr: Array = _frame(i)
	var u: Vector3 = fr[1]
	var v: Vector3 = fr[2]
	var lo: Vector2 = Vector2(INF, INF)
	var hi: Vector2 = -lo
	for w: Vector3 in _verts[i]:
		var q: Vector2 = Vector2(w.dot(u), w.dot(v))
		lo = lo.min(q)
		hi = hi.max(q)
	return [u, v, lo, hi]


## What holds flat piece i up: {-1: []} when collision does (it lies within CONTACT over or under
## it, touches it, or is under RESTING_DROP below it), else {piece: the spots (in i's frame, see
## _footprint) where it holds i}: the pieces met within CONTACT straight down or up from i's
## underside or top, and the pieces _holds says hold it. Empty: nothing does.
func _supports(i: int) -> Dictionary:
	var out: Dictionary = {}
	var fp: Array = _footprint(i)
	var u: Vector3 = fp[0]
	var v: Vector3 = fp[1]
	for dir: float in [-1.0, 1.0]:
		var met: Dictionary = _rays_meet(i, dir)
		if met.has(-1):
			return {-1: PackedVector2Array()}
		for j: int in met:
			var got: PackedVector2Array = out.get(j, PackedVector2Array())
			for p: Vector3 in met[j] as PackedVector3Array:
				got.append(Vector2(p.dot(u), p.dot(v)))
			out[j] = got
	if _drop_below(i) <= RESTING_DROP:
		return {-1: PackedVector2Array()}
	for r: Dictionary in _touching(i, CONTACT, COLLISION):
		if _hit_piece(r) < 0:
			return {-1: PackedVector2Array()}
	var lo: Vector2 = fp[2]
	var hi: Vector2 = fp[3]
	var rim: Vector2 = Vector2(minf(RESTING_RIM, (hi.x - lo.x) * 0.25), minf(RESTING_RIM, (hi.y - lo.y) * 0.25))
	var bot: float = _box[i].position.y
	var top: float = _box[i].end.y
	var mid: Vector3 = _box[i].get_center()
	var a: Vector2 = lo + rim
	var b: Vector2 = hi - rim
	var spots: Array[Vector2] = [(lo + hi) * 0.5, a, b, Vector2(a.x, b.y), Vector2(b.x, a.y)]
	var n: Vector3 = u.cross(v).normalized()
	for r: Dictionary in _touching(i, CONTACT, L_PIECE):
		var j: int = _hit_piece(r)
		if j < 0 or j == i:
			continue
		var at: PackedVector2Array = _holds(j, u, v, n, lo, hi, rim, spots, bot, top, mid)
		if at.is_empty():
			continue
		var got: PackedVector2Array = out.get(j, PackedVector2Array())
		got.append_array(at)
		out[j] = got
	return out


## Where piece j, touching flat piece i, holds it from under or over (in i's frame): its vertices
## within CONTACT of i's underside or top and inside i's footprint, RESTING_RIM in from its rim (a
## desk top's legs, a light's hanging rods); the spots, i's middle and four inset corners, where a
## vertical segment through i crosses j within CONTACT (a tube pressed into its fitting, a board
## lying across another); and j's middle when it passes through i (spans it top to bottom with its
## middle inside i's footprint: a bin inside its band, a pole through a bracket). A piece brushing
## i's edge (a stair rail past a board's end) holds nowhere.
func _holds(j: int, u: Vector3, v: Vector3, n: Vector3, lo: Vector2, hi: Vector2, rim: Vector2, spots: Array[Vector2], bot: float, top: float, mid: Vector3) -> PackedVector2Array:
	var out: PackedVector2Array = PackedVector2Array()
	var jb: AABB = _box[j]
	var jc: Vector2 = Vector2(jb.get_center().dot(u), jb.get_center().dot(v))
	if jb.position.y < bot - CONTACT and jb.end.y > top + CONTACT and jc.x > lo.x and jc.x < hi.x and jc.y > lo.y and jc.y < hi.y:
		out.append(jc)
	for q: Vector2 in spots:
		var pt: Vector3 = u * q.x + v * q.y + n * mid.dot(n)
		if _segment_hits(j, Vector3(pt.x, top + CONTACT, pt.z), Vector3(pt.x, bot - CONTACT, pt.z)):
			out.append(q)
	for w: Vector3 in _verts[j]:
		if absf(w.y - bot) > CONTACT and absf(w.y - top) > CONTACT:
			continue
		var q: Vector2 = Vector2(w.dot(u), w.dot(v))
		if q.x > lo.x + rim.x and q.x < hi.x - rim.x and q.y > lo.y + rim.y and q.y < hi.y - rim.y:
			out.append(q)
	return out


## What rays from piece i's underside (dir -1: its lowest vertices and its middle) or top (dir 1),
## straight down (up) within CONTACT, meet: {piece (-1 for collision): the ray starts that met it}.
func _rays_meet(i: int, dir: float) -> Dictionary:
	var out: Dictionary = {}
	var b: AABB = _box[i]
	var face: float = b.position.y if dir < 0.0 else b.end.y
	var pts: PackedVector3Array = PackedVector3Array([Vector3(b.get_center().x, face, b.get_center().z)])
	for v: Vector3 in _verts[i]:
		if absf(v.y - face) < 0.003:
			pts.append(v)
	for p: Vector3 in pts:
		var from: Vector3 = p + Vector3(0.0, dir * 0.001, 0.0)
		var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(from, from + Vector3(0.0, dir * CONTACT, 0.0), COLLISION | L_PIECE)
		q.hit_back_faces = true
		var r: Dictionary = _space.intersect_ray(q)
		if r.is_empty():
			continue
		var j: int = _hit_piece(r)
		if j == i:
			continue
		var got: PackedVector3Array = out.get(j, PackedVector3Array())
		got.append(p)
		out[j] = got
	return out


## How far below piece i's middle underside the first collision is (INF over nothing).
func _drop_below(i: int) -> float:
	var b: AABB = _box[i]
	var p: Vector3 = Vector3(b.get_center().x, b.position.y - 0.001, b.get_center().z)
	var r: Dictionary = _space.intersect_ray(PhysicsRayQueryParameters3D.create(p, p - Vector3(0.0, 60.0, 0.0), COLLISION))
	return p.y - (r["position"] as Vector3).y if not r.is_empty() else INF


## Negative: a 1 m board held level 1 m up by brushing a post's side (the stairwell boards' fault)
## lies in mid-air; the same board on the ground does not; nor does one 5 cm up on a 5 cm block.
func _resting_negative() -> void:
	var start: int = _tris.size()
	var probe: Node3D = Node3D.new()
	probe.name = "AuditRestingNegative"
	_arena.add_child(probe)
	var board: Vector3 = Vector3(1.0, 0.02, 0.2)
	var post: Vector3 = Vector3(0.1, 1.0, 0.1)
	# 0 brushing a post, 1 on the ground, 2 on a 5 cm block, 3 on a post at one end, 4 on posts at
	# both ends, 5 stacked on board 0; then the post, block and posts they need.
	for spec: Array in [[Vector3(-21.44, 1.0, 4.0), board], [Vector3(-22.0, 0.012, 6.0), board], [Vector3(-22.0, 0.061, 7.0), board],
			[Vector3(-23.55, 1.01, 4.0), board], [Vector3(-25.55, 1.01, 4.0), board], [Vector3(-21.44, 1.02, 4.0), board],
			[Vector3(-22.0, 1.0, 4.0), Vector3(0.1, 2.0, 0.1)], [Vector3(-22.0, 0.025, 7.0), Vector3(0.1, 0.05, 0.1)],
			[Vector3(-24.0, 0.5, 4.0), post], [Vector3(-26.0, 0.5, 4.0), post], [Vector3(-25.1, 0.5, 4.0), post]]:
		var mi: MeshInstance3D = MeshInstance3D.new()
		var bm: BoxMesh = BoxMesh.new()
		bm.size = spec[1]
		mi.mesh = bm
		probe.add_child(mi)
		mi.global_position = spec[0]
		_add_mesh(bm, mi.global_transform, mi, [] as Array[Material])
	_make_bodies(start)
	await get_tree().physics_frame
	var ids: Array[int] = []
	for k: int in 6:
		if _lies_flat(start + k):
			ids.append(start + k)
	var air: Dictionary = _in_air(ids)
	var got: Array[bool] = []
	for k: int in 6:
		got.append(ids.has(start + k) and air.has(start + k))
	var want: Array[bool] = [true, false, false, true, false, true]
	_check(got == want, "resting negative: in mid-air (want %s, got %s) for a board 1 m up brushing a post, on the ground, on a 5 cm block, on a post at one end, on posts at both ends, stacked on the first" % [want, got])
	_drop_from(start)
	probe.queue_free()


## Negative: a crate hung in mid-air over the park must float; the same crate on the ground must
## not; a crate 2 m up resting against invisible collision (a box body with no mesh) is no root
## and floats too (Q1 review I2).
func _grounding_negative() -> void:
	var start: int = _tris.size()
	var probe: Node3D = Node3D.new()
	probe.name = "AuditNegative"
	_arena.add_child(probe)
	var wall: StaticBody3D = StaticBody3D.new()
	wall.collision_layer = L_SOLID
	var ws: CollisionShape3D = CollisionShape3D.new()
	var wb: BoxShape3D = BoxShape3D.new()
	wb.size = Vector3(0.2, 3.0, 2.0)
	ws.shape = wb
	wall.add_child(ws)
	probe.add_child(wall)
	wall.global_position = Vector3(-20.0, 1.5, 8.0)
	for p: Vector3 in [Vector3(-20.0, 3.0, 4.0), Vector3(-20.0, 0.25, 4.0), Vector3(-19.65, 2.0, 8.0)]:
		var mi: MeshInstance3D = MeshInstance3D.new()
		var bm: BoxMesh = BoxMesh.new()
		bm.size = Vector3(0.5, 0.5, 0.5)
		mi.mesh = bm
		probe.add_child(mi)
		mi.global_position = p
	for c: Node in probe.get_children():
		if c is MeshInstance3D:
			var mi: MeshInstance3D = c as MeshInstance3D
			_add_mesh(mi.mesh, mi.global_transform, mi, [] as Array[Material])
	_make_bodies(start)
	await get_tree().physics_frame
	var air: bool = true
	for r: Dictionary in _touching(start, CONTACT, COLLISION | L_PIECE):
		air = air and _hit_piece(r) == start
	# On the ground: touches a held-up piece (the visible ground), so it is held up in turn.
	var ground: bool = false
	for r: Dictionary in _touching(start + 1, CONTACT, L_PIECE):
		var j: int = _hit_piece(r)
		ground = ground or (j >= 0 and j < _grounded.size() and _grounded[j] == 1)
	# Beside the bare collision: touches it, but does not hug it and touches no piece.
	var col: bool = false
	var pieces: bool = false
	for r: Dictionary in _touching(start + 2, CONTACT, L_PIECE | COLLISION):
		var j: int = _hit_piece(r)
		col = col or j < 0
		pieces = pieces or (j >= 0 and j != start + 2)
	var masked: bool = col and not pieces and not _hugs(start + 2)
	_check(air and ground and masked, "grounding negative: a crate 3 m up touches nothing (%s), the same crate on the ground rests on held-up ground (%s), a crate against bare collision is no root (%s)" % [air, ground, masked])
	_drop_from(start)
	probe.queue_free()


## Drops the pieces from `start` on (a negative's), with their bodies (made in their own batch).
func _drop_from(start: int) -> void:
	_forget_pieces()
	for k: int in range(_bodies.size() - 1, -1, -1):
		if int(_piece_of[_bodies[k]]) < start:
			break
		_piece_of.erase(_bodies[k])
		PhysicsServer3D.free_rid(_bodies[k])
		_bodies.remove_at(k)
	for i: int in range(start, _shapes.size()):
		PhysicsServer3D.free_rid(_shapes[i])
	_shapes.resize(start)
	_tris.resize(start)
	_verts.resize(start)
	_box.resize(start)
	_mat.resize(start)
	_owner.resize(start)
	_node.resize(start)


# --- solid_look --------------------------------------------------------------------------------

## [normal, u, v] of a piece's largest triangle: u along whichever of its edges gives the piece the
## smallest face (a box face's triangle is half a quad, and framing by the quad's diagonal set the
## sample grid off the panel; a long channel or angle has no square-cornered triangle at all, so its
## shortest edge runs aslant and made a 12 cm bar read as a 1 m wide panel), v across it.
func _frame(i: int) -> Array:
	if not _frames.has(i):
		_frames[i] = _find_frame(i)
	return _frames[i]


func _find_frame(i: int) -> Array:
	var t: PackedVector3Array = _tris[i]
	var best: float = -1.0
	var n: Vector3 = Vector3.UP
	var u: Vector3 = Vector3.RIGHT
	var edges: PackedVector3Array = PackedVector3Array()
	for k: int in range(0, t.size(), 3):
		var cr: Vector3 = (t[k + 1] - t[k]).cross(t[k + 2] - t[k])
		if cr.length() > best:
			best = cr.length()
			n = cr.normalized()
			edges = PackedVector3Array([t[k + 1] - t[k], t[k + 2] - t[k + 1], t[k] - t[k + 2]])
	var least: float = INF
	for e: Vector3 in edges:
		var a: Vector3 = e.normalized()
		var b: Vector3 = n.cross(a)
		var lo: Vector2 = Vector2(INF, INF)
		var hi: Vector2 = -lo
		for p: Vector3 in _verts[i]:
			var q: Vector2 = Vector2(p.dot(a), p.dot(b))
			lo = lo.min(q)
			hi = hi.max(q)
		var area: float = (hi.x - lo.x) * (hi.y - lo.y)
		if area < least * 0.999:
			least = area
			u = a
	return [n, u, n.cross(u).normalized()]


## [thickness, length, width, normal] of a piece: thickness along its largest face's normal, the
## other two along that face's edges (see _frame).
func _dims(i: int) -> Array:
	var fr: Array = _frame(i)
	var n: Vector3 = fr[0]
	var u: Vector3 = fr[1]
	var v: Vector3 = fr[2]
	var lo: Vector3 = Vector3(INF, INF, INF)
	var hi: Vector3 = -lo
	for p: Vector3 in _verts[i]:
		var q: Vector3 = Vector3(p.dot(n), p.dot(u), p.dot(v))
		lo = lo.min(q)
		hi = hi.max(q)
	var s: Vector3 = hi - lo
	return [s.x, maxf(s.y, s.z), minf(s.y, s.z), n]


## Caches over the pieces, dropped whenever pieces are added or dropped: a 2 m cell grid of piece
## boxes (cell -> piece indices) and each piece's own backing (_backed_share(j, false)).
const GRID_CELL: float = 2.0
var _grid: Dictionary = {}
var _direct_backed: Dictionary = {}
var _frames: Dictionary = {}


func _forget_pieces() -> void:
	_grid = {}
	_direct_backed = {}
	_frames = {}


func _cells(b: AABB) -> Array[Vector3i]:
	var lo: Vector3i = Vector3i((b.position / GRID_CELL).floor())
	var hi: Vector3i = Vector3i((b.end / GRID_CELL).floor())
	var out: Array[Vector3i] = []
	for x: int in range(lo.x, hi.x + 1):
		for y: int in range(lo.y, hi.y + 1):
			for z: int in range(lo.z, hi.z + 1):
				out.append(Vector3i(x, y, z))
	return out


## Pieces whose boxes meet `b`, ascending.
func _pieces_near(b: AABB) -> PackedInt32Array:
	if _grid.is_empty():
		for j: int in _tris.size():
			for c: Vector3i in _cells(_box[j]):
				if not _grid.has(c):
					_grid[c] = []  # an Array, not a packed one: a packed array read out of the Dictionary is a copy
				(_grid[c] as Array).append(j)
	var seen: Dictionary = {}
	for c: Vector3i in _cells(b):
		for j: int in _grid.get(c, []) as Array:
			if _box[j].intersects(b):
				seen[j] = true
	var out: PackedInt32Array = PackedInt32Array(seen.keys())
	out.sort()
	return out


## Share of a panel's sample points (a 5 x 5 grid over its face, on its mid-plane) with collision
## within BACKED_NEAR.
func _backed_share(i: int, via_pieces: bool = true) -> float:
	var pts: PackedVector3Array = _panel_grid(i)
	# Backing is collision in the panel's own plane or flat behind it: a ray along the normal
	# through each sample point, from BACKED_NEAR past one face to BACKED_NEAR past the other, must
	# meet it. No sphere round the point: that let a door hovering 10-15 cm off a wall pass (Q1
	# review I4). Rays both ways, from inside too: a one-sided trimesh (-colonly) is met only by a
	# ray crossing its front, and a hull round the panel only from inside.
	var d: Array = _dims(i)
	var n: Vector3 = d[3]
	var reach: float = float(d[0]) * 0.5 + BACKED_NEAR
	var hit: int = 0
	var open: PackedVector3Array = PackedVector3Array()
	for p: Vector3 in pts:
		var backed: bool = false
		for s: float in [1.0, -1.0]:
			if backed:
				break
			var rq: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(p + n * s * reach, p - n * s * reach, COLLISION)
			rq.hit_back_faces = true
			rq.hit_from_inside = true
			backed = not _space.intersect_ray(rq).is_empty()
		if backed:
			hit += 1
		else:
			open.append(p)
	if not via_pieces or float(hit) / float(pts.size()) >= BACKED_SHARE:
		return float(hit) / float(pts.size())
	# A card laid flush on a piece that is itself backed (a poster on its board, grime on a pane)
	# is backed through it, one level deep.
	var reach_box: AABB = _box[i].grow(reach)
	var under: Array[int] = []
	for j: int in _pieces_near(reach_box):
		if j == i or _box[j].get_volume() <= 0.0:
			continue
		if not _direct_backed.has(j):
			_direct_backed[j] = _backed_share(j, false)
		if float(_direct_backed[j]) >= BACKED_SHARE:
			under.append(j)
	for p: Vector3 in open:
		for j: int in under:
			if _segment_hits(j, p + n * reach, p - n * reach):
				hit += 1
				break
	return float(hit) / float(pts.size())


## True when the segment a-b crosses one of piece j's triangles.
func _segment_hits(j: int, a: Vector3, b: Vector3) -> bool:
	if not _box[j].grow(0.001).intersects(AABB(a, Vector3.ZERO).expand(b)):
		return false
	var t: PackedVector3Array = _tris[j]
	for k: int in range(0, t.size(), 3):
		if Geometry3D.segment_intersects_triangle(a, b, t[k], t[k + 1], t[k + 2]) != null:
			return true
	return false


## Height of a point over the floor under it, where a player stands (INF over nothing). Floors
## only: a shelf top under a store's ceiling grid does not bring the ceiling within reach.
func _over_ground(p: Vector3) -> float:
	var rq: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(p, p - Vector3(0, 60, 0), L_FLOOR)
	var r: Dictionary = _space.intersect_ray(rq)
	return p.y - (r["position"] as Vector3).y if not r.is_empty() else INF


## A 5 x 5 grid of points over a piece's face, inset 10%, on its mid-plane (see _dims).
func _panel_grid(i: int) -> PackedVector3Array:
	var fr: Array = _frame(i)
	var n: Vector3 = fr[0]
	var u: Vector3 = fr[1]
	var v: Vector3 = fr[2]
	var lo: Vector3 = Vector3(INF, INF, INF)
	var hi: Vector3 = -lo
	for p: Vector3 in _verts[i]:
		var q: Vector3 = Vector3(p.dot(n), p.dot(u), p.dot(v))
		lo = lo.min(q)
		hi = hi.max(q)
	var out: PackedVector3Array = PackedVector3Array()
	var mid: float = (lo.x + hi.x) * 0.5
	for a: int in 5:
		for b: int in 5:
			var cu: float = lerpf(lo.y, hi.y, 0.1 + 0.2 * a)
			var cv: float = lerpf(lo.z, hi.z, 0.1 + 0.2 * b)
			out.append(n * mid + u * cu + v * cv)
	return out


## Not read as solid: water, foliage, flames.
const SOFT_WORDS: PackedStringArray = ["water", "leaf", "leaves", "foliage", "grass", "lawn", "flame", "smoke"]


func _is_panel(i: int) -> bool:
	var words: String = (_owner[i].get_file() + " " + _mat_name(i)).to_lower()
	for w: String in SOFT_WORDS:
		if words.contains(w):
			return false
	var d: Array = _dims(i)
	if float(d[0]) > BLOCK_THICK or float(d[1]) <= PANEL_LONG or float(d[2]) <= PANEL_WIDE:
		return false
	return _skin_area(i) >= PANEL_FILL * float(d[1]) * float(d[2])


## A panel's triangles cover at least this share of its length x width (one side of a sheet is 1.0,
## a solid board 2.0). A bent rod or a cable only spans such a frame: there is nothing to walk into.
const PANEL_FILL: float = 0.5


func _skin_area(i: int) -> float:
	var t: PackedVector3Array = _tris[i]
	var area: float = 0.0
	for k: int in range(0, t.size(), 3):
		area += (t[k + 1] - t[k]).cross(t[k + 2] - t[k]).length() * 0.5
	return area


## Single leaves of a crown: joined into one mesh with their tree, they touch each other by chance.
const LEAFY: PackedStringArray = ["SM_tree", "SM_tree_b", "SM_tree_c", "SM_fallen_tree"]
const LEAF_SIZE: float = 0.35
const LEAF_TRIS: int = 24


func _is_leaf(i: int) -> bool:
	return LEAFY.has(_owner[i].get_file()) and _box[i].get_longest_axis_size() <= LEAF_SIZE and _tris[i].size() <= LEAF_TRIS * 3


## Scenes ruled walk-through (no collision by design): the school desk is clutter (interior kit
## spec, "solid": false); the trash can and street sign likewise (street_props_check spec,
## "solid": false); the sign carriers other than monument and pole (ruling R15).
## Each scene maps to the pieces ruled walk-through in it, as "mesh node:material": any other
## unbacked panel in those scenes fails like one anywhere else (Q1 review I3).
const WALK_THROUGH: Dictionary = {
	"res://props/interior/school_desk.tscn": ["SM_school_desk:vcol_flat.tres", "SM_school_desk:oak.tres"],
	"res://props/street/trash_can.tscn": ["Band:vcol_flat.tres", "Lid:vcol_flat.tres"],
	"res://props/street/street_sign.tscn": ["Plate:vcol_flat.tres"],
	# the yield triangle and round plate carry fitted collision; their corners outside it are air
	"res://props/street/yield_sign.tscn": ["SM_yield_sign:vcol_flat.tres"],
	"res://props/buildings/signs/mailbox.tscn": ["PaintBody:", "Plank:oak.tres"],
	"res://props/buildings/signs/yard.tscn": ["BoardTrim:vcol_flat.tres", "PaintBoard:"],
	"res://props/buildings/signs/wall.tscn": ["Cornice:vcol_flat.tres", "Cornice_1:vcol_flat.tres"],
	"res://props/buildings/signs/blade.tscn": ["PaintBlade:", "PaintChevron:", "Trim:vcol_flat.tres", "Trim_1:vcol_flat.tres", "Trim_2:vcol_flat.tres"],
	"res://props/buildings/signs/awning.tscn": ["PaintBoard:"],
	"res://props/buildings/signs/roof_letters.tscn": ["PaintBeam:", "Tile:"],
}
## A panel whose top is no higher than this (over the arena's ground plane, y 0) is ground dressing.
const GROUND_DRESSING: float = 0.06


## The scene of the walk-through ruling piece i falls under, or "" (with "?" + key when it is in a
## ruled scene but not on its list).
func _walk_through(i: int) -> String:
	var n: Node = _node[i]
	var key: String = "%s:%s" % [_node[i].name, _mat_name(i)]
	while n != null and n != _arena:
		if WALK_THROUGH.has(n.scene_file_path):
			var ok: bool = (WALK_THROUGH[n.scene_file_path] as Array).has(key)
			return n.scene_file_path.get_file() if ok else "?" + n.scene_file_path.get_file() + " " + key
		n = n.get_parent()
	return ""


func _solid_look() -> void:
	var bad: Array[int] = []
	var over: Array[int] = []
	var ruled: Dictionary = {}
	var panels: int = 0
	for i: int in _tris.size():
		if not _is_panel(i):
			continue
		if _box[i].end.y <= GROUND_DRESSING:
			continue  # lies on the ground (road paint, mats, litter): nothing to walk into
		panels += 1
		if _backed_share(i) >= BACKED_SHARE:
			continue
		var wt: String = _walk_through(i)
		if wt != "" and not wt.begins_with("?"):
			ruled[wt] = int(ruled.get(wt, 0)) + 1
			continue
		if wt != "":
			print("INFO solid_look: unlisted panel in ruled scene %s" % wt.substr(1))
		var low: Vector3 = _box[i].get_center()
		low.y = _box[i].position.y + 0.01
		# Overhead, flat or upright alike, is out of reach from the floor under it: a shelf or
		# awning slab at 1.5 m is not (Q1 review I4).
		if _over_ground(low) > PANEL_REACH:
			over.append(i)
		else:
			bad.append(i)
	for k: String in ruled:
		print("INFO solid_look: %d unbacked panels in %s, ruled walk-through" % [ruled[k], k])
	print("INFO solid_look: %d panels checked" % panels)
	print("INFO solid_look: %d overhead panels without collision, out of reach (CHECK_VERBOSE=1 lists them)" % over.size())
	for i: int in over if OS.has_environment("CHECK_VERBOSE") else [] as Array[int]:
		var d: Array = _dims(i)
		print("INFO solid_look: overhead panel %s at %s (%.2f x %.2f x %.2f) has no collision" % [_owner[i], _box[i].get_center().snapped(Vector3(0.01, 0.01, 0.01)), d[1], d[2], d[0]])
	_report("solid_look", bad, func(i: int) -> String:
		var d: Array = _dims(i)
		return "%s panel at %s (%.2f x %.2f, %.2f thick, %s, normal %s) has no collision under it (%.0f%% backed)" % [_owner[i], _box[i].get_center().snapped(Vector3(0.01, 0.01, 0.01)), d[1], d[2], d[0], _mat_name(i), (d[3] as Vector3).snapped(Vector3(0.1, 0.1, 0.1)), _backed_share(i) * 100.0])


## Negative: a 1 x 2 m door standing alone on the park lawn is reported; the same door laid on
## the ground is not.
func _solid_negative() -> void:
	var start: int = _tris.size()
	var probe: Node3D = Node3D.new()
	_arena.add_child(probe)
	# A bare wall (collision only, faces z 9.9) with a door 10 cm off it and one 2 cm off it.
	var wall: StaticBody3D = StaticBody3D.new()
	wall.collision_layer = L_WALL
	var ws: CollisionShape3D = CollisionShape3D.new()
	var wb: BoxShape3D = BoxShape3D.new()
	wb.size = Vector3(4.0, 3.0, 0.2)
	ws.shape = wb
	wall.add_child(ws)
	probe.add_child(wall)
	wall.global_position = Vector3(-20.0, 1.5, 10.0)
	for xf: Transform3D in [Transform3D(Basis.IDENTITY, Vector3(-20.0, 1.05, 4.0)), Transform3D(Basis(Vector3.RIGHT, PI * 0.5), Vector3(-20.0, 0.03, 6.0)), Transform3D(Basis.IDENTITY, Vector3(-21.0, 1.05, 9.775)), Transform3D(Basis.IDENTITY, Vector3(-19.0, 1.05, 9.855))]:
		var mi: MeshInstance3D = MeshInstance3D.new()
		var bm: BoxMesh = BoxMesh.new()
		bm.size = Vector3(1.0, 2.0, 0.05)
		mi.mesh = bm
		probe.add_child(mi)
		mi.global_transform = xf
		_add_mesh(bm, mi.global_transform, mi, [] as Array[Material])
	_make_bodies(start)
	await get_tree().physics_frame
	var standing: bool = _is_panel(start) and _backed_share(start) < BACKED_SHARE
	var laid: bool = _is_panel(start + 1) and _backed_share(start + 1) >= BACKED_SHARE
	var off10: bool = _is_panel(start + 2) and _backed_share(start + 2) < BACKED_SHARE
	var off2: bool = _is_panel(start + 3) and _backed_share(start + 3) >= BACKED_SHARE
	_check(standing and laid and off10 and off2, "solid_look negative: a door standing alone is unbacked (%s), the same door flat on the ground is backed (%s), 10 cm off a wall unbacked (%s), 2 cm off it backed (%s)" % [standing, laid, off10, off2])
	_drop_from(start)
	probe.queue_free()


# --- light_source ------------------------------------------------------------------------------

## A piece a light may come from: it glows (emissive material), or its own mesh node or material
## is named as a fixture, by whole word ("SignLamp" is sign + lamp; "grid_ledge" is no "led").
## The node's parents are not read: every piece under a Sign carrier is not a lamp (Q1 review I1).
func _is_fixture(i: int) -> bool:
	var m: Material = _mat[i]
	if m is BaseMaterial3D and (m as BaseMaterial3D).emission_enabled:
		return true
	var text: String = String(_node[i].name)
	if m != null:
		text += " " + m.resource_name + " " + m.resource_path.get_file().get_basename()
	for w: String in _tokens(text):
		if FIXTURE_WORDS.has(w):
			return true
	return false


static var _word_re: RegEx = RegEx.create_from_string("[A-Z]+(?![a-z])|[A-Z]?[a-z]+")


## The lower-case words of a name: split on case changes, digits and punctuation.
static func _tokens(text: String) -> PackedStringArray:
	var out: PackedStringArray = PackedStringArray()
	for r: RegExMatch in _word_re.search_all(text):
		out.append(r.get_string().to_lower())
	return out


## Closest point of piece i to p, and that triangle's front normal: [distance, point, normal].
func _closest(i: int, p: Vector3) -> Array:
	var t: PackedVector3Array = _tris[i]
	var best: float = INF
	var bp: Vector3 = Vector3.ZERO
	var bn: Vector3 = Vector3.UP
	for k: int in range(0, t.size(), 3):
		var q: Vector3 = _closest_on_tri(p, t[k], t[k + 1], t[k + 2])
		var d: float = p.distance_to(q)
		if d < best:
			best = d
			bp = q
			var cr: Vector3 = (t[k + 1] - t[k]).cross(t[k + 2] - t[k])
			bn = -cr.normalized() if cr.length_squared() > 1e-14 else Vector3.UP
	return [best, bp, bn]


static func _closest_on_tri(p: Vector3, a: Vector3, b: Vector3, c: Vector3) -> Vector3:
	var ab: Vector3 = b - a
	var ac: Vector3 = c - a
	var ap: Vector3 = p - a
	var d1: float = ab.dot(ap)
	var d2: float = ac.dot(ap)
	if d1 <= 0.0 and d2 <= 0.0:
		return a
	var bp: Vector3 = p - b
	var d3: float = ab.dot(bp)
	var d4: float = ac.dot(bp)
	if d3 >= 0.0 and d4 <= d3:
		return b
	var vc: float = d1 * d4 - d3 * d2
	if vc <= 0.0 and d1 >= 0.0 and d3 <= 0.0:
		return a + ab * (d1 / (d1 - d3))
	var cp: Vector3 = p - c
	var d5: float = ab.dot(cp)
	var d6: float = ac.dot(cp)
	if d6 >= 0.0 and d5 <= d6:
		return c
	var vb: float = d5 * d2 - d1 * d6
	if vb <= 0.0 and d2 >= 0.0 and d6 <= 0.0:
		return a + ac * (d2 / (d2 - d6))
	var va: float = d3 * d6 - d5 * d4
	if va <= 0.0 and (d4 - d3) >= 0.0 and (d5 - d6) >= 0.0:
		return b + (c - b) * ((d4 - d3) / ((d4 - d3) + (d5 - d6)))
	var denom: float = 1.0 / (va + vb + vc)
	return a + ab * (vb * denom) + ac * (vc * denom)


## True when p is inside piece i (odd crossings of a ray up through its triangles).
func _inside(i: int, p: Vector3) -> bool:
	if not _box[i].grow(0.001).has_point(p):
		return false
	var t: PackedVector3Array = _tris[i]
	var n: int = 0
	for k: int in range(0, t.size(), 3):
		if Geometry3D.ray_intersects_triangle(p, Vector3(0.0013, 1.0, 0.0007), t[k], t[k + 1], t[k + 2]) != null:
			n += 1
	return n % 2 == 1


## A lamp inside its prop's solid case sits this close to its own glowing piece.
const LAMP_IN_CASE: float = 0.12


## The fault with light l, or "" when it comes from a fixture.
func _light_fault(l: Light3D) -> String:
	var p: Vector3 = l.global_position
	var best: float = INF
	var why: String = "no fixture piece within %.1f m" % FIXTURE_NEAR
	var near_box: AABB = AABB(p, Vector3.ZERO).grow(FIXTURE_NEAR)
	var ok: bool = false
	var nearest: float = INF  ## distance to the closest fixture piece it may come from
	for i: int in _tris.size():
		if not _box[i].intersects(near_box) or not _is_fixture(i):
			continue
		var c: Array = _closest(i, p)
		if float(c[0]) > FIXTURE_NEAR:
			continue
		if _inside(i, p) or (p - (c[1] as Vector3)).dot(c[2] as Vector3) >= -0.005:
			ok = true
			nearest = minf(nearest, float(c[0]))
			continue
		if float(c[0]) < best:
			best = float(c[0])
			why = "behind its nearest fixture %s (%.2f m, on the side it does not face)" % [_owner[i], best]
	if not ok:
		if best == INF:  # name the nearest fixture within 2 m, to move the light to
			var far: float = 2.0
			var at: String = ""
			for i: int in _tris.size():
				if _box[i].intersects(AABB(p, Vector3.ZERO).grow(far)) and _is_fixture(i):
					var c: Array = _closest(i, p)
					if float(c[0]) < far:
						far = float(c[0])
						at = "; nearest fixture %s %.2f m off, at %s facing %s" % [_mat_name(i), far, (c[1] as Vector3).snapped(Vector3(0.01, 0.01, 0.01)), (c[2] as Vector3).snapped(Vector3(0.1, 0.1, 0.1))]
			why += at
		return why
	var pq: PhysicsPointQueryParameters3D = PhysicsPointQueryParameters3D.new()
	pq.position = p
	pq.collision_mask = COLLISION
	var inwall: Array[Dictionary] = _space.intersect_point(pq, 4)
	for hit: Dictionary in inwall:
		# A lamp post's light stands in its lantern, which the post's own collision hull covers.
		# So does a lamp inside a furniture case (a fridge's bulb behind its door): at its own bulb,
		# and only the prop's own collision may cover it.
		if l.get_parent().is_ancestor_of(hit["collider"] as Node) and (l is LanternLight or nearest <= LAMP_IN_CASE):
			continue
		return "inside collision %s" % (hit["collider"] as Node).name
	return ""


func _light_source() -> void:
	var lights: Array[Node] = _arena.find_children("*", "Light3D", true, false)
	var n: int = 0
	var bad: PackedStringArray = []
	for node: Node in lights:
		if node is DirectionalLight3D or not (node as Light3D).is_visible_in_tree():
			continue
		n += 1
		var f: String = _light_fault(node as Light3D)
		if f != "":
			bad.append("%s at %s: %s" % [_label(node), (node as Node3D).global_position.snapped(Vector3(0.01, 0.01, 0.01)), f])
	for b: String in bad:
		print("HIT light_source: %s" % b)
	_check(bad.is_empty(), "light_source: %d of %d lights not at a fixture" % [bad.size(), n])


## Negative: an omni light hung in open air over the park has no fixture.
func _light_negative() -> void:
	var l: OmniLight3D = OmniLight3D.new()
	_arena.add_child(l)
	l.global_position = Vector3(-20.0, 3.0, 4.0)
	await get_tree().physics_frame
	var f: String = _light_fault(l)
	_check(f != "", "light_source negative: a light in open air is caught (%s)" % f)
	# A light 5 cm off the foot of a sign carrier's plain piece: the carrier is under a node named
	# Sign, its pole (or back post) is no fixture (Q1 review I1). The rebuilt small map's carriers
	# are full of neon and lamps, so the lowest plain piece of each carrier is tried in turn (lowest
	# first) until one stands clear of every real fixture: that one must be caught.
	var lowest: Dictionary[String, int] = {}
	for i: int in _tris.size():
		if _owner[i].contains("/Sign/") and not _is_fixture(i):
			var key: String = _owner[i]
			if not lowest.has(key) or _box[i].position.y < _box[lowest[key]].position.y:
				lowest[key] = i
	var order: Array[int] = []
	order.assign(lowest.values())
	order.sort_custom(func(a: int, b: int) -> bool: return _box[a].position.y < _box[b].position.y)
	var pole: int = -1
	var g: String = "no sign carrier piece found"
	for cand: int in order:
		pole = cand
		var foot: Vector3 = _verts[cand][0]
		for v: Vector3 in _verts[cand]:
			if v.y < foot.y:
				foot = v
		var out: Vector3 = foot - _box[cand].get_center()
		out.y = 0.0
		l.global_position = foot + Vector3(0.0, 0.3, 0.0) + out.normalized() * 0.05
		await get_tree().physics_frame
		g = _light_fault(l)
		if g != "":
			print("INFO light_source negative: light at %s beside %s (%s)" % [l.global_position.snapped(Vector3(0.01, 0.01, 0.01)), _owner[cand], _mat_name(cand)])
			break
	_check(g != "" and pole >= 0, "light_source negative: a light on a sign carrier's pole is caught (%s)" % g)
	l.queue_free()


# --- facing ------------------------------------------------------------------------------------

## Pavement and paths (XZ rects): roads, sidewalks, park paths.
func _ways() -> Array[Rect2]:
	var out: Array[Rect2] = []
	var streets: CityStreets = _arena.get_node_or_null(^"Streets") as CityStreets
	if streets != null:
		out.append_array(streets.road_rects())
		out.append_array(streets.sidewalk_rects())
	var paths: Node = _arena.get_node_or_null(^"Park/Paths")
	if paths != null:
		for c: Node in paths.get_children():
			if c is CSGBox3D:
				var b: CSGBox3D = c as CSGBox3D
				var w: Vector3 = b.global_position
				var s: Vector3 = (b.global_basis * b.size).abs()
				out.append(Rect2(w.x - s.x * 0.5, w.z - s.z * 0.5, s.x, s.z))
	return out


## Degrees between n's front (-Z) and the way to the nearest point of a road, sidewalk or path
## (that the prop does not stand on).
func _facing_off(n: Node3D, ways: Array[Rect2]) -> Array:
	var p: Vector2 = Vector2(n.global_position.x, n.global_position.z)
	var best: float = INF
	var to: Vector2 = Vector2.ZERO
	for r: Rect2 in ways:
		if r.grow(-0.05).has_point(p):
			continue
		var q: Vector2 = p.clamp(r.position, r.end)
		if p.distance_to(q) < best:
			best = p.distance_to(q)
			to = q - p
	var f3: Vector3 = n.global_basis * (FRONTED[n.scene_file_path] as Vector3)
	var f: Vector2 = Vector2(f3.x, f3.z).normalized()
	return [rad_to_deg(f.angle_to(to.normalized())), best]


func _fronted() -> Array[Node3D]:
	var out: Array[Node3D] = []
	for n: Node in _arena.find_children("*", "Node3D", true, false):
		if FRONTED.has(n.scene_file_path) and (n as Node3D).is_visible_in_tree():
			out.append(n as Node3D)
	return out


func _facing() -> void:
	var ways: Array[Rect2] = _ways()
	var bad: PackedStringArray = []
	var props: Array[Node3D] = _fronted()
	for n: Node3D in props:
		var r: Array = _facing_off(n, ways)
		var off: float = absf(float(r[0]))
		print("INFO facing: %s (%s) front %.0f deg off its nearest way %.2f m off" % [_label(n), n.scene_file_path.get_file(), off, r[1]])
		if off > FACING_DEG:
			bad.append("%s (%s) faces %.0f deg away from its nearest road or path" % [_label(n), n.scene_file_path.get_file().get_basename(), off])
	for b: String in bad:
		print("HIT facing: %s" % b)
	_check(bad.size() == 0 and props.size() >= 8, "facing: %d of %d fronted props face away from their road or path" % [bad.size(), props.size()])


## Negative: the first fronted prop turned round faces away.
func _facing_negative() -> void:
	var props: Array[Node3D] = _fronted()
	if props.is_empty():
		_check(false, "facing negative: no fronted props found")
		return
	var n: Node3D = props[0]
	var keep: Transform3D = n.global_transform
	var before: float = absf(float(_facing_off(n, _ways())[0]))
	n.global_rotate(Vector3.UP, PI)
	var after: float = absf(float(_facing_off(n, _ways())[0]))
	n.global_transform = keep
	_check(after > FACING_DEG and absf(after - (180.0 - before)) < 1.0, "facing negative: %s turned round is %.0f deg off (was %.0f)" % [_label(n), after, before])
