class_name PlayerHitboxes
extends RefCounted
## The player's hitboxes (docs/decisions/2026-12-07-player-model-hitboxes.md): one simple shape per
## body part (capsules for the head and neck, chest, pelvis, thighs, shins and feet), standing and
## crouched. Shots test these, not the movement capsule (that one is only for movement, walls and
## doors); a shot through a gap misses. Pure maths, no physics: LagCompensation tests rays against
## where a player was at the shooter's view tick.
##
## Player space: feet at the origin, facing -Z, +X the player's right, y up. A part is a core
## segment a..b and a radius (a sphere when a == b). The model (player.glb, from
## assets/source/characters/player_py/player_model.py, which measures these numbers from it) is built
## in the standing pose; PlayerVisuals moves each mesh part with part_transform, so the body on screen
## and the hitboxes always agree. Every shape stays within the movement capsule's height.

enum Zone { HEAD, TORSO, LEGS }

const _DATA: GDScript = preload("res://player/player_hitboxes_data.gd")
## The parts, measured from the model by its generator (player_hitboxes_data.gd): name, zone, r,
## standing core segment a..b, "crouch" (the turn-and-move from standing to crouched) and "joint"
## (the part a shin or foot hangs from: it moves with that part's b, so knees and ankles stay joined;
## a shin's capsule stops short of the floor, so it gives its ankle as "end" instead).
const PARTS: Array[Dictionary] = _DATA.PARTS
## How far the arms (drawn, not hittable) and the held gun move when crouched; they keep their angle.
const ARMS_CROUCH_SHIFT: Vector3 = _DATA.ARMS_CROUCH_SHIFT
## A head hit this close behind the nearest hit still counts (m): the neck and jaw overlap the top
## of the chest, and a shot at the face should be a headshot.
const HEAD_PRIORITY: float = 0.12


## The nearest part a ray hits on a player standing at `feet`, turned `yaw` about y, crouched or not:
## {"t": distance along dir, "part": name, "zone": Zone}, or {} for no hit within max_dist.
## `dir` is unit length. A ray starting inside a part hits it at 0.
static func ray(from: Vector3, dir: Vector3, feet: Vector3, yaw: float, crouched: bool, max_dist: float) -> Dictionary:
	var to_local := Basis(Vector3.UP, -yaw)
	var o: Vector3 = to_local * (from - feet)
	var d: Vector3 = to_local * dir
	var best: Dictionary = {}
	var head: Dictionary = {}
	for part: Dictionary in PARTS:
		var seg: Array[Vector3] = segment(part, 1.0 if crouched else 0.0)
		var t: float = ray_capsule(o, d, seg[0], seg[1], part.r)
		if t < 0.0 or t > max_dist:
			continue
		var hit: Dictionary = {"t": t, "part": part.name, "zone": int(part.zone)}
		if int(part.zone) == Zone.HEAD:
			head = hit
		if best.is_empty() or t < float(best.t):
			best = hit
	if not head.is_empty() and float(head.t) - float(best.t) <= HEAD_PRIORITY:
		return head
	return best


## The part nearest the middle of a box that the box touches, on a player standing at `feet`,
## turned `yaw`, crouched or not: {"point": the nearest point of that part's core (world), "part":
## name}, or {} if the box touches no part. The box is centered on `center`, turned by `basis`
## (orthonormal), with half sizes `half` along the basis' axes. For the bat's swing.
static func box(center: Vector3, basis: Basis, half: Vector3, feet: Vector3, yaw: float, crouched: bool) -> Dictionary:
	var to_box: Basis = basis.transposed()
	var from_local := Basis(Vector3.UP, yaw)
	var best: Dictionary = {}
	var best_d: float = INF
	for part: Dictionary in PARTS:
		var seg: Array[Vector3] = segment(part, 1.0 if crouched else 0.0)
		var a: Vector3 = to_box * (feet + from_local * seg[0] - center)
		var b: Vector3 = to_box * (feet + from_local * seg[1] - center)
		# The distance from a point moving along a..b to the box is convex: narrow in on its lowest.
		var lo: float = 0.0
		var hi: float = 1.0
		for i: int in 24:
			var m1: float = lo + (hi - lo) / 3.0
			var m2: float = hi - (hi - lo) / 3.0
			if _box_dist(a.lerp(b, m1), half) <= _box_dist(a.lerp(b, m2), half):
				hi = m2
			else:
				lo = m1
		var t: float = (lo + hi) * 0.5
		var d: float = _box_dist(a.lerp(b, t), half)
		if d <= float(part.r) and d < best_d:
			best_d = d
			best = {"point": feet + from_local * seg[0].lerp(seg[1], t), "part": part.name}
	return best


