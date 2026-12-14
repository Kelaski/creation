class_name ScrapyardClimbs
extends RefCounted
## Where Scrapyard's robots can climb and drop (docs/decisions/2026-12-07-scrapyard-mode.md,
## "Smarter robots", "Wall climbing"). Every edge of the baked walking mesh is tried: a robot-sized
## capsule goes up the wall behind it, out round eaves and in over ledges, until it finds floor the
## mesh knows (a roof, a balcony, the far side of a fence), or goes over the edge and down to what
## is below. Each way found is a Climb with the exact line the robot follows, so no robot starts a
## wall it can't finish. ScrapyardNav joins them to its mesh, which makes a route take the wall
## whenever that is shorter than the stairs. Only reads the map's collision; changes nothing on it.

## Walls and floors that stop a climb: what robots collide with. Windows are open holes: a climb may
## go in through one, as players do.
const MASK: int = ScrapyardNav.WORLD_MASK
## The trying capsule (m): the robots' own (Robot.BODY_RADIUS), as tall as the routes' clearance.
const RADIUS: float = 0.3
const HEIGHT: float = 1.6
## One try per this much mesh edge (m); shorter edges than MIN_EDGE are skipped.
const SPACING: float = 2.0
const MIN_EDGE: float = 0.3
## Going up in steps this high (m), at most this high in all.
const UP: float = 0.25
const MAX_UP: float = 16.0
## From a wall (m): its reach inward each step, and out round an eave at most.
const IN: float = 0.7
const OUT_STEP: float = 0.15
const OUT_MAX: float = 1.05
## Over a top: floor is looked for this far in (m).
const OVER: Array[float] = [0.6, 1.0, 1.5]
## Steps without a wall to hold before giving up.
const LOOSE_STEPS: int = 2
## A landing is on the mesh within this (m, flat and by height).
const ON_MESH: float = 0.5
const ON_MESH_Y: float = 0.6
## The body may stop this far (m) over the floor found under a drop (a slope, a step).
const FALL_SLACK: float = 0.4
## The deepest drop (m).
const MAX_DROP: float = 30.0


## One way up, over or down.
class Climb:
	var foot: Vector3  ## on the mesh: where it starts
	var top: Vector3  ## on the mesh: where it ends
	var line: PackedVector3Array  ## the robot's feet from foot to where it lets go (over top)
	var wall: Vector3  ## the wall's flat outward normal
	var rise: float  ## m climbed


var climbs: Array[Climb] = []

var _space: PhysicsDirectSpaceState3D
var _closest: Callable  ## Vector3 -> the mesh's nearest point
var _tries: Array[PackedVector3Array] = []  ## [point on an edge, flat way out over it]
var _next: int = 0
var _q: PhysicsShapeQueryParameters3D


func _init(space: PhysicsDirectSpaceState3D, mesh: NavigationMesh, closest: Callable) -> void:
	_space = space
	_closest = closest
	var capsule: CapsuleShape3D = CapsuleShape3D.new()
	capsule.radius = RADIUS
	capsule.height = HEIGHT
	_q = PhysicsShapeQueryParameters3D.new()
	_q.shape = capsule
	_q.collision_mask = MASK
	_collect(mesh)


func done() -> bool:
	return _next >= _tries.size()


## Tries edges for about `msec` milliseconds (all that are left with INF).
func work(msec: float) -> void:
	var t0: int = Time.get_ticks_usec()
	while not done() and Time.get_ticks_usec() - t0 < msec * 1000.0:
		var c: Climb = _try(_tries[_next][0], _tries[_next][1])
		_next += 1
		if c != null:
			climbs.append(c)


## The mesh's outer edges (those only one polygon has), cut into tries.
func _collect(mesh: NavigationMesh) -> void:
	var v: PackedVector3Array = mesh.get_vertices()
	var count: Dictionary = {}
	var edges: Dictionary = {}
	for i: int in mesh.get_polygon_count():
		var poly: PackedInt32Array = mesh.get_polygon(i)
		var mid: Vector3 = Vector3.ZERO
		for k: int in poly:
			mid += v[k] / poly.size()
		for k: int in poly.size():
			var a: Vector3 = v[poly[k]]
			var b: Vector3 = v[poly[(k + 1) % poly.size()]]
			var key: Array[Vector3i] = NavParts.edge_key(a, b)
			count[key] = int(count.get(key, 0)) + 1
			edges[key] = [a, b, mid]
	for key: Array[Vector3i] in edges:
		if int(count[key]) != 1:
			continue
		var a: Vector3 = edges[key][0]
		var b: Vector3 = edges[key][1]
		var along: Vector3 = b - a
		along.y = 0.0
		if along.length() < MIN_EDGE:
			continue
		var out: Vector3 = along.normalized().cross(Vector3.UP)
		if out.dot(a - (edges[key][2] as Vector3)) < 0.0:
			out = -out
		var n: int = maxi(roundi(along.length() / SPACING), 1)
		for i: int in n:
			_tries.append(PackedVector3Array([a.lerp(b, (i + 0.5) / n), out]))


