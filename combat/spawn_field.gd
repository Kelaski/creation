class_name SpawnField
extends RefCounted
## Every place on a map a player may spawn (docs/decisions/2026-12-10-spawn-anywhere.md), found by
## scanning the map's own collision, so no map needs hand-placed points. Built once per map on the
## host (Combat.spawn_field); SpawnPicker chooses among the points.
##
## The scan: a grid of columns STEP apart over the map's floor circle; down each column, every
## floor (Motor.L_FLOOR or L_SOLID: streets, interior floors, roofs; not furniture or props, which
## are L_WALL) that faces up and has room for a standing player (SpawnClearance.is_free). A point
## under a table or in a wall fails that test. Then only points a player can get to stay:
## the ones joined by walking to a seed (the map's spawn markers), or on a roof: a patch of at
## least ROOF_MIN_POINTS points, ROOF_MIN_Y above the lowest seed, open to the sky. That leaves out
## sealed rooms and the tops of pillars, signs and bus stops.

## Grid spacing (m). 1 m finds a doorway's middle and keeps a small map's scan well under a second.
const STEP: float = 1.0
## Columns start this far above the map's center (m): under the sky barrier, over every roof.
const TOP: float = 50.0
## How far down a column looks (m below the center).
const BOTTOM: float = 5.0
## A floor this steep or less (its normal's y at least this) is one a player stands on.
const MIN_NORMAL_Y: float = 0.7
## Only every SPAWN_EVERY-th column (each way) gives spawn points, so a pick weighs fewer of them;
## the rest only join floors.
const SPAWN_EVERY: int = 2
## A walk-only point (a stair or ramp) has room for a player this much higher (m).
const WALK_LIFT: float = 0.4
## Floors per column at most.
const MAX_LAYERS: int = 12
## Two points are joined if they are within LINK_CELLS grid cells, their heights differ by at most
## LINK_SLOPE per meter apart plus LINK_STEP (stairs and ramps), and lines between them LINK_LIFT and
## LINK_LIFT + 1 m above the floor meet no wall.
const LINK_CELLS: int = 2
const LINK_SLOPE: float = 1.0
const LINK_STEP: float = 0.45
const LINK_LIFT: float = 0.6
const LINK_MASK: int = Motor.L_FLOOR | Motor.L_WALL | Motor.L_SOLID | Motor.L_BORDER | Motor.L_WINDOW
## A patch not joined to a seed is kept as a roof if it has this many points, sits this high over
## the lowest seed (m) and more than half its points see the sky.
const ROOF_MIN_POINTS: int = 12
const ROOF_MIN_Y: float = 2.0
const SKY_MASK: int = Motor.L_FLOOR | Motor.L_WALL | Motor.L_SOLID | Motor.L_BORDER | Motor.L_WINDOW
const FLOOR_MASK: int = Motor.L_FLOOR | Motor.L_SOLID


## The spawn points of the map whose floor is the circle of `radius` round `center`. `seeds` are
## places players surely reach (the spawn markers); with none, every patch counts as reached.
static func build(space: PhysicsDirectSpaceState3D, center: Vector3, radius: float, seeds: Array[Vector3]) -> Array[Vector3]:
	var pts: Array[Vector3] = []
	var spawnable: PackedByteArray = PackedByteArray()
	var cells: Dictionary[Vector2i, PackedInt32Array] = {}
	var n: int = ceili(radius / STEP)
	for ix: int in range(-n, n + 1):
		for iz: int in range(-n, n + 1):
			var off: Vector2 = Vector2(ix, iz) * STEP
			if off.length() > radius:
				continue
			var col: PackedInt32Array = PackedInt32Array()
			for f: Array in _column(space, center + Vector3(off.x, 0, off.y)):
				col.append(pts.size())
				pts.append(f[0] as Vector3)
				spawnable.append(int(f[1] as bool and ix % SPAWN_EVERY == 0 and iz % SPAWN_EVERY == 0))
			if not col.is_empty():
				cells[Vector2i(ix, iz)] = col
	var group: PackedInt32Array = _groups(space, pts, cells)
	var keep: Dictionary[int, bool] = {}
	var low: float = INF
	for s: Vector3 in seeds:
		low = minf(low, s.y)
		var g: int = _group_near(s, pts, group, center)
		if g >= 0:
			keep[g] = true
	if seeds.is_empty():
		for g: int in group:
			keep[g] = true
	else:
		_keep_roofs(space, pts, group, keep, low)
	var out: Array[Vector3] = []
	for i: int in pts.size():
		if spawnable[i] == 1 and keep.has(group[i]):
			out.append(pts[i])
	return out