## Distance from p to the box of half sizes `half` centered on the origin (0 inside).
static func _box_dist(p: Vector3, half: Vector3) -> float:
	return (p.abs() - half).max(Vector3.ZERO).length()


## A part's core segment [a, b] at crouch blend `c` (0 standing, 1 crouched), in player space.
static func segment(part: Dictionary, c: float) -> Array[Vector3]:
	var x: Transform3D = part_transform(part, c)
	return [x * (part.a as Vector3), x * (part.b as Vector3)]


## Moves the part from its standing pose to crouch blend `c`: its turn eases in, and its a goes in
## a straight line to the crouched spot (or stays on its parent's end, for a shin or foot).
## PlayerVisuals puts each mesh part at this transform (the model is built standing).
static func part_transform(part: Dictionary, c: float) -> Transform3D:
	var full: Transform3D = part.crouch
	var a: Vector3 = part.a
	var basis: Basis = Basis.IDENTITY.slerp(full.basis.orthonormalized(), c)
	var a2: Vector3 = a.lerp(full * a, c)
	if part.has("joint"):
		var parent: Dictionary = part_named(part.joint)
		var end: Vector3 = parent.get("end", parent.b)
		a2 = part_transform(parent, c) * end + (a - end)
	return Transform3D(basis, a2 - basis * a)


## The part named `name`, or {}.
static func part_named(name: String) -> Dictionary:
	for part: Dictionary in PARTS:
		if part.name == name:
			return part
	return {}


## Distance along unit `dir` to where the ray from `o` enters the capsule with core a..b and radius r
## (a sphere when a == b), or -1.0 for no hit. A ray starting inside returns 0.0.
static func ray_capsule(o: Vector3, dir: Vector3, a: Vector3, b: Vector3, r: float) -> float:
	var ba: Vector3 = b - a
	var baba: float = ba.dot(ba)
	if _closest_on(o, a, ba, baba).distance_to(o) <= r:
		return 0.0
	var best: float = INF
	if baba > 0.000001:
		# The side: an infinite cylinder round the segment, clipped to its length.
		var oa: Vector3 = o - a
		var bard: float = ba.dot(dir)
		var baoa: float = ba.dot(oa)
		var k2: float = baba - bard * bard
		if k2 > 0.000001:
			var k1: float = baba * oa.dot(dir) - baoa * bard
			var k0: float = baba * oa.dot(oa) - baoa * baoa - r * r * baba
			var h: float = k1 * k1 - k2 * k0
			if h >= 0.0:
				var t: float = (-k1 - sqrt(h)) / k2
				var y: float = baoa + t * bard
				if t >= 0.0 and y >= 0.0 and y <= baba:
					best = t
	best = minf(best, _sphere(o, dir, a, r))
	best = minf(best, _sphere(o, dir, b, r))
	return -1.0 if is_inf(best) else best


static func _closest_on(p: Vector3, a: Vector3, ba: Vector3, baba: float) -> Vector3:
	if baba <= 0.000001:
		return a
	return a + ba * clampf((p - a).dot(ba) / baba, 0.0, 1.0)


static func _sphere(o: Vector3, dir: Vector3, center: Vector3, r: float) -> float:
	var oc: Vector3 = o - center
	var b: float = oc.dot(dir)
	var c: float = oc.length_squared() - r * r
	var disc: float = b * b - c
	if disc < 0.0:
		return INF
	var t: float = -b - sqrt(disc)
	return t if t >= 0.0 else INF
