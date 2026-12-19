class_name ArenaContractCheck
extends Node
## Contract check for the small, medium and large arenas (one check(...) line each in _ready):
## markers, Cover, sky barrier and materials; the city buildings, stairs, roof parapets, park and
## rooftop marker; and regression guards (markers outside buildings, cover snag gaps, rooftop
## launches, every marker played under the shipped tag tuning).
##   godot --headless --path . res://tests/headless/arena_contract_check.tscn

var _failed: int = 0

## The shipped, Inspector-edited tag tuning: every TagSpawns built here uses it, not script defaults.
const SHIPPED_TAG_TUNING: String = "res://modes/tag/tag_tuning.tres"

## City-buildings rosters (plan Global Constraints table), in Building<N> order: entry i is
## Buildings/Building<i+1>. Index 0 is each arena's anchor and its tallest building (School small, Mall medium,
## Office large), so the tallest roof grows with arena size: 12 m, 16 m, 28 m.
## Small is modeled (Building nodes, the contract path): entries {type, floors, roof_access} in
## Buildings child order; the school (anchor) and the library carry the two roof routes.
const SMALL_ROSTER: Array[Dictionary] = [
	{"type": &"fire_station", "floors": 3, "roof_access": true}, # anchor
	{"type": &"motel", "floors": 2, "roof_access": true},
	{"type": &"diner", "floors": 1, "roof_access": false},
	{"type": &"gas_station", "floors": 1, "roof_access": false},
	{"type": &"laundromat", "floors": 2, "roof_access": false},
	{"type": &"cinema", "floors": 2, "roof_access": false},
]
const MEDIUM_ROSTER: Array[Dictionary] = [
	{"type": &"mall", "floors": 4, "roof_access": true}, # anchor
	{"type": &"library_roman", "floors": 2, "roof_access": true},
	{"type": &"theater", "floors": 2, "roof_access": false},
	{"type": &"bank", "floors": 2, "roof_access": false},
	{"type": &"nightclub", "floors": 2, "roof_access": true}, # the slide roof
	{"type": &"arcade_modern", "floors": 2, "roof_access": false},
	{"type": &"parking_garage", "floors": 3, "roof_access": false},
	{"type": &"house_north", "floors": 2, "roof_access": false},
	{"type": &"bungalow", "floors": 1, "roof_access": false},
	{"type": &"corner_store", "floors": 1, "roof_access": false},
]
const LARGE_ROSTER: Array[Dictionary] = [
	{"type": &"office_tower", "floors": 7, "roof_access": true}, # anchor
	{"type": &"casino", "floors": 4, "roof_access": false},
	{"type": &"courthouse", "floors": 3, "roof_access": false},
	{"type": &"school_brutal", "floors": 3, "roof_access": false},
	{"type": &"housing_slab", "floors": 5, "roof_access": false},
	{"type": &"stepped_block", "floors": 4, "roof_access": false},
	{"type": &"library_grand", "floors": 2, "roof_access": true},
	{"type": &"nightclub_bunker", "floors": 2, "roof_access": false},
	{"type": &"museum", "floors": 2, "roof_access": true}, # a slide roof
	{"type": &"sports_hall", "floors": 2, "roof_access": true}, # a slide roof
	{"type": &"arcade_tilt", "floors": 1, "roof_access": false},
	{"type": &"house_north", "floors": 2, "roof_access": false},
	{"type": &"house_north", "floors": 2, "roof_access": false},
	{"type": &"bungalow", "floors": 1, "roof_access": false},
	{"type": &"corner_store", "floors": 1, "roof_access": false},
]


func _ready() -> void:
	# CHECK_ARENAS=medium (or small,large) runs only those arenas: a faster loop while placing things.
	var only: String = OS.get_environment("CHECK_ARENAS")
	if only == "" or "small" in only.split(","):
		await check("res://maps/arena_small_01.tscn", "small", 39.0, 12.0, 4, 4, 7, false, SMALL_ROSTER, 0, "TagSpots", true, true)
	if only == "" or "medium" in only.split(","):
		await check("res://maps/arena_medium_01.tscn", "medium", 52.0, 17.0, 4, 4, 9, false, MEDIUM_ROSTER, 0, "TagSpots", true, true)
	if only == "" or "large" in only.split(","):
		await check("res://maps/arena_large_01.tscn", "large", 73.0, 24.0, 5, 6, 12, true, LARGE_ROSTER, 0, "TagSpots", true, true)
	await _selftest_building_contract()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


## While true, _check counts failures without printing: _expect_violation runs a deliberately
## broken arena through the contract and wants only the count.
var _quiet: bool = false


func _check(ok: bool, what: String) -> void:
	if not _quiet and (not ok or OS.has_environment("CHECK_VERBOSE")):  # PASS lines only on request: printing is slow
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


## Loads arena_path, instances it, and asserts its contract: an Arena root with min_zone_dist; a
## Floor CSGCylinder3D of radius floor_radius (per-size radius: 39 / 52 / 73 m; small grew from 36
## for its street grid, decision 30d496c);
## TagSpots/TeamZones/Spawns each holding exactly spots/zones/spawns Marker3D children; every
## marker with floor within 1 m below it and outside every building's footprint; and a
## TagSpawns built from the arena's own markers and tuning picking a round whose two zones are
## at least min_zone_dist apart. With a non-empty `buildings` roster (entries
## {"footprint": Vector2(x, z), "stories": int}, entry i = Buildings/Building<i+1>), also the
## city contract (_check_city): every building's recipe, stairs, the park, the anchor
## (buildings[anchor_index]) near a TagSpots marker, and one rooftop_group marker on its roof.
func check(arena_path: String, size_name: String, floor_radius: float, min_zone_dist: float, spots: int, zones: int, spawns: int, blocked_opposites: bool = false, buildings: Array[Dictionary] = [], anchor_index: int = 0, rooftop_group: String = "", expect_park: bool = true, expect_streets: bool = false) -> void:
	var packed: PackedScene = load(arena_path) as PackedScene
	_check(packed != null, "%s: %s loads" % [size_name, arena_path])
	if packed == null:
		return
	var arena: Node = packed.instantiate()
	# CityStreets builds (and emits streets_built) in _ready, so listen before the arena enters the tree.
	var streets: CityStreets = arena.get_node_or_null(^"Streets") as CityStreets
	var streets_built: Array[bool] = [false]
	if streets != null:
		streets.streets_built.connect(func() -> void: streets_built[0] = true)
	add_child(arena)
	_check(arena is Arena, "%s: root is an Arena" % size_name)
	if not (arena is Arena):
		arena.queue_free()
		return
	await get_tree().physics_frame
	await get_tree().physics_frame
	var a: Arena = arena as Arena
	_check(is_equal_approx(a.min_zone_dist, min_zone_dist), "%s: min_zone_dist == %.1f (%.1f)" % [size_name, min_zone_dist, a.min_zone_dist])
	var floor_cyl: CSGCylinder3D = arena.get_node_or_null(^"Floor") as CSGCylinder3D
	_check(floor_cyl != null and is_equal_approx(floor_cyl.radius, floor_radius), "%s: Floor radius == %.1f (%s)" % [size_name, floor_radius, str(floor_cyl.radius) if floor_cyl != null else "no Floor CSGCylinder3D"])

	var cover_boxes: Array[CSGBox3D] = []
	var cover: Node = arena.get_node_or_null(^"Cover")
	if cover:
		for c: Node in cover.get_children():
			if c is CSGBox3D:
				cover_boxes.append(c as CSGBox3D)

	_check_cover_props(cover_boxes, size_name)
	_check_light(arena, size_name)
	_check_sky_barrier(arena, floor_radius, size_name)
	_check_materials(arena, cover_boxes, size_name)
	var tag_spots: Array[Vector3] = _check_markers(arena, "TagSpots", spots, size_name, cover_boxes)
	var team_zones: Array[Vector3] = _check_markers(arena, "TeamZones", zones, size_name, cover_boxes)
	var spawn_points: Array[Vector3] = _check_markers(arena, "Spawns", spawns, size_name, cover_boxes)
	if blocked_opposites:
		_check_opposite_spawns_blocked(arena, spawn_points, size_name)
	_check_markers_outside_buildings(arena, size_name)
	_check_cover_building_gaps(arena, cover_boxes, size_name)
	_check_fence_gaps(arena, size_name, floor_radius)

	var tuning: TagTuning = load(SHIPPED_TAG_TUNING) as TagTuning
	_check(tuning != null, "%s: %s loads as a TagTuning" % [size_name, SHIPPED_TAG_TUNING])
	if tuning == null:
		arena.queue_free()
		return
	var ts: TagSpawns = TagSpawns.new(tuning, tag_spots, team_zones, min_zone_dist)
	var r: Dictionary = ts.pick_round(arena.get_world_3d().direct_space_state)
	var picked: Array = r["zones"]
	_check(picked.size() == 2, "%s: pick_round returns two zones (%s)" % [size_name, r])
	if picked.size() == 2:
		var d: float = team_zones[picked[0]].distance_to(team_zones[picked[1]])
		_check(d >= min_zone_dist, "%s: picked zones are >= %.1f m apart (%.1f)" % [size_name, min_zone_dist, d])

	if not buildings.is_empty():
		_check_city(arena, tag_spots, buildings, anchor_index, rooftop_group, expect_park, size_name)
		_check_every_marker_played(arena, tag_spots, team_zones, min_zone_dist, rooftop_group, size_name)
	if expect_streets:
		_check(streets != null, "%s: has a Streets (CityStreets) node" % size_name)
	if streets != null:
		await _check_streets(arena, streets, streets_built[0], floor_radius, tag_spots, team_zones, spawn_points, min_zone_dist, blocked_opposites, rooftop_group, size_name)

	arena.queue_free()


## Matches of this many rounds, this many matches, for _check_every_marker_played.
const PLAYED_ROUNDS_PER_MATCH: int = 5
const PLAYED_MATCHES: int = 24
const PLAYED_SEED: int = 7


## Every marker is real content only if rounds actually use it: TagSpawns, with the arena's own
## markers and the shipped tuning, over PLAYED_MATCHES seeded matches of PLAYED_ROUNDS_PER_MATCH
## rounds, picks every TagSpots marker as a round's spot and every TeamZones marker in a round's
## zone pair at least once (the rooftop one too, named in its own line). A marker can pass every
## placement check yet never be picked: pick_round drops zone pairs that see each other, so a spot
## whose every evenly-placed pair is in sight always carries the uneven penalty and loses.
func _check_every_marker_played(arena: Node, tag_spots: Array[Vector3], team_zones: Array[Vector3], min_zone_dist: float, rooftop_group: String, size_name: String) -> void:
	var tuning: TagTuning = load(SHIPPED_TAG_TUNING) as TagTuning
	var ts: TagSpawns = TagSpawns.new(tuning, tag_spots, team_zones, min_zone_dist)
	ts.rng.seed = PLAYED_SEED
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	var spot_picks: Array[int] = []
	spot_picks.resize(tag_spots.size())
	spot_picks.fill(0)
	var zone_picks: Array[int] = []
	zone_picks.resize(team_zones.size())
	zone_picks.fill(0)
	var rounds: int = PLAYED_MATCHES * PLAYED_ROUNDS_PER_MATCH
	## Rounds whose picked zone pair actually saw each other: pick_round's own fallback ("every
	## pairing is mutually visible: take the best one whatever it sees", tag_spawns.gd pick_round)
	## means a round can pick a pair and still leave them in sight of each other, which the
	## picks > 0 checks below can't catch -- a marker still gets picked either way. Removing Cover
	## is exactly the kind of change that can open such a sightline.
	var seen_violations: Array[String] = []
	for r: int in rounds:
		if r % PLAYED_ROUNDS_PER_MATCH == 0:
			ts.reset_match()
		var pick: Dictionary = ts.pick_round(space)
		if (pick["spot"] as int) >= 0:
			spot_picks[pick["spot"] as int] += 1
		var zones_picked: Array = pick["zones"] as Array
		for z: Variant in zones_picked:
			zone_picks[z as int] += 1
		if zones_picked.size() == 2 and ts._zones_see_each_other(zones_picked[0] as int, zones_picked[1] as int, space):
			seen_violations.append("round %d: zones %d/%d" % [r, zones_picked[0] as int, zones_picked[1] as int])
	_check(seen_violations.is_empty(), "%s: every round's picked zone pair is genuinely blocked from each other, not just picked (%d of %d rounds violated%s)" % [size_name, seen_violations.size(), rounds, "" if seen_violations.is_empty() else ": " + ", ".join(seen_violations.slice(0, 4))])
	for i: int in tag_spots.size():
		var roof: bool = not _is_ground_marker(arena, tag_spots[i])
		_check(spot_picks[i] > 0, "%s: tag rounds use TagSpots marker %d%s at %s (%d of %d rounds)" % [size_name, i, " (the rooftop one)" if roof else "", tag_spots[i], spot_picks[i], rounds])
	for i: int in team_zones.size():
		var roof: bool = not _is_ground_marker(arena, team_zones[i])
		_check(zone_picks[i] > 0, "%s: tag rounds start a team at TeamZones marker %d%s at %s (%d of %d rounds)" % [size_name, i, " (the rooftop one)" if roof else "", team_zones[i], zone_picks[i], rounds])
	var group: Array[Vector3] = tag_spots if rooftop_group == "TagSpots" else team_zones
	var has_roof: bool = false
	for p: Vector3 in group:
		has_roof = has_roof or not _is_ground_marker(arena, p)
	_check(has_roof, "%s: a %s marker above the street to play" % [size_name, rooftop_group])


## Asserts every Cover block is a real wall: use_collision on, collision_layer 2 (the walls layer),
## and an explicit size with x/z in [2, 6] m and y in [2, 4] m. Godot defaults (size 1x1x1,
## layer 1, no collision) fail this, so an unset property cannot pass silently.
## 0 Cover blocks is now the expected, correct state for every arena (2026-11-15 decision: the
## city's buildings are the only cover, no separate Cover prop layer) -- this is a no-op then, and
## the per-box checks below still apply whenever a future arena keeps some.
func _check_cover_props(cover_boxes: Array[CSGBox3D], size_name: String) -> void:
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


## Markers may stand inside a building (docs/decisions/2026-12-05-indoor-markers.md, reopening the
## "Markers vs. buildings" row of 2026-11-13-city-buildings.md). A street-level marker
## (_is_ground_marker; the promoted rooftop marker is skipped) inside a Building's footprint
## (grown by MARKER_BUILDING_CLEARANCE) must be a real indoor spot: its floor is right under it
## (within MARKER_FLOOR_GAP), a ceiling is over it within MARKER_CEILING_MAX, a standing player fits
## there (TagSpawns' capsule, free of Combat.MASK_WALLS), and an interior light (tod_interior) of
## that building is within MARKER_LIGHT_RADIUS, so it is a lit room, never a dark void. A marker
## near a building but not in it must keep MARKER_BUILDING_CLEARANCE off the wall, as before.
## Legacy CSG Shell buildings (the medium and large arenas) still keep every marker out.
const MARKER_BUILDING_CLEARANCE: float = 0.5
const MARKER_GROUPS: Array[String] = ["TagSpots", "TeamZones", "Spawns"]
const MARKER_FLOOR_GAP: float = 0.3
const MARKER_CEILING_MAX: float = 6.0
const MARKER_LIGHT_RADIUS: float = 10.0
## Indoor markers the small arena must have (the decision's picks), so the rule can't pass vacuously.
const SMALL_INDOOR_MARKERS: Array[String] = ["TagSpotC", "TeamZoneD", "SpawnE", "SpawnF", "SpawnG"]


func _check_markers_outside_buildings(arena: Node, size_name: String) -> void:
	var group: Node = arena.get_node_or_null(^"Buildings")
	if group == null:
		return
	var space: PhysicsDirectSpaceState3D = (arena as Node3D).get_world_3d().direct_space_state
	var probe: TagSpawns = TagSpawns.new(TagTuning.new(), [] as Array[Vector3], [] as Array[Vector3])
	var shells: Array[CSGBox3D] = []
	var hulls: Array[Dictionary] = []  # Building nodes: {name, parts (collision outline), node}
	for b: Node in group.get_children():
		var shell: CSGBox3D = b.get_node_or_null(^"Shell") as CSGBox3D
		if shell != null:
			shells.append(shell)
		elif b is Building:
			hulls.append({"name": b.name, "parts": (b as Building).footprint_parts(), "node": b})
	var indoor: Array[String] = []
	for group_name: String in MARKER_GROUPS:
		var markers: Node = arena.get_node_or_null(NodePath(group_name))
		if markers == null:
			continue
		for c: Node in markers.get_children():
			if not (c is Marker3D):
				continue
			var pos: Vector3 = (c as Marker3D).global_position
			if not _is_ground_marker(arena, pos):
				continue
			for shell: CSGBox3D in shells:
				var local: Vector3 = shell.global_transform.affine_inverse() * pos
				var half: Vector3 = shell.size * 0.5 + Vector3.ONE * MARKER_BUILDING_CLEARANCE
				var inside: bool = absf(local.x) < half.x and absf(local.z) < half.z
				_check(not inside, "%s: %s marker %s is outside %s's Shell footprint (+%.1f m)" % [size_name, group_name, c.name, shell.get_parent().name, MARKER_BUILDING_CLEARANCE])
			for hull: Dictionary in hulls:
				var parts: Array[PackedVector2Array] = hull["parts"] as Array[PackedVector2Array]
				if not _in_parts(_xz(pos), parts, MARKER_BUILDING_CLEARANCE):
					continue
				var deep: bool = _in_parts(_xz(pos), parts, -MARKER_BUILDING_CLEARANCE)
				_check(deep, "%s: %s marker %s inside %s keeps %.1f m off its walls" % [size_name, group_name, c.name, hull["name"], MARKER_BUILDING_CLEARANCE])
				_check(_indoor_spot_ok(pos, hull["node"] as Node, space, probe), "%s: %s marker %s inside %s is a lit indoor spot (floor under it, ceiling over it, room to stand, an interior light within %.0f m)" % [size_name, group_name, c.name, hull["name"], MARKER_LIGHT_RADIUS])
				indoor.append(String(c.name))
	if size_name == "small":
		for want: String in SMALL_INDOOR_MARKERS:
			_check(indoor.has(want), "%s: marker %s stands inside a building" % [size_name, want])


func _indoor_spot_ok(pos: Vector3, building: Node, space: PhysicsDirectSpaceState3D, probe: TagSpawns) -> bool:
	var down: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(pos + Vector3(0, 0.2, 0), pos - Vector3(0, MARKER_FLOOR_GAP, 0), Combat.MASK_WALLS))
	if down.is_empty():
		return false
	var at: Vector3 = down["position"] as Vector3
	var up: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(at + Vector3(0, 0.3, 0), at + Vector3(0, MARKER_CEILING_MAX, 0), Combat.MASK_WALLS))
	if up.is_empty() or not probe._is_free(space, at):
		return false
	for n: Node in building.get_tree().get_nodes_in_group(&"tod_interior"):
		if n is Light3D and building.is_ancestor_of(n) and (n as Light3D).global_position.distance_to(pos) <= MARKER_LIGHT_RADIUS:
			return true
	return false


## No Cover block leaves a snag gap beside a building: the horizontal gap between each Cover
## block's footprint and each Buildings/Building<N>/Shell footprint (both in their own rotated
## frames) is either closed (<= COVER_GAP_CLOSED, flush or overlapping) or wide enough for a
## player to pass (>= PLAYER_PASS_WIDTH: the 0.334 m-radius capsule plus margin). A gap in between
## catches a player instead of letting them through.
const COVER_GAP_CLOSED: float = 0.05
const PLAYER_PASS_WIDTH: float = 1.0
## A standing player's height (MoveTuning.stand_h): a spot with this much headroom can be stood on.
const PLAYER_HEADROOM: float = 1.584
const PLAYER_RADIUS: float = 0.334  ## MoveTuning.radius
const STAND_LIFT: float = 0.3  ## as room_exit_check's LIFT: a low lip beside the feet is stepped over