func _free(feet: Vector3) -> bool:
	_q.transform.origin = feet + Vector3.UP * (HEIGHT * 0.5)
	_q.motion = Vector3.ZERO
	return _space.intersect_shape(_q, 1).is_empty()


## How much of `motion` the capsule can go from `feet` (0..1).
func _go(feet: Vector3, motion: Vector3) -> float:
	_q.transform.origin = feet + Vector3.UP * (HEIGHT * 0.5)
	_q.motion = motion
	return _space.cast_motion(_q)[0]


## The floor under `feet` within `down` m, or INF.
func _floor(feet: Vector3, down: float) -> Vector3:
	var hit: Dictionary = _space.intersect_ray(PhysicsRayQueryParameters3D.create(feet + Vector3.UP * 0.3, feet + Vector3.DOWN * down, MASK))
	return Vector3.INF if hit.is_empty() or (hit["normal"] as Vector3).y < 0.6 else hit["position"] as Vector3


func _on_mesh(at: Vector3) -> bool:
	var c: Vector3 = _closest.call(at)
	return Vector2(c.x - at.x, c.z - at.z).length() < ON_MESH and absf(c.y - at.y) < ON_MESH_Y


## From `p` on the mesh's edge, `n` the way out over it: the way up the wall there, or over the
## edge and down. Null if it leads nowhere new.
func _try(p: Vector3, n: Vector3) -> Climb:
	var foot: Vector3 = _floor(p + Vector3.UP * 0.3, 1.2)
	if foot == Vector3.INF:
		return null
	var cur: Vector3 = foot + Vector3.UP * 0.1
	if not _free(cur):
		cur = foot + Vector3.UP * 0.3 - n * 0.1
		if not _free(cur):
			return null
	var line: PackedVector3Array = PackedVector3Array([cur])
	var loose: int = 0
	while cur.y - foot.y < MAX_UP:
		var inward: float = _go(cur, n * IN) * IN
		if inward > IN * 0.95:
			var c: Climb = _land(foot, cur, n, line)
			if c != null:
				return c
			loose += 1
			if loose > LOOSE_STEPS:
				return null
		else:
			loose = 0
		if inward > 0.05 and line.size() > 1 or inward > 0.05 and inward < IN * 0.95:
			cur += n * maxf(inward - 0.03, 0.0)
			line.append(cur)
		if _go(cur, Vector3.UP * UP) > 0.99:
			cur += Vector3.UP * UP
		else:
			var out: float = _round(cur, n)
			if out <= 0.0:
				return null
			cur -= n * out
			line.append(cur)
			cur += Vector3.UP * UP
		line.append(cur)
	return null


## Under an eave: how far out (m) the way up is clear, 0 if it isn't.
func _round(cur: Vector3, n: Vector3) -> float:
	var out: float = OUT_STEP
	while out <= OUT_MAX:
		if _go(cur, -n * out) < 0.99:
			return 0.0
		if _go(cur - n * out, Vector3.UP * UP) > 0.99:
			return out
		out += OUT_STEP
	return 0.0


## Nothing in the way at `cur`: floor on the mesh past it, other than where it came from?
func _land(foot: Vector3, cur: Vector3, n: Vector3, line: PackedVector3Array) -> Climb:
	for d: float in OVER:
		if _go(cur, n * d) < 0.99:
			return null
		var at: Vector3 = cur + n * d
		var down: Vector3 = _floor(at, MAX_DROP)
		if down == Vector3.INF or not _on_mesh(down):
			continue
		if cur.y - foot.y < 0.5 and absf(down.y - foot.y) < 0.6:
			return null  # just the floor going on
		var fall: float = at.y - down.y
		if fall > 0.0 and fall * (1.0 - _go(at, Vector3.DOWN * fall)) > FALL_SLACK:
			continue  # a crack the ray fits through and a robot doesn't
		var c: Climb = Climb.new()
		c.foot = _closest.call(foot)
		c.top = _closest.call(down)
		c.wall = -n
		c.rise = cur.y - foot.y
		c.line = line.duplicate()
		c.line.append(at)
		return c
	return null
