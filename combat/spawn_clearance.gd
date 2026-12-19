class_name SpawnClearance
extends RefCounted
## Whether a player fits at a spawn, with no nodes and no networking (the host's spawn pickers use
## it): room for a standing capsule clear of walls, doors, props and furniture (Combat.MASK_WALLS),
## and no other player standing there (players pass through each other, so nothing else stops two
## from spawning inside one another). settle() nudges a blocked or occupied spawn to the nearest
## free floor that is in plain reach of it (never through a wall).

## The test capsule: the player's own (0.334 m radius, 1.584 m tall, player.tscn) with margin,
## its bottom LIFT above the floor so the floor itself doesn't count.
const RADIUS: float = 0.42
const HEIGHT: float = 1.75
const LIFT: float = 0.075
## Another player this close (m, horizontally) and this close in height occupies a spot: two
## capsules of 0.334 m need 0.67 m; the rest is room to move.
const OCCUPIED_RADIUS: float = 1.2
const OCCUPIED_HEIGHT: float = 2.0
## settle() looks out ring by ring: rings NUDGE_STEP apart, NUDGE_RINGS of them.
const NUDGE_STEP: float = 0.75
const NUDGE_RINGS: int = 4
const NUDGE_REACH: float = NUDGE_STEP * NUDGE_RINGS
## A nudged point must be in plain line of the spawn at this height (m) above the floor.
const REACH_HEIGHT: float = 0.9

static var _capsule: CapsuleShape3D


## No wall, door, prop or furniture where a player would stand with their feet at `feet`.
static func is_free(space: PhysicsDirectSpaceState3D, feet: Vector3) -> bool:
	return overlaps(space, feet, 1).is_empty()


## What a player standing at `feet` would overlap (up to `limit` colliders).
static func overlaps(space: PhysicsDirectSpaceState3D, feet: Vector3, limit: int = 8) -> Array[Dictionary]:
	if _capsule == null:
		_capsule = CapsuleShape3D.new()
		_capsule.radius = RADIUS
		_capsule.height = HEIGHT
	var q: PhysicsShapeQueryParameters3D = PhysicsShapeQueryParameters3D.new()
	q.shape = _capsule
	q.transform = Transform3D(Basis.IDENTITY, feet + Vector3(0, HEIGHT * 0.5 + LIFT, 0))
	q.collision_mask = Combat.MASK_BODIES
	return space.intersect_shape(q, limit)


## True if one of `others` (players' feet, or spawns already handed out) stands at `feet`.
static func is_occupied(feet: Vector3, others: Array[Vector3]) -> bool:
	for o: Vector3 in others:
		if absf(o.y - feet.y) < OCCUPIED_HEIGHT and Vector2(o.x - feet.x, o.z - feet.z).length() < OCCUPIED_RADIUS:
			return true
	return false


## `spot` if a player fits there and nobody stands on it; else the nearest such floor point within
## NUDGE_REACH that a straight line from `spot` reaches past no wall; else null.
static func settle(space: PhysicsDirectSpaceState3D, spot: Vector3, others: Array[Vector3]) -> Variant:
	if is_free(space, spot) and not is_occupied(spot, others):
		return spot
	var eye: Vector3 = spot + Vector3(0, REACH_HEIGHT, 0)
	for r: int in range(1, NUDGE_RINGS + 1):
		var n: int = r * 6
		for i: int in n:
			var a: float = TAU * i / n
			var p: Vector3 = spot + Vector3(cos(a), 0.0, sin(a)) * (r * NUDGE_STEP)
			var f: Variant = TagSpawns.floor_below(space, p)
			if f == null:
				continue
			var feet: Vector3 = f as Vector3
			if absf(feet.y - spot.y) > 1.0 or not is_free(space, feet) or is_occupied(feet, others):
				continue
			var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(eye, feet + Vector3(0, REACH_HEIGHT, 0), Combat.MASK_WALLS)
			if space.intersect_ray(q).is_empty():
				return feet
	return null
