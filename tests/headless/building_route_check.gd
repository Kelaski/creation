extends MoveTestBase
## Route walk: a real player (sprint, mantle, no abilities) follows a Building's stair route,
## then its roof exit where it has one: each leg cut into sub-points SUB_STEP apart along the
## straight line between waypoints (a flight rises along it), steered at the sub-point CARROT
## ahead, walked slower into a sharp turn, and jumping only when a probe finds a ledge ahead that
## needs it (never on a timer). Every walk runs from each START_OFFSETS start (the nominal one and
## +-0.2 m in X and Z). Run on every roster building of the real small arena, on the test block
## (and turned copies), plus a sabotaged copy (its upper floor removed) whose walk must fail from
## every start. Task CC adds the school's floor-3 stair link walk (floor 2 up flight 2, through the
## door gap in WallStair and ClassA2, into the floor-3 corridor and back down) and the solid
## clutter walks (a player walking at the school's water tank, the arcade's roof AC and the north
## house's chimney is stopped in front of each).
##   tests/tools/run_headless.sh building_route_check

## Physics frames per second while walking: every walk from five starts is a lot of ticks. A tick
## is still one DT of movement (netfox's physics_factor scales move_and_slide's shorter step back
## up, as in a match ticking off the physics rate), only more of them run each real second.
const PHYSICS_HZ: int = 240
const BLOCK_SCENE: PackedScene = preload("res://props/buildings/test_block.tscn")
const LEG_SECONDS: float = 6.0
## A waypoint counts as reached within this horizontal distance and this height difference.
const REACH_XZ: float = 1.2
const REACH_Y: float = 1.0
## The walk starts this far in front of Stair0 (a decay route: on its first marker), moved by each
## of these (world X / Z) in turn: every walk must pass from all of them.
const START_BACK: float = 3.0
const START_OFFSETS: Array[Vector3] = [Vector3.ZERO, Vector3(0.2, 0, 0), Vector3(-0.2, 0, 0), Vector3(0, 0, 0.2), Vector3(0, 0, -0.2)]
## The path follower: sub-points this far apart along each leg; one counts as passed within
## PASS_XZ of it, or once you are past it along the leg, either way within PASS_Y of its height
## (so walking under a flight never counts as climbing it), or up to PASS_ABOVE above it (standing
## on something the route runs past, like a parked car's hood the ledge probe jumped onto: you
## just step off it); steer at the sub-point CARROT past the first one not passed.
const SUB_STEP: float = 0.5
const PASS_XZ: float = 0.6
const PASS_Y: float = 1.2
const PASS_ABOVE: float = 2.0
const CARROT: int = 2
## Into a turn sharper than TURN_DEG at a leg's end, the last TURN_SLOW_XZ m are walked with the
## stick at TURN_INPUT (about 3 m/s): a sprint would carry you meters past a stair's foot. The
## stick also eases to TURN_INPUT while you run faster than STEER_SLOW_SPEED more than
## STEER_SLOW_DEG off the way to the carrot (a sprint turns wide).
const TURN_DEG: float = 20.0
const STEER_SLOW_DEG: float = 30.0
const STEER_SLOW_SPEED: float = 3.5
const TURN_SLOW_XZ: float = 3.5
const TURN_INPUT: float = 0.4
## The ledge probe: rays at PROBE_HEIGHTS above your feet (a low lip, a knee-high ledge) find a face
## within PROBE_REACH past your capsule; a ray down just beyond it finds the top. A top between
## LEDGE_MIN and LEDGE_MAX above your feet needs a jump, held until you land again (so it
## mantles); lower you walk over, higher no jump reaches.
const PROBE_HEIGHTS: Array[float] = [0.05, 0.4]
const PROBE_REACH: float = 0.6
const LEDGE_MIN: float = 0.05
const LEDGE_MAX: float = 2.0
## Faces a path can meet (players, the sky barrier and the border ring are not ledges).
const PROBE_MASK: int = Motor.L_FLOOR | Motor.L_WALL | Motor.L_DOOR | Motor.L_SOLID
## Rotated copies of the block (degrees about Y) that must walk too: small's buildings turn by 90.
const YAWS: Array[float] = [90.0, 180.0, 270.0]
## The real small arena is walked too, set this far off so the test arena's own geometry at the
## origin is out of the way (the walk works in world positions).
const SMALL_ARENA: String = "res://maps/arena_small_01.tscn"
const ARENA_OFFSET: Vector3 = Vector3(0.0, 0.0, 300.0)
const MEDIUM_ARENA: String = "res://maps/arena_medium_01.tscn"
const LARGE_ARENA: String = "res://maps/arena_large_01.tscn"
## The bungalow's west wall is at x 18 (walls and eaves 3 m); the climb starts 1.4 m out from it.
const BUNGALOW_CLIMB_FROM: Vector3 = Vector3(16.6, 0.05, -20.0)
const BUNGALOW_EAVE: float = 3.0
const CLIMB_SECONDS: float = 4.0
## The north house's decay route markers (Rubble0 on the sidewalk at the ramp foot ... the last on
## floor 2) and its floor-2 height.
const RUBBLE_PREFIX: String = "Rubble"
const HOUSE_FLOOR2: float = 4.0
const SETTLE_SECONDS: float = 0.5


