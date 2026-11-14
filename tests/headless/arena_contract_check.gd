class_name ArenaContractCheck
extends Node
## Reusable contract check for an arena scene (Arena root, marker rings, min_zone_dist, a working
## TagSpawns pick). Tasks 3/4 (medium/large arenas) each add one more check(...) line in _ready,
## without touching this task's call.
##   godot --headless --path . res://tests/headless/arena_contract_check.tscn

var _failed: int = 0


func _ready() -> void:
	await check("res://maps/arena_small_01.tscn", "small", 10.0, 3, 3, 5)
	await check("res://maps/arena_medium_01.tscn", "medium", 16.0, 4, 4, 6)
	await check("res://maps/arena_large_01.tscn", "large", 22.0, 5, 6, 8, true)
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func _check(ok: bool, what: String) -> void:
	print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


## Loads arena_path, instances it, and asserts its contract: an Arena root with min_zone_dist;
## TagSpots/TeamZones/Spawns each holding exactly spots/zones/spawns Marker3D children; every
## marker with floor within 1 m below it and outside every Cover block's footprint; and a
## TagSpawns built from the arena's own markers and tuning picking a round whose two zones are
## at least min_zone_dist apart.
func check(arena_path: String, size_name: String, min_zone_dist: float, spots: int, zones: int, spawns: int, blocked_opposites: bool = false) -> void:
	var packed: PackedScene = load(arena_path) as PackedScene
	_check(packed != null, "%s: %s loads" % [size_name, arena_path])
	if packed == null:
		return
	var arena: Node = packed.instantiate()
	add_child(arena)
	_check(arena is Arena, "%s: root is an Arena" % size_name)
	if not (arena is Arena):
		arena.queue_free()
		return
	await get_tree().physics_frame
	await get_tree().physics_frame
	var a: Arena = arena as Arena
	_check(is_equal_approx(a.min_zone_dist, min_zone_dist), "%s: min_zone_dist == %.1f (%.1f)" % [size_name, min_zone_dist, a.min_zone_dist])

	var cover_boxes: Array[CSGBox3D] = []
	var cover: Node = arena.get_node_or_null(^"Cover")
	if cover:
		for c: Node in cover.get_children():
			if c is CSGBox3D:
				cover_boxes.append(c as CSGBox3D)

	_check_cover_props(cover_boxes, size_name)
	_check_light(arena, size_name)
	_check_sky_barrier(arena, size_name)
	_check_materials(arena, cover_boxes, size_name)
	var tag_spots: Array[Vector3] = _check_markers(arena, "TagSpots", spots, size_name, cover_boxes)
	var team_zones: Array[Vector3] = _check_markers(arena, "TeamZones", zones, size_name, cover_boxes)
	var spawn_points: Array[Vector3] = _check_markers(arena, "Spawns", spawns, size_name, cover_boxes)
	if blocked_opposites:
		_check_opposite_spawns_blocked(arena, spawn_points, size_name)

	var tuning: TagTuning = TagTuning.new()
	var ts: TagSpawns = TagSpawns.new(tuning, tag_spots, team_zones, min_zone_dist)
	var r: Dictionary = ts.pick_round(arena.get_world_3d().direct_space_state)
	var picked: Array = r["zones"]
	_check(picked.size() == 2, "%s: pick_round returns two zones (%s)" % [size_name, r])
	if picked.size() == 2:
		var d: float = team_zones[picked[0]].distance_to(team_zones[picked[1]])
		_check(d >= min_zone_dist, "%s: picked zones are >= %.1f m apart (%.1f)" % [size_name, min_zone_dist, d])

	arena.queue_free()


## Asserts every Cover block is a real wall: use_collision on, collision_layer 2 (the walls layer),
## and an explicit size with x/z in [2, 6] m and y in [2, 4] m. Godot defaults (size 1x1x1,
## layer 1, no collision) fail this, so an unset property cannot pass silently.
func _check_cover_props(cover_boxes: Array[CSGBox3D], size_name: String) -> void:
	_check(cover_boxes.size() > 0, "%s: has Cover blocks (%d)" % [size_name, cover_boxes.size()])
	for box: CSGBox3D in cover_boxes:
		_check(box.use_collision, "%s: Cover %s has use_collision on" % [size_name, box.name])
		_check(box.collision_layer == 2, "%s: Cover %s collision_layer == 2 (%d)" % [size_name, box.name, box.collision_layer])
		_check(box.size.x >= 2.0 and box.size.x <= 6.0, "%s: Cover %s size.x in [2, 6] (%.2f)" % [size_name, box.name, box.size.x])
		_check(box.size.z >= 2.0 and box.size.z <= 6.0, "%s: Cover %s size.z in [2, 6] (%.2f)" % [size_name, box.name, box.size.z])
		_check(box.size.y >= 2.0 and box.size.y <= 4.0, "%s: Cover %s size.y in [2, 4] (%.2f)" % [size_name, box.name, box.size.y])


