class_name ScrapyardNav
extends Node
## Scrapyard's ground routes (docs/decisions/2026-12-07-scrapyard-mode.md): a navigation mesh baked
## on the server from the arena's own collision when the match starts, so it always matches the map
## as built. Robots walk it for streets, doorways and stairs; walls are theirs to climb (Robot).
## Server only, and outside netfox rollback: players' games never bake or query it.

## Collision layers a robot can stand on or is stopped by (Motor.L_FLOOR | L_WALL | L_SOLID).
const WORLD_MASK: int = 1 | 2 | 16

## Robot body the mesh is cut for (m): wider than the robots' collision capsule (Robot.BODY_RADIUS),
## so routes keep clear of the corners a capsule would catch on.
@export var agent_radius: float = 0.4
@export var agent_height: float = 1.6
## Steps this high are walked, not climbed (m). Stairs are slopes (2026-12-05-stairs-slide-as-slopes).
@export var agent_step: float = 0.3
@export var agent_slope: float = 46.0
@export var cell_size: float = 0.2

## Climb spots (climb_spot): rays from this many directions, starting this far out (m); a foot
## stands this far out from its wall (m).
const CLIMB_ANGLES: int = 24
const CLIMB_REACH: float = 20.0
const CLIMB_FOOT: float = 0.8
## Climb spots are cached per target on a grid this coarse (m).
const CLIMB_CACHE_CELL: float = 2.0

var _map: RID
var _region: RID
var _mesh: NavigationMesh
var _climb_cache: Dictionary[Vector3i, Vector3] = {}


## Bakes the mesh from every static collider under `root`. Returns false when nothing walkable was found.
func bake(root: Node3D) -> bool:
	var source: NavigationMeshSourceGeometryData3D = _parse(root)
	NavigationServer3D.bake_from_source_geometry_data(_mesh, source)
	return _install()


## A fresh mesh with this node's agent numbers, and `root`'s static colliders read into the
## geometry it is baked from (main thread: it walks the scene tree).
func _parse(root: Node3D) -> NavigationMeshSourceGeometryData3D:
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
	# The voxel grid starts at the bounds' corner: snap it to whole meters, so a prop added at the
	# map's edge never shifts the grid and with it the routes through stairwells and doorways.
	var bounds: AABB = source.get_bounds()
	var lo: Vector3 = bounds.position.floor()
	_mesh.filter_baking_aabb = AABB(lo, bounds.end.ceil() - lo)
	return source


## Puts the baked mesh on a navigation map of its own. False when nothing walkable was baked.
func _install() -> bool:
	if _mesh.get_polygon_count() == 0:
		return false
	_free_map()
	_climb_cache.clear()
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


## Where to start climbing for a target up where no route goes (a roof without stairs): the foot
## of an outside wall under it. Rays at knee height run in from CLIMB_ANGLES directions,
## CLIMB_REACH m out, towards the spot under the target; each first wall they meet gives a foot
## just in front of it, kept when it is walkable and has open sky above it up past the target (so
## the climb never goes into a ceiling or an overhang). The foot nearest the target wins: walking
## straight from it at the target meets that same wall. `target` itself when no foot qualifies.
func climb_spot(target: Vector3) -> Vector3:
	var key: Vector3i = Vector3i((target / CLIMB_CACHE_CELL).round())
	if _climb_cache.has(key):
		return _climb_cache[key]
	var spot: Vector3 = target
	var space: PhysicsDirectSpaceState3D = get_viewport().find_world_3d().direct_space_state if is_inside_tree() else null
	if space != null and _map.is_valid():
		var best_d: float = INF
		for i: int in CLIMB_ANGLES:
			var a: float = TAU * float(i) / float(CLIMB_ANGLES)
			var out: Vector3 = closest(Vector3(target.x + cos(a) * CLIMB_REACH, 0.0, target.z + sin(a) * CLIMB_REACH))
			var knee: float = out.y + 0.5
			var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(
					Vector3(out.x, knee, out.z), Vector3(target.x, knee, target.z), WORLD_MASK))
			if hit.is_empty():
				continue
			var n: Vector3 = hit["normal"] as Vector3
			n.y = 0.0
			if n.length() < 0.5:
				continue
			var w: Vector3 = hit["position"] as Vector3
			var foot: Vector3 = closest(w + n.normalized() * CLIMB_FOOT)
			if Vector2(foot.x - w.x, foot.z - w.z).length() > CLIMB_FOOT + 0.75 or foot.y > target.y - 1.0:
				continue
			var up: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(foot + Vector3.UP * 0.5, Vector3(foot.x, target.y + 2.0, foot.z), WORLD_MASK)
			if not space.intersect_ray(up).is_empty():
				continue
			var d: float = Vector2(w.x - target.x, w.z - target.z).length()
			if d < best_d:
				best_d = d
				spot = foot
	_climb_cache[key] = spot
	return spot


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
