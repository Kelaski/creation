extends RefCounted
## Places for the robot checks, found on whichever small map is loaded, so the checks hold when its
## buildings change: a roof only climbs lead to, the street below it, open and walled street spots.

const UP: Vector3 = Vector3.UP
const RAYS: int = 16

var arena: Arena
var nav: ScrapyardNav
var gates: Array[Vector3] = []


func _init(a: Arena, n: ScrapyardNav) -> void:
	arena = a
	nav = n
	gates = ScrapyardNav.gate_points(a, ScrapyardMatch.GATE_INSET)


func buildings() -> Array[Building]:
	var out: Array[Building] = []
	for b: Node in arena.get_node(^"Buildings").get_children():
		if b is Building:
			out.append(b as Building)
	return out


## A building with stairs up to its roof.
func with_stairs() -> Building:
	for b: Building in buildings():
		if b.roof_exit() != Vector3.INF and b.stair_route().size() > 0:
			return b
	return null


## {"building", "at"}: a place on a roof no stairs lead to, with climbs up the most sides.
func climb_roof() -> Dictionary:
	var best: Dictionary = {}
	var most: int = 0
	for b: Building in buildings():
		if b.roof_exit() != Vector3.INF:
			continue
		var box: Rect2 = _bounds(b)
		var at: Vector3 = _roof_spot(b, box)
		if at == Vector3.INF:
			continue
		var sides: Dictionary = {}
		for c: ScrapyardClimbs.Climb in nav._links.values():
			if c.rise >= 1.0 and absf(c.top.y - at.y) < 0.6 and c.foot.y < 1.0 and box.has_point(Vector2(c.top.x, c.top.z)):
				sides[Vector3i(c.wall.round())] = true
		if sides.size() > most:
			most = sides.size()
			best = {"building": b, "at": at}
	return best


## Places in the street a drop from the roof at `roof` ends by, off different edges of it.
func below(roof: Vector3, count: int) -> Array[Vector3]:
	var found: Array[Array] = []
	for c: ScrapyardClimbs.Climb in nav._links.values():
		if c.rise < 1.0 and absf(c.foot.y - roof.y) < 0.6 and c.top.y < 0.6 and _flat(c.foot - roof).length() < 12.0:
			var out: Vector3 = _flat(c.top - c.foot).normalized()
			var at: Vector3 = nav.closest(c.top + out)
			if at.y < 0.6 and _flat(at - c.top).length() < 1.5:
				found.append([_flat(c.foot - roof).length(), out, at])
	found.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	var out_ways: Array[Vector3] = []
	var ats: Array[Vector3] = []
	for f: Array in found:
		if ats.size() < count and out_ways.all(func(w: Vector3) -> bool: return w.dot(f[1]) < 0.5):
			out_ways.append(f[1])
			ats.append(f[2])
	return ats


## Up to `count` [start, player]: both on the ground, the short way between them over something.
func over_heaps(count: int, detour: float) -> Array[Array]:
	var out: Array[Array] = []
	for c: ScrapyardClimbs.Climb in nav._links.values():
		if out.size() >= count:
			break
		if c.rise < 1.0 or c.foot.y > 0.6 or c.top.y > 3.0 or out.any(func(o: Array) -> bool: return (o[0] as Vector3).distance_to(c.foot) < 4.0):
			continue
		for turn: float in [0.0, 0.8, -0.8, 1.6, -1.6, 2.4, -2.4]:
			var to: Vector3 = nav.closest(c.foot + _flat(c.top - c.foot).normalized().rotated(UP, turn) * 10.0)
			if to.y > 0.6:
				continue
			var from: Vector3 = c.foot - c.wall * 0.15  # right up against it
			var r: ScrapyardNav.Route = nav.route(from, to, 0, detour)
			if not r.climbs.is_empty() and r.climbs.values()[0] == c and r.points[-1].distance_to(to) < 1.0:
				out.append([from, to])
				break
	return out


## Climbs from the ground onto things about as high as a car.
func low_climbs(count: int) -> Array[ScrapyardClimbs.Climb]:
	var out: Array[ScrapyardClimbs.Climb] = []
	for c: ScrapyardClimbs.Climb in nav._links.values():
		if out.size() < count and c.foot.y < 0.6 and c.top.y - c.foot.y > 1.4 and c.top.y < 3.5:
			out.append(c)
	return out


## Street spots spread over the map, with a few steps of room round them.
func streets(count: int) -> Array[Vector3]:
	var out: Array[Vector3] = []
	for at: Vector3 in _grid():
		if out.size() < count and blocked(at, 2.0) == 0 and out.all(func(o: Vector3) -> bool: return o.distance_to(at) > 13.0):
			out.append(at)
	return out