## Whether a standing player fits at p: headroom, and room for the body beside whatever it stands on
## (a ledge a few centimeters wide against a wall is no perch).
static func _stands(space: PhysicsDirectSpaceState3D, p: Vector3) -> bool:
	if not space.intersect_ray(PhysicsRayQueryParameters3D.create(p, p + Vector3(0, PLAYER_HEADROOM, 0), Motor.MASK_FULL)).is_empty():
		return false
	var capsule: CapsuleShape3D = CapsuleShape3D.new()
	capsule.radius = PLAYER_RADIUS
	capsule.height = PLAYER_HEADROOM - STAND_LIFT
	var q: PhysicsShapeQueryParameters3D = PhysicsShapeQueryParameters3D.new()
	q.shape = capsule
	q.transform.origin = p + Vector3(0, STAND_LIFT + capsule.height * 0.5, 0)
	q.collision_mask = Motor.MASK_FULL
	return space.intersect_shape(q, 1).is_empty()


func _check_cover_building_gaps(arena: Node, cover: Array[CSGBox3D], size_name: String) -> void:
	var group: Node = arena.get_node_or_null(^"Buildings")
	if group == null:
		return
	for b: Node in group.get_children():
		var shell_rect: PackedVector2Array = _building_poly(b)
		if shell_rect.is_empty():
			continue
		for box: CSGBox3D in cover:
			var gap: float = _rect_gap(_footprint_corners(box), shell_rect)
			var ok: bool = gap <= COVER_GAP_CLOSED or gap >= PLAYER_PASS_WIDTH
			_check(ok, "%s: Cover %s and %s's Shell are flush or a player-width apart (gap %.2f m; closed <= %.2f or >= %.2f)" % [size_name, box.name, b.name, gap, COVER_GAP_CLOSED, PLAYER_PASS_WIDTH])


## World XZ outline of one Buildings child: a Building node's collision hull (Building.footprint),
## or a CSG building's Shell rectangle; empty with neither.
func _building_poly(b: Node) -> PackedVector2Array:
	if b is Building:
		return (b as Building).footprint()
	var shell: CSGBox3D = b.get_node_or_null(^"Shell") as CSGBox3D
	return _footprint_corners(shell) if shell != null else PackedVector2Array()


## A Buildings child's convex outlines: a Building's footprint_parts() (an L-shaped building keeps
## its notch open), or the one Shell rectangle of a CSG building.
func _building_parts(b: Node) -> Array[PackedVector2Array]:
	if b is Building:
		return (b as Building).footprint_parts()
	var out: Array[PackedVector2Array] = []
	var poly: PackedVector2Array = _building_poly(b)
	if not poly.is_empty():
		out.append(poly)
	return out


## True when p is inside any of the parts, each grown by `margin`.
func _in_parts(p: Vector2, parts: Array[PackedVector2Array], margin: float = 0.0) -> bool:
	for part: PackedVector2Array in parts:
		var outline: PackedVector2Array = part
		if margin != 0.0:
			var grown: Array[PackedVector2Array] = Geometry2D.offset_polygon(part, margin, Geometry2D.JOIN_MITER)
			if grown.is_empty():
				continue
			outline = grown[0]
		if Geometry2D.is_point_in_polygon(p, outline):
			return true
	return false


## Smallest gap between any part of a and any part of b (0 when two overlap).
func _parts_gap(a: Array[PackedVector2Array], b: Array[PackedVector2Array]) -> float:
	var best: float = INF
	for pa: PackedVector2Array in a:
		for pb: PackedVector2Array in b:
			best = minf(best, _rect_gap(pa, pb))
	return best


## The four global x/z corners of a box's footprint, in order round it.
func _footprint_corners(box: CSGBox3D) -> PackedVector2Array:
	var h: Vector3 = box.size * 0.5
	var xf: Transform3D = box.global_transform
	var out: PackedVector2Array = []
	for c: Vector3 in [Vector3(-h.x, 0, -h.z), Vector3(h.x, 0, -h.z), Vector3(h.x, 0, h.z), Vector3(-h.x, 0, h.z)]:
		out.append(_xz(xf * c))
	return out


## Shortest distance between two convex quads (0 if they overlap).
func _rect_gap(a: PackedVector2Array, b: PackedVector2Array) -> float:
	if Geometry2D.intersect_polygons(a, b).size() > 0:
		return 0.0
	var best: float = INF
	for pair: Array in [[a, b], [b, a]]:
		var pts: PackedVector2Array = pair[0]
		var poly: PackedVector2Array = pair[1]
		for p: Vector2 in pts:
			for i: int in poly.size():
				var q: Vector2 = Geometry2D.get_closest_point_to_segment(p, poly[i], poly[(i + 1) % poly.size()])
				best = minf(best, p.distance_to(q))
	return best


## The arena brings its own light: NetTestMap frees TestArena (and its Sun) for a configured match.
func _check_light(arena: Node, size_name: String) -> void:
	var lights: Array[Node] = arena.find_children("*", "DirectionalLight3D", true, false)
	_check(lights.size() > 0, "%s: has a DirectionalLight3D (%d)" % [size_name, lights.size()])


## Players can't leave over the border: an L_SKY ceiling is above the floor's middle (at most
## SKY_MAX_HEIGHT up) and the Border ring (L_BORDER) closes every height a player can reach (rays
## out from the middle, at SKY_PROBE_HEIGHTS, hit the Border's collision within its outer radius
## + 1 m). A ray search distance, not a height assertion: 100 m clears every arena's ceiling
## (small 53, medium 57, large 69 = tallest roof + 41 m) with room for future stories, so a taller
## building fails the real geometry checks rather than a misleading "no ceiling found".
const SKY_MAX_HEIGHT: float = 100.0
const SKY_PROBE_HEIGHTS: Array[float] = [10.0, 20.0, 35.0]  ## the ground is _check_border_ring's (segments reach y <= 0)
const SKY_PROBE_DIRS: int = 16
## Layers that close the arena: the Border ring (L_BORDER: shots, hooks, warps; players are held to
## its circle by Motor) and the ceiling (L_SKY).
const MASK_CONTAIN: int = Motor.L_BORDER | Motor.L_SKY


func _check_sky_barrier(arena: Node, floor_radius: float, size_name: String) -> void:
	var border: ArenaBorder = arena.get_node_or_null(^"Border") as ArenaBorder
	_check(border != null and border.body() != null, "%s: has a built Border (ArenaBorder)" % size_name)
	if border == null or border.body() == null:
		return
	var reach: float = border.radius + border.thickness + 1.0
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
			if not _hits_border(space, from, to, border):
				open += 1
	_check(open == 0, "%s: the Border closes the ring at %s m (%d open rays)" % [size_name, SKY_PROBE_HEIGHTS, open])
	var ceiling_y: float = (up_hit["position"] as Vector3).y if not up_hit.is_empty() else INF
	_check_border_ring(arena, border, floor_radius, ceiling_y, size_name)
	_check_border_fence(arena, border, floor_radius, size_name)


## The visible fence (ArenaBorder, plan Task 3): posts and panels round the whole ring and a gate
## at every Streets.gates() entry, all visual (no CollisionObject3D under the fence); every part's
## inner face at or outside the ring's (Floor radius) -- nothing pokes into the playable area,
## where a near-vertical face by the ring would end wall-runs; gates centered on their road's chord
## and spanning it, with no post or panel standing in a road's band; no stretch of the ring
## without fence wider than FENCE_MAX_GAP; and the Boundary visual is gone.
const FENCE_MAX_GAP: float = 4.6
const FENCE_ANGLE_TOL: float = 0.002  ## radians


func _check_border_fence(arena: Node, border: ArenaBorder, floor_radius: float, size_name: String) -> void:
	_check(arena.get_node_or_null(^"Boundary") == null, "%s: the old Boundary / BoundaryHole visual is gone" % size_name)
	var posts: Array[Node3D] = border.fence_posts()
	var panels: Array[Node3D] = border.fence_panels()
	var gate_nodes: Array[Node3D] = border.gates()
	# Each arc between gates is n panels on n + 1 posts (one flanking each gate end).
	_check(not panels.is_empty() and posts.size() == panels.size() + gate_nodes.size(), "%s: the fence has posts and panels all round (%d posts == %d panels + %d gates)" % [size_name, posts.size(), panels.size(), gate_nodes.size()])
	var fence: Node = border.get_node_or_null(^"Generated/Fence")
	_check(fence != null and fence.find_children("*", "CollisionObject3D", true, false).is_empty(), "%s: the fence has no collision of its own" % size_name)
	# Inner faces: the footprint polygon of each part's mesh bounds, nearest point to the center.
	var worst: float = INF
	var worst_name: String = ""
	for part: Node3D in posts + panels + gate_nodes:
		var d: float = _footprint_min_radius(part)
		if d < worst:
			worst = d
			worst_name = String(part.name)
	_check(worst >= floor_radius - 0.001, "%s: every fence part's inner face is at or outside the ring's (r=%.2f; nearest %s at %.3f)" % [size_name, floor_radius, worst_name, worst])
	var streets: CityStreets = arena.get_node_or_null(^"Streets") as CityStreets
	var gates: Array[Dictionary] = streets.gates() if streets != null else [] as Array[Dictionary]
	if streets != null and streets.spec != null:
		_check(is_equal_approx(streets.spec.border_radius, floor_radius), "%s: Streets spec border_radius == Floor radius (%.1f)" % [size_name, streets.spec.border_radius])
	var open_ends: int = 0
	if streets != null:
		for r: StreetLayout.Road in streets.layout().roads:
			if r.alive():
				open_ends += (1 if r.lo_open else 0) + (1 if r.hi_open else 0)
	_check(gates.size() == open_ends and gate_nodes.size() == gates.size() and gates.size() > 0, "%s: one gate per road end through the border (%d gates, %d gate props, %d open ends)" % [size_name, gates.size(), gate_nodes.size(), open_ends])
	var spans: Array[Vector2] = []
	var line_ok: bool = true
	for g: Dictionary in gates:
		var half: float = asin((g["width"] as float) * 0.5 / floor_radius)
		var ang: float = g["angle"] as float
		spans.append(Vector2(ang, half))
		# The road it belongs to really runs through here: both chord ends on its band's edges.
		var r: StreetLayout.Road = streets.layout().roads[g["road"] as int]
		for sg: float in [-1.0, 1.0]:
			var p: Vector2 = Vector2(cos(ang + sg * half), sin(ang + sg * half)) * floor_radius
			var across: float = p.y if r.along_x else p.x
			if absf(absf(across - r.across) - streets.layout().band()) > 0.02:
				line_ok = false
				print("  %s: gate at %.1f deg: chord end %s off its road's band" % [size_name, rad_to_deg(ang), p])
		var best: Node3D = null
		for n: Node3D in gate_nodes:
			if absf(angle_difference(_xz(n.global_position).angle(), ang)) < FENCE_ANGLE_TOL:
				best = n
		if best == null:
			line_ok = false
			print("  %s: no gate prop at %.2f deg" % [size_name, rad_to_deg(ang)])
			continue
		var dist: float = _xz(best.global_position).length()
		var vis_half: float = atan(best.global_transform.basis.x.length() * 6.0 / dist)  # gate is 12 m wide
		var tangent: float = absf(_xz(best.global_transform.basis.z).normalized().dot(_xz(best.global_position).normalized()))
		if absf(vis_half - half) > FENCE_ANGLE_TOL or tangent < 0.9999:
			line_ok = false
			print("  %s: gate at %.1f deg spans %.3f rad (road %.3f), radial dot %.5f" % [size_name, rad_to_deg(ang), vis_half, half, tangent])
	_check(line_ok, "%s: every gate is centered on, tangent to and spans its road's chord through the border" % size_name)
	# No post or panel inside a gate's span (posts flank it); fence everywhere else.
	var in_gate: int = 0
	var marks: Array[float] = []
	for part: Node3D in posts + panels:
		var a: float = _xz(part.global_position).angle()
		for s: Vector2 in spans:
			var inner: float = s.y - (ArenaBorder.POST_SIZE * 0.5 + 0.01) / floor_radius
			if absf(angle_difference(a, s.x)) < inner:
				in_gate += 1
				print("  %s: %s stands in the gate at %.1f deg" % [size_name, part.name, rad_to_deg(s.x)])
		if posts.has(part):
			marks.append(fposmod(a, TAU))
	_check(in_gate == 0, "%s: no fence post or panel stands in a road's gate (%d)" % [size_name, in_gate])
	for s: Vector2 in spans:
		marks.append(fposmod(s.x - s.y, TAU))
		marks.append(fposmod(s.x + s.y, TAU))
	marks.sort()
	var widest: float = 0.0
	for k: int in marks.size():
		var a0: float = marks[k]
		var a1: float = marks[(k + 1) % marks.size()] + (TAU if k == marks.size() - 1 else 0.0)
		var inside_gate: bool = false
		for s: Vector2 in spans:
			if absf(angle_difference((a0 + a1) * 0.5, s.x)) < s.y:
				inside_gate = true
		if not inside_gate:
			widest = maxf(widest, (a1 - a0) * floor_radius)
	_check(widest <= FENCE_MAX_GAP, "%s: fence posts at most %.1f m apart round the ring outside the gates (widest %.2f m)" % [size_name, FENCE_MAX_GAP, widest])


## Nearest distance (x/z) from the arena center to a prop's footprint: the x/z box of its mesh
## bounds (local), transformed by its global transform.
func _footprint_min_radius(part: Node3D) -> float:
	var box: AABB = AABB()
	var any: bool = false
	for c: Node in part.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = c as MeshInstance3D
		var b: AABB = part.global_transform.affine_inverse() * mi.global_transform * mi.get_aabb()
		box = box.merge(b) if any else b
		any = true
	if not any:
		return INF
	var pts: PackedVector2Array = PackedVector2Array()
	for k: int in 4:
		var l: Vector3 = box.position + Vector3(box.size.x * float(k & 1), 0.0, box.size.z * float((k >> 1) & 1))
		pts.append(_xz(part.global_transform * l))
	var poly: PackedVector2Array = PackedVector2Array([pts[0], pts[1], pts[3], pts[2]])
	var best: float = INF
	for k: int in 4:
		best = minf(best, Geometry2D.get_closest_point_to_segment(Vector2.ZERO, poly[k], poly[(k + 1) % 4]).length())
	return best


## True if a ray from `from` to `to` on MASK_CONTAIN first hits the Border's collision.
func _hits_border(space: PhysicsDirectSpaceState3D, from: Vector3, to: Vector3, border: ArenaBorder) -> bool:
	var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(from, to, MASK_CONTAIN))
	return not hit.is_empty() and hit["collider"] == border.body()


## The Border ring's contract (plan Global Constraints): one StaticBody3D on Motor.L_BORDER, mask 0,
## at least BORDER_MIN_SEGMENTS box segments, every one's inner face at the Floor radius
## (+-BORDER_RADIUS_TOL), facing outward at its own angle (within BORDER_ANGLE_TOL_DEG: a
## mis-rotated box leaves a gap even though it "exists"), and spanning from the floor (y <= 0) to
## the ceiling. The old Boundary collision and SkyBarrier side walls are gone.
const BORDER_MIN_SEGMENTS: int = 96
const BORDER_RADIUS_TOL: float = 0.01
const BORDER_ANGLE_TOL_DEG: float = 1.0


func _check_border_ring(arena: Node, border: ArenaBorder, floor_radius: float, ceiling_y: float, size_name: String) -> void:
	var body: StaticBody3D = border.body()
	_check(body.collision_layer == Motor.L_BORDER and body.collision_mask == 0, "%s: Border collision on layer %d, mask 0 (%d, %d)" % [size_name, Motor.L_BORDER, body.collision_layer, body.collision_mask])
	var segs: Array[CollisionShape3D] = []
	for c: Node in body.get_children():
		if c is CollisionShape3D:
			segs.append(c as CollisionShape3D)
	_check(segs.size() >= BORDER_MIN_SEGMENTS, "%s: Border has >= %d segments (%d)" % [size_name, BORDER_MIN_SEGMENTS, segs.size()])
	_check(border.segments == StreetLayout.BORDER_SIDES, "%s: Border.segments == StreetLayout.BORDER_SIDES (%d vs %d)" % [size_name, border.segments, StreetLayout.BORDER_SIDES])
	var bad: Array[String] = []
	for cs: CollisionShape3D in segs:
		var box: BoxShape3D = cs.shape as BoxShape3D
		if box == null:
			bad.append("%s not a box" % cs.name)
			continue
		var pos: Vector2 = _xz(cs.global_position)
		var inner: float = pos.length() - box.size.x * 0.5
		var facing: float = rad_to_deg(absf(angle_difference(pos.angle(), _xz(cs.global_transform.basis.x).angle())))
		var bottom: float = cs.global_position.y - box.size.y * 0.5
		var top: float = cs.global_position.y + box.size.y * 0.5
		if absf(inner - floor_radius) > BORDER_RADIUS_TOL or facing > BORDER_ANGLE_TOL_DEG or bottom > 0.0 or top < ceiling_y:
			bad.append("%s inner r %.3f, facing off %.2f deg, y %.2f..%.2f" % [cs.name, inner, facing, bottom, top])
	_check(bad.is_empty(), "%s: every Border segment's inner face at r=%.1f +-%.2f, facing out, spanning y 0 -> ceiling %.2f (%d bad%s)" % [size_name, floor_radius, BORDER_RADIUS_TOL, ceiling_y, bad.size(), "" if bad.is_empty() else ": " + ", ".join(bad.slice(0, 4))])
	# No moat at the ground: the Floor polygon's edges fall short of the ring, which the Border's
	# skirt fills flush; straight down just inside the ring there is ground (or a prop) at y >= 0.
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	var holes: Array[String] = []
	for i: int in 360:
		var a: float = deg_to_rad(float(i) + 0.5)
		var p: Vector3 = Vector3(cos(a), 0, sin(a)) * (floor_radius - 0.2)
		var down: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3(0, 0.5, 0), p + Vector3(0, -2, 0), Motor.MASK_FULL))
		if down.is_empty() or (down["position"] as Vector3).y < -0.001:
			holes.append("a=%.1f" % rad_to_deg(a))
	_check(holes.is_empty(), "%s: ground at y >= 0 right up to the Border (360 directions, 0.2 m inside it; %d holes%s)" % [size_name, holes.size(), "" if holes.is_empty() else ": " + ", ".join(holes.slice(0, 4))])
	# Nothing else solid within 1.2 m of the ring: the motor's follow latch (MotorProbe.ray_hits mask)
	# would end a border run on any other near-vertical face that close.
	var follow_mask: int = (Motor.MASK_FULL | Motor.L_BORDER) & ~Motor.L_PLAYER & ~Motor.L_SKY
	var ring_hits: int = 0
	var ring_rays: int = 0
	var intruders: Array[String] = []
	for i: int in 720:
		var a: float = TAU * (float(i) + 0.5) / 720.0
		var dir: Vector3 = Vector3(cos(a), 0.0, sin(a))
		for h: float in [0.5, 1.0, 2.0, 4.0, 8.0, 12.0]:
			var from: Vector3 = dir * (floor_radius - 1.2) + Vector3(0, h, 0)
			var to: Vector3 = dir * (floor_radius + 0.5) + Vector3(0, h, 0)
			var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(from, to, follow_mask))
			ring_rays += 1
			if not hit.is_empty() and hit["collider"] == border.body():
				ring_hits += 1
			else:
				intruders.append("a=%.1f h=%.1f %s" % [rad_to_deg(a), h, "miss" if hit.is_empty() else String((hit["collider"] as Node).get_path())])
	_check(intruders.is_empty() and ring_hits == ring_rays, "%s: ring is the first solid within 1.2 m of it (%d/%d rays hit the Border first%s)" % [size_name, ring_hits, ring_rays, "" if intruders.is_empty() else ": " + ", ".join(intruders.slice(0, 4))])
	var old_walls: int = 0
	var barrier: Node = arena.get_node_or_null(^"SkyBarrier")
	if barrier != null:
		for c: Node in barrier.get_children():
			if String(c.name).begins_with("Wall"):
				old_walls += 1
	_check(old_walls == 0, "%s: no SkyBarrier side walls left (%d)" % [size_name, old_walls])