## True when p is inside one of the convex outlines.
func _in_parts(p: Vector2, parts: Array[PackedVector2Array]) -> bool:
	for part: PackedVector2Array in parts:
		if Geometry2D.is_point_in_polygon(p, part):
			return true
	return false


func _ready() -> void:
	Engine.physics_ticks_per_second = PHYSICS_HZ
	await _setup(420.0)
	# CHECK_ARENAS=large (or small,medium) walks only those arenas: a faster loop while building.
	var only: PackedStringArray = OS.get_environment("CHECK_ARENAS").split(",", false)
	if only.is_empty() or "small" in only:
		await _walk_small_arena()
	if only.is_empty() or "medium" in only:
		await _walk_arena_routes(MEDIUM_ARENA, "medium", 10)
	if only.is_empty() or "large" in only:
		await _walk_arena_routes(LARGE_ARENA, "large", 15)
	if not only.is_empty():
		_finish()
		return
	var b: Building = BLOCK_SCENE.instantiate() as Building
	b.position = Vector3(60.0, 0.0, 60.0)
	var group: Node3D = Node3D.new()
	group.name = "Buildings"
	add_child(group)
	group.add_child(b)
	await get_tree().physics_frame
	await get_tree().physics_frame
	for off: Vector3 in START_OFFSETS:
		var result: String = await walk_arena(self, off)
		_check(result == "", "test_block from start %s: the whole route walks (%s)" % [off, result])
	for i: int in YAWS.size():
		var turned: Building = BLOCK_SCENE.instantiate() as Building
		turned.position = Vector3(60.0, 0.0, -60.0 + 25.0 * i)
		turned.rotation_degrees.y = YAWS[i]
		group.add_child(turned)
		await get_tree().physics_frame
		await get_tree().physics_frame
		for off: Vector3 in START_OFFSETS:
			var r: String = await walk_building(turned, off)
			_check(r == "", "test_block turned %d deg from start %s: the whole route walks (%s)" % [int(YAWS[i]), off, r])
		turned.queue_free()
		await get_tree().physics_frame
	# The negative: take away the upper floor, and the walk must report a leg it could not make.
	var broken: Building = BLOCK_SCENE.instantiate() as Building
	broken.position = Vector3(-60.0, 0.0, 60.0)
	add_child(broken)
	await get_tree().physics_frame
	for n: Node in broken.find_children("Floor*", "StaticBody3D", true, false):
		(n as StaticBody3D).collision_layer = 0
	for n: Node in broken.find_children("Roof*", "StaticBody3D", true, false):
		(n as StaticBody3D).collision_layer = 0
	await get_tree().physics_frame
	for off: Vector3 in START_OFFSETS:
		var bad: String = await walk_building(broken, off)
		_check(bad != "", "a block with no upper floor fails its walk from start %s (%s)" % [off, bad])
	_finish()


