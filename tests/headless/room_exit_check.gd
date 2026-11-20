extends "res://tests/headless/building_route_check.gd"
## Walk-out check (small-arena buildings, Task 5 onward): with the real furniture in place, a player
## can walk out of every room of the detailed buildings to the street, and no furniture boxes a
## player in or blocks a room's only door.
## Each building gets a graph of standing spots: every CELL m over its footprint (and OUTSIDE m
## round it), rays down find every surface a player could stand on (floors, stairs, the street,
## furniture tops) -- a spot when the surface is flat enough and a player capsule (lifted LIFT, so
## a low lip is stepped over) fits on it. Neighbouring spots connect when within STEP of height
## (walking, both ways; diagonals only round clear corners) or by a drop (one way, down, when the
## capsule fits over the lower spot at the upper spot's height). No climbing: no jumps, mantles or
## abilities. A surface with another body flush on top (a wall top under a slab) is no spot. The
## graph is flooded backwards from the building's street marker (Stair0), cheapest first (a drop
## costs DROP_COST spots, so the path out takes stairs where there are some; the school's floor-3
## corridor and classrooms have none down, as Task 3 built them: a drop through a stair hole or the
## collapsed floor, or the windows onto the gym roof); every
## spot of every room (ROOMS: a storey and a rect) must be reached -- one that is not is boxed in --
## then a real player (the movement code, building_route_check's test player) walks from the
## room's middle along the flood's path, spot by spot, out to the street.
## The negative: a bank of lockers pushed against classroom A0's only door must leave that room
## reported boxed in.
##   tests/tools/run_headless.sh room_exit_check

const CELL: float = 0.25
const STEP: float = 0.35
const LIFT: float = 0.3
## A room's spots are the ones within BAND of its storey.
const BAND: float = 0.45
const OUTSIDE: float = 2.5
const MIN_CELLS: int = 8
const MAX_LAYERS: int = 8
const SEAM_DODGE: float = 0.013
## A drop costs as much as walking this many spots: stairs win wherever there are some.
const DROP_COST: int = 60
## The walk out follows the flood's path spot by spot at FOLLOW_STICK (a walk, so it never
## overshoots a doorway), aiming FOLLOW_AHEAD spots on (walking off a drop's edge the path's way); a spot counts as
## passed within PASS_NEAR; no progress for STUCK_SECONDS fails it.
const FOLLOW_AHEAD: int = 2
const FOLLOW_STICK: float = 0.6
const PASS_NEAR: float = 0.45
const STUCK_SECONDS: float = 3.0
## After a drop the walk picks the path up at its nearest spot within this (the landing scatters).
const DROP_PICKUP: float = 1.5
const WALK_SECONDS: float = 90.0
const MASK_GROUND: int = Motor.L_FLOOR | Motor.L_WALL | Motor.L_SOLID
const MASK_BODY: int = Motor.L_FLOOR | Motor.L_WALL | Motor.L_DOOR | Motor.L_SOLID
const LOCKERS: PackedScene = preload("res://props/interior/lockers.tscn")