## The patchy-grass ground on the Floor (GPF), grid_wall on any Cover (the old
## Boundary ring is gone: the Border builds the fence).
func _check_materials(arena: Node, cover: Array[CSGBox3D], size_name: String) -> void:
	var floor_node: CSGShape3D = arena.get_node_or_null(^"Floor") as CSGShape3D
	# GPF: every arena's floor is the patchy-grass ground, with its own baked wear mask.
	var want: String = "res://maps/ground/%s_ground.tres" % String(arena.scene_file_path.get_file().get_basename())
	_check(floor_node != null and _material_path(floor_node) == want, "%s: Floor uses %s" % [size_name, want.get_file()])
	for box: CSGBox3D in cover:
		_check(_material_path(box) == "res://maps/grid_wall.tres", "%s: Cover %s uses grid_wall.tres" % [size_name, box.name])


func _material_path(shape: CSGShape3D) -> String:
	var m: Material = shape.get("material") as Material
	return m.resource_path if m != null else ""


## Each spawn and the one opposite it by index (index + half the count) have no clear line between
## them at eye height. Index order is not how Combat.find_spawn picks, so
## _check_farthest_spawns_blocked checks the pairs a real match actually opens with.
func _check_opposite_spawns_blocked(arena: Node, spawn_points: Array[Vector3], size_name: String) -> void:
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	var half: int = floori(spawn_points.size() / 2.0)
	for i: int in half:
		var eye: Vector3 = Vector3(0, TagSpawns.EYE_HEIGHT, 0)
		var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(spawn_points[i] + eye, spawn_points[i + half] + eye, Combat.MASK_WALLS)
		_check(not space.intersect_ray(q).is_empty(), "%s: spawns %d and %d have cover between them" % [size_name, i, i + half])
	_check_farthest_spawns_blocked(arena, spawn_points, size_name)


## Spawns this close (m) to the farthest one also count as the pick: the host may have drifted a
## little from its spawn before the next player joins, which can swap near-tied spawns.
const FARTHEST_SPAWN_SLACK: float = 3.0


## The pairs a match really opens with have no clear line between them at eye height. With one
## living enemy standing on spawn i (the host on spawn 0 when the next player joins, or anyone who
## respawned there), Combat.find_spawn puts the new player on the spawn farthest from it. For every
## i, that spawn and every spawn within FARTHEST_SPAWN_SLACK of its distance must be blocked from i.
func _check_farthest_spawns_blocked(arena: Node, spawn_points: Array[Vector3], size_name: String) -> void:
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	var eye: Vector3 = Vector3(0, TagSpawns.EYE_HEIGHT, 0)
	for i: int in spawn_points.size():
		var far: float = -1.0
		for j: int in spawn_points.size():
			if j != i:
				far = maxf(far, spawn_points[i].distance_to(spawn_points[j]))
		for j: int in spawn_points.size():
			var d: float = spawn_points[i].distance_to(spawn_points[j])
			if j == i or d < far - FARTHEST_SPAWN_SLACK:
				continue
			var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(spawn_points[i] + eye, spawn_points[j] + eye, Combat.MASK_WALLS)
			_check(not space.intersect_ray(q).is_empty(), "%s: a player on spawn %d and the one find_spawn sends to spawn %d (%.1f m, farthest %.1f) have cover between them" % [size_name, i, j, d, far])


# --- City buildings (docs/superpowers/plans/2026-11-13-city-buildings.md) -----------------------

const STORY_HEIGHT: float = 4.0
## Bounding circle = half-diagonal of the footprint + this margin. Used only for Floor containment
## (_check_buildings), where a conservative circle just keeps a building a little off the edge;
## building-vs-building and building-vs-Park clearance use real rectangles (MIN_STREET_GAP).
const BUILDING_MARGIN: float = 2.0
const HEIGHT_TOL: float = 0.05
const SIZE_TOL: float = 0.05
## A ramp's low/high end must meet its floor heights within this.
const STAIRS_END_TOL: float = 0.5
## Steepest walkable ramp: player.gd keeps CharacterBody3D's default 45 deg floor_max_angle, and
## a steeper ramp counts as a wall the motor slides the player back down. Every flight is built
## at atan(0.8) = 38.66 deg (4.15 m rise over a 5.1875 m run), so 40 leaves margin under 45.
const STAIRS_MAX_SLOPE_DEG: float = 40.0
## Fractions along each ramp (low end -> high end) that must have floor within 1 m below.
const STAIRS_SAMPLES: Array[float] = [0.1, 0.5, 0.9]
const ANCHOR_ANGLE_TOL_DEG: float = 5.0
## A ground marker stands STREET_Y above the surface under it: 0.05 on the bare Floor (y = 0),
## 0.20 on a 0.15 m sidewalk (curb-aware via CityStreets.surface_height when a Streets node exists).
const STREET_Y: float = 0.05
const MARKER_Y_TOL: float = 0.1


## The height a ground marker at pos's x/z should have: STREET_Y above the street surface there
## (Streets.surface_height: sidewalk tops, bevels, road), or above the Floor without a Streets.
func _ground_marker_y(arena: Node, pos: Vector3) -> float:
	var streets: CityStreets = arena.get_node_or_null(^"Streets") as CityStreets
	if streets == null or streets.spec == null:
		return STREET_Y
	return STREET_Y + streets.surface_height(_xz(pos))


## True for a marker standing on the ground (Floor or street surface), within MARKER_Y_TOL of
## _ground_marker_y; false for a rooftop marker.
func _is_ground_marker(arena: Node, pos: Vector3) -> bool:
	return absf(pos.y - _ground_marker_y(arena, pos)) <= MARKER_Y_TOL
## The rooftop marker sits this far above total_height: the Roof slab's top face is at
## total_height + 0.15, plus the 0.05 m street markers keep above the ground Floor.
const ROOF_MARKER_ABOVE: float = 0.2
## The rooftop marker's floor-below ray starts this far above it (Review Focus 5), well clear of
## the slab's top face.
const ROOF_RAY_UP: float = 0.5


## Runs every city-buildings check on an instanced arena. tag_spots are the TagSpots global
## positions (_check_markers' result).
func _check_city(arena: Node, tag_spots: Array[Vector3], buildings: Array[Dictionary], anchor_index: int, rooftop_group: String, expect_park: bool, size_name: String) -> void:
	# Modeled Building nodes take the contract path (roster entries {type, floors, roof_access});
	# the CSG greybox arenas (medium, large, and small until it is converted) keep the checks below.
	if _is_building_arena(arena):
		_check_building_contract(arena, tag_spots, buildings, anchor_index, rooftop_group, expect_park, size_name)
		return
	var nodes: Array[Node] = _check_buildings(arena, buildings, size_name)
	for i: int in nodes.size():
		if nodes[i] != null:
			_check_stairs_reachable(nodes[i], int(buildings[i]["stories"]), size_name)
	# A street arena's park is a whole block of props on a flush lawn: _check_park_block's job.
	if expect_park and arena.get_node_or_null(^"Streets") == null:
		_check_park(arena, size_name)
	_check_buildings_dont_overlap(arena, size_name)
	_check_anchor_tallest(nodes, anchor_index, size_name)
	_check_anchor_near_tagspot(nodes, anchor_index, tag_spots, size_name)
	var anchor: Node = nodes[anchor_index] if anchor_index >= 0 and anchor_index < nodes.size() else null
	_check_rooftop_marker(arena, rooftop_group, anchor, size_name)
	_check_rooftop_launch(arena, nodes, anchor, size_name)


## Review Focus 4: a launch from a roof can't leave the arena either. From the roof top of the
## anchor and of the tallest building (one probe if they're the same), an L_SKY ceiling is
## straight above, and horizontal rays out in SKY_PROBE_DIRS directions, every
## ROOF_PROBE_STEP m from just above the roof up to just under that ceiling, all hit the Border
## within its outer radius + 1 m. _check_sky_barrier's fixed SKY_PROBE_HEIGHTS stop at 35 m, but a
## grapple from a 12 m roof (27 m reach + 6.5 m end_pop) peaks near 45.7 m, so the band above
## 35 m needs its own sweep. A sweep rather than fixed ability rises (rocket jump 8 m, warp 10 m,
## grapple 33.5 m) so it stays right if those are retuned: any height under the ceiling is covered.
const ROOF_PROBE_STEP: float = 1.0
## The top probe sits this far under the ceiling's underside.
const ROOF_PROBE_CEILING_GAP: float = 0.25


func _check_rooftop_launch(arena: Node, nodes: Array[Node], anchor: Node, size_name: String) -> void:
	var border: ArenaBorder = arena.get_node_or_null(^"Border") as ArenaBorder
	if border == null or border.body() == null:
		return
	var tallest: Node = null
	var tallest_top: float = -INF
	for b: Node in nodes:
		var t: Vector3 = _roof_top(b) if b != null else Vector3.INF
		if t != Vector3.INF and t.y > tallest_top:
			tallest = b
			tallest_top = t.y
	var launch: Array[Node] = []
	for b: Node in [anchor, tallest]:
		if b != null and not launch.has(b):
			launch.append(b)
	_check(not launch.is_empty(), "%s: has a roof to probe a rooftop launch from" % size_name)
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	for b: Node in launch:
		var top: Vector3 = _roof_top(b)
		if top == Vector3.INF:
			continue
		var tag: String = "%s: rooftop launch from %s (roof top y=%.2f)" % [size_name, b.name, top.y]
		var up_hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(top + Vector3(0, 0.05, 0), top + Vector3(0, SKY_MAX_HEIGHT, 0), Motor.L_SKY))
		_check(not up_hit.is_empty(), "%s has an L_SKY ceiling straight above" % tag)
		if up_hit.is_empty():
			continue
		var ceiling_y: float = (up_hit["position"] as Vector3).y
		var reach: float = _xz(top).length() + border.radius + border.thickness + 1.0
		var heights: Array[float] = []
		var h: float = top.y + ROOF_PROBE_STEP
		while h < ceiling_y - ROOF_PROBE_CEILING_GAP:
			heights.append(h)
			h += ROOF_PROBE_STEP
		heights.append(ceiling_y - ROOF_PROBE_CEILING_GAP)
		var open: Array[String] = []
		for y: float in heights:
			for i: int in SKY_PROBE_DIRS:
				var a: float = TAU * float(i) / float(SKY_PROBE_DIRS) + 0.1
				var from: Vector3 = Vector3(top.x, y, top.z)
				var to: Vector3 = from + Vector3(cos(a), 0, sin(a)) * reach
				if not _hits_border(space, from, to, border):
					open.append("y=%.1f dir %d" % [y, i])
		_check(open.is_empty(), "%s: the Border closes the ring at every height up to the ceiling at y=%.2f (%d heights, %d open rays%s)" % [tag, ceiling_y, heights.size(), open.size(), "" if open.is_empty() else ": " + ", ".join(open.slice(0, 4))])


## The middle of a building's roof top: a CSG building's Roof slab top face, or a Building node's
## footprint center at its roof_height(). Vector3.INF without a roof.
func _roof_top(b: Node) -> Vector3:
	if b is Building:
		var fp: PackedVector2Array = (b as Building).footprint()
		if fp.is_empty():
			return Vector3.INF
		var lo: Vector2 = Vector2(INF, INF)
		var hi: Vector2 = Vector2(-INF, -INF)
		for p: Vector2 in fp:
			lo = lo.min(p)
			hi = hi.max(p)
		var c: Vector2 = (lo + hi) * 0.5
		return Vector3(c.x, (b as Building).roof_height(), c.y)
	var roof: CSGBox3D = b.get_node_or_null(^"Roof") as CSGBox3D
	return roof.global_position + Vector3(0, roof.size.y * 0.5, 0) if roof != null else Vector3.INF


## Asserts use_collision on and exactly `layer`. Godot's defaults (off, layer 1) fail it.
func _check_collision(shape: CSGShape3D, layer: int, what: String) -> void:
	_check(shape.use_collision, "%s has use_collision on" % what)
	_check(shape.collision_layer == layer, "%s collision_layer == %d (%d)" % [what, layer, shape.collision_layer])


## For each roster entry i: Buildings/Building<i+1> with the recipe's Shell (CSGBox3D, layer 2,
## footprint either way round, total_height tall, standing on y=0, bounding circle inside the
## Floor), Roof (CSGBox3D, layer 1 L_FLOOR, y = total_height, with a StairwellRoof hole) and
## Floor2..Floor<stories> (CSGBox3D, layer 1 L_FLOOR, y = (k-1)*4) and no Floor<stories+1>;
## Buildings holds no extra Building<N> (Review Focus 1). Pairwise overlap is
## _check_buildings_dont_overlap's job. Returns the Building<N> nodes in roster order, null where
## one is missing.
func _check_buildings(arena: Node, buildings: Array[Dictionary], size_name: String) -> Array[Node]:
	var out: Array[Node] = []
	out.resize(buildings.size())
	var group: Node = arena.get_node_or_null(^"Buildings")
	_check(group != null, "%s: has a Buildings node" % size_name)
	if group == null:
		return out
	var count: int = 0
	for c: Node in group.get_children():
		if String(c.name).begins_with("Building"):
			count += 1
	_check(count == buildings.size(), "%s: Buildings has %d Building<N> children (%d)" % [size_name, buildings.size(), count])
	var floor_disc: CSGCylinder3D = arena.get_node_or_null(^"Floor") as CSGCylinder3D
	for i: int in buildings.size():
		var footprint: Vector2 = buildings[i]["footprint"]
		var stories: int = buildings[i]["stories"]
		var height: float = stories * STORY_HEIGHT
		var tag: String = "%s: Building%d (%dx%d, %d stories)" % [size_name, i + 1, int(footprint.x), int(footprint.y), stories]
		var b: Node = group.get_node_or_null(NodePath("Building%d" % (i + 1)))
		_check(b != null, "%s exists" % tag)
		if b == null:
			continue
		out[i] = b
		var shell: CSGBox3D = b.get_node_or_null(^"Shell") as CSGBox3D
		_check(shell != null, "%s has a Shell CSGBox3D" % tag)
		if shell != null:
			_check_collision(shell, Motor.L_WALL, "%s Shell" % tag)
			var s: Vector2 = Vector2(shell.size.x, shell.size.z)
			var fits: bool = s.distance_to(footprint) <= SIZE_TOL or s.distance_to(Vector2(footprint.y, footprint.x)) <= SIZE_TOL
			_check(fits, "%s Shell footprint is %dx%d (%.2fx%.2f)" % [tag, int(footprint.x), int(footprint.y), s.x, s.y])
			_check(absf(shell.size.y - height) <= SIZE_TOL, "%s Shell is %.1f m tall (%.2f)" % [tag, height, shell.size.y])
			var base: float = shell.global_position.y - shell.size.y * 0.5
			_check(absf(base) <= HEIGHT_TOL, "%s Shell stands on y=0 (base %.2f)" % [tag, base])
			if floor_disc != null:
				var reach: float = _xz(shell.global_position).length() + _bounding_radius(s)
				_check(reach <= floor_disc.radius, "%s bounding circle stays inside the Floor (%.1f <= %.1f)" % [tag, reach, floor_disc.radius])
		var roof: CSGBox3D = b.get_node_or_null(^"Roof") as CSGBox3D
		_check(roof != null, "%s has a Roof CSGBox3D" % tag)
		if roof != null:
			_check_collision(roof, Motor.L_FLOOR, "%s Roof" % tag)
			_check(absf(roof.global_position.y - height) <= HEIGHT_TOL, "%s Roof at y == %.1f (%.2f)" % [tag, height, roof.global_position.y])
			var hole: CSGBox3D = roof.get_node_or_null(^"StairwellRoof") as CSGBox3D
			_check(hole != null and hole.operation == CSGShape3D.OPERATION_SUBTRACTION, "%s Roof has a StairwellRoof SUBTRACTION hole" % tag)
		for k: int in range(2, stories + 1):
			var slab: CSGBox3D = b.get_node_or_null(NodePath("Floor%d" % k)) as CSGBox3D
			_check(slab != null, "%s has a Floor%d CSGBox3D" % [tag, k])
			if slab == null:
				continue
			_check_collision(slab, Motor.L_FLOOR, "%s Floor%d" % [tag, k])
			var want: float = (k - 1) * STORY_HEIGHT
			_check(absf(slab.global_position.y - want) <= HEIGHT_TOL, "%s Floor%d at y == %.1f (%.2f)" % [tag, k, want, slab.global_position.y])
		_check(b.get_node_or_null(NodePath("Floor%d" % (stories + 1))) == null, "%s has no Floor%d" % [tag, stories + 1])
	return out


## Shared by every arena (Review Focus 2): every pair of Buildings/Building<N> Shells leaves a
## street between them, the shortest horizontal gap between their real footprints (each in its own
## rotated frame, _footprint_corners/_rect_gap) at least MIN_STREET_GAP. Real rectangles, not
## bounding circles: circles round TagRush-sized footprints need far more clearance than the
## buildings themselves, which is what forced every arena's buildings down to ~60% of the plan's
## sizes. Overlapping or touching Shells give a gap of 0 and fail. It walks every Building<N>
## actually present under Buildings, so it stays correct for any roster size/order.
## MIN_STREET_GAP: a real street, not a squeeze. 2.5 m is over three 0.76 m player capsules side
## by side (two players pass with room to strafe), 2.5x PLAYER_PASS_WIDTH (the single-file cover
## gap), and still lets the medium/large arenas pack their TagRush-sized rosters.
const MIN_STREET_GAP: float = 2.5


## Gap rule (docs/decisions/2026-12-07-medium-large-cities.md): between a building and the border
## fence a player either can't start in (sealed: the building meets the fence, <= FENCE_SEALED_MAX)
## or fits through with room to run and turn (>= FENCE_GAP_MIN; the capsule is 0.67 m wide). A
## The gap is the fence radius less
## the farthest footprint corner from the arena center.
const FENCE_SEALED_MAX: float = 0.2
const FENCE_GAP_MIN: float = 1.5


func _check_fence_gaps(arena: Node, size_name: String, floor_radius: float) -> void:
	var group: Node = arena.get_node_or_null(^"Buildings")
	if group == null:
		return
	for c: Node in group.get_children():
		var far: float = 0.0
		for part: PackedVector2Array in _building_parts(c):
			for v: Vector2 in part:
				far = maxf(far, v.length())
		if far == 0.0:
			continue
		var gap: float = floor_radius - far
		var ok: bool = gap <= FENCE_SEALED_MAX or gap >= FENCE_GAP_MIN
		_check(ok, "%s: %s is sealed against the fence or leaves a player-sized gap (gap %.2f m; sealed <= %.1f or >= %.1f)" % [size_name, c.name, gap, FENCE_SEALED_MAX, FENCE_GAP_MIN])
	# Rim domes (greybox cylinders) follow the same rule: measured at the widest ring, the band.
	# (Small has none.)
	if size_name == "small":
		return
	for d: Node in arena.find_children("Dome*", "Node3D", true, false):
		var reach: float = 0.0
		for part: Node in d.get_children():
			var cyl: CSGCylinder3D = part as CSGCylinder3D
			if cyl != null:
				var at: Vector3 = cyl.global_position
				reach = maxf(reach, Vector2(at.x, at.z).length() + cyl.radius)
		if reach == 0.0:
			continue
		var dome_gap: float = floor_radius - reach
		var dome_ok: bool = dome_gap <= FENCE_SEALED_MAX or dome_gap >= FENCE_GAP_MIN
		_check(dome_ok, "%s: %s is sealed against the fence or leaves a player-sized gap (gap %.2f m; sealed <= %.1f or >= %.1f)" % [size_name, d.name, dome_gap, FENCE_SEALED_MAX, FENCE_GAP_MIN])


func _check_buildings_dont_overlap(arena: Node, size_name: String) -> void:
	var group: Node = arena.get_node_or_null(^"Buildings")
	if group == null:
		return
	var names: Array[String] = []
	var polys: Array[Array] = []
	for c: Node in group.get_children():
		var parts: Array[PackedVector2Array] = _building_parts(c)
		if (String(c.name).begins_with("Building") or c is Building) and not parts.is_empty():
			names.append(String(c.name))
			polys.append(parts)
	for i: int in polys.size():
		for j: int in range(i + 1, polys.size()):
			var gap: float = _parts_gap(polys[i] as Array[PackedVector2Array], polys[j] as Array[PackedVector2Array])
			_check(gap >= MIN_STREET_GAP, "%s: %s and %s leave a street between them (gap %.2f m >= %.1f)" % [size_name, names[i], names[j], gap, MIN_STREET_GAP])


