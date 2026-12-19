class_name ScrapyardNav
extends Node
## Scrapyard's ground routes (docs/decisions/2026-12-07-scrapyard-mode.md): a navigation mesh baked
## on the server from the arena's own collision when the match starts, so it always matches the map
## as built. Robots walk it for streets, doorways and stairs, and climb and drop where
## ScrapyardClimbs found a way: those join the mesh as links, so a route (route()) takes a wall
## whenever that is shorter than the stairs.
## Server only, and outside netfox rollback: players' games never bake or query it.

## The search for climbs: looking for them, sorting out which lead from where to where, waiting for
## the engine to join them to the mesh.
enum Stage { LOOK, SORT, JOIN, DONE }

## Collision layers a robot can stand on or is stopped by (Motor.FLOORS | WALLS | L_SOLID).
const WORLD_MASK: int = 1 | 2 | 16 | 4096 | 8192

## Robot body the mesh is cut for (m): wider than the robots' collision capsule (Robot.BODY_RADIUS),
## so routes keep clear of the corners a capsule would catch on.
@export var agent_radius: float = 0.4
## Routes answered in one physics frame at most (take_turn): a wave asking all at once would hitch.
## Enough for ScrapyardMatch.ROBOT_CAP robots asking every Robot.REPATH_S.
@export var routes_per_frame: int = 3
## The climbs are looked for after the bake, this long each frame (ms).
@export var climb_work_ms: float = 6.0
@export var agent_height: float = 1.6
## Steps this high are walked, not climbed (m). Stairs are slopes (2026-12-05-stairs-slide-as-slopes).
@export var agent_step: float = 0.3
@export var agent_slope: float = 46.0
## Fine enough that the gaps past furniture stay open: at 0.2 m three rooms on the small map were cut off.
@export var cell_size: float = 0.1

## What a climb costs a route, in meters walked: starting one, each meter up (robots climb that much
## slower than they run) and each meter of falling.
const CLIMB_ENTER: float = 1.0
const CLIMB_UP: float = 1.45
const CLIMB_FALL: float = 0.5
## Navigation layers: the mesh, climbs by the way their wall faces (4 from LAYER_SIDE on), and drops.
const LAYER_MESH: int = 1
const LAYER_SIDE: int = 2
const LAYER_DROP: int = 32
const LAYERS_ALL: int = 63
## closest(): the mesh is cut into squares this wide, each with all that lies this near it (m).
const TILE: float = 6.0
const TILE_REACH: float = 3.0


## A way to a place: points to walk to in turn, and the climb that starts at a point, if any.
class Route:
	var points: PackedVector3Array = PackedVector3Array()
	var climbs: Dictionary[int, ScrapyardClimbs.Climb] = {}
	var cost: float = 0.0  ## m walked, climbs counted as CLIMB_*

	func goes_up() -> bool:
		return climbs.values().any(func(c: ScrapyardClimbs.Climb) -> bool: return c.rise >= 1.0)

var _map: RID
var _region: RID
var _tiles: Dictionary[Vector2i, RID] = {}  ## the mesh in pieces, for closest()
var _tile_maps: Array[RID] = []
var _tile_polygons: Dictionary[Vector2i, Array] = {}  ## the tiles nobody has asked yet
var _tile_vertices: PackedVector3Array = PackedVector3Array()
var _mesh: NavigationMesh
var _stage: Stage = Stage.DONE
var _worked_frame: int = -1
var _finder: ScrapyardClimbs  ## until the climbs are joined
var _parts: NavParts
var _ways: Array[Vector2i] = []  ## each climb found: the part it leads from, the part it leads to
var _region_was: int = 0  ## the engine's versions of the mesh and map before the climbs joined
var _map_was: int = 0
var _turn_frame: int = -1
var _turns: int = 0
var _links: Dictionary[RID, ScrapyardClimbs.Climb] = {}