## Every roster building of another arena (medium, large) walks its stair route
## and, where it has one, on to its roof exit, from every start.
func _walk_arena_routes(path: String, size_name: String, expect: int) -> void:
	var arena: Node3D = (load(path) as PackedScene).instantiate() as Node3D
	arena.position = ARENA_OFFSET
	DoorSystem.strip(arena)
	add_child(arena)
	await get_tree().physics_frame
	await get_tree().physics_frame
	var group: Node = arena.get_node_or_null(^"Buildings")
	var walked: int = 0
	for c: Node in group.get_children() if group != null else []:
		if c is Building:
			for off: Vector3 in START_OFFSETS:
				var r: String = await walk_building(c as Building, off)
				_check(r == "", "%s arena %s from start %s: the whole route walks (%s)" % [size_name, c.name, off, r])
			walked += 1
	_check(walked == expect, "%s arena: walked its %d roster buildings (%d)" % [size_name, expect, walked])
	arena.queue_free()
	await get_tree().physics_frame


## Every roster building of the real small arena walks its route (streets, props and furniture in
## place), each one checked in its own line.
func _walk_small_arena() -> void:
	var arena: Node3D = (load(SMALL_ARENA) as PackedScene).instantiate() as Node3D
	arena.position = ARENA_OFFSET
	DoorSystem.strip(arena)  # doors open for players (door_check); these walks test the rest
	add_child(arena)
	await get_tree().physics_frame
	await get_tree().physics_frame
	var group: Node = arena.get_node_or_null(^"Buildings")
	var walked: int = 0
	for c: Node in group.get_children() if group != null else []:
		if c is Building:
			for off: Vector3 in START_OFFSETS:
				var r: String = await walk_building(c as Building, off)
				_check(r == "", "small arena %s from start %s: the whole route walks (%s)" % [c.name, off, r])
			walked += 1
	_check(walked == 6, "small arena: walked its 6 roster buildings (%d)" % walked)
	# One-floor roofs are mantle-reachable on purpose (ruling R1): from the alley west of the
	# bungalow, a jump and a mantle (no abilities) put a player on its roof.
	var bungalow: Building = arena.get_node_or_null(^"Buildings/Bungalow") as Building
	if bungalow != null:
		var top: float = await climb_onto(ARENA_OFFSET + BUNGALOW_CLIMB_FROM, -PI / 2.0)
		_check(top >= BUNGALOW_EAVE - 0.2, "small arena Bungalow: a jump and a mantle from the west alley reach its roof (standing at y=%.2f, eave %.1f)" % [top, BUNGALOW_EAVE])
	# The collapsed-garage decay route (ruling R13): from the sidewalk at the ramp foot, up the
	# slumped roof slab and the rubble, through the open floor-2 window, standing on floor 2.
	var house: Building = arena.get_node_or_null(^"Buildings/HouseNorth") as Building
	_check(house != null, "small arena has Buildings/HouseNorth")
	if house != null:
		for off: Vector3 in START_OFFSETS:
			var r: String = await walk_markers(house, RUBBLE_PREFIX, off)
			# Let go of the keys and come to rest where the walk ended.
			for t: int in int(SETTLE_SECONDS / DT):
				_set_input(Vector2.ZERO, 0.0, false, false)
				await _step()
			var on_floor2: bool = _p.is_on_floor() and absf(_p.global_position.y - (house.global_position.y + HOUSE_FLOOR2)) <= 0.2
			var inside: bool = _in_parts(Vector2(_p.global_position.x, _p.global_position.z), house.footprint_parts())
			_check(r == "" and on_floor2 and inside, "small arena HouseNorth from start %s: the garage rubble ramp walks from the street through the floor-2 window onto floor 2 (%s; player at %s, on floor %s, inside %s)" % [off, r, _p.global_position, _p.is_on_floor(), inside])
		_check_rubble_perches(arena, house)
	await _walk_school_floor3(arena)
	await _walk_school_floor2_pocket(arena)
	await _check_clutter_blocks(arena)
	arena.queue_free()
	await get_tree().physics_frame