## Checks group_name's Marker3D children: exactly `expected` of them, each with floor within 1 m
## below it (a ray, like TagSpawns.floor_below) and outside every Cover block's horizontal
## footprint (Cover blocks are axis-aligned, so a half-extent compare suffices). Returns their
## global positions.
func _check_markers(arena: Node, group_name: String, expected: int, size_name: String, cover: Array[CSGBox3D]) -> Array[Vector3]:
	var out: Array[Vector3] = []
	var group: Node = arena.get_node_or_null(NodePath(group_name))
	_check(group != null, "%s: has a %s node" % [size_name, group_name])
	if group == null:
		return out
	var markers: Array[Marker3D] = []
	for c: Node in group.get_children():
		if c is Marker3D:
			markers.append(c as Marker3D)
	_check(markers.size() == expected, "%s: %s has %d Marker3D children (%d)" % [size_name, group_name, expected, markers.size()])
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	for m: Marker3D in markers:
		var pos: Vector3 = m.global_position
		out.append(pos)
		var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(pos + Vector3(0, 0.1, 0), pos - Vector3(0, 1.0, 0), Combat.MASK_WALLS)
		var hit: Dictionary = space.intersect_ray(q)
		_check(not hit.is_empty(), "%s: %s marker %s has floor within 1 m below it" % [size_name, group_name, m.name])
		for box: CSGBox3D in cover:
			var half: Vector3 = box.size * 0.5
			var local: Vector3 = pos - box.global_position
			var inside: bool = absf(local.x) < half.x and absf(local.z) < half.z
			_check(not inside, "%s: %s marker %s is outside Cover block %s" % [size_name, group_name, m.name, box.name])
	return out


## The arena brings its own light: NetTestMap frees TestArena (and its Sun) for a configured match.
func _check_light(arena: Node, size_name: String) -> void:
	var lights: Array[Node] = arena.find_children("*", "DirectionalLight3D", true, false)
	_check(lights.size() > 0, "%s: has a DirectionalLight3D (%d)" % [size_name, lights.size()])


## Players can't leave over the Boundary ring: something on Motor.L_SKY is above the floor's
## middle (a ceiling, at most SKY_MAX_HEIGHT up) and round it at every height a player can reach
## (rays out from the middle, at SKY_PROBE_HEIGHTS, stop within the Boundary's outer radius + 2 m).
const SKY_MAX_HEIGHT: float = 60.0
const SKY_PROBE_HEIGHTS: Array[float] = [10.0, 20.0, 35.0]
const SKY_PROBE_DIRS: int = 16


func _check_sky_barrier(arena: Node, size_name: String) -> void:
	var boundary: CSGCylinder3D = arena.get_node_or_null(^"Boundary") as CSGCylinder3D
	_check(boundary != null, "%s: has a Boundary CSGCylinder3D" % size_name)
	if boundary == null:
		return
	var reach: float = boundary.radius + 2.0
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	var up: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(Vector3(0, 1, 0), Vector3(0, SKY_MAX_HEIGHT, 0), Motor.L_SKY)
	var up_hit: Dictionary = space.intersect_ray(up)
	_check(not up_hit.is_empty(), "%s: an L_SKY ceiling within %.0f m above the middle" % [size_name, SKY_MAX_HEIGHT])
	var open: int = 0
	for h: float in SKY_PROBE_HEIGHTS:
		for i: int in SKY_PROBE_DIRS:
			var a: float = TAU * float(i) / float(SKY_PROBE_DIRS) + 0.1
			var from: Vector3 = Vector3(0, h, 0)
			var to: Vector3 = from + Vector3(cos(a), 0, sin(a)) * reach
			if space.intersect_ray(PhysicsRayQueryParameters3D.create(from, to, Motor.L_SKY)).is_empty():
				open += 1
	_check(open == 0, "%s: L_SKY walls close the ring at %s m (%d open rays)" % [size_name, SKY_PROBE_HEIGHTS, open])


## Greybox style, like TestArena: grid_floor on the Floor, grid_wall on the Boundary and Cover.
func _check_materials(arena: Node, cover: Array[CSGBox3D], size_name: String) -> void:
	var floor_node: CSGShape3D = arena.get_node_or_null(^"Floor") as CSGShape3D
	var boundary: CSGShape3D = arena.get_node_or_null(^"Boundary") as CSGShape3D
	_check(floor_node != null and _material_path(floor_node) == "res://maps/grid_floor.tres", "%s: Floor uses grid_floor.tres" % size_name)
	_check(boundary != null and _material_path(boundary) == "res://maps/grid_wall.tres", "%s: Boundary uses grid_wall.tres" % size_name)
	for box: CSGBox3D in cover:
		_check(_material_path(box) == "res://maps/grid_wall.tres", "%s: Cover %s uses grid_wall.tres" % [size_name, box.name])


func _material_path(shape: CSGShape3D) -> String:
	var m: Material = shape.get("material") as Material
	return m.resource_path if m != null else ""


## Each spawn and the one opposite it on the ring (index + half the count; the host's spawn 0 and
## the next player's farthest pick) have no clear line between them at eye height.
func _check_opposite_spawns_blocked(arena: Node, spawn_points: Array[Vector3], size_name: String) -> void:
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	var half: int = floori(spawn_points.size() / 2.0)
	for i: int in half:
		var eye: Vector3 = Vector3(0, TagSpawns.EYE_HEIGHT, 0)
		var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(spawn_points[i] + eye, spawn_points[i + half] + eye, Combat.MASK_WALLS)
		_check(not space.intersect_ray(q).is_empty(), "%s: spawns %d and %d have cover between them" % [size_name, i, i + half])
