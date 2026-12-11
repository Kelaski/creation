class_name ScrapyardTargets
extends CombatTargets
## Scrapyard's robots as Combat's targets (host): shots and the bat's swing test each robot's own
## shapes (RobotHitboxes), where it was and in the pose it had when the shooter saw it; grenades
## hurt robots in reach like players (their whole-body capsule); damage goes to
## ScrapyardMatch.robot_hit.

## Shots at a robot's head do the weapon's head damage (off: the same as its body).
const HEADSHOTS: bool = true

var _match: ScrapyardMatch


func _init(m: ScrapyardMatch) -> void:
	_match = m


func ray(from: Vector3, dir: Vector3, max_dist: float, rewind_s: float, pierce: bool) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var reach: float = max_dist
	for r: Robot in _match.swarm.robots():
		var s: Array = _match.swarm.state_ago(r.id, rewind_s)
		var hit: Dictionary = RobotHitboxes.ray(from, dir, s[0] as Vector3, float(s[1]), r.kind, s[2] as Vector3, reach)
		if hit.is_empty():
			continue
		var t: float = hit["t"]
		if not pierce:
			reach = t  # only a nearer robot matters now
		var zone: int = hit["zone"]
		out.append({"target": r.id, "dist": t, "point": from + dir * t, "part": hit["part"],
				"head": HEADSHOTS and zone == RobotHitboxes.Zone.HEAD, "low": zone == RobotHitboxes.Zone.LEGS})
	out.sort_custom(func(x: Dictionary, y: Dictionary) -> bool: return x.dist < y.dist)
	if not pierce and out.size() > 1:
		out.resize(1)
	return out


func box(center: Vector3, basis: Basis, half: Vector3, rewind_s: float) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for r: Robot in _match.swarm.robots():
		var s: Array = _match.swarm.state_ago(r.id, rewind_s)
		var hit: Dictionary = RobotHitboxes.box(center, basis, half, s[0] as Vector3, float(s[1]), r.kind, s[2] as Vector3)
		if not hit.is_empty():
			out.append({"target": r.id, "point": hit["point"]})
	return out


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