## The school's floor-3 stair link (task CC): flight 2 tops out in the stairwell's south pocket,
## and a door gap in WallStair opens it into ClassA2, whose corridor door leads on. A player walks
## from floor 2 (the foot of flight 2, Stair3) up the flight, through the gap and the classroom, to
## the floor-3 corridor, and back down the same way to floor 2. Points in the arena's own frame
## (school.py world coordinates).
const FLOOR3_UP: Array[Vector3] = [
	Vector3(2.3, 8.0, 1.6), Vector3(3.0, 8.0, 1.15), Vector3(4.4, 8.0, 1.15), Vector3(6.1, 8.0, 6.2), Vector3(6.1, 8.0, 8.5),
]
const FLOOR3_DOWN: Array[Vector3] = [
	Vector3(6.1, 8.0, 6.2), Vector3(4.4, 8.0, 1.15), Vector3(3.0, 8.0, 1.15), Vector3(2.3, 8.0, 1.6), Vector3(2.3, 4.0, 8.8),
]
## The floor-3 corridor (x, z, in the arena frame) and floor 3's height.
const FLOOR3_CORRIDOR: Rect2 = Rect2(3.3, 7.3, 15.4, 2.4)
const FLOOR3_Y: float = 8.0
const FLOOR2_Y: float = 4.0


func _walk_school_floor3(arena: Node3D) -> void:
	var school: Building = arena.get_node_or_null(^"Buildings/School") as Building
	_check(school != null, "small arena has Buildings/School")
	if school == null:
		return
	var foot: Node3D = school.find_child("Stair3", true, false) as Node3D
	_check(foot != null, "small arena School has its Stair3 marker (the foot of flight 2)")
	if foot == null:
		return
	for off: Vector3 in START_OFFSETS:
		await _place(foot.global_position + off + Vector3(0.0, 0.05, 0.0))
		var up: Array[Vector3] = []
		for p: Vector3 in FLOOR3_UP:
			up.append(arena.to_global(p))
		var r: String = await walk_legs(up, up.size(), "Floor3Up")
		var here: Vector3 = arena.to_local(_p.global_position)
		var in_corridor: bool = FLOOR3_CORRIDOR.has_point(Vector2(here.x, here.z)) and absf(here.y - FLOOR3_Y) <= 0.2
		_check(r == "" and in_corridor, "small arena School from start %s: walks from floor 2 up flight 2, through the stair link and ClassA2 into the floor-3 corridor (%s; at %s)" % [off, r, here])
		var down: Array[Vector3] = []
		for p: Vector3 in FLOOR3_DOWN:
			down.append(arena.to_global(p))
		var r2: String = await walk_legs(down, down.size(), "Floor3Down")
		for t: int in int(SETTLE_SECONDS / DT):
			_set_input(Vector2.ZERO, 0.0, false, false)
			await _step()
		var back: Vector3 = arena.to_local(_p.global_position)
		_check(r2 == "" and absf(back.y - FLOOR2_Y) <= 0.2, "small arena School from start %s: walks back from the floor-3 corridor down to floor 2 (%s; at %s)" % [off, r2, back])


## The school's floor-2 link: the pocket under flight 2's top landing (stairwell south end, walled in
## by WallStair, flight 2's wedge and flight 1's hole) opens east through the same door gap in
## WallStair one storey down (school.py LINK2) into ClassA1. A player walks from the foot of flight 2
## (Stair3) along the floor-2 corridor, through ClassA1's door and the gap into the pocket, and back
## out the same way to the corridor. Points in the arena's own frame (school.py world coordinates).
const POCKET2_IN: Array[Vector3] = [
	Vector3(4.0, 4.0, 8.5), Vector3(6.1, 4.0, 8.5), Vector3(6.1, 4.0, 6.2), Vector3(4.4, 4.0, 1.15), Vector3(3.0, 4.0, 1.15), Vector3(1.0, 4.0, 1.15),
]
const POCKET2_OUT: Array[Vector3] = [
	Vector3(3.0, 4.0, 1.15), Vector3(4.4, 4.0, 1.15), Vector3(6.1, 4.0, 6.2), Vector3(6.1, 4.0, 8.5),
]
## Floor 2's pocket (x, z, in the arena frame: south of flight 1's hole, west of WallStair).
const POCKET2: Rect2 = Rect2(-0.7, 0.3, 4.0, 2.0)


