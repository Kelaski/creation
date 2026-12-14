class_name TrainingTargets
extends CombatTargets
## Training's dummies as Combat's targets: each is tested with a standing player's hitboxes
## (PlayerHitboxes), so a shot that hits a dummy would have hit a player there. They never move, so
## there is nothing to rewind.

## A standing player's movement capsule (player.tscn), for blasts and the grenade's fuse.
const BODY_HEIGHT: float = 1.584
const BODY_RADIUS: float = 0.334

var _match: TrainingMatch


func _init(m: TrainingMatch) -> void:
	_match = m


func ray(from: Vector3, dir: Vector3, max_dist: float, _rewind_s: float, pierce: bool) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for d: TrainingDummy in _match.standing():
		var hb: Dictionary = PlayerHitboxes.ray(from, dir, d.global_position, d.global_rotation.y, false, max_dist)
		if hb.is_empty():
			continue
		out.append({"target": d.id, "dist": float(hb.t), "point": from + dir * float(hb.t),
				"head": int(hb.zone) == PlayerHitboxes.Zone.HEAD, "low": int(hb.zone) == PlayerHitboxes.Zone.LEGS})
	out.sort_custom(func(x: Dictionary, y: Dictionary) -> bool: return x.dist < y.dist)
	if not pierce and out.size() > 1:
		out.resize(1)
	return out


func box(center: Vector3, basis: Basis, half: Vector3, _rewind_s: float) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for d: TrainingDummy in _match.standing():
		var hit: Dictionary = PlayerHitboxes.box(center, basis, half, d.global_position, d.global_rotation.y, false)
		if not hit.is_empty():
			out.append({"target": d.id, "point": hit.point})
	return out


func hurt(id: int, attacker: int, amount: float, head: bool, _weapon: String, lethal: bool) -> void:
	_match.dummy_hit(id, attacker, amount, head, lethal)


func blast(shooter: int, pos: Vector3, space: PhysicsDirectSpaceState3D) -> void:
	var w: LauncherStats = Weapons.of("gl") as LauncherStats
	for d: TrainingDummy in _match.standing():
		var c: Vector3 = _core(d, pos)
		var gap: float = c.distance_to(pos) - BODY_RADIUS
		if gap > w.damage_radius:
			continue
		if space != null and not space.intersect_ray(PhysicsRayQueryParameters3D.create(pos, c, Combat.MASK_WALLS)).is_empty():
			continue
		_match.dummy_hit(d.id, shooter, w.damage_at(maxf(gap, 0.0)), false, false)


func near(pos: Vector3, radius: float) -> bool:
	for d: TrainingDummy in _match.standing():
		if _core(d, pos).distance_to(pos) - BODY_RADIUS <= radius:
			return true
	return false


func points() -> Array[Vector3]:
	var out: Array[Vector3] = []
	for d: TrainingDummy in _match.dummies():
		out.append(d.global_position)
	return out


func _core(d: TrainingDummy, pos: Vector3) -> Vector3:
	return CapsuleRay.closest_on_core(pos, d.global_position, BODY_HEIGHT, BODY_RADIUS)
