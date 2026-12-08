class_name PlayerHitboxes
extends RefCounted
## The player's hitboxes (docs/decisions/2026-12-07-player-model-hitboxes.md): one simple shape per
## body part, a sphere for the head and capsules for the chest, pelvis, thighs, shins and feet,
## standing and crouched. Shots test these, not the movement capsule (that one is only for movement, walls and
## doors); a shot through a gap misses. Pure maths, no physics: LagCompensation tests rays against
## where a player was at the shooter's view tick.
##
## Player space: feet at the origin, facing -Z, +X the player's right, y up. A part is a core
## segment a..b and a radius (a sphere when a == b). The model (player.glb, from
## assets/source/characters/player_py/player_model.py, which uses these same numbers) is built in the
## standing pose; PlayerVisuals moves each mesh part with part_transform, so the body on screen and
## the hitboxes always agree. Every shape stays within the movement capsule's radius and height.

enum Zone { HEAD, TORSO, LEGS }

const LEG_X: float = 0.09  ## each leg's center line, off the middle
const THIGH_R: float = 0.075
const SHIN_R: float = 0.06
const FOOT_R: float = 0.045
const HEAD_R: float = 0.11
const CHEST_R: float = 0.11
const PELVIS_R: float = 0.12

## name, zone, radius, standing a / b, crouched a / b. Human proportions on the 1.584 m body: a head
## about a seventh of the height, shoulders at 1.31, hips at 0.80, knees at 0.43. Thighs run
## hip -> knee, shins knee -> ankle; a part keeps its length crouched (it turns and moves, it never
## stretches; only the crouched direction counts). A shin hangs from its thigh and a foot from its
## shin ("joint"): the part moves with the parent's b, so the knee and ankle stay joined mid-crouch.
const PARTS: Array[Dictionary] = [
	{"name": "head", "zone": Zone.HEAD, "r": HEAD_R,
		"a": Vector3(0, 1.474, 0), "b": Vector3(0, 1.474, 0),
		"ca": Vector3(0, 0.90, -0.10), "cb": Vector3(0, 0.90, -0.10)},
	{"name": "chest", "zone": Zone.TORSO, "r": CHEST_R,
		"a": Vector3(-0.08, 1.20, 0), "b": Vector3(0.08, 1.20, 0),
		"ca": Vector3(-0.08, 0.72, -0.04), "cb": Vector3(0.08, 0.72, -0.04)},
	{"name": "pelvis", "zone": Zone.TORSO, "r": PELVIS_R,
		"a": Vector3(0, 0.86, 0), "b": Vector3(0, 1.02, 0),
		"ca": Vector3(0, 0.50, 0.11), "cb": Vector3(0, 0.63, 0.04)},
	{"name": "thigh_r", "zone": Zone.LEGS, "r": THIGH_R,
		"a": Vector3(LEG_X, 0.80, 0), "b": Vector3(LEG_X, 0.43, 0),
		"ca": Vector3(LEG_X, 0.46, 0.165), "cb": Vector3(LEG_X, 0.40, -0.20)},
	{"name": "shin_r", "zone": Zone.LEGS, "r": SHIN_R, "joint": "thigh_r",
		"a": Vector3(LEG_X, 0.43, 0), "b": Vector3(LEG_X, 0.08, 0),
		"ca": Vector3(LEG_X, 0.40, -0.20), "cb": Vector3(LEG_X, 0.08, -0.06)},
	{"name": "foot_r", "zone": Zone.LEGS, "r": FOOT_R, "joint": "shin_r",
		"a": Vector3(LEG_X, FOOT_R, 0.05), "b": Vector3(LEG_X, FOOT_R, -0.08),
		"ca": Vector3(LEG_X, FOOT_R, -0.01), "cb": Vector3(LEG_X, FOOT_R, -0.14)},
	{"name": "thigh_l", "zone": Zone.LEGS, "r": THIGH_R,
		"a": Vector3(-LEG_X, 0.80, 0), "b": Vector3(-LEG_X, 0.43, 0),
		"ca": Vector3(-LEG_X, 0.46, 0.165), "cb": Vector3(-LEG_X, 0.40, -0.20)},
	{"name": "shin_l", "zone": Zone.LEGS, "r": SHIN_R, "joint": "thigh_l",
		"a": Vector3(-LEG_X, 0.43, 0), "b": Vector3(-LEG_X, 0.08, 0),
		"ca": Vector3(-LEG_X, 0.40, -0.20), "cb": Vector3(-LEG_X, 0.08, -0.06)},
	{"name": "foot_l", "zone": Zone.LEGS, "r": FOOT_R, "joint": "shin_l",
		"a": Vector3(-LEG_X, FOOT_R, 0.05), "b": Vector3(-LEG_X, FOOT_R, -0.08),
		"ca": Vector3(-LEG_X, FOOT_R, -0.01), "cb": Vector3(-LEG_X, FOOT_R, -0.14)},
]


## The nearest part a ray hits on a player standing at `feet`, turned `yaw` about y, crouched or not:
## {"t": distance along dir, "part": name, "zone": Zone}, or {} for no hit within max_dist.
## `dir` is unit length. A ray starting inside a part hits it at 0.
static func ray(from: Vector3, dir: Vector3, feet: Vector3, yaw: float, crouched: bool, max_dist: float) -> Dictionary:
	var to_local := Basis(Vector3.UP, -yaw)
	var o: Vector3 = to_local * (from - feet)
	var d: Vector3 = to_local * dir
	var best: Dictionary = {}
	for part: Dictionary in PARTS:
		var seg: Array[Vector3] = segment(part, 1.0 if crouched else 0.0)
		var t: float = ray_capsule(o, d, seg[0], seg[1], part.r)
		if t < 0.0 or t > max_dist:
			continue
		if best.is_empty() or t < float(best.t):
			best = {"t": t, "part": part.name, "zone": part.zone}
	return best


## A part's core segment [a, b] at crouch blend `c` (0 standing, 1 crouched), in player space. The
## segment turns about a as a moves, so its length never changes.
static func segment(part: Dictionary, c: float) -> Array[Vector3]:
	var x: Transform3D = part_transform(part, c)
	return [x * (part.a as Vector3), x * (part.b as Vector3)]


## Moves the part from its standing pose to crouch blend `c`: turns it about its standing a, so the
## segment's direction goes from the standing one to the crouched one, and carries a to its blended
## spot. PlayerVisuals puts each mesh part at this transform (the model is built standing).
static func part_transform(part: Dictionary, c: float) -> Transform3D:
	var a: Vector3 = part.a
	var a2: Vector3 = (part.a as Vector3).lerp(part.ca, c)
	if part.has("joint"):
		var parent: Dictionary = part_named(part.joint)
		a2 = segment(parent, c)[1] + (a - (parent.b as Vector3))
	var d0: Vector3 = (part.b as Vector3) - a
	var d1: Vector3 = (part.cb as Vector3) - (part.ca as Vector3)
	var basis := Basis.IDENTITY
	if d0.length_squared() > 0.000001 and d1.length_squared() > 0.000001:
		var full := Basis(Quaternion(d0.normalized(), d1.normalized()))
		basis = Basis.IDENTITY.slerp(full, c)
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