## Bakes the mesh from every static collider under `root` on `mask`. Returns false when nothing
## walkable was found. With `climbing`, the climbs are looked for over the next frames
## (climbs_ready).
func bake(root: Node3D, mask: int = WORLD_MASK, climbing: bool = true) -> bool:
	_stage = Stage.DONE
	var source: NavigationMeshSourceGeometryData3D = _parse(root, mask)
	NavigationServer3D.bake_from_source_geometry_data(_mesh, source)
	if not _install():
		return false
	if climbing:
		_finder = ScrapyardClimbs.new(root.get_world_3d().direct_space_state, _mesh, closest)
		_stage = Stage.LOOK
	return true


## A fresh mesh with this node's agent numbers, and `root`'s static colliders on `mask` read into
## the geometry it is baked from (main thread: it walks the scene tree).
func _parse(root: Node3D, mask: int = WORLD_MASK) -> NavigationMeshSourceGeometryData3D:
	_mesh = NavigationMesh.new()
	_mesh.geometry_parsed_geometry_type = NavigationMesh.PARSED_GEOMETRY_STATIC_COLLIDERS
	_mesh.geometry_collision_mask = mask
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
	_cut_tiles()
	return true


## A step of the search at most once a drawn frame: steps catching up on a slow one don't add to it.
func _physics_process(_delta: float) -> void:
	if _stage == Stage.DONE or not is_ready() or Engine.get_process_frames() == _worked_frame:
		return
	_worked_frame = Engine.get_process_frames()
	match _stage:
		Stage.LOOK:
			_finder.work(climb_work_ms)
			if _finder.done():
				_parts = NavParts.new(_mesh)
				_ways.clear()
				_stage = Stage.SORT
		Stage.SORT:
			var until: int = Time.get_ticks_usec() + int(climb_work_ms * 1000.0)
			while _ways.size() < _finder.climbs.size() and Time.get_ticks_usec() < until:
				var c: ScrapyardClimbs.Climb = _finder.climbs[_ways.size()]
				_ways.append(Vector2i(_parts.at(c.foot), _parts.at(c.top)))
			if _ways.size() == _finder.climbs.size():
				_join()
				_stage = Stage.JOIN
		Stage.JOIN:
			if NavigationServer3D.region_get_iteration_id(_region) != _region_was and NavigationServer3D.map_get_iteration_id(_map) != _map_was:
				_cut_tiles()  # without the sealed-off parts
				_stage = Stage.DONE
				_finder = null
				_parts = null


## The climbs join the mesh, without its sealed-off parts. The engine takes them in on its own
## thread; until then routes go by the mesh as it was.
func _join() -> void:
	NavigationServer3D.map_set_use_async_iterations(_map, true)
	NavigationServer3D.region_set_use_async_iterations(_region, true)
	_region_was = NavigationServer3D.region_get_iteration_id(_region)
	_map_was = NavigationServer3D.map_get_iteration_id(_map)
	_drop_sealed()
	for c: ScrapyardClimbs.Climb in _finder.climbs:
		var link: RID = NavigationServer3D.link_create()
		NavigationServer3D.link_set_map(link, _map)
		NavigationServer3D.link_set_bidirectional(link, false)
		NavigationServer3D.link_set_start_position(link, c.foot)
		NavigationServer3D.link_set_end_position(link, c.top)
		NavigationServer3D.link_set_enter_cost(link, CLIMB_ENTER)
		NavigationServer3D.link_set_travel_cost(link, _climb_cost(c) / maxf(c.foot.distance_to(c.top), 0.1))
		NavigationServer3D.link_set_navigation_layers(link, _climb_layer(c))
		_links[link] = c


## Takes the mesh's sealed-off parts out (tops and closets neither stairs nor a climb reach from its
## biggest part). A search for a place in one would go through the whole map and end nowhere useful;
## without them it ends at the nearest place a robot can get to.
func _drop_sealed() -> void:
	var reached: Dictionary[int, bool] = {_parts.biggest(): true}
	var grew: bool = true
	while grew:
		grew = false
		for w: Vector2i in _ways:
			if reached.has(w.x) and not reached.has(w.y):
				reached[w.y] = true
				grew = true
	var usable: Array[ScrapyardClimbs.Climb] = []
	for i: int in _ways.size():
		if reached.has(_ways[i].x):
			usable.append(_finder.climbs[i])
	_finder.climbs = usable
	var kept: Array[PackedInt32Array] = []
	for i: int in _parts.of.size():
		if reached.has(_parts.of[i]):
			kept.append(_mesh.get_polygon(i))
	_mesh.clear_polygons()
	for polygon: PackedInt32Array in kept:
		_mesh.add_polygon(polygon)
	NavigationServer3D.region_set_navigation_mesh(_region, _mesh)