## Building name -> {bounds: Rect2 (local x, z), top: highest storey + 1 m, rooms: [[name, storey y,
## Rect2 (local x, z)], ...]}. Local = the building's own frame (school origin (9, 0, 10), library
## (7, 0, -27.2), as in school.py / library.py).
const ROOMS: Dictionary = {
	"School": {
		"bounds": Rect2(-10.0, -10.0, 20.0, 20.0),
		"top": 13.5,
		"rooms": [
			["ClassA0", 0.0, Rect2(-5.4, -9.7, 5.0, 6.7)], ["ClassB0", 0.0, Rect2(-0.1, -9.7, 4.7, 6.7)], ["ClassC0", 0.0, Rect2(4.9, -9.7, 4.8, 6.7)],
			["Corridor0", 0.0, Rect2(-5.7, -2.7, 15.4, 2.4)], ["Stairwell0", 0.0, Rect2(-9.7, -9.7, 4.0, 9.4)], ["Gym", 0.0, Rect2(0.3, 0.0, 9.4, 9.7)],
			["ClassA1", 4.0, Rect2(-5.4, -9.7, 5.0, 6.7)], ["ClassB1", 4.0, Rect2(-0.1, -9.7, 4.7, 6.7)], ["ClassC1", 4.0, Rect2(4.9, -9.7, 4.8, 6.7)],
			["Corridor1", 4.0, Rect2(-5.7, -2.7, 15.4, 2.4)], ["Stairwell1", 4.0, Rect2(-9.7, -9.7, 4.0, 9.4)],
			["ClassA2", 8.0, Rect2(-5.4, -9.7, 5.0, 6.7)], ["ClassB2", 8.0, Rect2(-0.1, -9.7, 4.7, 6.7)], ["ClassC2", 8.0, Rect2(4.9, -9.7, 4.8, 6.7)],
			["Corridor2", 8.0, Rect2(-5.7, -2.7, 15.4, 2.4)], ["Stairwell2", 8.0, Rect2(-9.7, -9.7, 4.0, 9.4)],
		],
	},
	"Library": {
		"bounds": Rect2(-8.0, -7.0, 16.0, 14.0),
		"top": 9.5,
		"rooms": [["Hall", 0.0, Rect2(-7.7, -6.7, 15.4, 13.4)], ["Gallery", 4.0, Rect2(-7.7, -6.7, 15.4, 13.4)]],
	},
}
const EXIT_MARKER: String = "Stair0"
## The negative: lockers flat against classroom A0's door (school frame), facing into the room.
const BLOCK_AT: Vector3 = Vector3(-2.9, 0.0, -3.27)

var _capsule: CapsuleShape3D


func _ready() -> void:
	Engine.physics_ticks_per_second = PHYSICS_HZ
	await _setup(900.0)
	_capsule = CapsuleShape3D.new()
	_capsule.radius = _p.motor.tuning.radius
	_capsule.height = _p.motor.tuning.stand_h - LIFT
	var arena: Node3D = (load(SMALL_ARENA) as PackedScene).instantiate() as Node3D
	arena.position = ARENA_OFFSET
	add_child(arena)
	await get_tree().physics_frame
	await get_tree().physics_frame
	var rooms_checked: int = 0
	var only: String = OS.get_environment("ROOM_EXIT_ONLY")  # debugging: one building
	for bname: String in ROOMS:
		if only != "" and bname != only:
			continue
		var b: Building = arena.get_node_or_null(NodePath("Buildings/" + bname)) as Building
		_check(b != null, "small arena has Buildings/%s" % bname)
		if b == null:
			continue
		var spec: Dictionary = ROOMS[bname]
		var g: Dictionary = _graph(b, spec)
		_check(int(g.get("exit", -1)) >= 0, "%s: its street marker %s is a standing spot (%d spots)" % [bname, EXIT_MARKER, (g.get("pos", []) as Array).size()])
		if int(g.get("exit", -1)) < 0:
			continue
		for room: Array in spec["rooms"]:
			var res: Dictionary = _room(b, g, float(room[1]), room[2] as Rect2)
			_check(res["cells"] >= MIN_CELLS and (res["boxed"] as Array).is_empty(),
				"%s %s: every standing spot reaches the street (%d spots, boxed in: %s)" % [bname, room[0], res["cells"], _first(res["boxed"] as Array)])
			if int(res["start"]) >= 0:
				var walk: String = await _walk_out(g, int(res["start"]))
				_check(walk == "", "%s %s: a player walks from the room's middle out to the street (%s)" % [bname, room[0], walk])
			rooms_checked += 1
	_check(rooms_checked == 18, "checked all 18 rooms (%d)" % rooms_checked)
	# The negative: lockers against classroom A0's only door box the room in.
	var school: Building = arena.get_node(^"Buildings/School") as Building
	var block: Node3D = LOCKERS.instantiate() as Node3D
	block.position = BLOCK_AT
	school.add_child(block)
	await get_tree().physics_frame
	await get_tree().physics_frame
	var spec_s: Dictionary = ROOMS["School"]
	var gs: Dictionary = _graph(school, spec_s)
	var room0: Array = spec_s["rooms"][0] as Array
	var bad: Dictionary = _room(school, gs, float(room0[1]), room0[2] as Rect2)
	_check((bad["boxed"] as Array).size() >= MIN_CELLS, "lockers against %s's door: the room is reported boxed in (%d of %d spots cut off)" % [room0[0], (bad["boxed"] as Array).size(), bad["cells"]])
	block.queue_free()
	arena.queue_free()
	_finish()