func _walk_school_floor2_pocket(arena: Node3D) -> void:
	var school: Building = arena.get_node_or_null(^"Buildings/School") as Building
	if school == null:
		return
	var foot: Node3D = school.find_child("Stair3", true, false) as Node3D
	if foot == null:
		return
	for off: Vector3 in START_OFFSETS:
		await _place(foot.global_position + off + Vector3(0.0, 0.05, 0.0))
		var legs_in: Array[Vector3] = []
		for p: Vector3 in POCKET2_IN:
			legs_in.append(arena.to_global(p))
		var r: String = await walk_legs(legs_in, legs_in.size(), "Pocket2In")
		var here: Vector3 = arena.to_local(_p.global_position)
		var in_pocket: bool = POCKET2.has_point(Vector2(here.x, here.z)) and absf(here.y - FLOOR2_Y) <= 0.2
		_check(r == "" and in_pocket, "small arena School from start %s: walks from the floor-2 corridor through ClassA1 and the floor-2 link into the stairwell pocket (%s; at %s)" % [off, r, here])
		var legs_out: Array[Vector3] = []
		for p: Vector3 in POCKET2_OUT:
			legs_out.append(arena.to_global(p))
		var r2: String = await walk_legs(legs_out, legs_out.size(), "Pocket2Out")
		for t: int in int(SETTLE_SECONDS / DT):
			_set_input(Vector2.ZERO, 0.0, false, false)
			await _step()
		var back: Vector3 = arena.to_local(_p.global_position)
		var in_corridor: bool = FLOOR3_CORRIDOR.has_point(Vector2(back.x, back.z)) and absf(back.y - FLOOR2_Y) <= 0.2
		_check(r2 == "" and in_corridor, "small arena School from start %s: walks back out of the floor-2 pocket to the floor-2 corridor (%s; at %s)" % [off, r2, back])


## Solid clutter (task CC): a player walking straight at a roof piece is stopped in front of it.
## Each case: building, start and piece center (arena frame; the start's y is found by a ray down),
## walk direction, and the piece's half depth along it. Stopped = the player's furthest progress
## past the center along the walk stays short of the near face (-half_depth) over CLUTTER_WALK s.
const CLUTTER_WALK: float = 3.0
const CLUTTER_CASES: Array[Array] = [
	["School water tank (gym roof)", Vector3(14.6, 0.0, 11.3), Vector3(17.9, 0.0, 11.3), Vector3(1, 0, 0), 0.62],
	["Arcade roof AC", Vector3(24.0, 0.0, 7.6), Vector3(24.0, 0.0, 11.0), Vector3(0, 0, 1), 0.6],
	# (Q3: from x 5.3, z 29.3: x 6.6 is in the fallen corner's roof hole, and the vent stack stands at
	# z 28.45.)
	["HouseNorth chimney (pitched roof)", Vector3(5.3, 0.0, 29.3), Vector3(4.0, 0.0, 29.3), Vector3(-1, 0, 0), 0.48],
]


func _check_clutter_blocks(arena: Node3D) -> void:
	# The negative first: with the clutter bodies' collision off (as before task CC), each walk
	# must go through the piece; then with it on, each must be stopped.
	var bodies: Array[Node] = arena.find_children("*ClutterCol_*", "StaticBody3D", true, false)
	var layers: Array[int] = []
	for n: Node in bodies:
		layers.append((n as StaticBody3D).collision_layer)
		(n as StaticBody3D).collision_layer = 0
	await get_tree().physics_frame
	await _walk_clutter_cases(arena, false)
	for i: int in bodies.size():
		(bodies[i] as StaticBody3D).collision_layer = layers[i]
	await get_tree().physics_frame
	await _walk_clutter_cases(arena, true)