## True if a robot may ask for a route in this physics frame (routes_per_frame of them may).
func take_turn() -> bool:
	var frame: int = Engine.get_physics_frames()
	if frame != _turn_frame:
		_turn_frame = frame
		_turns = 0
	_turns += 1
	return _turns <= routes_per_frame


## Every climb is found and joined (or none were asked for).
func climbs_ready() -> bool:
	return is_ready() and _stage == Stage.DONE


## Climbs are being looked for: they will be ready soon.
func finding_climbs() -> bool:
	return _stage != Stage.DONE


func climb_count() -> int:
	return _links.size()


static func _climb_cost(c: ScrapyardClimbs.Climb) -> float:
	var flat: float = Vector2(c.top.x - c.foot.x, c.top.z - c.foot.z).length()
	return flat + c.rise * CLIMB_UP + maxf(c.foot.y + c.rise - c.top.y, 0.0) * CLIMB_FALL


static func _climb_layer(c: ScrapyardClimbs.Climb) -> int:
	if c.rise < 1.0:
		return LAYER_DROP
	return LAYER_SIDE << (roundi(atan2(c.wall.z, c.wall.x) / (PI * 0.5)) & 3)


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
	return NavigationServer3D.map_get_path(_map, from, to, true, LAYER_MESH)


## The quickest way from `from` towards `to`, climbs and drops included. A way that climbs is
## swapped for one over walls facing the two ways `side` (0..3) picks, when that costs at most
## `detour` m more: robots sent at one roof come over several of its edges.
func route(from: Vector3, to: Vector3, side: int = 0, detour: float = 0.0) -> Route:
	var best: Route = _route(from, to, LAYERS_ALL)
	if not best.goes_up():
		return best
	# The engine's search weighs whole mesh polygons, so it may take a wall over shorter stairs.
	var walk: Route = _route(from, to, LAYER_MESH | LAYER_DROP)
	if _as_good(walk, best, 0.0):
		return walk
	var sides: int = LAYER_SIDE << (side & 3) | LAYER_SIDE << ((side + 1) & 3)
	var other: Route = _route(from, to, LAYER_MESH | LAYER_DROP | sides) if detour > 0.0 else walk
	return other if _as_good(other, best, detour) else best


## Route `a` ends where `b` does and costs at most `more` m more.
static func _as_good(a: Route, b: Route, more: float) -> bool:
	return not a.points.is_empty() and a.points[-1].distance_to(b.points[-1]) <= 1.0 and a.cost <= b.cost + more


func _route(from: Vector3, to: Vector3, layers: int) -> Route:
	var out: Route = Route.new()
	if not _map.is_valid():
		return out
	var ask: NavigationPathQueryParameters3D = NavigationPathQueryParameters3D.new()
	ask.map = _map
	ask.start_position = from
	ask.target_position = to
	ask.navigation_layers = layers
	ask.metadata_flags = NavigationPathQueryParameters3D.PATH_METADATA_INCLUDE_TYPES | NavigationPathQueryParameters3D.PATH_METADATA_INCLUDE_RIDS
	var found: NavigationPathQueryResult3D = NavigationPathQueryResult3D.new()
	NavigationServer3D.query_path(ask, found)
	out.points = found.path
	var rids: Array[RID] = found.path_rids
	for i: int in out.points.size() - 1:
		var c: ScrapyardClimbs.Climb = _links.get(rids[i])
		if c != null and out.points[i].distance_to(c.foot) < 0.6 and out.points[i + 1].distance_to(c.top) < 0.6:
			out.climbs[i] = c
			out.cost += CLIMB_ENTER + _climb_cost(c)
		else:
			out.cost += out.points[i].distance_to(out.points[i + 1])
	return out