func _first(cells: Array) -> String:
	if cells.is_empty():
		return "none"
	var out: PackedStringArray = []
	var box: AABB = AABB(cells[0] as Vector3, Vector3.ZERO)
	for c: Variant in cells:
		box = box.expand(c as Vector3)
	for i: int in mini(4, cells.size()):
		out.append(str(cells[i]))
	return "%d within %s..%s, e.g. %s" % [cells.size(), box.position.snappedf(0.01), box.end.snappedf(0.01), ", ".join(out)]


## The building's standing-spot graph, flooded backwards from its street marker:
## {pos: [world points], col: [Vector2i column of each spot], next: [spot index one move closer to
## the street, -1 when not reached], exit: the street spot (-1 without one), origin: Vector2}.
func _graph(b: Building, spec: Dictionary) -> Dictionary:
	var bounds: Rect2 = (spec["bounds"] as Rect2).grow(OUTSIDE)
	# Off the round numbers: a ray exactly on the seam between two slab pieces can miss both.
	bounds.position += Vector2(SEAM_DODGE, SEAM_DODGE)
	var top: float = float(spec["top"])
	var nx: int = ceili(bounds.size.x / CELL)
	var nz: int = ceili(bounds.size.y / CELL)
	var space: PhysicsDirectSpaceState3D = b.get_world_3d().direct_space_state
	var pos: Array[Vector3] = []
	var col: Array[Vector2i] = []
	var by_col: Dictionary = {}
	for i: int in nx + 1:
		for k: int in nz + 1:
			var c: Vector2i = Vector2i(i, k)
			var list: Array[int] = []
			var from: Vector3 = b.to_global(Vector3(bounds.position.x + i * CELL, top, bounds.position.y + k * CELL))
			for layer: int in MAX_LAYERS:
				var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(from, Vector3(from.x, b.global_position.y - 1.0, from.z), MASK_GROUND, [_p.get_rid()]))
				if hit.is_empty():
					break
				var p: Vector3 = hit["position"] as Vector3
				if (hit["normal"] as Vector3).y >= 0.7 and not _buried(space, p) and _fits(space, p):
					list.append(pos.size())
					pos.append(p)
					col.append(c)
				from = p - Vector3(0.0, 0.05, 0.0)
			if not list.is_empty():
				by_col[c] = list
	var g: Dictionary = {"pos": pos, "col": col, "origin": bounds.position, "exit": -1}
	var marker: Node3D = b.find_child(EXIT_MARKER, true, false) as Node3D
	if marker == null:
		return g
	var exit: int = -1
	var best: float = 1.0
	for s: int in pos.size():
		var d: float = pos[s].distance_to(marker.global_position)
		if d < best:
			best = d
			exit = s
	g["exit"] = exit
	var nxt: Array[int] = []
	nxt.resize(pos.size())
	nxt.fill(-1)
	if exit < 0:
		g["next"] = nxt
		return g
	# Cheapest way out (Dial's bucket queue): a walk costs 1 a spot, a drop DROP_COST, so the path
	# takes the stairs wherever there are some and drops only where it must.
	nxt[exit] = exit
	var dist: Array[int] = []
	dist.resize(pos.size())
	dist.fill(-1)
	dist[exit] = 0
	var buckets: Dictionary = {0: [exit]}
	var d: int = 0
	while not buckets.is_empty():
		if not buckets.has(d):
			d += 1
			continue
		var bucket: Array = buckets[d]
		buckets.erase(d)
		for sv: Variant in bucket:
			var s: int = int(sv)
			if dist[s] == d:  # not already reached cheaper
				_relax(s, space, pos, col, by_col, nxt, dist, buckets)
		d += 1
	g["next"] = nxt
	return g