## Review Focus 3. Flight f (1..stories) is Stairs<f>, from y=(f-1)*4 up to Floor<f+1> or, for the
## top flight, the Roof: exactly `stories` flights, so a 1-story building still has Stairs1 up
## through its StairwellRoof (the roof is open and every loadout needs a way up). Each: a
## CSGBox3D on layer 1 (L_FLOOR, like Floor<k> and Roof) whose low/high ends meet those heights; floor within 1 m below 3 points along it (the
## _check_markers ray); and, straight down from 1 m above the upper slab at the ramp's 90% point,
## the first thing hit is this ramp (other Stairs skipped), so the stairwell hole above it lines up.
func _check_stairs_reachable(building_node: Node, stories: int, size_name: String) -> void:
	var space: PhysicsDirectSpaceState3D = (building_node as Node3D).get_world_3d().direct_space_state
	for f: int in range(1, stories + 1):
		var upper_name: String = "Roof" if f == stories else "Floor%d" % (f + 1)
		var tag: String = "%s: %s Stairs%d (to %s)" % [size_name, building_node.name, f, upper_name]
		var stairs: CSGBox3D = building_node.get_node_or_null(NodePath("Stairs%d" % f)) as CSGBox3D
		_check(stairs != null, "%s exists" % tag)
		if stairs == null:
			continue
		_check_collision(stairs, Motor.L_FLOOR, tag)
		var lower_y: float = (f - 1) * STORY_HEIGHT
		var upper_y: float = f * STORY_HEIGHT
		var ends: Array[Vector3] = _ramp_ends(stairs)
		# The walking surface is whichever local y face points up (as _ramp_ends picks it).
		var up_n: Vector3 = stairs.global_transform.basis.y.normalized()
		var slope_deg: float = rad_to_deg(acos(clampf(absf(up_n.y), 0.0, 1.0)))
		_check(slope_deg <= STAIRS_MAX_SLOPE_DEG, "%s is walkable: slope %.1f deg <= %.1f (CharacterBody3D floor_max_angle is 45)" % [tag, slope_deg, STAIRS_MAX_SLOPE_DEG])
		_check(absf(ends[0].y - lower_y) <= STAIRS_END_TOL, "%s low end meets y=%.1f (%.2f)" % [tag, lower_y, ends[0].y])
		_check(absf(ends[1].y - upper_y) <= STAIRS_END_TOL, "%s high end meets y=%.1f (%.2f)" % [tag, upper_y, ends[1].y])
		for t: float in STAIRS_SAMPLES:
			var p: Vector3 = ends[0].lerp(ends[1], t)
			var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(p + Vector3(0, 0.1, 0), p - Vector3(0, 1.0, 0), Combat.MASK_WALLS)
			_check(not space.intersect_ray(q).is_empty(), "%s has floor within 1 m below its %d%% point" % [tag, int(t * 100.0)])
		var top: Vector3 = ends[0].lerp(ends[1], STAIRS_SAMPLES[-1])
		var hit: Dictionary = _first_hit_skipping_other_stairs(space, Vector3(top.x, upper_y + 1.0, top.z), top - Vector3(0, 0.5, 0), stairs)
		var open: bool = not hit.is_empty() and hit["collider"] == stairs
		_check(open, "%s is open from above at its top end, the %s stairwell lines up (first hit: %s)" % [tag, upper_name, _hit_name(hit)])
		if f == stories:
			_check_roof_exit_guarded(space, building_node, ends, tag)


## The top flight's high end now sits about 1.0 m short of the Parapet (recomputed after the
## TagRush-scale rebuild moved parapets flush to the hatch, not the ~1.3 m gap to the open roof's
## edge the pre-rework geometry had): a player still holding forward past the top reaches it
## quickly. So straight ahead of the hatch, at knee height above the roof (ROOF_GUARD_UP = 0.35 m,
## not waist height), an L_WALL guard (the Parapet) stops a ray within ROOF_GUARD_REACH of the
## ramp's high end, and the roof is still underfoot just short of it (the guard is on the roof,
## not past its edge). Measured from the top flight's high end, which is flush with the roof's top
## face (roof y + 0.15): 0.35 m up is mid-height on the 0.5 m Parapet that sits on that face.
const ROOF_GUARD_UP: float = 0.35
const ROOF_GUARD_REACH: float = 2.0


func _check_roof_exit_guarded(space: PhysicsDirectSpaceState3D, building_node: Node, ends: Array[Vector3], tag: String) -> void:
	var d: Vector3 = Vector3(ends[1].x - ends[0].x, 0, ends[1].z - ends[0].z).normalized()
	var from: Vector3 = ends[1] + Vector3(0, ROOF_GUARD_UP, 0)
	var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(from, from + d * ROOF_GUARD_REACH, Motor.L_WALL))
	_check(not hit.is_empty(), "%s: a wall-layer guard ahead of the roof hatch within %.1f m at roof + %.2f m (hit: %s)" % [tag, ROOF_GUARD_REACH, ROOF_GUARD_UP, _hit_name(hit)])
	if hit.is_empty():
		return
	var short: Vector3 = (hit["position"] as Vector3) - d * 0.3
	var under: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(short, short - Vector3(0, 1.5, 0), Combat.MASK_WALLS))
	var roof: Node = building_node.get_node_or_null(^"Roof")
	_check(not under.is_empty() and under["collider"] == roof, "%s: the roof is underfoot just short of that guard (hit: %s)" % [tag, _hit_name(under)])


## Global top-face end points of a ramp box, [low, high]: along its longer horizontal local axis,
## on whichever local y face points up.
func _ramp_ends(stairs: CSGBox3D) -> Array[Vector3]:
	var s: Vector3 = stairs.size
	var xf: Transform3D = stairs.global_transform
	var along: Vector3 = Vector3(s.x * 0.5, 0, 0) if s.x >= s.z else Vector3(0, 0, s.z * 0.5)
	var face: Vector3 = Vector3(0, s.y * 0.5 if xf.basis.y.y >= 0.0 else -s.y * 0.5, 0)
	var a: Vector3 = xf * (along + face)
	var b: Vector3 = xf * (-along + face)
	var out: Array[Vector3] = [a, b]
	if a.y > b.y:
		out.reverse()
	return out


## intersect_ray from -> to on Combat.MASK_WALLS, stepping past any Stairs<N> other than `own`
## (a switchback flight above can sit over this one's top end).
func _first_hit_skipping_other_stairs(space: PhysicsDirectSpaceState3D, from: Vector3, to: Vector3, own: Node) -> Dictionary:
	var start: Vector3 = from
	for _i: int in 6:
		var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(start, to, Combat.MASK_WALLS))
		if hit.is_empty():
			return hit
		var c: Node = hit["collider"] as Node
		if c == own or c == null or not String(c.name).begins_with("Stairs"):
			return hit
		start = (hit["position"] as Vector3) + (to - from).normalized() * 0.05
	return {}


## A Park node with a CSGBox3D on layer 2 (wall/hedge/bench) and a CSGCylinder3D on layer 16
## (the fountain), whose footprint (the x/z box round its props) leaves at least MIN_STREET_GAP to
## every building's real Shell footprint (_rect_gap, as _check_buildings_dont_overlap).
func _check_park(arena: Node, size_name: String) -> void:
	var park: Node3D = arena.get_node_or_null(^"Park") as Node3D
	_check(park != null, "%s: has a Park node" % size_name)
	if park == null:
		return
	var walls: int = 0
	for n: Node in park.find_children("*", "CSGBox3D", true, false):
		var box: CSGBox3D = n as CSGBox3D
		if box.operation == CSGShape3D.OPERATION_UNION and box.use_collision and box.collision_layer == Motor.L_WALL:
			walls += 1
	var fountains: int = 0
	for n: Node in park.find_children("*", "CSGCylinder3D", true, false):
		var cyl: CSGCylinder3D = n as CSGCylinder3D
		if cyl.operation == CSGShape3D.OPERATION_UNION and cyl.use_collision and cyl.collision_layer == Motor.L_SOLID:
			fountains += 1
	_check(walls > 0, "%s: Park has a CSGBox3D wall/hedge/bench with collision on layer 2 (%d)" % [size_name, walls])
	_check(fountains > 0, "%s: Park has a CSGCylinder3D fountain with collision on layer 16 (%d)" % [size_name, fountains])
	var pbox: AABB = _park_box(park)
	_check(pbox.size.x > 0.0 and pbox.size.z > 0.0, "%s: Park has props with a real footprint (%.1fx%.1f m)" % [size_name, pbox.size.x, pbox.size.z])
	var group: Node = arena.get_node_or_null(^"Buildings")
	if group == null or pbox.size.x <= 0.0:
		return
	var prect: PackedVector2Array = PackedVector2Array([
		Vector2(pbox.position.x, pbox.position.z), Vector2(pbox.end.x, pbox.position.z),
		Vector2(pbox.end.x, pbox.end.z), Vector2(pbox.position.x, pbox.end.z)])
	for b: Node in group.get_children():
		var shell: CSGBox3D = b.get_node_or_null(^"Shell") as CSGBox3D
		if shell == null:
			continue
		var gap: float = _rect_gap(prect, _footprint_corners(shell))
		_check(gap >= MIN_STREET_GAP, "%s: Park and %s leave a street between them (gap %.2f m >= %.1f)" % [size_name, b.name, gap, MIN_STREET_GAP])


## The anchor (buildings_nodes[anchor_index]) is strictly the tallest building in its arena: its
## Shell is taller than every other Building<N>'s Shell. Regression guard for the bug where
## medium's School was taller than its Mall anchor; the roster's own story counts can't catch it,
## so this compares the built Shells.
func _check_anchor_tallest(buildings_nodes: Array[Node], anchor_index: int, size_name: String) -> void:
	var anchor: Node = buildings_nodes[anchor_index] if anchor_index >= 0 and anchor_index < buildings_nodes.size() else null
	var anchor_shell: CSGBox3D = anchor.get_node_or_null(^"Shell") as CSGBox3D if anchor != null else null
	_check(anchor_shell != null, "%s: anchor Building%d has a Shell to compare heights" % [size_name, anchor_index + 1])
	if anchor_shell == null:
		return
	for i: int in buildings_nodes.size():
		if i == anchor_index or buildings_nodes[i] == null:
			continue
		var shell: CSGBox3D = buildings_nodes[i].get_node_or_null(^"Shell") as CSGBox3D
		if shell == null:
			continue
		_check(anchor_shell.size.y > shell.size.y + HEIGHT_TOL, "%s: anchor %s (%.1f m) is taller than %s (%.1f m)" % [size_name, anchor.name, anchor_shell.size.y, buildings_nodes[i].name, shell.size.y])


## Placement rule 3: the anchor building (buildings_nodes[anchor_index]) sits at the same angle
## from the arena center as some TagSpots marker (within ANCHOR_ANGLE_TOL_DEG), no farther out
## than the anchor itself (a marker on the anchor's roof counts; one beyond it doesn't).
func _check_anchor_near_tagspot(buildings_nodes: Array[Node], anchor_index: int, tag_spots: Array[Vector3], size_name: String) -> void:
	var in_range: bool = anchor_index >= 0 and anchor_index < buildings_nodes.size()
	_check(in_range, "%s: anchor_index %d names a roster building" % [size_name, anchor_index])
	if not in_range:
		return
	var anchor: Node = buildings_nodes[anchor_index]
	var label: String = "Building%d" % (anchor_index + 1)
	var circle: Vector3 = _building_circle(anchor) if anchor != null else Vector3(0, 0, -1)
	_check(circle.z >= 0.0, "%s: anchor %s exists with a Shell to locate it" % [size_name, label])
	if circle.z < 0.0:
		return
	var a: Vector2 = Vector2(circle.x, circle.y)
	var best: float = INF
	for p: Vector3 in tag_spots:
		var m: Vector2 = _xz(p)
		if m.length() < 0.5 or m.length() > a.length() + 0.5:
			continue
		best = minf(best, rad_to_deg(absf(angle_difference(a.angle(), m.angle()))))
	_check(best <= ANCHOR_ANGLE_TOL_DEG, "%s: anchor %s is at the same angle as a TagSpots marker no farther out (%.1f deg off, max %.1f)" % [size_name, label, best, ANCHOR_ANGLE_TOL_DEG])


## Exactly one rooftop_group marker stands on the anchor's Roof (y = total_height +
## ROOF_MARKER_ABOVE within MARKER_Y_TOL, so one embedded in the slab at +0.05 fails);
## every other marker in that group is a ground marker (_is_ground_marker: STREET_Y above the
## Floor or the street surface under it, so a sidewalk marker at 0.20 counts); and the rooftop marker's floor-below
## ray (started ROOF_RAY_UP above it, Review Focus 5) hits the anchor's Roof itself.
func _check_rooftop_marker(arena: Node, rooftop_group: String, anchor_building: Node, size_name: String) -> void:
	var valid: bool = rooftop_group == "TagSpots" or rooftop_group == "TeamZones"
	_check(valid, "%s: rooftop_group is TagSpots or TeamZones (\"%s\")" % [size_name, rooftop_group])
	var group: Node = arena.get_node_or_null(NodePath(rooftop_group)) if valid else null
	var modeled: bool = anchor_building is Building
	var roof: CSGBox3D = anchor_building.get_node_or_null(^"Roof") as CSGBox3D if anchor_building != null and not modeled else null
	_check(roof != null or modeled, "%s: the anchor building has a Roof for the %s rooftop marker" % [size_name, rooftop_group])
	if group == null or (roof == null and not modeled):
		return
	var want: float = (anchor_building as Building).roof_height() + ROOF_MARKER_ABOVE if modeled else roof.global_position.y + ROOF_MARKER_ABOVE
	var low: float = want - MARKER_Y_TOL
	var high: float = want + MARKER_Y_TOL
	var on_roof: Array[Marker3D] = []
	var stray: Array[String] = []
	for c: Node in group.get_children():
		if not (c is Marker3D):
			continue
		var mpos: Vector3 = (c as Marker3D).global_position
		var y: float = mpos.y
		if y >= low and y <= high:
			on_roof.append(c as Marker3D)
		elif not _is_ground_marker(arena, mpos):
			stray.append("%s y=%.2f (ground %.2f)" % [c.name, y, _ground_marker_y(arena, mpos)])
	_check(on_roof.size() == 1, "%s: exactly one %s marker at the anchor's roof height, y in [%.2f, %.2f] (%d)" % [size_name, rooftop_group, low, high, on_roof.size()])
	_check(stray.is_empty(), "%s: every other %s marker is at street level, %.2f above the surface under it (%s)" % [size_name, rooftop_group, STREET_Y, ", ".join(stray)])
	if on_roof.size() != 1:
		return
	var pos: Vector3 = on_roof[0].global_position
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(pos + Vector3(0, ROOF_RAY_UP, 0), pos - Vector3(0, 1.0, 0), Combat.MASK_WALLS)
	var hit: Dictionary = space.intersect_ray(q)
	if modeled:
		var within: bool = Geometry2D.is_point_in_polygon(_xz(pos), (anchor_building as Building).footprint())
		_check(within, "%s: rooftop marker %s is within the anchor's footprint" % [size_name, on_roof[0].name])
		var on_anchor: bool = not hit.is_empty() and hit["collider"] is Node and anchor_building.is_ancestor_of(hit["collider"] as Node)
		_check(on_anchor, "%s: rooftop marker %s's floor-below ray finds the anchor's own roof (hit: %s)" % [size_name, on_roof[0].name, _hit_name(hit)])
		return
	_check(not hit.is_empty() and hit["collider"] == roof, "%s: rooftop marker %s's floor-below ray finds the anchor's Roof (hit: %s)" % [size_name, on_roof[0].name, _hit_name(hit)])


## (x, z, radius) of a building's bounding circle from its Shell; radius -1 without a Shell.
func _building_circle(b: Node) -> Vector3:
	if b is Building:
		var fp: PackedVector2Array = (b as Building).footprint()
		if fp.is_empty():
			return Vector3(0, 0, -1)
		var lo: Vector2 = Vector2(INF, INF)
		var hi: Vector2 = Vector2(-INF, -INF)
		for p: Vector2 in fp:
			lo = lo.min(p)
			hi = hi.max(p)
		return Vector3((lo.x + hi.x) * 0.5, (lo.y + hi.y) * 0.5, _bounding_radius(hi - lo))
	var shell: CSGBox3D = b.get_node_or_null(^"Shell") as CSGBox3D
	if shell == null:
		return Vector3(0, 0, -1)
	var c: Vector2 = _xz(shell.global_position)
	return Vector3(c.x, c.y, _bounding_radius(Vector2(shell.size.x, shell.size.z)))


## The Park's footprint: the global box around every CSGBox3D and CSGCylinder3D under it (an
## empty AABB if it has none).
func _park_box(park: Node3D) -> AABB:
	var box: AABB = AABB()
	var any: bool = false
	for n: Node in park.find_children("*", "CSGShape3D", true, false):
		var local: AABB
		if n is CSGBox3D:
			var s: Vector3 = (n as CSGBox3D).size
			local = AABB(-s * 0.5, s)
		elif n is CSGCylinder3D:
			var cyl: CSGCylinder3D = n as CSGCylinder3D
			local = AABB(Vector3(-cyl.radius, -cyl.height * 0.5, -cyl.radius), Vector3(cyl.radius * 2.0, cyl.height, cyl.radius * 2.0))
		else:
			continue
		var g: AABB = (n as Node3D).global_transform * local
		box = box.merge(g) if any else g
		any = true
	return box if any else AABB()


func _bounding_radius(footprint: Vector2) -> float:
	return footprint.length() * 0.5 + BUILDING_MARGIN


func _xz(v: Vector3) -> Vector2:
	return Vector2(v.x, v.z)


func _hit_name(hit: Dictionary) -> String:
	if hit.is_empty():
		return "nothing"
	var c: Object = hit["collider"]
	return String((c as Node).name) if c is Node else str(c)


# --- Modeled buildings (docs/superpowers/specs/2026-11-18-small-arena-buildings-design.md) -----
# An arena whose Buildings children are Building nodes (small, once converted; medium and large stay
# CSG greybox) is checked here instead of by the Shell/Roof/Stairs recipe above.

## The sky ceiling clears the tallest roof by this much (the old 12 m roof + 41 = 53 m small arena).
const SKY_ABOVE_TALLEST: float = 41.0
## Buildings that carry a roof exit, per arena: the anchor and the library, plus one building with
## a slide roof on medium and two on large (docs/decisions/2026-12-07-medium-large-cities.md).
const ROOF_ACCESS_COUNT: Dictionary = {"small": 2, "medium": 3, "large": 4}
## A roof exit stands on the roof, within this of roof_height().
const ROOF_EXIT_TOL: float = 0.5
## Without roof_access, the end of the stair route is at least this far under the roof (no stair
## route leads up). Mantle-reachable low roofs and awnings are allowed on purpose.
const NO_ROOF_ROUTE_GAP: float = 1.0


func _is_building_arena(arena: Node) -> bool:
	var group: Node = arena.get_node_or_null(^"Buildings")
	if group == null:
		return false
	for c: Node in group.get_children():
		if c is Building:
			return true
	return false