func _walk_clutter_cases(arena: Node3D, solid: bool) -> void:
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	for c: Array in CLUTTER_CASES:
		var start: Vector3 = arena.to_global(c[1] as Vector3)
		var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(start + Vector3(0, 30.0, 0), start - Vector3(0, 1.0, 0), Motor.MASK_FULL))
		_check(not hit.is_empty(), "%s: the start has a roof under it" % c[0])
		if hit.is_empty():
			continue
		await _place((hit["position"] as Vector3) + Vector3(0, 0.05, 0))
		var center: Vector3 = arena.to_global(c[2] as Vector3)
		var dir: Vector3 = c[3] as Vector3
		var yaw: float = atan2(-dir.x, -dir.z)
		var best: float = -INF
		for t: int in int(CLUTTER_WALK / DT):
			_set_input(Vector2(0, -1), yaw)
			await _step()
			best = maxf(best, (_p.global_position - center).dot(dir))
		var half: float = float(c[4])
		if solid:
			_check(best < -half, "%s: walking into it stops the player (furthest %.2f m past its center, near face at -%.2f)" % [c[0], best, half])
		else:
			_check(best > -half + 0.3, "%s, its collision off (the negative): the player walks into it (furthest %.2f m past its center, near face at -%.2f)" % [c[0], best, half])


## The garage's walkable rubble (bodies named FloorRubble*) is a new perch: from a standing eye
## (PERCH_EYE) over every point of it higher than PERCH_MIN_HEIGHT (sampled every PERCH_SAMPLE m
## from straight above), no line to a Spawns marker within PERCH_SPAWN_RADIUS (0.9 m and 1.6 m over
## it) is clear (the rim boards' 20 m rule, arena_contract_check). The ramp's first 2 m rise beside
## the sidewalk is street level: it sees what the sidewalk sees (SpawnD across the road).
## Checked against a sabotaged copy: with WallGarageE's collision off, the heap top sees SpawnA.
const PERCH_EYE: float = 1.6
const PERCH_MIN_HEIGHT: float = 2.0
const PERCH_SAMPLE: float = 0.3
const PERCH_SPAWN_RADIUS: float = 20.0
## The garage's x/z box in the house's own frame (house_north.py, world minus the origin (4, 0, 29)).
const GARAGE_BOX: Rect2 = Rect2(-4.8, 1.0, 9.0, 5.0)


func _check_rubble_perches(arena: Node, house: Building) -> void:
	var space: PhysicsDirectSpaceState3D = house.get_world_3d().direct_space_state
	var points: Array[Vector3] = []
	var x: float = GARAGE_BOX.position.x
	while x <= GARAGE_BOX.end.x:
		var z: float = GARAGE_BOX.position.y
		while z <= GARAGE_BOX.end.y:
			var top: Vector3 = house.to_global(Vector3(x, 20.0, z))
			var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(top, top - Vector3(0, 20.0, 0), Motor.MASK_FULL))
			if not hit.is_empty() and String((hit["collider"] as Node).name).begins_with("FloorRubble"):
				var p: Vector3 = hit["position"] as Vector3
				if p.y - house.global_position.y > PERCH_MIN_HEIGHT:
					points.append(p)
			z += PERCH_SAMPLE
		x += PERCH_SAMPLE
	_check(points.size() > 20, "small arena HouseNorth: the rubble has perch points to test (%d)" % points.size())
	var seen: Array[String] = []
	for s: Node in arena.get_node(^"Spawns").get_children():
		var sp: Vector3 = (s as Node3D).global_position
		for p: Vector3 in points:
			if Vector2(p.x - sp.x, p.z - sp.z).length() > PERCH_SPAWN_RADIUS:
				continue
			if _sees(space, p, sp):
				seen.append("%s from %s" % [s.name, p])
				break
	_check(seen.is_empty(), "small arena HouseNorth: no perch on the garage rubble sees a spawn within %.0f m (%s)" % [PERCH_SPAWN_RADIUS, ", ".join(seen)])


## True when a standing eye over `from` has a clear line to 0.9 m or 1.6 m over `spawn`.
func _sees(space: PhysicsDirectSpaceState3D, from: Vector3, spawn: Vector3) -> bool:
	for h: float in [0.9, 1.6]:
		if space.intersect_ray(PhysicsRayQueryParameters3D.create(from + Vector3(0, PERCH_EYE, 0), spawn + Vector3(0, h, 0), Combat.MASK_WALLS)).is_empty():
			return true
	return false