## The nearest walkable point to `at`. The engine's search goes through every polygon of the mesh it is
## asked about, so the tile under `at` is asked first: it holds every polygon within TILE_REACH of it,
## and an answer nearer than that is the whole mesh's answer too.
func closest(at: Vector3) -> Vector3:
	if not _map.is_valid():
		return at
	var tile: RID = _tile(Vector2i(floori(at.x / TILE), floori(at.z / TILE)))
	if tile.is_valid():
		var near: Vector3 = NavigationServer3D.region_get_closest_point(tile, at)
		if near.distance_squared_to(at) < TILE_REACH * TILE_REACH:
			return near
	return NavigationServer3D.map_get_closest_point(_map, at)


## Sorts the mesh's polygons into the tiles closest() asks; each is made when first asked (_tile).
func _cut_tiles() -> void:
	_free_tiles()
	_tile_vertices = _mesh.get_vertices()
	for i: int in _mesh.get_polygon_count():
		var polygon: PackedInt32Array = _mesh.get_polygon(i)
		var lo: Vector3 = _tile_vertices[polygon[0]]
		var hi: Vector3 = lo
		for v: int in polygon:
			lo = lo.min(_tile_vertices[v])
			hi = hi.max(_tile_vertices[v])
		for x: int in range(floori((lo.x - TILE_REACH) / TILE), floori((hi.x + TILE_REACH) / TILE) + 1):
			for y: int in range(floori((lo.z - TILE_REACH) / TILE), floori((hi.z + TILE_REACH) / TILE) + 1):
				var key := Vector2i(x, y)
				if not _tile_polygons.has(key):
					_tile_polygons[key] = []
				_tile_polygons[key].append(polygon)


## The tile at `key` as a region the engine can search, on a map of its own (tiles overlap, which one
## map complains about). An empty RID where the mesh has nothing near.
func _tile(key: Vector2i) -> RID:
	if _tiles.has(key) or not _tile_polygons.has(key):
		return _tiles.get(key, RID())
	var vertices := PackedVector3Array()
	var at: Dictionary[int, int] = {}  # a vertex of the whole mesh -> its place in the tile's
	var mesh := NavigationMesh.new()
	mesh.cell_size = cell_size
	mesh.cell_height = cell_size
	for whole: PackedInt32Array in _tile_polygons[key]:
		var polygon := PackedInt32Array()
		for v: int in whole:
			if not at.has(v):
				at[v] = vertices.size()
				vertices.append(_tile_vertices[v])
			polygon.append(at[v])
		mesh.add_polygon(polygon)
	mesh.set_vertices(vertices)
	var map: RID = NavigationServer3D.map_create()
	NavigationServer3D.map_set_cell_size(map, cell_size)
	NavigationServer3D.map_set_cell_height(map, cell_size)
	NavigationServer3D.map_set_use_async_iterations(map, false)
	var tile: RID = NavigationServer3D.region_create()
	NavigationServer3D.region_set_use_async_iterations(tile, false)
	NavigationServer3D.region_set_map(tile, map)
	NavigationServer3D.region_set_navigation_mesh(tile, mesh)
	NavigationServer3D.map_force_update(map)
	_tiles[key] = tile
	_tile_maps.append(map)
	_tile_polygons.erase(key)
	return tile


func _free_tiles() -> void:
	for tile: RID in _tiles.values():
		NavigationServer3D.free_rid(tile)
	_tiles.clear()
	for map: RID in _tile_maps:
		NavigationServer3D.free_rid(map)
	_tile_maps.clear()
	_tile_polygons.clear()


func _exit_tree() -> void:
	_free_map()


func _free_map() -> void:
	_free_tiles()
	for link: RID in _links:
		NavigationServer3D.free_rid(link)
	_links.clear()
	_finder = null
	if _region.is_valid():
		NavigationServer3D.free_rid(_region)
	if _map.is_valid():
		NavigationServer3D.free_rid(_map)
	_region = RID()
	_map = RID()
