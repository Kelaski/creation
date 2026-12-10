class_name SpawnPicker
extends RefCounted
## Which of a map's spawn points (SpawnField) a respawn or joiner gets, on the host
## (docs/decisions/2026-12-10-spawn-anywhere.md). No nodes and no networking: Combat.find_spawn and
## TagMatch.respawn_point hand it the living enemies' feet and aim.
##
## A spot is seen by an enemy within SEEN_NEAR of it, whichever way they face, or by one whose view
## (VIEW_DEG wide round their aim's heading) holds it with a clear line from their eyes. Among the
## unseen spots, one of the FARTHEST_FEW farthest from the nearest enemy, at random. If none is
## unseen: the spot fewest enemies see, then the farthest. Spots on another player (`occupied`) are
## never used, and spots within `avoid_radius` of `avoid` (tag's tag) only when nothing else is
## left. The pick then goes through SpawnClearance.settle, for doors and players that moved.

const SEEN_NEAR: float = 12.0
const VIEW_DEG: float = 100.0
const FARTHEST_FEW: int = 10
## Eye height of the enemy and the height looked at above the spot (m), as TagSpawns.
const EYE_HEIGHT: float = TagSpawns.EYE_HEIGHT
const TARGET_HEIGHT: float = TagSpawns.TARGET_HEIGHT
## The pick looks at no more than this many spots, farthest first, before it settles for the
## fallback (keeps a pick quick when nearly everything is seen).
const MAX_TESTED: int = 400

static var _cos_half: float = cos(deg_to_rad(VIEW_DEG * 0.5))


## The spot for a player whose living enemies stand at `enemies` (feet) and look along `aims`
## (same order). With no spots, Vector3.ZERO.
static func pick(spots: Array[Vector3], enemies: Array[Vector3], aims: Array[Vector3], space: PhysicsDirectSpaceState3D, occupied: Array[Vector3], rng: RandomNumberGenerator, avoid: Vector3 = Vector3.INF, avoid_radius: float = 0.0) -> Vector3:
	if spots.is_empty():
		return Vector3.ZERO
	if enemies.is_empty():
		var free: Array[Vector3] = spots.filter(func(s: Vector3) -> bool: return not SpawnClearance.is_occupied(s, occupied))
		var any: Vector3 = (free if not free.is_empty() else spots)[rng.randi_range(0, (free if not free.is_empty() else spots).size() - 1)]
		var at: Variant = SpawnClearance.settle(space, any, occupied) if space != null else any
		return at as Vector3 if at != null else any
	var order: PackedInt32Array = _farthest_first(spots, enemies, occupied, avoid, avoid_radius)
	if order.is_empty():
		order = _farthest_first(spots, enemies, occupied, Vector3.INF, 0.0)
	if order.is_empty():
		order = _farthest_first(spots, enemies, [] as Array[Vector3], Vector3.INF, 0.0)
	var unseen: Array[Vector3] = []
	var best_fb: int = order[0]
	var best_fb_w: int = enemies.size() + 1
	for k: int in mini(order.size(), MAX_TESTED):
		var i: int = order[k]
		var w: int = watchers(spots[i], enemies, aims, space)
		if w == 0:
			unseen.append(spots[i])
			if unseen.size() >= FARTHEST_FEW:
				break
		elif w < best_fb_w:
			best_fb_w = w
			best_fb = i
	var chosen: Vector3 = unseen[rng.randi_range(0, unseen.size() - 1)] if not unseen.is_empty() else spots[best_fb]
	if space == null:
		return chosen
	var settled: Variant = SpawnClearance.settle(space, chosen, occupied)
	return settled as Vector3 if settled != null else chosen


## How many of `enemies` (looking along `aims`) see `spot`.
static func watchers(spot: Vector3, enemies: Array[Vector3], aims: Array[Vector3], space: PhysicsDirectSpaceState3D) -> int:
	var n: int = 0
	for k: int in enemies.size():
		var aim: Vector3 = aims[k] if k < aims.size() else Vector3.ZERO
		n += int(seen_by(spot, enemies[k], aim, space))
	return n


## True if an enemy standing at `enemy` (feet), looking along `aim`, sees `spot` (feet).
static func seen_by(spot: Vector3, enemy: Vector3, aim: Vector3, space: PhysicsDirectSpaceState3D) -> bool:
	if enemy.distance_to(spot) < SEEN_NEAR:
		return true
	var heading: Vector2 = Vector2(aim.x, aim.z)
	var to: Vector2 = Vector2(spot.x - enemy.x, spot.z - enemy.z)
	if heading.length_squared() > 1e-6 and heading.normalized().dot(to.normalized()) < _cos_half:
		return false
	if space == null:
		return true
	var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(enemy + Vector3(0, EYE_HEIGHT, 0), spot + Vector3(0, TARGET_HEIGHT, 0), Combat.MASK_WALLS)
	return space.intersect_ray(q).is_empty()


## Indices of `spots` not on one of `occupied` nor within `avoid_radius` of `avoid`, farthest from
## the nearest of `enemies` first (ties by index). Sorted natively: each key packs the distance in
## centimeters over the index.
static func _farthest_first(spots: Array[Vector3], enemies: Array[Vector3], occupied: Array[Vector3], avoid: Vector3, avoid_radius: float) -> PackedInt32Array:
	var keys: PackedFloat64Array = PackedFloat64Array()
	var check_avoid: bool = avoid_radius > 0.0 and avoid.is_finite()
	for i: int in spots.size():
		var s: Vector3 = spots[i]
		if check_avoid and s.distance_to(avoid) < avoid_radius:
			continue
		if not occupied.is_empty() and SpawnClearance.is_occupied(s, occupied):
			continue
		var nearest: float = 1.0e6
		for e: Vector3 in enemies:
			nearest = minf(nearest, e.distance_squared_to(s))
		var cm: float = roundf(sqrt(nearest) * 100.0) if not enemies.is_empty() else 0.0
		keys.append(cm * 1048576.0 + float(1048575 - i))
	keys.sort()
	var out: PackedInt32Array = PackedInt32Array()
	out.resize(keys.size())
	for k: int in keys.size():
		var key: float = keys[keys.size() - 1 - k]
		out[k] = 1048575 - int(fmod(key, 1048576.0))
	return out
