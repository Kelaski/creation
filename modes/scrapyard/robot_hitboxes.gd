class_name RobotHitboxes
extends RefCounted
## A robot's hit shapes (docs/decisions/2026-12-07-scrapyard-mode.md, "Robot hit shapes"): per part
## (body, head, each arm, each leg) a few convex hulls measured from its model by the generator
## (robot_hitboxes_data.gd), posed by RobotPose exactly as RobotView poses the model. A shot past
## the model misses. Pure maths, no physics bodies, as PlayerHitboxes: the server tests rays against
## where and how a robot was when the shooter saw it (RobotSwarm.state_ago).

enum Zone { HEAD, BODY, LEGS }

const _DATA: GDScript = preload("res://modes/scrapyard/robot_hitboxes_data.gd")


class Hull:
	extends RefCounted
	var c: Vector3  ## the middle of a ball round it, from the part's pivot
	var r: float
	var planes: Array[Plane] = []


class Part:
	extends RefCounted
	var name: String
	var pivot: Vector3  ## where it turns: feet at the origin, facing -Z
	var zone: Zone
	var hulls: Array[Hull] = []


## kind id -> its parts, read from the data once.
static var _parts: Dictionary[StringName, Array] = {}
## kind id -> a ball round every pose of it: (x, y, z from its feet, radius).
static var _bounds: Dictionary[StringName, Vector4] = {}


## The parts of a kind with a model; none for any other.
static func parts(kind_id: StringName) -> Array:
	if not _parts.has(kind_id):
		_read(kind_id)
	return _parts[kind_id]


static func zone_of(part: String) -> Zone:
	if part == "Head":
		return Zone.HEAD
	return Zone.LEGS if part.begins_with("Leg") else Zone.BODY


## The nearest part a ray meets on a robot with its feet at `feet`, turned `yaw`, in `pose`:
## {"t": distance along dir, "part": name, "zone": Zone}, or {} for none within `max_dist`. `dir` is
## unit length. A ray starting inside a part meets it at 0.
static func ray(from: Vector3, dir: Vector3, feet: Vector3, yaw: float, kind: RobotKind, pose: Vector4, max_dist: float) -> Dictionary:
	var list: Array = parts(kind.id)
	var ball: Vector4 = _bounds[kind.id]
	if not _near_ball(from - feet, dir, Vector3(ball.x, ball.y, ball.z), ball.w, max_dist):
		return {}
	var best: float = max_dist
	var hit: Part = null
	var root: Transform3D = _root(feet, yaw, kind, pose)
	for p: Part in list:
		var inv: Transform3D = (root * _turned(p, pose)).inverse()
		var o: Vector3 = inv * from
		var d: Vector3 = inv.basis * dir
		for h: Hull in p.hulls:
			if not _near_ball(o, d, h.c, h.r, best):
				continue
			var t: float = _ray_hull(o, d, h.planes, best)
			if t >= 0.0:
				best = t
				hit = p
	return {} if hit == null else {"t": best, "part": hit.name, "zone": hit.zone}


## The part nearest the middle of a box that the box touches (the bat's swing; as
## PlayerHitboxes.box): {"point": world, "part": name}, or {}. A hull counts as touched when the
## point of it nearest the box's middle, or its own middle, is in the box.
static func box(center: Vector3, basis: Basis, half: Vector3, feet: Vector3, yaw: float, kind: RobotKind, pose: Vector4) -> Dictionary:
	var best: Dictionary = {}
	var best_d: float = INF
	var to_box: Transform3D = Transform3D(basis, center).affine_inverse()
	var root: Transform3D = _root(feet, yaw, kind, pose)
	for p: Part in parts(kind.id):
		var at: Transform3D = root * _turned(p, pose)
		for h: Hull in p.hulls:
			var mid: Vector3 = at * h.c
			if (to_box * mid).length() > half.length() + h.r:
				continue
			# Walk in from the hull's nearest point to the box and back until they meet (both convex).
			var pt: Vector3 = mid
			for i: int in 12:
				var in_box: Vector3 = center + basis * (to_box * pt).clamp(-half, half)
				pt = at * _into_hull(at.affine_inverse() * in_box, h.planes)
			var gap: Vector3 = ((to_box * pt).abs() - half).max(Vector3.ZERO)
			var d: float = pt.distance_to(center)
			if gap.length() < 0.01 and d < best_d:
				best_d = d
				best = {"point": pt, "part": p.name}
	return best