## One step of the flood: every spot n next to s that can move onto s (a walk within STEP, or a
## drop down onto s) takes s as its way out when that makes n's way out cheaper.
func _relax(s: int, space: PhysicsDirectSpaceState3D, pos: Array[Vector3], col: Array[Vector2i], by_col: Dictionary, nxt: Array[int], dist: Array[int], buckets: Dictionary) -> void:
	var c: Vector2i = col[s]
	for dx: int in [-1, 0, 1]:
		for dz: int in [-1, 0, 1]:
			if dx == 0 and dz == 0:
				continue
			var nc: Vector2i = c + Vector2i(dx, dz)
			if not by_col.has(nc):
				continue
			for n: int in by_col[nc] as Array[int]:
				var dh: float = pos[n].y - pos[s].y
				if dh < -STEP:
					continue
				var cost: int = dist[s] + (DROP_COST if dh > STEP else 1)
				if dist[n] >= 0 and dist[n] <= cost:
					continue
				if dx != 0 and dz != 0 and not (_near(by_col, pos, c + Vector2i(dx, 0), pos[s].y, pos[n].y) and _near(by_col, pos, c + Vector2i(0, dz), pos[s].y, pos[n].y)):
					continue
				if dh > STEP and not _drop_clear(space, pos[s], pos[n].y):
					continue
				dist[n] = cost
				nxt[n] = s
				if not buckets.has(cost):
					buckets[cost] = []
				(buckets[cost] as Array).append(n)


## True when column c has a spot between heights a and b (within STEP): the corner a diagonal cuts.
func _near(by_col: Dictionary, pos: Array[Vector3], c: Vector2i, a: float, b: float) -> bool:
	if not by_col.has(c):
		return false
	for s: int in by_col[c] as Array[int]:
		if pos[s].y >= minf(a, b) - STEP and pos[s].y <= maxf(a, b) + STEP:
			return true
	return false


## True when the surface at p is covered: just above it is inside another body (a wall top flush
## under a floor slab is no floor).
func _buried(space: PhysicsDirectSpaceState3D, p: Vector3) -> bool:
	var q: PhysicsPointQueryParameters3D = PhysicsPointQueryParameters3D.new()
	q.position = p + Vector3(0.0, 0.02, 0.0)
	q.collision_mask = MASK_BODY
	q.exclude = [_p.get_rid()]
	return not space.intersect_point(q, 1).is_empty()


## A player capsule standing at p (lifted LIFT) touches nothing.
func _fits(space: PhysicsDirectSpaceState3D, p: Vector3) -> bool:
	var q: PhysicsShapeQueryParameters3D = PhysicsShapeQueryParameters3D.new()
	q.shape = _capsule
	q.transform = Transform3D(Basis.IDENTITY, p + Vector3(0.0, LIFT + _capsule.height * 0.5, 0.0))
	q.collision_mask = MASK_BODY
	q.exclude = [_p.get_rid()]
	return space.intersect_shape(q, 1).is_empty()