## The contract for Building nodes under Buildings (roster entries {type, floors, roof_access}, in
## child order): the roster; base at y = 0; footprint inside the Floor; footprints a street apart
## (and, with a Streets node, off every road and sidewalk: _check_nothing_on_roads); the anchor the
## tallest by roof_height(), near a TagSpots marker, with the rooftop marker on its roof; the sky
## ceiling at least tallest + 41; exactly two roof_access buildings, each with its roof exit on
## the roof and inside its footprint; and no stair route up to any other roof (the last stair
## point under roof_height() - 1, no roof exit). Walking the routes is building_route_check's.
func _check_building_contract(arena: Node, tag_spots: Array[Vector3], roster: Array[Dictionary], anchor_index: int, rooftop_group: String, expect_park: bool, size_name: String) -> void:
	var group: Node = arena.get_node_or_null(^"Buildings")
	var nodes: Array[Node] = []
	for c: Node in group.get_children():
		if c is Building:
			nodes.append(c)
	_check(nodes.size() == roster.size(), "%s: Buildings has %d Building children (%d)" % [size_name, roster.size(), nodes.size()])
	var floor_disc: CSGCylinder3D = arena.get_node_or_null(^"Floor") as CSGCylinder3D
	var tallest: float = -INF
	var access: int = 0
	for i: int in nodes.size():
		var b: Building = nodes[i] as Building
		var tag: String = "%s: %s" % [size_name, b.name]
		if i < roster.size():
			_check(b.building_type == StringName(roster[i]["type"]), "%s is a %s (%s)" % [tag, roster[i]["type"], b.building_type])
			_check(b.floors == int(roster[i]["floors"]), "%s has %d floors (%d)" % [tag, int(roster[i]["floors"]), b.floors])
			_check(b.roof_access == bool(roster[i]["roof_access"]), "%s roof_access == %s (%s)" % [tag, roster[i]["roof_access"], b.roof_access])
		_check(absf(b.global_position.y) <= HEIGHT_TOL, "%s stands on y=0 (%.2f)" % [tag, b.global_position.y])
		var fp: PackedVector2Array = b.footprint()
		_check(fp.size() >= 3, "%s has a footprint (%d points)" % [tag, fp.size()])
		if floor_disc != null:
			var center: Vector2 = _xz(floor_disc.global_position)
			var far: float = 0.0
			for p: Vector2 in fp:
				far = maxf(far, p.distance_to(center))
			_check(far <= floor_disc.radius, "%s footprint stays inside the Floor (%.1f <= %.1f)" % [tag, far, floor_disc.radius])
		var roof_y: float = b.roof_height()
		tallest = maxf(tallest, roof_y)
		var exit: Vector3 = b.roof_exit()
		_check(b.roof_access == (exit != Vector3.INF), "%s: roof_access == (roof_exit() != INF) (%s)" % [tag, b.roof_access])
		if b.roof_access:
			access += 1
			_check(exit != Vector3.INF and absf(exit.y - roof_y) <= ROOF_EXIT_TOL and Geometry2D.is_point_in_polygon(_xz(exit), fp), "%s: the roof exit stands on the roof inside the footprint (%s, roof %.2f)" % [tag, exit, roof_y])
		else:
			var route: PackedVector3Array = b.stair_route()
			_check(not route.is_empty() and route[route.size() - 1].y < roof_y - NO_ROOF_ROUTE_GAP, "%s: no stair route up to its roof (last point %s, roof %.2f)" % [tag, route[route.size() - 1] if not route.is_empty() else "none", roof_y])
	var want_access: int = int(ROOF_ACCESS_COUNT.get(size_name, 2))
	_check(access == want_access, "%s: exactly %d buildings have roof_access (%d)" % [size_name, want_access, access])
	_check_buildings_dont_overlap(arena, size_name)
	if expect_park and arena.get_node_or_null(^"Streets") == null:
		_check_park(arena, size_name)
	var in_range: bool = anchor_index >= 0 and anchor_index < nodes.size()
	_check(in_range, "%s: anchor_index %d names a roster building" % [size_name, anchor_index])
	if not in_range:
		return
	var anchor: Building = nodes[anchor_index] as Building
	for i: int in nodes.size():
		if i != anchor_index:
			var other: float = (nodes[i] as Building).roof_height()
			_check(anchor.roof_height() > other + HEIGHT_TOL, "%s: anchor %s (roof %.1f m) is taller than %s (%.1f m)" % [size_name, anchor.name, anchor.roof_height(), nodes[i].name, other])
	_check_anchor_near_tagspot(nodes, anchor_index, tag_spots, size_name)
	_check_rooftop_marker(arena, rooftop_group, anchor, size_name)
	_check_rooftop_launch(arena, nodes, anchor, size_name)
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	var up: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(0, 1, 0), Vector3(0, SKY_MAX_HEIGHT * 2.0, 0), Motor.L_SKY))
	var ceiling: float = (up["position"] as Vector3).y if not up.is_empty() else -INF
	_check(ceiling >= tallest + SKY_ABOVE_TALLEST - 0.01, "%s: the sky ceiling (%.1f) is at least the tallest roof + %.0f (%.1f)" % [size_name, ceiling, SKY_ABOVE_TALLEST, tallest + SKY_ABOVE_TALLEST])


# --- Self-test: the contract on a test-only arena of test_block instances -------------------------

const TEST_BLOCK: String = "res://props/buildings/test_block.tscn"
const SELFTEST_ROSTER: Array[Dictionary] = [
	{"type": &"test_block", "floors": 2, "roof_access": true},  # anchor, scaled 1.5 (roof 12 m)
	{"type": &"test_block", "floors": 2, "roof_access": true},
	{"type": &"test_block", "floors": 2, "roof_access": false},
	{"type": &"test_block", "floors": 2, "roof_access": false},
]
## Ways to break the arena, each of which the contract has to catch.
const SELFTEST_BREAKS: Array[String] = [
	"overlap", "three_roof_access", "stair_route_to_a_roof", "roof_exit_without_access", "anchor_not_tallest", "outside_floor",
	"off_the_ground", "low_sky", "roster_mismatch", "marker_off_the_roof",
]


## A Floor, Buildings (the roster's four test blocks; the third and fourth lose their RoofAccess
## marker), a TagSpots with a ground and a rooftop marker, and an L_SKY ceiling; `broken` changes
## one thing.
func _selftest_arena(broken: String) -> Node3D:
	var arena: Node3D = Node3D.new()
	var floor_cyl: CSGCylinder3D = CSGCylinder3D.new()
	floor_cyl.name = "Floor"
	floor_cyl.radius = 39.0
	floor_cyl.height = 1.0
	floor_cyl.position = Vector3(0, -0.5, 0)
	arena.add_child(floor_cyl)
	var group: Node3D = Node3D.new()
	group.name = "Buildings"
	arena.add_child(group)
	var spots: Array[Vector3] = [Vector3(-16, 0, 0), Vector3(10, 0, 0), Vector3(-16, 0, 20), Vector3(10, 0, 18)]
	var scene: PackedScene = load(TEST_BLOCK) as PackedScene
	for i: int in spots.size():
		var b: Building = scene.instantiate() as Building
		b.name = "Building%d" % (i + 1)
		b.position = spots[i]
		b.roof_access = SELFTEST_ROSTER[i]["roof_access"]
		group.add_child(b)
		if not b.roof_access and not (broken == "roof_exit_without_access" and i == 2):
			var marker: Node = b.find_child("RoofAccess", true, false)
			marker.get_parent().remove_child(marker)
			marker.free()
	var anchor: Building = group.get_node(^"Building1") as Building
	anchor.scale = Vector3.ONE * 1.5
	match broken:
		"overlap":
			(group.get_node(^"Building2") as Building).position = Vector3(-6, 0, 0)
		"stair_route_to_a_roof":
			var top: Node3D = group.get_node(^"Building3").find_child("Stair4", true, false) as Node3D
			top.global_position.y = 8.0
		"three_roof_access":
			(group.get_node(^"Building3") as Building).roof_access = true
		"anchor_not_tallest":
			anchor.scale = Vector3.ONE
		"outside_floor":
			(group.get_node(^"Building4") as Building).position = Vector3(10, 0, 50)
		"off_the_ground":
			(group.get_node(^"Building2") as Building).position.y = 1.0
		"roster_mismatch":
			(group.get_node(^"Building4") as Building).floors = 3
	var markers: Node3D = Node3D.new()
	markers.name = "TagSpots"
	arena.add_child(markers)
	var ground: Marker3D = Marker3D.new()
	ground.name = "Ground"
	ground.position = Vector3(-3, STREET_Y, 0)
	markers.add_child(ground)
	var roof_marker: Marker3D = Marker3D.new()
	roof_marker.name = "Roof"
	roof_marker.position = Vector3(-16, 12.0 + ROOF_MARKER_ABOVE, 0) if broken != "marker_off_the_roof" else Vector3(-16, 12.0 + ROOF_MARKER_ABOVE, 14.0)
	markers.add_child(roof_marker)
	var sky: StaticBody3D = StaticBody3D.new()
	sky.name = "Sky"
	sky.collision_layer = Motor.L_SKY
	var cs: CollisionShape3D = CollisionShape3D.new()
	var box: BoxShape3D = BoxShape3D.new()
	box.size = Vector3(200, 1, 200)
	cs.shape = box
	sky.add_child(cs)
	sky.position = Vector3(0, 12.0 + SKY_ABOVE_TALLEST + (-6.0 if broken == "low_sky" else 0.5), 0)
	arena.add_child(sky)
	return arena


func _selftest_run(arena: Node3D) -> void:
	var spots: Array[Vector3] = []
	for m: Node in arena.get_node(^"TagSpots").get_children():
		spots.append((m as Marker3D).global_position)
	_check_building_contract(arena, spots, SELFTEST_ROSTER.duplicate(), 0, "TagSpots", false, "selftest")


## A bare Building (no model) whose collision is one wall-layer box per rect (Rect2 in building-local XZ).
func _box_building(rects: Array[Rect2], pos: Vector3) -> Building:
	var b: Building = Building.new()
	b.position = pos
	for i: int in rects.size():
		var body: StaticBody3D = StaticBody3D.new()
		body.name = "Wall%d" % i
		body.collision_layer = Motor.L_WALL
		var cs: CollisionShape3D = CollisionShape3D.new()
		var box: BoxShape3D = BoxShape3D.new()
		box.size = Vector3(rects[i].size.x, 4.0, rects[i].size.y)
		cs.shape = box
		cs.position = Vector3(rects[i].get_center().x, 2.0, rects[i].get_center().y)
		body.add_child(cs)
		b.add_child(body)
	return b


## R8: an L-shaped building keeps its notch open. The hull spans the notch, the parts do not: a point
## in the notch is not inside the building, and a building standing in the notch, 3 m from the L's
## arms, passes the street-gap rule although the hulls overlap.
func _selftest_l_shape() -> void:
	var root: Node3D = Node3D.new()
	add_child(root)
	var l_shape: Building = _box_building([Rect2(-10, -10, 20, 6), Rect2(4, -4, 6, 14)], Vector3.ZERO)
	var in_notch: Building = _box_building([Rect2(-3, 2, 4, 4)], Vector3.ZERO)
	root.add_child(l_shape)
	root.add_child(in_notch)
	var hull: PackedVector2Array = l_shape.footprint()
	var parts: Array[PackedVector2Array] = l_shape.footprint_parts()
	var notch: Vector2 = Vector2(0, -1)
	_check(parts.size() == 2, "L-shape: footprint_parts has one outline per body (%d)" % parts.size())
	_check(Geometry2D.is_point_in_polygon(notch, hull), "L-shape: the hull spans the notch")
	_check(not _in_parts(notch, parts, MARKER_BUILDING_CLEARANCE), "L-shape: a marker in the notch is not inside the building (+%.1f m)" % MARKER_BUILDING_CLEARANCE)
	_check(_in_parts(Vector2(7, 8), parts) and _in_parts(Vector2(-6, -7), parts), "L-shape: a point in either arm is inside the building")
	var hull_gap: float = _rect_gap(hull, in_notch.footprint())
	var parts_gap: float = _parts_gap(parts, in_notch.footprint_parts())
	_check(hull_gap == 0.0, "L-shape: the hulls of the L and the building in its notch overlap (%.2f)" % hull_gap)
	_check(absf(parts_gap - 3.0) <= 0.01 and parts_gap >= MIN_STREET_GAP, "L-shape: the parts are 3 m apart and pass MIN_STREET_GAP (%.2f)" % parts_gap)
	root.queue_free()
	await get_tree().physics_frame


## The contract passes on the intact test arena and catches every way of breaking it.
func _selftest_building_contract() -> void:
	await _selftest_l_shape()
	var good: Node3D = _selftest_arena("")
	add_child(good)
	await get_tree().physics_frame
	await get_tree().physics_frame
	_check(_is_building_arena(good), "selftest: a Buildings of Building nodes takes the contract path")
	_selftest_run(good)
	good.queue_free()
	await get_tree().physics_frame
	for broken: String in SELFTEST_BREAKS:
		var arena: Node3D = _selftest_arena(broken)
		add_child(arena)
		await get_tree().physics_frame
		await get_tree().physics_frame
		var before: int = _failed
		_quiet = true
		_selftest_run(arena)
		_quiet = false
		var found: int = _failed - before
		_failed = before
		_check(found > 0, "selftest: the contract catches '%s' (%d violations)" % [broken, found])
		arena.queue_free()
		await get_tree().physics_frame


# --- City streets (docs/superpowers/plans/2026-11-15-city-streets.md) ---------------------------
# Run for every arena with a Streets (CityStreets) node; a no-op for arenas without one.

## The band between street_radius and the Floor edge (Global Constraints): roads stay out of it.
const OPEN_EDGE_ARENAS: Array[String] = ["small"]
const MIN_RIM_BAND: float = 10.0
## Smallest park lawn side per arena size (Global Constraints).
const PARK_LAWN_MIN: Dictionary = {"small": 20.0, "medium": 26.0, "large": 34.0}
const PARK_MIN_TREES: int = 4
const PARK_MIN_BENCHES: int = 4
## A flush lawn's top sits at most this far above the ground (the player has no step-up).
const FLUSH_TOL: float = 0.02
## A curb-parked car's outer side is within this of its road rect's edge.
const CAR_CURB_TOL: float = 0.3
## Clear sidewalk width a solid prop on a sidewalk leaves beside it (ruling R1).
const MIN_CLEAR_SIDEWALK: float = 1.5
## Two footprints sharing less than this area (m^2) only touch.
const OVERLAP_EPS: float = 0.01
## _check_rim_filled samples the rim mid-radius every RIM_SAMPLE_DEG; no uncovered run longer
## than RIM_MAX_GAP of arc (the lot-depth minimum: a gap a rim piece could have filled).
const RIM_SAMPLE_DEG: float = 2.0
const RIM_MAX_GAP: float = 12.6
## Markers stand at least this far (x/z) from every street lamp and signal pole.
const MARKER_POLE_CLEARANCE: float = 1.0
## Street prop scenes (res://props/street/<name>.tscn).
const PROP_DIR: String = "res://props/street/"

func _check_streets(arena: Node, streets: CityStreets, built: bool, floor_radius: float, tag_spots: Array[Vector3], team_zones: Array[Vector3], spawn_points: Array[Vector3], min_zone_dist: float, blocked_opposites: bool, rooftop_group: String, size_name: String) -> void:
	_check_streets_layout(streets, built, floor_radius, size_name)
	if streets.spec == null:
		return
	# A street arena's opening line runs down a street: the farthest-spawn pairs a match opens
	# with are checked whatever blocked_opposites says (with it, check() already ran them).
	if not blocked_opposites:
		_check_farthest_spawns_blocked(arena, spawn_points, size_name)
	_check_nothing_on_roads(arena, streets, size_name)
	_check_markers_off_roads(arena, streets, size_name)
	_check_buildings_on_blocks(arena, streets, floor_radius, size_name)
	# The rebuilt small map (docs/decisions/2026-12-10-small-map-redesign.md, plan v5) has no park
	# block and no filled rim band: an overgrown square on the crossing, lots behind the buildings
	# and an open edge loop with a few fill pieces.
	if not OPEN_EDGE_ARENAS.has(size_name):
		_check_park_block(arena, streets, floor_radius, size_name)
		_check_rim_filled(arena, streets, floor_radius, size_name)
	_check_rim_boards(arena, size_name)
	_check_rim_boards_clear_buildings(arena, size_name)
	_check_bus_stops_face_roads(arena, streets, size_name)
	_check_board_perches(arena, size_name)
	_check_carrier_perches(arena, size_name)
	_check_clutter_perches(arena, size_name)
	_check_wall_top_perches(arena, size_name)
	_check_ground_clutter_clear(arena, streets, size_name)
	_check_outer_streets(arena, streets, floor_radius, size_name)
	await _check_fairness_without_props(arena, streets, tag_spots, team_zones, spawn_points, min_zone_dist, blocked_opposites, rooftop_group, size_name)


## Streets has a spec, its streets_built fired while the arena entered the tree, it built road and
## sidewalk bodies, and the rim band (Floor radius - street_radius) is at least MIN_RIM_BAND.
func _check_streets_layout(streets: CityStreets, built: bool, floor_radius: float, size_name: String) -> void:
	_check(streets.spec != null, "%s: Streets has a CityStreetSpec" % size_name)
	_check(built, "%s: Streets emitted streets_built" % size_name)
	_check(streets.surface_bodies().size() == (2 if streets.pad_rects().is_empty() else 3), "%s: Streets built its road and sidewalk bodies, and one for its paved lots if it has any (%d)" % [size_name, streets.surface_bodies().size()])
	if streets.spec == null:
		return
	var band: float = floor_radius - streets.spec.street_radius
	_check(band >= MIN_RIM_BAND - 0.001, "%s: rim band (Floor %.1f - street_radius %.1f) is >= %.0f m (%.1f)" % [size_name, floor_radius, streets.spec.street_radius, MIN_RIM_BAND, band])
	_check(not streets.road_rects().is_empty() and not streets.intersections().is_empty(), "%s: Streets has roads and at least one intersection (%d roads, %d junctions)" % [size_name, streets.road_rects().size(), streets.intersections().size()])

## No Buildings/* Shell or Rim/* piece overlaps a road or sidewalk rect. Solid Props (anything
## under Props with collision) may stand on a sidewalk (ruling R1) if they leave
## MIN_CLEAR_SIDEWALK of it clear beside them, but never on a road -- except cars, which may sit on
## a road only inside one road rect within CAR_CURB_TOL of its edge (parked at the curb), and
## never on both edges of one road at the same point (one lane always clear).
func _check_nothing_on_roads(arena: Node, streets: CityStreets, size_name: String) -> void:
	var roads: Array[Rect2] = streets.road_rects()
	var walks: Array[Rect2] = streets.sidewalk_rects()
	var pieces: Array[Dictionary] = []
	var group: Node = arena.get_node_or_null(^"Buildings")
	if group != null:
		for b: Node in group.get_children():
			var fp: PackedVector2Array = _building_poly(b)
			if not fp.is_empty():
				pieces.append({"name": "Buildings/%s" % b.name, "poly": fp})
	var rim: Node = arena.get_node_or_null(^"Rim")
	if rim != null:
		for p: Node in rim.get_children():
			for part: Dictionary in _piece_polys(p):
				pieces.append({"name": "Rim/%s/%s" % [p.name, part["name"]], "poly": part["poly"]})
	var pavement: Array[Rect2] = roads + walks
	for piece: Dictionary in pieces:
		var hits: int = 0
		for r: Rect2 in pavement:
			if _overlap_area(piece["poly"] as PackedVector2Array, _rect_corners(r)) > OVERLAP_EPS:
				hits += 1
		_check(hits == 0, "%s: %s stays off every road and sidewalk (overlaps %d)" % [size_name, piece["name"], hits])
	_check_props_on_streets(arena, roads, walks, size_name)

func _rect_corners(r: Rect2) -> PackedVector2Array:
	return PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)])


func _poly_in_rect(poly: PackedVector2Array, r: Rect2) -> bool:
	var grown: Rect2 = r.grow(0.01)
	for c: Vector2 in poly:
		if not grown.has_point(c):
			return false
	return true


func _overlap_area(a: PackedVector2Array, b: PackedVector2Array) -> float:
	var total: float = 0.0
	for poly: PackedVector2Array in Geometry2D.intersect_polygons(a, b):
		var s: float = 0.0
		for i: int in poly.size():
			var q: Vector2 = poly[(i + 1) % poly.size()]
			s += poly[i].x * q.y - q.x * poly[i].y
		total += absf(s) * 0.5
	return total


## Global x/z box round every enabled collision shape of a CollisionObject3D with a non-zero
## layer under n (an empty Rect2 if none: clutter props have no collision).
func _collision_rect(n: Node) -> Rect2:
	var out: Rect2 = Rect2()
	var any: bool = false
	for c: Node in n.find_children("*", "CollisionShape3D", true, false):
		var cs: CollisionShape3D = c as CollisionShape3D
		var body: CollisionObject3D = cs.get_parent() as CollisionObject3D
		if cs.shape == null or cs.disabled or body == null or body.collision_layer & ~Motor.L_SHOT == 0:
			continue
		var b: AABB = cs.global_transform * cs.shape.get_debug_mesh().get_aabb()
		var r: Rect2 = Rect2(b.position.x, b.position.z, b.size.x, b.size.z)
		out = out.merge(r) if any else r
		any = true
	return out


