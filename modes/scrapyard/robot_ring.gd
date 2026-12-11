class_name RobotRing
extends RefCounted
## Scrapyard's robots surround a player instead of queueing (docs/decisions/2026-12-07-scrapyard-
## mode.md, "Smarter robots"): those near one player share the circle round them evenly, each
## taking the place nearest where it is, in the order they stand, and walk round to it without
## going through the player. Every place is in reach, so nobody waits. Server only.

## A robot goes round by at most this much at a time (radians): a chord clear of the player.
const STEP: float = 0.9
## Of its reach: how far from the player a robot stands.
const STAND: float = 0.75


## The circle is looked at in this many sectors, this far (m) from the player, for open ground.
const SECTORS: int = 24
const LOOK_AT: float = 1.2


## The bearings (radians) round a player that robots now at bearings `from` should take: spread
## evenly over the sectors that are `open` (one byte each from bearing 0 on; none given: all are).
static func slots(from: PackedFloat32Array, open: PackedByteArray = PackedByteArray()) -> PackedFloat32Array:
	var free: Array[int] = []
	for i: int in SECTORS:
		if open.is_empty() or open[i] != 0:
			free.append(i)
	if free.is_empty():
		return from
	# Bearings as places along the open sectors laid end to end, which close into a circle.
	var n: int = from.size()
	var along: PackedFloat32Array = PackedFloat32Array()
	for a: float in from:
		along.append(_along(a, free) / free.size() * TAU)
	var order: Array = range(n)
	order.sort_custom(func(a: int, b: int) -> bool: return along[a] < along[b])
	# Turn the even spread so that all of them together have the least way to go.
	var sum: Vector2 = Vector2.ZERO
	for i: int in n:
		sum += Vector2.from_angle(along[order[i]] - TAU * i / n)
	var first: float = sum.angle() if sum.length() > 0.001 else along[order[0]]
	var out: PackedFloat32Array = PackedFloat32Array()
	out.resize(n)
	for i: int in n:
		var at: float = fposmod(first + TAU * i / n, TAU) / TAU * free.size()
		var k: int = mini(int(at), free.size() - 1)
		out[order[i]] = wrapf((free[k] + at - k) * TAU / SECTORS, -PI, PI)
	return out


## How many open sectors lie before bearing `a`, with its share of its own; one in a closed sector
## counts as at the nearer open one's edge.
static func _along(a: float, free: Array[int]) -> float:
	var s: float = fposmod(a, TAU) / TAU * SECTORS
	var best: float = 0.0
	var best_d: float = INF
	for k: int in free.size():
		var mid: float = free[k] + 0.5
		var d: float = fposmod(s - mid + SECTORS * 0.5, SECTORS) - SECTORS * 0.5
		if absf(d) < best_d:
			best_d = absf(d)
			best = k + 0.5 + clampf(d, -0.5, 0.5)
	return best


## The sectors round `feet` a robot can stand in: floor there and no wall before it.
static func open_sectors(feet: Vector3, nav: ScrapyardNav, space: PhysicsDirectSpaceState3D) -> PackedByteArray:
	var out: PackedByteArray = PackedByteArray()
	for i: int in SECTORS:
		var p: Vector3 = feet + Basis(Vector3.UP, (i + 0.5) * TAU / SECTORS) * Vector3.BACK * LOOK_AT
		out.append(int(_open(feet, p, nav, space)))
	return out


static func _open(feet: Vector3, p: Vector3, nav: ScrapyardNav, space: PhysicsDirectSpaceState3D) -> bool:
	if nav != null and nav.is_ready():
		var f: Vector3 = nav.closest(p)
		if Vector2(f.x - p.x, f.z - p.z).length() > 0.3 or absf(f.y - p.y) > 1.0:
			return false
	for up: float in [0.5, 1.0]:
		var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(feet + Vector3.UP * up, p + Vector3.UP * up, Robot.WORLD_MASK)
		if not space.intersect_ray(q).is_empty():
			return false
	return true


## Every robot's place among those near its player; NAN for one not near any.
static func place(robots: Array[Robot], tactics: RobotTactics) -> void:
	var near: Dictionary[int, Array] = {}
	for r: Robot in robots:
		r.ring = NAN
		var d: Vector3 = r.global_position - r.target
		if r.flank.sneaking() or Vector2(d.x, d.z).length() > tactics.ring_range or absf(d.y) > 2.0:
			continue
		if not near.has(r.chase.id):
			near[r.chase.id] = []
		near[r.chase.id].append(r)
	for pack: Array in near.values():
		var from: PackedFloat32Array = PackedFloat32Array()
		for r: Robot in pack:
			from.append(bearing(r))
		var one: Robot = pack[0]
		var to: PackedFloat32Array = slots(from, open_sectors(one.target, one.nav(), one.get_world_3d().direct_space_state))
		for i: int in pack.size():
			(pack[i] as Robot).ring = to[i]


static func bearing(r: Robot) -> float:
	return atan2(r.global_position.x - r.target.x, r.global_position.z - r.target.z)


## Where `r` walks to get to its place: the place itself, or a point on the way round when that is
## open ground.
static func point(r: Robot) -> Vector3:
	var off: float = angle_difference(bearing(r), r.ring)
	if absf(off) > STEP:
		var way: Vector3 = _at(r, bearing(r) + clampf(off, -STEP, STEP))
		if _open(r.target, way, r.nav(), r.get_world_3d().direct_space_state):
			return way
	return _at(r, r.ring)


static func _at(r: Robot, angle: float) -> Vector3:
	return r.target + Basis(Vector3.UP, angle) * Vector3.BACK * r.kind.reach * STAND