## A drop onto spot `low` from height `from_y`: the capsule fits over it up there and falls
## straight onto it (a ray down from there meets nothing before `low`).
func _drop_clear(space: PhysicsDirectSpaceState3D, low: Vector3, from_y: float) -> bool:
	var up: Vector3 = Vector3(low.x, from_y, low.z)
	if not _fits(space, up):
		return false
	var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(up + Vector3(0.0, LIFT, 0.0), low - Vector3(0.0, 0.1, 0.0), MASK_BODY, [_p.get_rid()]))
	return not hit.is_empty() and absf((hit["position"] as Vector3).y - low.y) < 0.05


## A room's spots (inside rect, within BAND of storey y): {cells: count, boxed: [world points not
## reached], start: the reached spot nearest the room's middle, -1 when none}.
func _room(b: Building, g: Dictionary, y: float, rect: Rect2) -> Dictionary:
	var pos: Array[Vector3] = g["pos"]
	var nxt: Array[int] = g["next"]
	var storey: float = b.global_position.y + y
	var mid: Vector3 = b.to_global(Vector3(rect.get_center().x, y, rect.get_center().y))
	var count: int = 0
	var boxed: Array = []
	var start: int = -1
	var best: float = INF
	for s: int in pos.size():
		if absf(pos[s].y - storey) > BAND:
			continue
		var l: Vector3 = b.to_local(pos[s])
		if not rect.has_point(Vector2(l.x, l.z)):
			continue
		count += 1
		if nxt[s] < 0:
			boxed.append(pos[s].snappedf(0.01))
			continue
		var d: float = Vector2(pos[s].x - mid.x, pos[s].z - mid.z).length()
		if d < best:
			best = d
			start = s
	return {"cells": count, "boxed": boxed, "start": start}


## Walks from spot `from` to the street along the flood's path: every LEG_EVERY-th spot, every drop
## (both its ends) and the street spot as legs. "" or the failing leg.
func _walk_out(g: Dictionary, from: int) -> String:
	var pos: Array[Vector3] = g["pos"]
	var nxt: Array[int] = g["next"]
	var path: Array[Vector3] = [pos[from]]
	var s: int = from
	while nxt[s] != s:
		s = nxt[s]
		path.append(pos[s])
	await _place(pos[from] + Vector3(0.0, 0.05, 0.0))
	var last: int = path.size() - 1
	var k: int = 0
	var best: int = 0
	var stuck: float = 0.0
	for t: int in int(WALK_SECONDS / DT):
		var here: Vector3 = _p.global_position
		for j: int in range(k, mini(k + 8, last + 1)):
			if Vector2(path[j].x - here.x, path[j].z - here.z).length() < PASS_NEAR and absf(path[j].y - here.y) < 0.8:
				k = j
		if here.y < path[k].y - STEP and _p.is_on_floor():
			# Landed after a drop: pick the path up again at its nearest spot at this height.
			var near: float = DROP_PICKUP
			for j: int in range(k + 1, mini(k + 16, last + 1)):
				var d: float = Vector2(path[j].x - here.x, path[j].z - here.z).length()
				if d < near and absf(path[j].y - here.y) < 0.8:
					near = d
					k = j
		if k == last:
			return ""
		var ai: int = mini(k + FOLLOW_AHEAD, last)
		var aim: Vector3 = path[ai]
		for j: int in range(k + 1, ai + 1):
			if path[j].y < path[j - 1].y - STEP:  # a drop: walk on off the edge, the way the path goes over it
				var over: Vector3 = path[j] - path[j - 1]
				over.y = 0.0
				aim = path[j] + over.normalized() * 0.6
				break
		var dir: Vector2 = Vector2(aim.x - here.x, aim.z - here.z)
		_set_input(Vector2(0.0, -FOLLOW_STICK), atan2(-dir.x, -dir.y))
		await _step()
		if k > best:
			best = k
			stuck = 0.0
		else:
			stuck += DT
			if stuck > STUCK_SECONDS:
				return "stuck at path spot %d of %d %s (player at %s)" % [k, last, path[k].snappedf(0.01), here.snappedf(0.01)]
	return "not out in %.0f s (path spot %d of %d)" % [WALK_SECONDS, k, last]