## The x/z footprints of a rim piece, one per part: each union CSGBox3D (its rotated rectangle),
## CSGCylinder3D or CSGSphere3D (a CIRCLE_SIDES polygon inscribed in its circle) under it, and
## each street prop instance's collision box. Parts are measured separately, so the empty ground
## between a patch's props or a building's wings is never counted as covered.
const CIRCLE_SIDES: int = 16


func _piece_polys(n: Node) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	# A modeled rim building (ruling R3: a Building under Rim): one outline per collision body.
	if n is Building:
		var parts: Array[PackedVector2Array] = (n as Building).footprint_parts()
		for i: int in parts.size():
			out.append({"name": "part%d" % i, "poly": parts[i]})
		return out
	var shapes: Array[Node] = n.find_children("*", "CSGShape3D", true, false)
	if n is CSGShape3D:
		shapes.append(n)
	for c: Node in shapes:
		var csg: CSGShape3D = c as CSGShape3D
		if csg.operation != CSGShape3D.OPERATION_UNION:
			continue
		var poly: PackedVector2Array = PackedVector2Array()
		if csg is CSGBox3D:
			poly = _footprint_corners(csg as CSGBox3D)
		elif csg is CSGCylinder3D or csg is CSGSphere3D:
			var rad: float = (csg as CSGCylinder3D).radius if csg is CSGCylinder3D else (csg as CSGSphere3D).radius
			var center: Vector2 = _xz(csg.global_position)
			for i: int in CIRCLE_SIDES:
				poly.append(center + Vector2.from_angle(TAU * i / CIRCLE_SIDES) * rad)
		if not poly.is_empty():
			out.append({"name": String(n.get_path_to(csg)), "poly": poly})
	# The piece itself may be a prop instance (a rim billboard or welcome sign), not only a group
	# holding some (a green patch's trees): count it too.
	var props: Array[Node] = n.find_children("*", "Node3D", true, false)
	props.push_front(n)
	for prop: Node in props:
		if prop is Node3D and String(prop.scene_file_path).begins_with(PROP_DIR):
			var poly: PackedVector2Array = _prop_footprint(prop as Node3D)
			if not poly.is_empty():
				out.append({"name": "." if prop == n else String(n.get_path_to(prop)), "poly": poly})
	return out


## A prop's collision footprint as the rectangle of its collision shapes' box in the prop's own
## frame, turned with the prop: a yawed rim billboard counts its real span, not the larger
## axis-aligned box round it. Empty when the prop has no collision on any layer.
func _prop_footprint(prop: Node3D) -> PackedVector2Array:
	var inv: Transform3D = prop.global_transform.affine_inverse()
	var box: AABB = AABB()
	var any: bool = false
	for c: Node in prop.find_children("*", "CollisionShape3D", true, false):
		var cs: CollisionShape3D = c as CollisionShape3D
		var body: CollisionObject3D = cs.get_parent() as CollisionObject3D
		if cs.shape == null or cs.disabled or body == null or body.collision_layer & ~Motor.L_SHOT == 0:
			continue
		var b: AABB = (inv * cs.global_transform) * cs.shape.get_debug_mesh().get_aabb()
		box = box.merge(b) if any else b
		any = true
	if not any or box.size.x <= 0.0 or box.size.z <= 0.0:
		return PackedVector2Array()
	var out: PackedVector2Array = PackedVector2Array()
	for corner: Vector2 in [Vector2(box.position.x, box.position.z), Vector2(box.end.x, box.position.z), Vector2(box.end.x, box.end.z), Vector2(box.position.x, box.end.z)]:
		out.append(_xz(prop.global_transform * Vector3(corner.x, 0.0, corner.y)))
	return out

## Solid Props (_collision_rect non-empty) on the streets: on a sidewalk they leave
## MIN_CLEAR_SIDEWALK clear beside them (ruling R1); never on a road, except cars parked at the
## curb (inside one road rect, outer side within CAR_CURB_TOL of its edge), and never two cars on
## opposite edges of one road at the same point (one lane always clear).
## The rebuilt small map's street-end wrecks lie on the roads on purpose (plan v5, 2026-12-10-small-map-redesign.md:
## "car wrecks and a bus wreck on the ends of Main Street, a fallen tree and a tanker on the ends
## of Mill Road"): cover to run around, each with open ground round both its ends.
const ROAD_WRECKS: Array[String] = ["BusWreck", "TankerWreck", "FallenTree", "CarWreckEast", "CarWreckWestA", "CarWreckWestB", "CarWreckWestC"]


## Measured: every direct child of Props -- each is expected to be one prop instance, since a
## grouping node under Props would be measured as one merged collision rect -- plus every street
## prop instance (a PROP_DIR scene) under Park and Rim, so no park tree or bench, nor rim
## dressing, stands on the pavement either.
func _check_props_on_streets(arena: Node, roads: Array[Rect2], walks: Array[Rect2], size_name: String) -> void:
	var measured: Array[Node] = []
	var props: Node = arena.get_node_or_null(^"Props")
	if props != null:
		for c: Node in props.get_children():
			if not ROAD_WRECKS.has(String(c.name)):
				measured.append(c)
		for w: String in ROAD_WRECKS:
			_check(size_name != "small" or props.has_node(NodePath(w)), "%s: the street-end wreck Props/%s is there" % [size_name, w])
	for group_path: NodePath in [^"Park", ^"Rim"]:
		var group: Node = arena.get_node_or_null(group_path)
		if group == null:
			continue
		for n: Node in group.find_children("*", "Node3D", true, false):
			if String(n.scene_file_path).begins_with(PROP_DIR):
				measured.append(n)
	var parked: Array[Dictionary] = []
	for p: Node in measured:
		var label: String = String(arena.get_path_to(p))
		var r: Rect2 = _collision_rect(p)
		if not r.has_area():
			continue
		var poly: PackedVector2Array = _rect_corners(r)
		var is_car: bool = String(p.scene_file_path).get_file().begins_with("car_")
		var on: Array[int] = []
		for i: int in roads.size():
			if _overlap_area(poly, _rect_corners(roads[i])) > OVERLAP_EPS:
				on.append(i)
		if not on.is_empty() and not is_car:
			_check(false, "%s: solid prop %s stays off the roads (on %d road rects)" % [size_name, label, on.size()])
		elif not on.is_empty():
			var home: int = -1
			for i: int in on:
				if roads[i].grow(0.01).encloses(r):
					home = i
			var curb: float = _curb_gap(roads[home], r) if home >= 0 else INF
			_check(home >= 0 and curb <= CAR_CURB_TOL, "%s: car %s is parked at the curb: inside one road rect, %.2f m from its edge (<= %.1f)" % [size_name, label, curb, CAR_CURB_TOL])
			if home >= 0:
				parked.append({"road": home, "rect": r, "name": label})
		for w: Rect2 in walks:
			if _overlap_area(poly, _rect_corners(w)) > OVERLAP_EPS:
				var clear: float = _sidewalk_clear(w, r)
				_check(clear >= MIN_CLEAR_SIDEWALK, "%s: %s leaves %.2f m of clear sidewalk beside it (>= %.1f)" % [size_name, label, clear, MIN_CLEAR_SIDEWALK])
	for i: int in parked.size():
		for j: int in range(i + 1, parked.size()):
			if parked[i]["road"] != parked[j]["road"]:
				continue
			var road: Rect2 = roads[parked[i]["road"] as int]
			var ra: Rect2 = parked[i]["rect"]
			var rb: Rect2 = parked[j]["rect"]
			var ax: int = 0 if road.size.x >= road.size.y else 1
			var across: int = 1 - ax
			var same_side: bool = (ra.get_center()[across] < road.get_center()[across]) == (rb.get_center()[across] < road.get_center()[across])
			var overlap: float = minf(ra.end[ax], rb.end[ax]) - maxf(ra.position[ax], rb.position[ax])
			_check(same_side or overlap <= 0.0, "%s: cars %s and %s leave one lane clear (opposite curbs overlap %.2f m along the road)" % [size_name, parked[i]["name"], parked[j]["name"], overlap])


## Distance from a car's outer side to the nearer long edge of its road rect.
func _curb_gap(road: Rect2, r: Rect2) -> float:
	if road.size.x >= road.size.y:
		return minf(r.position.y - road.position.y, road.end.y - r.end.y)
	return minf(r.position.x - road.position.x, road.end.x - r.end.x)


## Widest clear strip a prop footprint r leaves on sidewalk piece w, across the piece (its short
## axis; both axes for a square corner or cap).
func _sidewalk_clear(w: Rect2, r: Rect2) -> float:
	var best: float = 0.0
	if w.size.x <= w.size.y + 0.01:
		best = maxf(best, maxf(r.position.x - w.position.x, w.end.x - r.end.x))
	if w.size.y <= w.size.x + 0.01:
		best = maxf(best, maxf(r.position.y - w.position.y, w.end.y - r.end.y))
	return best

## No TagSpots/TeamZones/Spawns marker stands on a road, nor within MARKER_POLE_CLEARANCE of a
## street lamp or signal pole (solid L_WALL props the builder places on the sidewalks); and one on
## a sidewalk is not sunk below its surface (y >= surface_height - 0.01).
func _check_markers_off_roads(arena: Node, streets: CityStreets, size_name: String) -> void:
	var poles: Array[Vector2] = []
	for lamp: Node3D in streets.lamps():
		poles.append(_xz(lamp.global_position))
	var signals: Node = streets.get_node_or_null(^"Generated/Signals")
	if signals != null:
		for s: Node in signals.get_children():
			poles.append(_xz((s as Node3D).global_position))
	for group_name: String in MARKER_GROUPS:
		var markers: Node = arena.get_node_or_null(NodePath(group_name))
		if markers == null:
			continue
		for c: Node in markers.get_children():
			if not (c is Marker3D):
				continue
			var pos: Vector3 = (c as Marker3D).global_position
			var p: Vector2 = _xz(pos)
			_check(not streets.is_on_road(p), "%s: %s marker %s at %s is off the roads" % [size_name, group_name, c.name, p])
			if streets.is_on_road(p) or streets.is_on_sidewalk(p):
				# tag_match starts a round's tag at the TagSpots marker itself: one under the
				# sidewalk top starts it sunk into the pavement.
				var surface: float = streets.surface_height(p)
				_check(pos.y >= surface - 0.01, "%s: %s marker %s on the street surface is not sunk into it (y=%.2f, surface %.2f)" % [size_name, group_name, c.name, pos.y, surface])
			var nearest: float = INF
			for q: Vector2 in poles:
				nearest = minf(nearest, p.distance_to(q))
			_check(nearest >= MARKER_POLE_CLEARANCE, "%s: %s marker %s is >= %.1f m from every lamp and signal pole (%.2f)" % [size_name, group_name, c.name, MARKER_POLE_CLEARANCE, nearest])


## Every roster Buildings/Building<N> Shell footprint lies inside one block, where a block on the
## street_radius square's edge runs on outward to the Floor's bounding square (roster buildings
## may reach into the rim band, decision e4882c7); and the building is rotated a multiple of 90
## deg. Staying off roads and sidewalks is _check_nothing_on_roads'; the Floor rule is
## _check_buildings'.
func _check_buildings_on_blocks(arena: Node, streets: CityStreets, floor_radius: float, size_name: String) -> void:
	var group: Node = arena.get_node_or_null(^"Buildings")
	if group == null:
		return
	var blocks: Array[Rect2] = []
	for b: Rect2 in streets.block_rects():
		blocks.append(_outer_block(b, streets.spec.street_radius, floor_radius))
	for b: Node in group.get_children():
		var poly: PackedVector2Array = _building_poly(b)
		if not (String(b.name).begins_with("Building") or b is Building) or poly.is_empty():
			continue
		var home: int = -1
		for i: int in blocks.size():
			if _poly_in_rect(poly, blocks[i]):
				home = i
		_check(home >= 0, "%s: %s lies inside one block (outer blocks run to the Floor) (corners %s)" % [size_name, b.name, poly])
		var yaw: float = rad_to_deg((b as Node3D).global_rotation.y)
		var off: float = fposmod(yaw + 45.0, 90.0) - 45.0
		_check(absf(off) <= 0.5, "%s: %s is rotated a multiple of 90 deg (%.2f deg)" % [size_name, b.name, yaw])


## A block rect from CityStreets.block_rects(), with every side on the street_radius square
## pushed out to the Floor's bounding square.
func _outer_block(r: Rect2, street_radius: float, floor_radius: float) -> Rect2:
	var lo: Vector2 = r.position
	var hi: Vector2 = r.end
	if lo.x <= -street_radius + 0.01:
		lo.x = -floor_radius
	if lo.y <= -street_radius + 0.01:
		lo.y = -floor_radius
	if hi.x >= street_radius - 0.01:
		hi.x = floor_radius
	if hi.y >= street_radius - 0.01:
		hi.y = floor_radius
	return Rect2(lo, hi - lo)

## Park/Lawn (a CSGBox3D) is at least PARK_LAWN_MIN square, flush with the ground (top <=
## FLUSH_TOL), inside the Floor and inside block_rect(spec.park_block) (an outer block running on to
## the Floor), off every road and sidewalk, at least MIN_STREET_GAP from every roster Shell, and no
## roster building stands in the park block. The Park holds >= PARK_MIN_TREES trees,
## >= PARK_MIN_BENCHES benches and a fountain (street prop instances).
func _check_park_block(arena: Node, streets: CityStreets, floor_radius: float, size_name: String) -> void:
	var park: Node3D = arena.get_node_or_null(^"Park") as Node3D
	var lawn: CSGBox3D = park.get_node_or_null(^"Lawn") as CSGBox3D if park != null else null
	_check(lawn != null, "%s: has a Park with a Lawn CSGBox3D" % size_name)
	if lawn == null:
		return
	var need: float = PARK_LAWN_MIN.get(size_name, 20.0) as float
	_check(lawn.size.x >= need - SIZE_TOL and lawn.size.z >= need - SIZE_TOL, "%s: Park/Lawn is at least %.0fx%.0f m (%.1fx%.1f)" % [size_name, need, need, lawn.size.x, lawn.size.z])
	var top: float = lawn.global_position.y + lawn.size.y * 0.5
	_check(top <= FLUSH_TOL, "%s: Park/Lawn is flush with the ground (top y %.3f <= %.2f)" % [size_name, top, FLUSH_TOL])
	var poly: PackedVector2Array = _footprint_corners(lawn)
	var far: float = 0.0
	for c: Vector2 in poly:
		far = maxf(far, c.length())
	_check(far <= floor_radius, "%s: Park/Lawn stays inside the Floor (farthest corner %.1f <= %.1f)" % [size_name, far, floor_radius])
	var block: Rect2 = _outer_block(streets.block_rect(streets.spec.park_block), streets.spec.street_radius, floor_radius)
	_check(block.has_area() and _poly_in_rect(poly, block), "%s: Park/Lawn lies inside park block %s (%s)" % [size_name, streets.spec.park_block, block])
	var hits: int = 0
	for r: Rect2 in streets.road_rects() + streets.sidewalk_rects():
		if _overlap_area(poly, _rect_corners(r)) > OVERLAP_EPS:
			hits += 1
	_check(hits == 0, "%s: Park/Lawn stays off every road and sidewalk (overlaps %d)" % [size_name, hits])
	var group: Node = arena.get_node_or_null(^"Buildings")
	if group != null:
		for b: Node in group.get_children():
			var fp: PackedVector2Array = _building_poly(b)
			if fp.is_empty():
				continue
			_check(_overlap_area(fp, _rect_corners(block)) <= OVERLAP_EPS, "%s: the park block holds no building (%s)" % [size_name, b.name])
			var gap: float = _rect_gap(poly, fp)
			_check(gap >= MIN_STREET_GAP, "%s: Park/Lawn and %s leave a street between them (gap %.2f m >= %.1f)" % [size_name, b.name, gap, MIN_STREET_GAP])
	var counts: Dictionary = {"tree": 0, "bench": 0, "fountain": 0}
	for n: Node in park.find_children("*", "Node3D", true, false):
		# Count the prop scenes themselves (not the .glb models inside them), standing on the lawn.
		if not String(n.scene_file_path).begins_with(PROP_DIR):
			continue
		if not Geometry2D.is_point_in_polygon(_xz((n as Node3D).global_position), poly):
			continue
		var prop: String = String(n.scene_file_path).get_file().get_basename()
		if counts.has(prop):
			counts[prop] = (counts[prop] as int) + 1
	_check((counts["tree"] as int) >= PARK_MIN_TREES, "%s: Park has >= %d trees (%d)" % [size_name, PARK_MIN_TREES, counts["tree"]])
	_check((counts["bench"] as int) >= PARK_MIN_BENCHES, "%s: Park has >= %d benches (%d)" % [size_name, PARK_MIN_BENCHES, counts["bench"]])
	_check((counts["fountain"] as int) >= 1, "%s: Park has a fountain (%d)" % [size_name, counts["fountain"]])

## Round the rim's mid-radius (between street_radius and the Floor edge), sampled every
## RIM_SAMPLE_DEG, no run of samples outside every Rim/* part (_piece_polys), roster building
## Shell, the Park's Lawn (the park block is a green patch reaching the rim) and road end spans
## more than RIM_MAX_GAP of arc (counted from the last covered sample to the next). A road end
## counts only where the road reaches the rim: its band past a rim-capped end (not a T-junction's
## dead side, not a short cap).
func _check_rim_filled(arena: Node, streets: CityStreets, floor_radius: float, size_name: String) -> void:
	var rm: float = (streets.spec.street_radius + floor_radius) * 0.5
	var polys: Array[PackedVector2Array] = []
	var rim: Node = arena.get_node_or_null(^"Rim")
	_check(rim != null, "%s: has a Rim node" % size_name)
	if rim != null:
		for p: Node in rim.get_children():
			for part: Dictionary in _piece_polys(p):
				polys.append(part["poly"] as PackedVector2Array)
	var group: Node = arena.get_node_or_null(^"Buildings")
	if group != null:
		for b: Node in group.get_children():
			var fp: PackedVector2Array = _building_poly(b)
			if not fp.is_empty():
				polys.append(fp)
	var lawn: CSGBox3D = arena.get_node_or_null(^"Park/Lawn") as CSGBox3D
	if lawn != null:
		polys.append(_footprint_corners(lawn))
	var band: float = streets.spec.road_width * 0.5 + streets.spec.sidewalk_width
	# {along_x, across, at, dir}: the band past a capped rim end (dir = +-1), or (dir = 0) the
	# band where a road really runs, [at, to] along it -- an open end runs through the rim to the
	# border, so the rim there is pavement; a T's dead side or a short cap covers nothing.
	var ends: Array[Dictionary] = []
	for r: StreetLayout.Road in streets.layout().roads:
		if not r.alive():
			continue
		if r.lo_open or r.hi_open:
			ends.append({"along_x": r.along_x, "across": r.across, "at": r.lo_end(), "to": r.hi_end(), "dir": 0.0})
		if r.lo_rim() and not r.lo_open:
			ends.append({"along_x": r.along_x, "across": r.across, "at": r.lo, "dir": -1.0})
		if r.hi_rim() and not r.hi_open:
			ends.append({"along_x": r.along_x, "across": r.across, "at": r.hi, "dir": 1.0})
	var n: int = roundi(360.0 / RIM_SAMPLE_DEG)
	var covered: Array[bool] = []
	for i: int in n:
		var a: float = deg_to_rad(RIM_SAMPLE_DEG * i + 0.37)
		var p: Vector2 = Vector2(cos(a), sin(a)) * rm
		var hit: bool = false
		for e: Dictionary in ends:
			var along: float = p.x if e["along_x"] else p.y
			var across: float = p.y if e["along_x"] else p.x
			if absf(across - (e["across"] as float)) > band:
				continue
			if (e["dir"] as float) == 0.0:
				hit = hit or (along >= (e["at"] as float) and along <= (e["to"] as float))
			elif (along - (e["at"] as float)) * (e["dir"] as float) >= 0.0:
				hit = true
		for poly: PackedVector2Array in polys:
			if hit:
				break
			hit = Geometry2D.is_point_in_polygon(p, poly)
		covered.append(hit)
	var worst: int = 0
	var worst_at: float = 0.0
	var run: int = 0
	for k: int in n * 2:
		if covered[k % n]:
			run = 0
			continue
		run += 1
		if run > worst and run <= n:
			worst = run
			worst_at = RIM_SAMPLE_DEG * (k % n)
	var arc: float = deg_to_rad(RIM_SAMPLE_DEG) * rm * (worst + 1) if worst > 0 else 0.0
	_check(arc <= RIM_MAX_GAP, "%s: the rim at r=%.1f has no uncovered run over %.1f m of arc (longest %.1f m, ending near %.0f deg)" % [size_name, rm, RIM_MAX_GAP, arc, worst_at])