## Every floor down the column at `at` (x, z; y is the map's center height) a player can walk on,
## top first, as [point, spawnable]: spawnable if a standing player fits there
## (SpawnClearance.is_free), walk-only if they fit only WALK_LIFT higher (stairs and ramps, whose
## slope the standing test's capsule dips into). Walk-only points join floors; nobody spawns on them.
static func _column(space: PhysicsDirectSpaceState3D, at: Vector3) -> Array[Array]:
	var out: Array[Array] = []
	var from: Vector3 = Vector3(at.x, at.y + TOP, at.z)
	var to: Vector3 = Vector3(at.x, at.y - BOTTOM, at.z)
	for k: int in MAX_LAYERS:
		var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(from, to, FLOOR_MASK)
		q.hit_back_faces = false
		q.hit_from_inside = false
		var hit: Dictionary = space.intersect_ray(q)
		if hit.is_empty():
			break
		var p: Vector3 = hit["position"] as Vector3
		if (hit["normal"] as Vector3).y >= MIN_NORMAL_Y:
			if SpawnClearance.is_free(space, p):
				out.append([p, true])
			elif SpawnClearance.is_free(space, p + Vector3(0, WALK_LIFT, 0)):
				out.append([p, false])
		from = p - Vector3(0, 0.02, 0)
		if from.y <= to.y:
			break
	return out


## A group number per point: points joined by walking share one.
static func _groups(space: PhysicsDirectSpaceState3D, pts: Array[Vector3], cells: Dictionary[Vector2i, PackedInt32Array]) -> PackedInt32Array:
	var parent: PackedInt32Array = PackedInt32Array()
	parent.resize(pts.size())
	for i: int in pts.size():
		parent[i] = i
	for cell: Vector2i in cells:
		var here: PackedInt32Array = cells[cell]
		for dx: int in range(0, LINK_CELLS + 1):
			for dz: int in range(-LINK_CELLS, LINK_CELLS + 1):
				if dx == 0 and dz <= 0:
					continue  # each pair of cells once
				var other: Vector2i = cell + Vector2i(dx, dz)
				if not cells.has(other):
					continue
				for a: int in here:
					for b: int in cells[other]:
						if _find(parent, a) != _find(parent, b) and _linked(space, pts[a], pts[b]):
							parent[_find(parent, a)] = _find(parent, b)
		# Points stacked in one cell (floors of a building) are never joined directly.
	var out: PackedInt32Array = PackedInt32Array()
	out.resize(pts.size())
	for i: int in pts.size():
		out[i] = _find(parent, i)
	return out


static func _find(parent: PackedInt32Array, i: int) -> int:
	while parent[i] != i:
		parent[i] = parent[parent[i]]
		i = parent[i]
	return i


## True if a player walks between floor points `a` and `b` (neighbors on the grid).
static func _linked(space: PhysicsDirectSpaceState3D, a: Vector3, b: Vector3) -> bool:
	var flat: float = Vector2(a.x - b.x, a.z - b.z).length()
	if absf(a.y - b.y) > flat * LINK_SLOPE + LINK_STEP:
		return false
	# Two lines along the floor between them, at knee and head height: a wall, a closed room's side
	# or a low beam in between blocks the way.
	for lift: float in [LINK_LIFT, LINK_LIFT + 1.0]:
		var up: Vector3 = Vector3(0, lift, 0)
		var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(a + up, b + up, LINK_MASK)
		if not space.intersect_ray(q).is_empty():
			return false
	return true


## The group of the point nearest `seed` (within 3 m, by height too), or -1.
static func _group_near(seed: Vector3, pts: Array[Vector3], group: PackedInt32Array, _center: Vector3) -> int:
	var best: int = -1
	var best_d: float = 3.0
	for i: int in pts.size():
		var d: float = pts[i].distance_to(seed)
		if d < best_d:
			best_d = d
			best = group[i]
	return best


## Adds to `keep` every group that is a roof (see the top of this file).
static func _keep_roofs(space: PhysicsDirectSpaceState3D, pts: Array[Vector3], group: PackedInt32Array, keep: Dictionary[int, bool], low: float) -> void:
	var members: Dictionary[int, PackedInt32Array] = {}
	for i: int in pts.size():
		if not keep.has(group[i]):
			if not members.has(group[i]):
				members[group[i]] = PackedInt32Array()
			members[group[i]].append(i)
	for g: int in members:
		var idx: PackedInt32Array = members[g]
		if idx.size() < ROOF_MIN_POINTS:
			continue
		var open: int = 0
		var high: int = 0
		for i: int in idx:
			high += int(pts[i].y >= low + ROOF_MIN_Y)
			var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(pts[i] + Vector3(0, 0.3, 0), pts[i] + Vector3(0, TOP, 0), SKY_MASK)
			open += int(space.intersect_ray(q).is_empty())
		if high * 2 > idx.size() and open * 2 > idx.size():
			keep[g] = true
