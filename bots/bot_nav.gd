class_name BotNav
extends ScrapyardNav
## The bots' ground routes (docs/decisions/2026-12-10-lobby-bots.md): the same navigation mesh
## Scrapyard's robots walk, baked on the host from the arena's own collision, so it matches any
## map as built. Baked off the main thread, so the match doesn't hitch as it starts; bots stand
## guard until it is ready. Host only, never rollback state.

signal baked(ok: bool)

## The "mainland" is the biggest connected part of the routes (the streets and all they lead to).
## Rooms and upper floors people only leave over a rail or through a window are cut off from it.
const HOME_TRIES: int = 14
const MAINLAND_CELL: float = 1.0
## A route counts as arriving when it ends this close to where it was asked to go (m).
const ARRIVE: float = 1.2
## Ways out of a cut-off place are looked for this far out (m), in this many directions, and at
## these heights below the bot's feet (m).
const ESCAPE_RINGS: Array[float] = [2.0, 3.0, 4.5, 6.0, 8.0, 11.0]
const ESCAPE_ANGLES: int = 16
const ESCAPE_DROPS: Array[float] = [0.0, 3.0, 6.0, 9.0]

var _baking: bool = false
var _home: Vector3 = Vector3.ZERO
var _mainland: Dictionary[Vector3i, bool] = {}


func _init() -> void:
	agent_radius = 0.4  # the player's capsule (0.334 m) and room to round corners; whole cells


## Starts the bake; `baked` fires when the routes can be queried.
func bake_async(root: Node3D) -> void:
	if _baking:
		return
	_baking = true
	var source: NavigationMeshSourceGeometryData3D = _parse(root)
	NavigationServer3D.bake_from_source_geometry_data_async(_mesh, source, _on_baked)


func _on_baked() -> void:
	_baking = false
	if not is_inside_tree():
		return
	var ok: bool = _install()
	if ok:
		_pick_home()
	baked.emit(ok)


func bake(root: Node3D, mask: int = WORLD_MASK, _climbing: bool = false) -> bool:
	var ok: bool = super(root, mask, false)  # bots walk: the robots' climbs aren't for them
	if ok:
		_pick_home()
	return ok


## The mainland's reference point: of a few random points, the one most of the others can be
## reached from.
func _pick_home() -> void:
	_mainland.clear()
	var points: Array[Vector3] = []
	for i: int in HOME_TRIES:
		points.append(random_point())
	var best: int = -1
	for a: Vector3 in points:
		var n: int = 0
		for b: Vector3 in points:
			if reaches(a, b):
				n += 1
		if n > best:
			best = n
			_home = a


## True when a route from `from` really arrives at `to`.
func reaches(from: Vector3, to: Vector3) -> bool:
	var route: PackedVector3Array = path(from, to)
	if route.is_empty():
		return false
	var end: Vector3 = route[route.size() - 1]
	var want: Vector3 = closest(to)
	return end.distance_to(want) < ARRIVE


## True when `at` is on the mainland: a route leads from there to the streets. False up on a
## cut-off floor, in a closed room, or off the routes altogether (in the air, on a roof's edge).
func on_mainland(at: Vector3) -> bool:
	if not _map.is_valid():
		return true
	var c: Vector3 = closest(at)
	if Vector2(c.x - at.x, c.z - at.z).length() > 1.0 or absf(c.y - at.y) > 1.5:
		return false
	var key := Vector3i((c / MAINLAND_CELL).round())
	if not _mainland.has(key):
		_mainland[key] = reaches(_home, c)
	return _mainland[key]


## A random point of the mainland (falls back to any point after a few tries).
func random_mainland_point() -> Vector3:
	var at: Vector3 = random_point()
	for i: int in 6:
		if on_mainland(at):
			break
		at = random_point()
	return at


## The way out of a cut-off place for a body at `from` (feet): the nearest mainland point it has
## a clear straight line to from head height (over a rail, through a window, off an edge).
## Vector3.INF when there is none in reach.
func escape_point(from: Vector3, space: PhysicsDirectSpaceState3D, exclude: Array[RID]) -> Vector3:
	var head: Vector3 = from + Vector3(0.0, 1.45, 0.0)
	var best: Vector3 = Vector3.INF
	var best_d: float = INF
	for ring: float in ESCAPE_RINGS:
		for a: int in ESCAPE_ANGLES:
			var dir := Vector3(cos(TAU * a / ESCAPE_ANGLES), 0.0, sin(TAU * a / ESCAPE_ANGLES))
			for drop: float in ESCAPE_DROPS:
				var p: Vector3 = from + dir * ring - Vector3(0.0, drop, 0.0)
				var c: Vector3 = closest(p)
				if c.distance_to(p) > 1.2 or c.y > from.y + 0.6:
					continue
				var d: float = Vector2(c.x - from.x, c.z - from.z).length() + absf(c.y - from.y) * 0.3
				if d >= best_d or d < 1.0 or not on_mainland(c):
					continue
				# Seen from standing, or from the top of a hop (what people see over a rail).
				for lift: float in [0.0, 0.9]:
					var q := PhysicsRayQueryParameters3D.create(head + Vector3(0.0, lift, 0.0), c + Vector3(0.0, 1.0 + lift, 0.0), WORLD_MASK, exclude)
					if space.intersect_ray(q).is_empty():
						best = c
						best_d = d
						break
		if best != Vector3.INF and ring >= best_d:
			break
	return best


## A random walkable point (uniform over the mesh's area).
func random_point() -> Vector3:
	return NavigationServer3D.map_get_random_point(_map, 1, true) if _map.is_valid() else Vector3.ZERO


## True when `at` is on (or within `slack` m of) walkable ground: not inside a wall, not off a ledge.
func walkable(at: Vector3, slack: float = 0.6) -> bool:
	if not _map.is_valid():
		return true
	var c: Vector3 = closest(at)
	return Vector2(c.x - at.x, c.z - at.z).length() <= slack and absf(c.y - at.y) < 1.2


## Length of a route (m).
static func length(route: PackedVector3Array) -> float:
	var d: float = 0.0
	for i: int in range(1, route.size()):
		d += route[i - 1].distance_to(route[i])
	return d