## Rim facades became billboards (decision 2026-11-16-edge-billboards): no Rim/Facade* piece is
## left, exactly one WelcomeSign stands under Rim, there is at least one Billboard, every
## Billboard headline in the arena is different, and every board's face (local -Z, where its
## text reads) turns toward the arena center, not the fence.
const BOARD_FACING_MIN_DOT: float = 0.8


func _check_rim_boards(arena: Node, size_name: String) -> void:
	var rim: Node = arena.get_node_or_null(^"Rim")
	if rim == null:
		return
	var facades: Array[String] = []
	var signs: int = 0
	var heads: Dictionary = {}
	var dup: Array[String] = []
	var boards: Array[Node3D] = []
	for c: Node in rim.get_children():
		if String(c.name).begins_with("Facade"):
			facades.append(String(c.name))
		if c is WelcomeSign:
			signs += 1
			boards.append(c as Node3D)
		elif c is Billboard:
			boards.append(c as Node3D)
			var h: String = (c as Billboard).headline
			if heads.has(h):
				dup.append(h)
			heads[h] = true
	_check(facades.is_empty(), "%s: no Rim/Facade* piece is left (%s)" % [size_name, ", ".join(facades)])
	_check(signs == 1, "%s: exactly one WelcomeSign under Rim (%d)" % [size_name, signs])
	_check(not heads.is_empty() and dup.is_empty(), "%s: %d Billboards under Rim, every headline different (repeated: %s)" % [size_name, heads.size(), ", ".join(dup)])
	for b: Node3D in boards:
		var face: Vector3 = -b.global_basis.z
		var inward: Vector3 = -Vector3(b.global_position.x, 0.0, b.global_position.z).normalized()
		var d: float = face.dot(inward)
		_check(d >= BOARD_FACING_MIN_DOT, "%s: Rim/%s faces the center (face . inward = %.2f >= %.1f)" % [size_name, b.name, d, BOARD_FACING_MIN_DOT])


## No Rim Billboard or WelcomeSign comes within RIM_BOARD_BUILDING_CLEARANCE (x/z) of any part
## of any Building in the arena (ruling R11: a billboard end sat on the bungalow's corner). The
## board is measured by its collision footprint (_prop_footprint), the building by
## footprint_parts(). Arenas without Building nodes (medium, large) pass trivially.
const RIM_BOARD_BUILDING_CLEARANCE: float = 1.0


## A Rim board standing on a roof, not on the ground.
func _on_roof(n: Node3D) -> bool:
	return n.global_position.y > 2.0


func _check_rim_boards_clear_buildings(arena: Node, size_name: String) -> void:
	var rim: Node = arena.get_node_or_null(^"Rim")
	if rim == null:
		return
	var buildings: Array[Building] = []
	for n: Node in arena.find_children("*", "Node3D", true, false):
		if n is Building:
			buildings.append(n as Building)
	for c: Node in rim.get_children():
		if not (c is Billboard or c is WelcomeSign):
			continue
		var board: PackedVector2Array = _prop_footprint(c as Node3D)
		_check(not board.is_empty(), "%s: Rim/%s has a collision footprint" % [size_name, c.name])
		if board.is_empty():
			continue
		if _on_roof(c as Node3D):
			# A rooftop board (plan v5: the cinema's and the garage's) stands wholly on its roof.
			var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
			var y: float = (c as Node3D).global_position.y
			var off: int = 0
			var own: Array[RID] = []
			for body: Node in c.find_children("*", "CollisionObject3D", true, false):
				own.append((body as CollisionObject3D).get_rid())
			for q: Vector2 in board:
				var query: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(Vector3(q.x, y + 0.3, q.y), Vector3(q.x, y - 0.3, q.y), Motor.MASK_FULL)
				query.exclude = own
				if space.intersect_ray(query).is_empty():
					off += 1
			_check(off == 0, "%s: rooftop Rim/%s stands wholly on its roof (%d of %d footprint corners off it)" % [size_name, c.name, off, board.size()])
			continue
		var gap: float = INF
		var nearest: String = "none"
		for b: Building in buildings:
			for part: PackedVector2Array in b.footprint_parts():
				var g: float = _rect_gap(board, part)
				if g < gap:
					gap = g
					nearest = String(b.name)
		_check(gap >= RIM_BOARD_BUILDING_CLEARANCE, "%s: Rim/%s stays >= %.1f m clear of every Building (nearest %s, %.2f m)" % [size_name, c.name, RIM_BOARD_BUILDING_CLEARANCE, nearest, gap])


## Every Props/BusStop* shelter opens onto its road (ruling R12): the shelter's open side -- the
## bus_stop.glb's local +Z, the back glass and the bench's back being on its -Z -- points at the
## closest point of the nearest live road's centerline (dot > BUS_STOP_FACING_MIN_DOT).
const BUS_STOP_FACING_MIN_DOT: float = 0.7
const BUS_STOP_SCENE: String = "res://props/street/bus_stop.tscn"


func _check_bus_stops_face_roads(arena: Node, streets: CityStreets, size_name: String) -> void:
	var props: Node = arena.get_node_or_null(^"Props")
	if props == null:
		return
	var roads: Array[StreetLayout.Road] = []
	for r: StreetLayout.Road in streets.layout().roads:
		if r.alive():
			roads.append(r)
	var count: int = 0
	for c: Node in props.get_children():
		if not (c is Node3D) or c.scene_file_path != BUS_STOP_SCENE:
			continue
		count += 1
		var stop: Node3D = c as Node3D
		var p: Vector2 = _xz(stop.global_position)
		var best: float = INF
		var target: Vector2 = p
		for r: StreetLayout.Road in roads:
			var a: Vector2 = Vector2(r.lo_end(), r.across) if r.along_x else Vector2(r.across, r.lo_end())
			var b: Vector2 = Vector2(r.hi_end(), r.across) if r.along_x else Vector2(r.across, r.hi_end())
			var q: Vector2 = Geometry2D.get_closest_point_to_segment(p, a, b)
			if p.distance_to(q) < best:
				best = p.distance_to(q)
				target = q
		var open: Vector2 = _xz(stop.global_basis.z).normalized()
		var to_road: Vector2 = (target - p).normalized()
		var d: float = open.dot(to_road)
		_check(best < INF and d > BUS_STOP_FACING_MIN_DOT, "%s: Props/%s opens onto its road (open side . to road centerline %s = %.2f > %.1f)" % [size_name, stop.name, target, d, BUS_STOP_FACING_MIN_DOT])
	_check(count >= 1, "%s: has a bus stop under Props (%d)" % [size_name, count])


## Board tops and base tops are perches (solid L_WALL, mantleable). A player standing on any of
## them must not see a spawn within PERCH_SPAWN_RADIUS (horizontal): from a standing eye
## (Combat EYE 1.6 m) above every point of every upward face of every Rim Billboard/WelcomeSign
## collision (sampled every PERCH_SAMPLE m, where a standing player has headroom), rays to every
## Spawns marker at 0.9 m and 1.6 m on Combat.MASK_WALLS all hit something.
## PERCH_EXEMPT lists board+spawn lines whose line is a known, pending design call (named in its
## line, not silently skipped): large Spawn0, Spawn90, Spawn180 and Spawn270 stand 5-9 m in front
## of rim boards whose old facade tops overlooked them the same way, and no walkable spot outside
## the buildings within 10 m (16 m for Spawn180) is both hidden from every perch and keeps every
## spawn pair blocked (edge-billboards Task 2 report, fix section).
const PERCH_SPAWN_RADIUS: float = 20.0
const PERCH_SAMPLE: float = 0.5
const PERCH_EYE: float = 1.6
## Keyed size -> "Board:Spawn" -> minimum allowed perch distance (m); closer than that fails.
const PERCH_EXEMPT: Dictionary[String, Dictionary] = {
	"large": {
		"BillboardE1:Spawn0": 6.2,
		"BillboardE2:Spawn0": 8.7,
		"BillboardN:Spawn90": 4.8,
		"BillboardW1:Spawn180": 6.8,
		"BillboardW2:Spawn180": 5.0,
		"WelcomeSign:Spawn270": 5.4,
	},
}


func _check_board_perches(arena: Node, size_name: String) -> void:
	var rim: Node = arena.get_node_or_null(^"Rim")
	var spawns: Node = arena.get_node_or_null(^"Spawns")
	if rim == null or spawns == null:
		return
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	var exempt: Dictionary = PERCH_EXEMPT.get(size_name, {}) as Dictionary
	for c: Node in rim.get_children():
		if not (c is Billboard or c is WelcomeSign):
			continue
		var points: Array[Vector3] = _perch_points(c as Node3D, space)
		_check(not points.is_empty(), "%s: Rim/%s has perch points to test (%d)" % [size_name, c.name, points.size()])
		for s: Node in spawns.get_children():
			if not (s is Marker3D):
				continue
			var sp: Vector3 = (s as Marker3D).global_position
			var seen: float = INF
			for p: Vector3 in points:
				var d: float = Vector2(p.x - sp.x, p.z - sp.z).length()
				if d > PERCH_SPAWN_RADIUS or d >= seen:
					continue
				for h: float in [0.9, 1.6]:
					if space.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3(0, PERCH_EYE, 0), sp + Vector3(0, h, 0), Combat.MASK_WALLS)).is_empty():
						seen = d
						break
			if seen == INF:
				continue
			var key: String = "%s:%s" % [c.name, s.name]
			var ex: bool = exempt.has(key) and seen >= float(exempt[key])
			_check(ex, "%s: no perch on Rim/%s sees %s within %.0f m (clear line from %.1f m%s)" % [size_name, c.name, s.name, PERCH_SPAWN_RADIUS, seen, "; exempt, pending design call" if ex else ""])


## Solid sign carriers (ruling R16: a monument or pole sign under a Building's Sign marker) are
## held to the rim boards' perch rule: from a standing eye (PERCH_EYE) over every standable point
## of their collision (found by rays straight down every CARRIER_PERCH_SAMPLE m: the first hit is
## the carrier, its normal.y >= CARRIER_STAND_NORMAL, more than 1 m up, with standing headroom), no
## line to a Spawns marker within PERCH_SPAWN_RADIUS (0.9 m and 1.6 m over it) on
## Combat.MASK_WALLS is clear. A top too steep to stand on (the pole sign's hood) has no points.
const CARRIER_PERCH_SAMPLE: float = 0.2
const CARRIER_STAND_NORMAL: float = 0.7


func _check_carrier_perches(arena: Node, size_name: String) -> void:
	var spawns: Node = arena.get_node_or_null(^"Spawns")
	if spawns == null:
		return
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	for n: Node in arena.find_children("*", "Node3D", true, false):
		if not (n is SignCarrier) or n.find_children("*", "StaticBody3D", true, false).is_empty():
			continue
		var carrier: SignCarrier = n as SignCarrier
		var owner_b: Node = carrier.get_parent()
		while owner_b != null and not (owner_b is Building):
			owner_b = owner_b.get_parent()
		var tag: String = "%s's %s sign" % [owner_b.name if owner_b != null else "?", carrier.scene_file_path.get_file().get_basename()]
		var points: Array[Vector3] = _carrier_perch_points(carrier, space)
		for s: Node in spawns.get_children():
			if not (s is Marker3D):
				continue
			var sp: Vector3 = (s as Marker3D).global_position
			var seen: float = INF
			var seen_from: Vector3 = Vector3.ZERO
			for p: Vector3 in points:
				var d: float = Vector2(p.x - sp.x, p.z - sp.z).length()
				if d > PERCH_SPAWN_RADIUS or d >= seen:
					continue
				for h: float in [0.9, 1.6]:
					if space.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3(0, PERCH_EYE, 0), sp + Vector3(0, h, 0), Combat.MASK_WALLS)).is_empty():
						seen = d
						seen_from = p
						break
			_check(seen == INF, "%s: no perch on %s (%d standable points) sees %s within %.0f m (%s)" % [size_name, tag, points.size(), s.name, PERCH_SPAWN_RADIUS, "no clear line" if seen == INF else "clear line from %s, %.1f m" % [seen_from, seen]])


## Solid roof and yard clutter (task CC: bodies named *ClutterCol_* under the Buildings) is held to
## the same perch rule: from a standing eye (PERCH_EYE) over every standable point of its top
## (rays straight down every CARRIER_PERCH_SAMPLE m: the first hit is the piece, normal.y >=
## CARRIER_STAND_NORMAL, standing headroom) that stands CLUTTER_PERCH_RISE or more over the piece's
## own base (the bottom of its collision: the surface a player steps up from, as carriers and boards
## measure from their own base), no line to a Spawns marker within PERCH_SPAWN_RADIUS (0.9 m and
## 1.6 m over it) on Combat.MASK_WALLS is clear. Every such piece prints an INFO line (its top over
## its base, over the ground, and its nearest spawn), and the count of pieces tested per building
## must equal CLUTTER_PERCH_PIECES: a piece that drifts under the rise (or loses its standable top)
## fails loudly instead of leaving the check.
const CLUTTER_PERCH_RISE: float = 0.4
const CLUTTER_PERCH_PIECES: Dictionary[String, int] = {
	# Q1 solid_look added the open doors (Arcade +2) and the generator-built furniture (HouseNorth
	# bed and TV, Bungalow bed, TV and kitchen table): all under the spawn sight test.
	# Q3: an overhead piece is now measured from the surface under it, which brings in the school's
	# wall dish (12.5 m over the street, nearest spawn 24 m: not a new top, newly tested). The rim
	# overhangs got collision (ruling R29): Dome Depot's three canopy bays, the Planetarium and Round
	# Bun door hoods all fall 52 degrees and have no standable top (Q3 fix round 1: the canopy was a
	# flat slab at 3.2 m, 2 cm over the jump-plus-mantle reach, and saw TeamZoneA). The damage pass
	# added no clutter top over the rise (its heaps are low).
	# The rebuilt small map (2026-12-10): the six new buildings' counters, machines, wrecks and ACs.
	"FireStation": 1, "Motel": 0, "Diner": 7, "GasStation": 6, "Laundromat": 7, "Cinema": 2,   # the box office is a full-height kiosk under the marquee now: no top to stand on
}


func _check_clutter_perches(arena: Node, size_name: String) -> void:
	var spawns: Node = arena.get_node_or_null(^"Spawns")
	var group: Node = arena.get_node_or_null(^"Buildings")
	if spawns == null or group == null:
		return
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	var pieces: int = 0
	var tested: Dictionary[String, int] = {}
	# Q3 (ruling R29): the rim pieces' solid overhangs (canopy, hoods) are held to the rule too.
	var bodies: Array[Node] = group.find_children("*ClutterCol_*", "StaticBody3D", true, false)
	var rim: Node = arena.get_node_or_null(^"Rim")
	if rim != null:
		bodies.append_array(rim.find_children("*ClutterCol_*", "StaticBody3D", true, false))
	for n: Node in bodies:
		var body: StaticBody3D = n as StaticBody3D
		var owner_b: Node = body.get_parent()
		while owner_b != null and not (owner_b is Building):
			owner_b = owner_b.get_parent()
		var tag: String = "%s/%s" % [owner_b.name if owner_b != null else "?", body.name]
		pieces += 1
		var base: float = _body_bottom(body)
		# An overhead piece (Building.is_overhead_clutter: a canopy, a wall AC) is a perch at its
		# full height over the surface under it, not just over its own thin bottom (Q3: a 28 cm
		# canopy slab 3 m up never reached the rise and so was never tested).
		var bld: Building = owner_b as Building
		if bld != null and bld.is_overhead_clutter(body):
			base = bld._surface_under(bld._body_box(body), body)
		var points: Array[Vector3] = []
		var rise: float = -INF
		for p: Vector3 in _body_top_points(body, space):
			var r: float = p.y - 0.02 - base
			rise = maxf(rise, r)
			if r >= CLUTTER_PERCH_RISE:
				points.append(p)
		if points.is_empty():
			continue
		var bname: String = String(owner_b.name) if owner_b != null else "?"
		tested[bname] = int(tested.get(bname, 0)) + 1
		var ground: float = (owner_b as Node3D).global_position.y if owner_b != null else 0.0
		var nearest: float = INF
		var nearest_name: String = ""
		for s: Node in spawns.get_children():
			if s is Marker3D:
				var sp: Vector3 = (s as Marker3D).global_position
				for p: Vector3 in points:
					var d: float = Vector2(p.x - sp.x, p.z - sp.z).length()
					if d < nearest:
						nearest = d
						nearest_name = s.name
		var top: float = -INF
		for p: Vector3 in points:
			top = maxf(top, p.y)
		print("INFO %s: clutter top %s stands %.2f m over its base (base y %.2f, top y %.2f, %.2f m over the ground), %d standable points, nearest spawn %s at %.1f m" % [size_name, tag, rise, base, top - 0.02, top - 0.02 - ground, points.size(), nearest_name, nearest])
		for s: Node in spawns.get_children():
			if not (s is Marker3D):
				continue
			var sp: Vector3 = (s as Marker3D).global_position
			var seen_from: Vector3 = Vector3.INF
			for p: Vector3 in points:
				if Vector2(p.x - sp.x, p.z - sp.z).length() > PERCH_SPAWN_RADIUS:
					continue
				for h: float in [0.9, 1.6]:
					if space.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3(0, PERCH_EYE, 0), sp + Vector3(0, h, 0), Combat.MASK_WALLS)).is_empty():
						seen_from = p
						break
				if seen_from != Vector3.INF:
					break
			_check(seen_from == Vector3.INF, "%s: no perch on clutter %s sees %s within %.0f m (%s)" % [size_name, tag, s.name, PERCH_SPAWN_RADIUS, "no clear line" if seen_from == Vector3.INF else "clear line from %s" % seen_from])
	if size_name == "small":
		_check(pieces >= 40, "%s: solid clutter pieces found under Buildings (%d)" % [size_name, pieces])
		var names: Array[String] = []
		for k: String in CLUTTER_PERCH_PIECES:
			names.append(k)
		for k: String in tested:
			if not names.has(k):
				names.append(k)
		for k: String in names:
			var want: int = int(CLUTTER_PERCH_PIECES.get(k, 0))
			_check(int(tested.get(k, 0)) == want, "%s: %s has exactly %d clutter tops %.1f m or more over their base under the perch test (%d)" % [size_name, k, want, CLUTTER_PERCH_RISE, int(tested.get(k, 0))])


## Wall tops (Q3 fix round 1, widened in the final fix wave, user ruling "ridge them"): every
## wall-layer body under a small-arena Building (not clutter, not Floor/Roof, not the furnished
## interiors' "Collision*" prop scenes) is sampled like a clutter top (_body_top_points: rays straight
## down, the first hit is the body, normal.y >= CARRIER_STAND_NORMAL, standing headroom on
## Combat.MASK_WALLS; _foothold: its 6 cm square stands too), and every point WALL_TOP_RISE or more
## over the building's ground is held to the perch rule: no line from a standing eye to a Spawns
## marker within PERCH_SPAWN_RADIUS (0.9 m and 1.6 m over it). A top that saw one is crested in its
## generator (lib.CREST: 60 degree faces, never raised). Each body with points prints an INFO line.
## Inside each WALL_DAMAGE rect (world x/z: the Q3 breaches and parapet gaps across their wall's
## thickness, from the generators' BREACH_* and PARAPET_* lists) no standable point may remain at
## all. Negatives: a point 3 m up 10 m from SpawnA is caught, and the sampler still finds standable
## wall tops (the parapets of roofs no spawn sees), so the body filter cannot pass vacuously.
const WALL_DAMAGE: Dictionary[String, Array] = {
}
const WALL_TOP_RISE: float = 0.4
const WALL_TOPS_MIN: int = 5  ## standable wall tops the sampler must still find (filter negative)


