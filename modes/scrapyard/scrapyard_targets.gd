class_name ScrapyardTargets
extends CombatTargets
## Scrapyard's robots as Combat's targets (host): shots test each robot's capsule (RobotKind size)
## and its arm capsules (fists that stick out past the body), where the shooter saw it, the top HEAD_SHARE of it counting as the head; grenades hurt robots
## in reach like players; damage goes to ScrapyardMatch.robot_hit.

## The top of a robot this tall (share of its height) is its head.
const HEAD_SHARE: float = 0.22
## The bottom share counts as legs (the sniper's lower damage).
const LOW_SHARE: float = 0.35

var _match: ScrapyardMatch


func _init(m: ScrapyardMatch) -> void:
	_match = m


func ray(from: Vector3, dir: Vector3, max_dist: float, rewind_s: float, pierce: bool) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for r: Robot in _match.swarm.robots():
		var feet: Vector3 = _match.swarm.position_ago(r.id, rewind_s)
		var yaw: float = _match.swarm.yaw_ago(r.id, rewind_s)
		var t: float = CapsuleRay.hit(from, dir, feet, r.kind.height, r.kind.radius, max_dist)
		var on_arm: bool = false
		for c: Array in arm_capsules(feet, yaw, r.kind):
			var ta: float = CapsuleRay.hit(from, dir, c[0] as Vector3, float(c[1]), r.kind.arm_radius, max_dist)
			if ta >= 0.0 and (t < 0.0 or ta < t):
				t = ta
				on_arm = true
		if t < 0.0:
			continue
		var p: Vector3 = from + dir * t
		var up: float = (p.y - feet.y) / r.kind.height
		# An arm is a body hit (never the head, nor the legs' lower damage).
		out.append({"target": r.id, "dist": t, "point": p, "head": not on_arm and up >= 1.0 - HEAD_SHARE,
				"low": not on_arm and up <= LOW_SHARE})
	out.sort_custom(func(x: Dictionary, y: Dictionary) -> bool: return x.dist < y.dist)
	if not pierce and out.size() > 1:
		out.resize(1)
	return out


## A robot's arm hit shapes, facing `yaw` with its feet at `feet`: [[capsule bottom, height], ...]
## (none when the kind has no arm_offset).
static func arm_capsules(feet: Vector3, yaw: float, k: RobotKind) -> Array[Array]:
	var out: Array[Array] = []
	if k.arm_offset <= 0.0:
		return out
	var right: Vector3 = Vector3(cos(yaw), 0.0, -sin(yaw))  # yaw 0 faces -z, its right is +x
	var bottom: float = k.arm_bottom - k.arm_radius  # CapsuleRay's capsules stand on their bottom
	var height: float = k.arm_top - k.arm_bottom + 2.0 * k.arm_radius
	for side: float in [-1.0, 1.0]:
		out.append([feet + right * (side * k.arm_offset) + Vector3(0.0, bottom, 0.0), height])
	return out


## True if point `p` is in a robot's body or arm capsules (feet at `feet`, facing `yaw`), give or
## take `slack` m.
static func inside(p: Vector3, feet: Vector3, yaw: float, k: RobotKind, slack: float = 0.0) -> bool:
	if CapsuleRay.segment_distance(p, feet, k.height, k.radius) <= k.radius + slack:
		return true
	for c: Array in arm_capsules(feet, yaw, k):
		if CapsuleRay.segment_distance(p, c[0] as Vector3, float(c[1]), k.arm_radius) <= k.arm_radius + slack:
			return true
	return false


func hurt(id: int, attacker: int, amount: float, head: bool, _weapon: String, lethal: bool) -> void:
	var r: Robot = _match.swarm.robot(id)
	if r == null:
		return
	_match.robot_hit(id, attacker, r.hp if lethal else amount, head)


func blast(shooter: int, pos: Vector3, space: PhysicsDirectSpaceState3D) -> void:
	var w: LauncherStats = Weapons.of("gl") as LauncherStats
	for r: Robot in _match.swarm.robots():
		var c: Vector3 = CapsuleRay.closest_on_core(pos, r.global_position, r.kind.height, r.kind.radius)
		var gap: float = c.distance_to(pos) - r.kind.radius
		if gap > w.damage_radius:
			continue
		if space != null and not space.intersect_ray(PhysicsRayQueryParameters3D.create(pos, c, Combat.MASK_WALLS)).is_empty():
			continue
		var dealt: float = w.damage_at(maxf(gap, 0.0))
		if dealt > 0.0:
			_match.robot_hit(r.id, shooter, dealt, false)


func near(pos: Vector3, radius: float) -> bool:
	for r: Robot in _match.swarm.robots():
		var c: Vector3 = CapsuleRay.closest_on_core(pos, r.global_position, r.kind.height, r.kind.radius)
		if c.distance_to(pos) - r.kind.radius <= radius:
			return true
	return false