## Where part `part` is in the world (its origin at its pivot, as the model's node).
static func part_transform(kind: RobotKind, part: String, feet: Vector3, yaw: float, pose: Vector4) -> Transform3D:
	for p: Part in parts(kind.id):
		if p.name == part:
			return _root(feet, yaw, kind, pose) * _turned(p, pose)
	return Transform3D(Basis(Vector3.UP, yaw), feet)


## A wire mesh of hull `h`, from its part's pivot (debug drawing).
static func wire_mesh(h: Hull) -> ArrayMesh:
	var shape: ConvexPolygonShape3D = ConvexPolygonShape3D.new()
	shape.points = Geometry3D.compute_convex_mesh_points(h.planes)
	var solid: ArrayMesh = shape.get_debug_mesh()  # edges, and faces that would hide the model
	var wires: ArrayMesh = ArrayMesh.new()
	for i: int in solid.get_surface_count():
		if solid.surface_get_primitive_type(i) == Mesh.PRIMITIVE_LINES:
			wires.add_surface_from_arrays(Mesh.PRIMITIVE_LINES, solid.surface_get_arrays(i))
	return wires


## How high this kind's hips are (m): it bends over there to sneak.
static func hip(kind: RobotKind) -> float:
	for p: Part in parts(kind.id):
		if p.name == "LegL":
			return p.pivot.y
	return kind.height * 0.38


static func _root(feet: Vector3, yaw: float, kind: RobotKind, pose: Vector4) -> Transform3D:
	return Transform3D(Basis(Vector3.UP, yaw), feet) * RobotPose.root(pose, hip(kind))


static func _turned(p: Part, pose: Vector4) -> Transform3D:
	return Transform3D(Basis(Vector3.RIGHT, RobotPose.turn(p.name, pose)), p.pivot)


## The ray comes within `r` of `c` before `max_dist`.
static func _near_ball(o: Vector3, d: Vector3, c: Vector3, r: float, max_dist: float) -> bool:
	var to: Vector3 = c - o
	var along: float = clampf(to.dot(d), 0.0, max_dist)
	return to.distance_squared_to(d * along) <= r * r


## Distance along unit `d` to where the ray from `o` enters the hull (0 from inside it), or -1 for
## no hit nearer than `max_dist`. (Geometry3D.segment_intersects_convex skips the faces a ray runs
## along, so a level shot over a flat top would hit.)
static func _ray_hull(o: Vector3, d: Vector3, planes: Array[Plane], max_dist: float) -> float:
	var enter: float = 0.0
	var leave: float = max_dist
	for pl: Plane in planes:
		var out: float = pl.distance_to(o)
		var rate: float = pl.normal.dot(d)
		if absf(rate) < 0.000001:
			if out > 0.0:
				return -1.0
		elif rate < 0.0:
			enter = maxf(enter, -out / rate)
		else:
			leave = minf(leave, -out / rate)
		if enter > leave:
			return -1.0
	return enter


## `p` moved onto the hull if it is outside it (near its nearest point), else `p`.
static func _into_hull(p: Vector3, planes: Array[Plane]) -> Vector3:
	for pl: Plane in planes:
		var out: float = pl.distance_to(p)
		if out > 0.0:
			p -= pl.normal * out
	return p


static func _read(kind_id: StringName) -> void:
	var list: Array[Part] = []
	var mid: Vector3 = Vector3(0.0, 1.0, 0.0)
	var reach: float = 0.0
	for row: Dictionary in (_DATA.KINDS as Dictionary).get(String(kind_id), []) as Array:
		var p: Part = Part.new()
		p.name = row["name"]
		p.pivot = row["pivot"]
		p.zone = zone_of(p.name)
		for hd: Dictionary in row["hulls"] as Array:
			var h: Hull = Hull.new()
			h.c = hd["c"]
			h.r = hd["r"]
			h.planes.assign(hd["planes"] as Array)
			p.hulls.append(h)
			reach = maxf(reach, p.pivot.distance_to(mid) + h.c.length() + h.r)
		list.append(p)
	_parts[kind_id] = list
	_bounds[kind_id] = Vector4(mid.x, mid.y, mid.z, reach + absf(sin(RobotPose.STOOP)) * mid.y)