func _check_wall_top_perches(arena: Node, size_name: String) -> void:
	var spawns: Node = arena.get_node_or_null(^"Spawns")
	var group: Node = arena.get_node_or_null(^"Buildings")
	if spawns == null or group == null or size_name != "small":
		return
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	var bodies: int = 0  # wall bodies with standable tops
	var broken: int = 0  # of those, with points in a WALL_DAMAGE rect
	for b: Node in group.get_children():
		if not (b is Building):
			continue
		var rects: Array = WALL_DAMAGE.get(String(b.name), [])
		var ground: float = (b as Node3D).global_position.y
		for n: Node in b.find_children("*", "StaticBody3D", true, false):
			var body: StaticBody3D = n as StaticBody3D
			var nm: String = String(body.name)
			# "Collision*" bodies are the furnished interiors' prop scenes (interior_props_check).
			if nm.contains(Building.CLUTTER_COL) or body.collision_layer & (Building.L_FLOOR | Building.L_OPEN_FLOOR | Building.L_SHOT) != 0 or nm.begins_with("Floor") or nm.begins_with("Roof") or nm.begins_with("Collision"):
				continue
			var points: Array[Vector3] = []
			var in_damage: bool = false
			for p: Vector3 in _body_top_points(body, space):
				if p.y - 0.02 - ground >= WALL_TOP_RISE and _foothold(body, p, space):
					points.append(p)
					for r: Rect2 in rects:
						in_damage = in_damage or r.has_point(Vector2(p.x, p.z))
			if points.is_empty():
				continue
			bodies += 1
			if in_damage:
				broken += 1
			var top: float = -INF
			for p: Vector3 in points:
				top = maxf(top, p.y - 0.02)
			var tag: String = "%s/%s" % [b.name, nm]
			print("INFO %s: wall top %s stands %.2f m over the ground, %d standable points (first %s)%s" % [size_name, tag, top - ground, points.size(), points[0], " IN A Q3 BREACH" if in_damage else ""])
			for s: Node in spawns.get_children():
				if not (s is Marker3D):
					continue
				var seen_from: Vector3 = _perch_sees(points, (s as Marker3D).global_position, space)
				_check(seen_from == Vector3.INF, "%s: no wall top %s sees %s within %.0f m (%s)" % [size_name, tag, s.name, PERCH_SPAWN_RADIUS, "no clear line" if seen_from == Vector3.INF else "clear line from %s" % seen_from])
	print("INFO %s: %d wall bodies with standable tops under the wall-top perch test" % [size_name, bodies])
	_check(broken == 0, "%s: the Q3 breaches and parapet gaps leave no standable broken wall top (%d bodies with points)" % [size_name, broken])
	_check(bodies >= WALL_TOPS_MIN, "%s: the wall-top sampler still finds standable wall tops (%d >= %d: the negative for its body filter)" % [size_name, bodies, WALL_TOPS_MIN])
	var sa: Node = spawns.get_node_or_null(^"SpawnA")
	if sa is Marker3D:
		var sp: Vector3 = (sa as Marker3D).global_position
		_check(_perch_sees([sp + Vector3(10, 3, 0)] as Array[Vector3], sp, space) != Vector3.INF or _perch_sees([sp + Vector3(-10, 3, 0)] as Array[Vector3], sp, space) != Vector3.INF or _perch_sees([sp + Vector3(0, 3, 10)] as Array[Vector3], sp, space) != Vector3.INF or _perch_sees([sp + Vector3(0, 3, -10)] as Array[Vector3], sp, space) != Vector3.INF, "%s: the wall-top perch test catches a point 3 m up 10 m from SpawnA (the negative)" % size_name)


## True when the 6 cm square round standing point p (from _body_top_points) stands on body too:
## the rays straight down at its four corners hit body with normal.y >= CARRIER_STAND_NORMAL. A
## single ray grazing a crest's edge (the face plane of the wall) is not a foothold.
func _foothold(body: CollisionObject3D, p: Vector3, space: PhysicsDirectSpaceState3D) -> bool:
	for o: Vector2 in [Vector2(0.03, 0.03), Vector2(-0.03, 0.03), Vector2(0.03, -0.03), Vector2(-0.03, -0.03)]:
		var q: Vector3 = p + Vector3(o.x, 0, o.y)
		var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(q + Vector3(0, 1.0, 0), q - Vector3(0, 0.5, 0), Motor.MASK_FULL))
		if hit.is_empty() or hit["collider"] != body or (hit["normal"] as Vector3).y < CARRIER_STAND_NORMAL:
			return false
	return true


## The first of points (standing spots) within PERCH_SPAWN_RADIUS of spawn sp with a clear line from
## a standing eye to sp (0.9 m or 1.6 m over it), or Vector3.INF.
func _perch_sees(points: Array[Vector3], sp: Vector3, space: PhysicsDirectSpaceState3D) -> Vector3:
	for p: Vector3 in points:
		if Vector2(p.x - sp.x, p.z - sp.z).length() > PERCH_SPAWN_RADIUS:
			continue
		for h: float in [0.9, 1.6]:
			if space.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3(0, PERCH_EYE, 0), sp + Vector3(0, h, 0), Combat.MASK_WALLS)).is_empty():
				return p
	return Vector3.INF


## Ground-level solid clutter (task CC fix round 1: every *ClutterCol_* body a Building does not
## call overhead, Building.is_overhead_clutter) stays off every road and sidewalk rect and clear of
## every street prop's collision (Props, the street builder's lamps and poles under Streets, and
## the prop instances in Park and Rim): its x/z box, shrunk CLUTTER_CLEAR_EPS, overlaps none.
const CLUTTER_CLEAR_EPS: float = 0.01


func _check_ground_clutter_clear(arena: Node, streets: CityStreets, size_name: String) -> void:
	var group: Node = arena.get_node_or_null(^"Buildings")
	if group == null:
		return
	var pavement: Array[Rect2] = streets.road_rects() + streets.sidewalk_rects()
	var props: Array[Dictionary] = []
	var holders: Array[Node] = []
	var prop_root: Node = arena.get_node_or_null(^"Props")
	if prop_root != null:
		holders.append_array(prop_root.get_children())
	var street_root: Node = arena.get_node_or_null(^"Streets")
	if street_root != null:  # the builder's lamps and poles: every body but the road and sidewalk
		holders.append_array(street_root.find_children("*", "StaticBody3D", true, false))
	for path: NodePath in [^"Park", ^"Rim"]:
		var h: Node = arena.get_node_or_null(path)
		if h != null:
			for n: Node in h.find_children("*", "Node3D", true, false):
				if String(n.scene_file_path).begins_with(PROP_DIR) and not _on_roof(n as Node3D):
					holders.append(n)
	var surfaces: Array = streets.surface_bodies()
	for p: Node in holders:
		if surfaces.has(p):
			continue  # the road and sidewalk bodies themselves: the pavement rects cover them
		var r: Rect2 = _collision_rect(p)
		if r.has_area():
			props.append({"name": String(arena.get_path_to(p)), "rect": r})
	var ground: int = 0
	for b: Node in group.get_children():
		if not (b is Building):
			continue
		for n: Node in b.find_children("*ClutterCol_*", "StaticBody3D", true, false):
			if (b as Building).is_overhead_clutter(n as StaticBody3D):
				continue
			ground += 1
			var r: Rect2 = _collision_rect(n).grow(-CLUTTER_CLEAR_EPS)
			var hits: Array[String] = []
			for w: Rect2 in pavement:
				if r.intersects(w):
					hits.append("pavement %s" % w)
			for pr: Dictionary in props:
				if r.intersects(pr["rect"] as Rect2):
					hits.append(String(pr["name"]))
			_check(hits.is_empty(), "%s: ground clutter %s/%s stays off the roads, sidewalks and street props (%s)" % [size_name, b.name, n.name, ", ".join(hits)])
	if size_name == "small":
		_check(ground >= 15, "%s: ground-level clutter pieces checked against the streets (%d)" % [size_name, ground])
		# The negative: a 0.6 m piece set on a road's middle, and one on a street prop, are caught.
		var on_road: Rect2 = Rect2(pavement[0].get_center() - Vector2(0.3, 0.3), Vector2(0.6, 0.6)).grow(-CLUTTER_CLEAR_EPS)
		var on_prop: Rect2 = Rect2((props[0]["rect"] as Rect2).get_center() - Vector2(0.3, 0.3), Vector2(0.6, 0.6)).grow(-CLUTTER_CLEAR_EPS) if not props.is_empty() else Rect2()
		var road_hit: bool = false
		for w: Rect2 in pavement:
			road_hit = road_hit or on_road.intersects(w)
		var prop_hit: bool = false
		for pr: Dictionary in props:
			prop_hit = prop_hit or on_prop.intersects(pr["rect"] as Rect2)
		_check(road_hit and prop_hit, "%s: the ground clutter test catches a piece on a road and one on a street prop (the negative; %d props)" % [size_name, props.size()])


## The bottom of a body's collision, world y.
func _body_bottom(body: CollisionObject3D) -> float:
	var lo: float = INF
	for c: Node in body.find_children("*", "CollisionShape3D", false, false):
		var cs: CollisionShape3D = c as CollisionShape3D
		lo = minf(lo, (cs.global_transform * cs.shape.get_debug_mesh().get_aabb()).position.y)
	return lo


## Standable points on one body's top (see _check_clutter_perches).
func _body_top_points(body: CollisionObject3D, space: PhysicsDirectSpaceState3D) -> Array[Vector3]:
	var box: AABB = AABB()
	var first: bool = true
	for c: Node in body.find_children("*", "CollisionShape3D", false, false):
		var cs: CollisionShape3D = c as CollisionShape3D
		var bb: AABB = cs.global_transform * cs.shape.get_debug_mesh().get_aabb()
		box = bb if first else box.merge(bb)
		first = false
	var out: Array[Vector3] = []
	if first:
		return out
	var x: float = box.position.x + CARRIER_PERCH_SAMPLE * 0.5
	while x <= box.end.x:
		var z: float = box.position.z + CARRIER_PERCH_SAMPLE * 0.5
		while z <= box.end.z:
			var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x, box.end.y + 1.0, z), Vector3(x, box.position.y - 0.1, z), Motor.MASK_FULL))
			if not hit.is_empty() and hit["collider"] == body and (hit["normal"] as Vector3).y >= CARRIER_STAND_NORMAL:
				var p: Vector3 = (hit["position"] as Vector3) + Vector3(0, 0.02, 0)
				if _stands(space, p):
					out.append(p)
			z += CARRIER_PERCH_SAMPLE
		x += CARRIER_PERCH_SAMPLE
	return out


## Standable points on a carrier's collision: see _check_carrier_perches.
func _carrier_perch_points(carrier: SignCarrier, space: PhysicsDirectSpaceState3D) -> Array[Vector3]:
	var box: AABB = AABB()
	var first: bool = true
	for c: Node in carrier.find_children("*", "CollisionShape3D", true, false):
		var cs: CollisionShape3D = c as CollisionShape3D
		var bb: AABB = cs.global_transform * cs.shape.get_debug_mesh().get_aabb()
		box = bb if first else box.merge(bb)
		first = false
	var out: Array[Vector3] = []
	# Cell centers (half a step in from the bounds): a ray grazing a shape's very rim reports an
	# arbitrary normal, and nothing stands on a zero-width rim.
	var x: float = box.position.x + CARRIER_PERCH_SAMPLE * 0.5
	while x <= box.end.x:
		var z: float = box.position.z + CARRIER_PERCH_SAMPLE * 0.5
		while z <= box.end.z:
			var top: Vector3 = Vector3(x, box.end.y + 1.0, z)
			var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(top, Vector3(x, box.position.y - 0.1, z), Motor.MASK_FULL))
			if not hit.is_empty() and carrier.is_ancestor_of(hit["collider"] as Node) and (hit["normal"] as Vector3).y >= CARRIER_STAND_NORMAL:
				var p: Vector3 = (hit["position"] as Vector3) + Vector3(0, 0.02, 0)
				if p.y - carrier.global_position.y > 1.0 and _stands(space, p):
					out.append(p)
			z += CARRIER_PERCH_SAMPLE
		x += CARRIER_PERCH_SAMPLE
	return out


## Points on every upward face (|normal.y| >= 0.7, above 1 m) of a prop's trimesh collision,
## every PERCH_SAMPLE m, where a standing player (PLAYER_HEADROOM) has headroom.
func _perch_points(prop: Node3D, space: PhysicsDirectSpaceState3D) -> Array[Vector3]:
	var out: Array[Vector3] = []
	for n: Node in prop.find_children("*", "CollisionShape3D", true, false):
		var cs: CollisionShape3D = n as CollisionShape3D
		var body: CollisionObject3D = cs.get_parent() as CollisionObject3D
		if cs.disabled or body == null or body.collision_layer & ~Motor.L_SHOT == 0 or not (cs.shape is ConcavePolygonShape3D):
			continue
		var faces: PackedVector3Array = (cs.shape as ConcavePolygonShape3D).get_faces()
		var xf: Transform3D = cs.global_transform
		for i: int in range(0, faces.size(), 3):
			var a: Vector3 = xf * faces[i]
			var b: Vector3 = xf * faces[i + 1]
			var c: Vector3 = xf * faces[i + 2]
			var nrm: Vector3 = (b - a).cross(c - a)
			if nrm.length() < 1e-6 or nrm.normalized().y < 0.7 or a.y < 1.0:
				continue
			var steps: int = maxi(1, ceili(maxf(a.distance_to(b), maxf(b.distance_to(c), c.distance_to(a))) / PERCH_SAMPLE))
			for u: int in steps + 1:
				for v: int in steps + 1 - u:
					var p: Vector3 = a + (b - a) * (float(u) / steps) + (c - a) * (float(v) / steps) + Vector3(0, 0.02, 0)
					if _stands(space, p):
						out.append(p)
	return out


## Roads past the border are scenery (decision 2026-11-16-border-fence, "Outside the fence"):
## every street collision shape stays inside the ring's inner face; rays straight down the outer
## roads and sidewalks (from 1.5 m past the ring's inner face, clear of its 1 m thickness) hit
## nothing on MASK_FULL; outer lamps carry no collision; the playable queries say "not road" out
## there; and no TagSpots/TeamZones/Spawns marker stands past the border.
func _check_outer_streets(arena: Node, streets: CityStreets, floor_radius: float, size_name: String) -> void:
	var l: StreetLayout = streets.layout()
	var out_pts: int = 0
	for n: Node in streets.find_children("*", "CollisionShape3D", true, false):
		var cs: CollisionShape3D = n as CollisionShape3D
		var pts: PackedVector3Array = PackedVector3Array()
		if cs.shape is ConvexPolygonShape3D:
			pts = (cs.shape as ConvexPolygonShape3D).points
		elif cs.shape is ConcavePolygonShape3D:
			pts = (cs.shape as ConcavePolygonShape3D).get_faces()
		elif cs.shape is BoxShape3D:
			var h: Vector3 = (cs.shape as BoxShape3D).size * 0.5
			for k: int in 8:
				pts.append(Vector3(h.x * (1 if k & 1 else -1), h.y * (1 if k & 2 else -1), h.z * (1 if k & 4 else -1)))
		for p: Vector3 in pts:
			var g: Vector3 = streets.to_local(cs.global_transform * p)
			if not l.inside_border(Vector2(g.x, g.z) * (1.0 - 0.0002)):
				out_pts += 1
	_check(out_pts == 0, "%s: no street collision past the border (%d points)" % [size_name, out_pts])
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	var rays: int = 0
	var hits: int = 0
	var playable: int = 0
	for r: StreetLayout.Road in l.roads:
		if not r.alive():
			continue
		for end: int in 2:
			if not (r.lo_open if end == 0 else r.hi_open):
				continue
			var sg: float = -1.0 if end == 0 else 1.0
			var d: float = floor_radius + 1.5
			while d < floor_radius + l.outer_length:
				for off: float in [0.0, l.half_w() + l.sidewalk_width * 0.5, -(l.half_w() + l.sidewalk_width * 0.5)]:
					var c: float = r.across + off
					var t: float = sg * sqrt(d * d - c * c)
					var p: Vector2 = Vector2(t, c) if r.along_x else Vector2(c, t)
					if streets.is_on_road(p) or streets.is_on_sidewalk(p):
						playable += 1
					var g: Vector3 = streets.to_global(Vector3(p.x, 0.0, p.y))
					rays += 1
					var down: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(g + Vector3.UP * 8.0, g + Vector3.DOWN * 5.0, Motor.MASK_FULL))
					# A rim landmark may stand across the road out of town (the small map's fallen overpass).
					if not down.is_empty() and not String(arena.get_path_to(down["collider"] as Node)).begins_with("Landmarks/"):
						hits += 1
				d += 2.0
	_check(rays > 0 and hits == 0, "%s: rays down the roads past the border hit nothing (%d of %d)" % [size_name, hits, rays])
	_check(playable == 0, "%s: is_on_road / is_on_sidewalk say no past the border (%d)" % [size_name, playable])
	var solid_lamps: int = 0
	for lamp: Node3D in streets.outer_lamps():
		if not lamp.find_children("*", "CollisionObject3D", true, false).is_empty():
			solid_lamps += 1
	_check(not streets.outer_lamps().is_empty() and solid_lamps == 0, "%s: %d lamps past the border, none with collision (%d)" % [size_name, streets.outer_lamps().size(), solid_lamps])
	var outside: int = 0
	for group_name: String in MARKER_GROUPS:
		var markers: Node = arena.get_node_or_null(NodePath(group_name))
		if markers != null:
			for c: Node in markers.get_children():
				if c is Marker3D and not l.inside_border(_xz((c as Marker3D).global_position)):
					outside += 1
	_check(outside == 0, "%s: every marker is inside the border (%d outside)" % [size_name, outside])


## Props are bonus cover, never load-bearing: with collision off on every CollisionObject3D of
## every street prop instance (a res://props/street/ scene) anywhere in the arena -- Props, Park,
## Rim dressing, lot cars -- and every L_WALL body under Streets (lamps, signal poles), the
## fairness checks still pass: the farthest-spawn pairs (and opposite pairs where the arena checks
## them), the picked zone pair, every marker played and its zone pairs genuinely blocked. Rim CSG
## buildings stay solid (they are buildings). Collision is restored afterwards.
func _check_fairness_without_props(arena: Node, streets: CityStreets, tag_spots: Array[Vector3], team_zones: Array[Vector3], spawn_points: Array[Vector3], min_zone_dist: float, blocked_opposites: bool, rooftop_group: String, size_name: String) -> void:
	var saved: Array[Array] = []
	for prop: Node in arena.find_children("*", "Node3D", true, false):
		if not String(prop.scene_file_path).begins_with(PROP_DIR):
			continue
		for c: Node in prop.find_children("*", "CollisionObject3D", true, false):
			saved.append([c, (c as CollisionObject3D).collision_layer])
	for c: Node in streets.find_children("*", "CollisionObject3D", true, false):
		if ((c as CollisionObject3D).collision_layer & (Motor.WALLS | Motor.L_SHOT)) != 0:
			saved.append([c, (c as CollisionObject3D).collision_layer])
	_check(not saved.is_empty(), "%s: props and street poles to switch off for the fairness re-run (%d bodies)" % [size_name, saved.size()])
	for pair: Array in saved:
		(pair[0] as CollisionObject3D).collision_layer = 0
	await get_tree().physics_frame
	await get_tree().physics_frame
	var tag: String = "%s [props off]" % size_name
	if blocked_opposites:
		_check_opposite_spawns_blocked(arena, spawn_points, tag)  # includes the farthest pairs
	else:
		_check_farthest_spawns_blocked(arena, spawn_points, tag)
	var tuning: TagTuning = load(SHIPPED_TAG_TUNING) as TagTuning
	var ts: TagSpawns = TagSpawns.new(tuning, tag_spots, team_zones, min_zone_dist)
	var r: Dictionary = ts.pick_round(arena.get_world_3d().direct_space_state)
	var picked: Array = r["zones"]
	_check(picked.size() == 2 and team_zones[picked[0]].distance_to(team_zones[picked[1]]) >= min_zone_dist, "%s: pick_round returns two zones >= %.1f m apart (%s)" % [tag, min_zone_dist, r])
	_check_every_marker_played(arena, tag_spots, team_zones, min_zone_dist, rooftop_group, tag)
	for pair: Array in saved:
		(pair[0] as CollisionObject3D).collision_layer = pair[1] as int
	await get_tree().physics_frame