## Street spots with nothing within `clear` m and an open, straight lane `lane` m long that ends in
## a spot as open: [spot, the lane's far end].
func open_streets(count: int, clear: float, lane: float) -> Array[Array]:
	var out: Array[Array] = []
	for at: Vector3 in _grid():
		if out.size() >= count:
			break
		if blocked(at, clear) > 0 or out.any(func(o: Array) -> bool: return (o[0] as Vector3).distance_to(at) < 12.0):
			continue
		for i: int in 8:
			var far: Vector3 = at + Vector3.FORWARD.rotated(UP, TAU * i / 8) * lane
			var end: Vector3 = nav.closest(far)
			if end.distance_to(far) < 0.5 and blocked(end, clear) == 0 and _straight(at, end):
				out.append([at, end])
				break
	return out


## A street spot with a wall along one side, and a place `lane` m off with a straight way there.
func by_a_wall(lane: float) -> Array:
	for at: Vector3 in _grid(1.0):
		var n: int = blocked(at, 1.6)
		if n < 5 or n > 8 or blocked(at, 4.0) > 8:
			continue
		for i: int in 8:
			var far: Vector3 = at + Vector3.FORWARD.rotated(UP, TAU * i / 8) * lane
			var end: Vector3 = nav.closest(far)
			if end.distance_to(far) < 0.5 and blocked(end, 2.0) == 0 and _straight(at, end):
				return [at, end]
	return []


## How many of RAYS directions something stands in within `r` m of `at`.
func blocked(at: Vector3, r: float) -> int:
	var n: int = 0
	for i: int in RAYS:
		n += int(not _clear(at, at + Vector3.FORWARD.rotated(UP, TAU * i / RAYS) * r))
	return n


## Nothing between two spots on the ground, from a robot's shins to its chest.
func _clear(a: Vector3, b: Vector3) -> bool:
	for up: float in [0.35, 0.8, 1.2]:
		var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(a + UP * up, b + UP * up, ScrapyardNav.WORLD_MASK)
		if not arena.get_world_3d().direct_space_state.intersect_ray(q).is_empty():
			return false
	return true


## A straight way there and back: the engine's route one way can bow round something its way back doesn't.
func _straight(a: Vector3, b: Vector3) -> bool:
	return _direct(a, b) and _direct(b, a) and _clear(a, b)


func _direct(a: Vector3, b: Vector3) -> bool:
	var p: PackedVector3Array = nav.path(a, b)
	var d: float = 0.0
	for i: int in p.size() - 1:
		d += p[i].distance_to(p[i + 1])
	return p.size() > 1 and p[-1].distance_to(b) < 0.5 and d < a.distance_to(b) * 1.005


## Walkable ground, from the middle of the map outwards.
func _grid(step: float = 2.0) -> Array[Vector3]:
	var out: Array[Vector3] = []
	var n: int = int(arena.map_radius() / step)
	for x: int in range(-n, n + 1):
		for z: int in range(-n, n + 1):
			var at: Vector3 = arena.global_position + Vector3(x, 0.0, z) * step
			var on: Vector3 = nav.closest(at)
			if _flat(on - at).length() < 0.2 and on.y < 0.6:
				out.append(on)
	out.sort_custom(func(a: Vector3, b: Vector3) -> bool: return a.length_squared() < b.length_squared())
	return out


func _roof_spot(b: Building, box: Rect2) -> Vector3:
	var best: Vector3 = Vector3.INF
	var mid: Vector3 = Vector3(box.get_center().x, b.roof_height(), box.get_center().y)
	var x: float = box.position.x
	while x < box.end.x:
		var z: float = box.position.y
		while z < box.end.y:
			var want: Vector3 = Vector3(x, b.roof_height(), z)
			var on: Vector3 = nav.closest(want)
			if on.distance_to(want) < 0.4 and on.distance_to(mid) < best.distance_to(mid):
				var foot: PackedVector3Array = nav.path(gates[0], on)
				if foot.is_empty() or foot[-1].distance_to(on) > 2.0:
					best = on
			z += 1.0
		x += 1.0
	return best


static func _bounds(b: Building) -> Rect2:
	var foot: PackedVector2Array = b.footprint()
	var r: Rect2 = Rect2(foot[0], Vector2.ZERO)
	for p: Vector2 in foot:
		r = r.expand(p)
	return r


static func _flat(v: Vector3) -> Vector3:
	return Vector3(v.x, 0.0, v.z)
