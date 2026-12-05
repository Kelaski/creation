class_name FfaSpawns
extends RefCounted
## Which of the map's spawn points a free-for-all respawn or joiner gets, with no nodes and no
## networking (Combat.find_spawn uses it on the host). Tag's respawn rule, applied to fixed spawns
## (docs/decisions/2026-12-05-ffa-spawn-sight.md): a spawn no living enemy sees wins over one
## that is seen, and among those, the spawn farthest from the nearest living enemy. Seen means
## what TagSpawns.respawn_point means: an enemy within TagSpawns.SEEN_NEAR, or a clear ray from an
## enemy's eyes (TagSpawns.EYE_HEIGHT) to TagSpawns.TARGET_HEIGHT above the spawn. If every spawn
## is seen, the farthest one (the rule before this change).


## The spawn for a player whose living enemies stand at `enemies` (their feet). With no enemies,
## the first spawn; with no spawns, Vector3.ZERO. A null `space` checks distance only.
static func pick(spawns: Array[Vector3], enemies: Array[Vector3], space: PhysicsDirectSpaceState3D) -> Vector3:
	if spawns.is_empty():
		return Vector3.ZERO
	var best_unseen: int = -1
	var best_unseen_d: float = -1.0
	var best_seen: int = 0
	var best_seen_d: float = -1.0
	for i: int in spawns.size():
		var nearest: float = nearest_enemy(spawns[i], enemies)
		if space != null and seen(spawns[i], enemies, space):
			if nearest > best_seen_d:
				best_seen_d = nearest
				best_seen = i
		elif nearest > best_unseen_d:
			best_unseen_d = nearest
			best_unseen = i
	return spawns[best_unseen if best_unseen >= 0 else best_seen]


## Distance from `spawn` to the nearest of `enemies` (INF with none).
static func nearest_enemy(spawn: Vector3, enemies: Array[Vector3]) -> float:
	var nearest: float = INF
	for e: Vector3 in enemies:
		nearest = minf(nearest, e.distance_to(spawn))
	return nearest


## True if any of `enemies` is within TagSpawns.SEEN_NEAR of `spawn` or has a clear line to it.
static func seen(spawn: Vector3, enemies: Array[Vector3], space: PhysicsDirectSpaceState3D) -> bool:
	for e: Vector3 in enemies:
		if e.distance_to(spawn) < TagSpawns.SEEN_NEAR or sees(space, e, spawn):
			return true
	return false


## True if an eye at `from` (feet) + TagSpawns.EYE_HEIGHT has a clear line to `to` (feet) +
## TagSpawns.TARGET_HEIGHT, past walls (Combat.MASK_WALLS).
static func sees(space: PhysicsDirectSpaceState3D, from: Vector3, to: Vector3) -> bool:
	var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(from + Vector3(0, TagSpawns.EYE_HEIGHT, 0), to + Vector3(0, TagSpawns.TARGET_HEIGHT, 0), Combat.MASK_WALLS)
	return space.intersect_ray(q).is_empty()