## Runs at a wall from `start` facing `yaw`, jump held (pressed every CLIMB_JUMP_EVERY ticks),
## for CLIMB_SECONDS; the highest height the player stood on. (A climb, not a route walk.)
const CLIMB_JUMP_EVERY: int = 20


func climb_onto(start: Vector3, yaw: float) -> float:
	await _place(start)
	var best: float = -INF
	for t: int in int(CLIMB_SECONDS / DT):
		var press: bool = t % CLIMB_JUMP_EVERY == 0
		_set_input(Vector2(0, -1), yaw, press, true)
		await _step()
		if _p.is_on_floor():
			best = maxf(best, _p.global_position.y)
	return best


## Walks every Building under root's Buildings node from start offset `off`; "" when all walk,
## otherwise the first failure.
func walk_arena(root: Node, off: Vector3 = Vector3.ZERO) -> String:
	var group: Node = root.get_node_or_null(^"Buildings")
	if group == null:
		return "no Buildings node"
	var walked: int = 0
	for c: Node in group.get_children():
		if c is Building:
			var r: String = await walk_building(c as Building, off)
			if r != "":
				return "%s: %s" % [c.name, r]
			walked += 1
	return "" if walked > 0 else "no Building nodes"


## Walks b's stair route in order, then its roof exit, from START_BACK short of Stair0 moved by
## `off`. "" when every leg is reached within LEG_SECONDS, otherwise the first leg that was not.
func walk_building(b: Building, off: Vector3 = Vector3.ZERO) -> String:
	var route: PackedVector3Array = b.stair_route()
	if route.is_empty():
		return "no stair route"
	var legs: Array[Vector3] = []
	legs.append_array(route)
	var exit: Vector3 = b.roof_exit()
	if exit != Vector3.INF:
		legs.append(exit)
	# Start in the street, START_BACK short of Stair0 on the side away from Stair1 (the building's
	# own front, whatever its yaw), facing it.
	var back: Vector3 = route[0] - route[1] if route.size() > 1 else -b.global_basis.z
	back.y = 0.0
	back = back.normalized()
	await _place(route[0] + back * START_BACK + off + Vector3(0.0, 0.05, 0.0))
	return await walk_legs(legs, route.size(), "Stair")


## Walks a Building's decay route: the markers <prefix>0..N in order (stops at the first gap),
## starting on Marker 0 moved by `off`. "" when every leg is reached within LEG_SECONDS.
func walk_markers(b: Building, prefix: String, off: Vector3 = Vector3.ZERO) -> String:
	var legs: Array[Vector3] = []
	while true:
		var m: Node3D = b.find_child("%s%d" % [prefix, legs.size()], true, false) as Node3D
		if m == null:
			break
		legs.append(m.global_position)
	if legs.size() < 2:
		return "fewer than two %s markers (%d)" % [prefix, legs.size()]
	await _place(legs[0] + off + Vector3(0.0, 0.05, 0.0))
	return await walk_legs(legs, legs.size(), prefix)


## Follows the legs in turn (the header: sub-points, carrot, slowing into sharp turns, the ledge
## probe; sprint, no abilities). Legs past `named` are the roof exit. "" or the first leg not
## reached within LEG_SECONDS.
func walk_legs(legs: Array[Vector3], named: int, prefix: String) -> String:
	for i: int in legs.size():
		var target: Vector3 = legs[i]
		var from: Vector3 = legs[i - 1] if i > 0 else _p.global_position
		var pts: PackedVector3Array = _sub_points(from, target)
		var slow_in: bool = i + 1 < legs.size() and _turn_deg(from, target, legs[i + 1]) > TURN_DEG
		var k: int = 1
		var reached: bool = false
		var climbing: bool = false  # jumped at a ledge: jump stays held (a mantle) until you land
		for t: int in int(LEG_SECONDS / DT):
			var here: Vector3 = _p.global_position
			var to: Vector2 = Vector2(target.x - here.x, target.z - here.z)
			if to.length() <= REACH_XZ and absf(here.y - target.y) <= REACH_Y:
				reached = true
				break
			while k < pts.size() - 1 and _passed(pts, k, here):
				k += 1
			var aim: Vector3 = pts[mini(k + CARROT - 1, pts.size() - 1)]
			var dir: Vector2 = Vector2(aim.x - here.x, aim.z - here.z)
			if dir.length() < 0.05:
				dir = to
			var hv: Vector2 = Vector2(_p.velocity.x, _p.velocity.z)
			var off_line: bool = hv.length() > STEER_SLOW_SPEED and rad_to_deg(absf(hv.angle_to(dir))) > STEER_SLOW_DEG
			var stick: float = TURN_INPUT if (slow_in and to.length() < TURN_SLOW_XZ) or off_line else 1.0
			var on_floor: bool = _p.motor.contact_floor
			var ledge: bool = _ledge_ahead(Vector3(dir.x, 0.0, dir.y).normalized())
			var press: bool = ledge and on_floor
			if press:
				climbing = true
			elif on_floor:
				climbing = false
			_set_input(Vector2(0, -stick), atan2(-dir.x, -dir.y), press, press or climbing)
			await _step()
		if not reached:
			var label: String = "%s%d" % [prefix, i] if i < named else "roof exit"
			return "leg to %s %s not reached in %.0f s (player at %s)" % [label, target, LEG_SECONDS, _p.global_position]
	return ""


