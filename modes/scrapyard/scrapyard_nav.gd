class_name ScrapyardNav
extends Node
## Scrapyard's ground routes (docs/decisions/2026-12-07-scrapyard-mode.md): a navigation mesh baked
## on the server from the arena's own collision when the match starts, so it always matches the map
## as built. Robots walk it for streets, doorways and stairs; walls are theirs to climb (Robot).
## Server only, and outside netfox rollback: players' games never bake or query it.

## Collision layers a robot can stand on or is stopped by (Motor.L_FLOOR | L_WALL | L_SOLID).
const WORLD_MASK: int = 1 | 2 | 16

## Robot body the mesh is cut for (m).
@export var agent_radius: float = 0.4
@export var agent_height: float = 1.6
## Steps this high are walked, not climbed (m). Stairs are slopes (2026-12-05-stairs-slide-as-slopes).
@export var agent_step: float = 0.3
@export var agent_slope: float = 46.0
@export var cell_size: float = 0.2

var _map: RID
var _region: RID
var _mesh: NavigationMesh


## Bakes the mesh from every static collider under `root`. Returns false when nothing walkable was found.
func bake(root: Node3D) -> bool:
	_mesh = NavigationMesh.new()
	_mesh.geometry_parsed_geometry_type = NavigationMesh.PARSED_GEOMETRY_STATIC_COLLIDERS
	_mesh.geometry_collision_mask = WORLD_MASK
	_mesh.cell_size = cell_size
	_mesh.cell_height = cell_size
	_mesh.agent_radius = agent_radius
	_mesh.agent_height = agent_height
	_mesh.agent_max_climb = agent_step
	_mesh.agent_max_slope = agent_slope
	var source := NavigationMeshSourceGeometryData3D.new()
	NavigationServer3D.parse_source_geometry_data(_mesh, source, root)
	NavigationServer3D.bake_from_source_geometry_data(_mesh, source)
	if _mesh.get_polygon_count() == 0:
		return false
	_free_map()
	_map = NavigationServer3D.map_create()
	NavigationServer3D.map_set_cell_size(_map, cell_size)
	NavigationServer3D.map_set_cell_height(_map, cell_size)
	# Synchronous updates: the mesh is baked once per match, and robots query it right after.
	NavigationServer3D.map_set_use_async_iterations(_map, false)
	NavigationServer3D.map_set_active(_map, true)
	_region = NavigationServer3D.region_create()
	NavigationServer3D.region_set_use_async_iterations(_region, false)
	NavigationServer3D.region_set_map(_region, _map)
	NavigationServer3D.region_set_navigation_mesh(_region, _mesh)
	NavigationServer3D.map_force_update(_map)
	return true


## Robot entry points: one per street end that runs through the border (CityStreets.gates()),
## `inset` m inside the arena floor's edge, on the ground. Empty on a map without streets.
static func gate_points(arena: Arena, inset: float) -> Array[Vector3]:
	var out: Array[Vector3] = []
	var streets: CityStreets = arena.get_node_or_null(^"Streets") as CityStreets
	if streets == null:
		return out
	var r: float = arena.map_radius() - inset
	for g: Dictionary in streets.gates():
		var a: float = g["angle"] as float
		out.append(arena.global_position + Vector3(cos(a) * r, 0.0, sin(a) * r))
	return out


## True once the navigation server has synced the baked map (a physics frame or two after bake()):
## queries before that come back empty.
func is_ready() -> bool:
	return _map.is_valid() and NavigationServer3D.region_get_iteration_id(_region) > 0 		and NavigationServer3D.map_get_iteration_id(_map) > 0


func polygon_count() -> int:
	return _mesh.get_polygon_count() if _mesh != null else 0


## The walkable route from `from` towards `to`. It ends at the nearest walkable point to `to` that
## can be reached on foot, which is short of `to` when that takes a climb.
func path(from: Vector3, to: Vector3) -> PackedVector3Array:
	if not _map.is_valid():
		return PackedVector3Array()
	return NavigationServer3D.map_get_path(_map, from, to, true)


## The nearest walkable point to `at`.
func closest(at: Vector3) -> Vector3:
	return NavigationServer3D.map_get_closest_point(_map, at) if _map.is_valid() else at


func _exit_tree() -> void:
	_free_map()


func _free_map() -> void:
	if _region.is_valid():
		NavigationServer3D.free_rid(_region)
	if _map.is_valid():
		NavigationServer3D.free_rid(_map)
	_region = RID()
	_map = RID()
