class_name BotNav
extends ScrapyardNav
## The bots' ground routes (docs/decisions/2026-12-10-lobby-bots.md): the same navigation mesh
## Scrapyard's robots walk, baked on the host from the arena's own collision, so it matches any
## map as built. Baked off the main thread, so the match doesn't hitch as it starts; bots stand
## guard until it is ready. Host only, never rollback state.

signal baked(ok: bool)

var _baking: bool = false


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
	baked.emit(_install())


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