## Points from a to b (both included) about SUB_STEP apart along the straight line, y too (a
## flight rises along it).
func _sub_points(a: Vector3, b: Vector3) -> PackedVector3Array:
	var n: int = maxi(1, ceili(Vector2(b.x - a.x, b.z - a.z).length() / SUB_STEP))
	var out: PackedVector3Array = []
	for j: int in n + 1:
		out.append(a.lerp(b, float(j) / float(n)))
	return out


## Sub-point k (not the last) is passed from `here`: within PASS_XZ of it or past it along the
## leg, and no more than PASS_Y below it or PASS_ABOVE above it.
func _passed(pts: PackedVector3Array, k: int, here: Vector3) -> bool:
	var p: Vector3 = pts[k]
	if p.y - here.y > PASS_Y or here.y - p.y > PASS_ABOVE:
		return false
	var d: Vector2 = Vector2(here.x - p.x, here.z - p.z)
	if d.length() <= PASS_XZ:
		return true
	var seg: Vector2 = Vector2(pts[k + 1].x - p.x, pts[k + 1].z - p.z)
	return seg.length() > 0.001 and d.dot(seg) > 0.0


## How sharply (degrees, seen from above) the route turns at b, from a -> b onto b -> c.
func _turn_deg(a: Vector3, b: Vector3, c: Vector3) -> float:
	var u: Vector2 = Vector2(b.x - a.x, b.z - a.z)
	var v: Vector2 = Vector2(c.x - b.x, c.z - b.z)
	if u.length() < 0.01 or v.length() < 0.01:
		return 0.0
	return rad_to_deg(absf(u.angle_to(v)))


## A ledge just ahead along `dir` that needs a jump: a near-vertical face at knee height within
## PROBE_REACH past the capsule, with a walkable top LEDGE_MIN..LEDGE_MAX above your feet.
func _ledge_ahead(dir: Vector3) -> bool:
	if dir == Vector3.ZERO:
		return false
	var space: PhysicsDirectSpaceState3D = _p.get_world_3d().direct_space_state
	var feet: Vector3 = _p.global_position
	for low: float in PROBE_HEIGHTS:
		var from: Vector3 = feet + Vector3(0, low, 0)
		var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(from, from + dir * (_p.motor.tuning.radius + PROBE_REACH), PROBE_MASK, [_p.get_rid()]))
		if hit.is_empty() or absf((hit["normal"] as Vector3).y) >= 0.7:
			continue
		var over: Vector3 = (hit["position"] as Vector3) + dir * 0.2
		var top: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(over.x, feet.y + LEDGE_MAX + 0.2, over.z), Vector3(over.x, feet.y, over.z), PROBE_MASK, [_p.get_rid()]))
		if top.is_empty() or (top["normal"] as Vector3).y < 0.7:
			continue
		var h: float = (top["position"] as Vector3).y - feet.y
		if h >= LEDGE_MIN and h <= LEDGE_MAX:
			return true
	return false
