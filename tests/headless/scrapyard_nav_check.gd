extends Node
## ScrapyardNav (docs/decisions/2026-12-07-scrapyard-mode.md, "How robots find their way"): the
## server bakes a navigation mesh from the small arena's static collision. A ground route runs from
## one edge gate to another, a route from a gate reaches a room inside the fire station, and a route to the
## diner's roof (no stairs up) ends short on the ground, where a robot starts climbing.
##   tests/tools/run_headless.sh scrapyard_nav_check
## Exits 0 on a pass.

const SMALL_ARENA: String = "res://maps/arena_small_01.tscn"
## Gate spawn points sit this far inside the floor's edge (m).
const GATE_INSET: float = 3.0
## A route counts as arriving within this distance of its target (m).
const ARRIVE: float = 1.0

var _failed: int = 0


func _ready() -> void:
	get_tree().create_timer(120.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	await _run()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _run() -> void:
	var arena: Arena = (load(SMALL_ARENA) as PackedScene).instantiate() as Arena
	add_child(arena)
	for i: int in 4:
		await get_tree().physics_frame
	var nav: ScrapyardNav = ScrapyardNav.new()
	add_child(nav)
	var t0: int = Time.get_ticks_msec()
	_check(nav.bake(arena), "bake: the small arena gives a walkable mesh")
	_check(nav.polygon_count() > 100, "bake: %d polygons in %d ms" % [nav.polygon_count(), Time.get_ticks_msec() - t0])
	var frames: int = 0
	while not nav.is_ready() and frames < 30:
		await get_tree().physics_frame
		frames += 1
	_check(nav.is_ready(), "bake: the map is synced and ready to query (%d frames)" % frames)

	var gates: Array[Vector3] = ScrapyardNav.gate_points(arena, GATE_INSET)
	_check(gates.size() >= 2, "gates: %d edge gates" % gates.size())
	if gates.size() < 2:
		return
	for g: Vector3 in gates:
		var c: Vector3 = nav.closest(g)
		_check(c.distance_to(g) < 1.5 and c.y < 0.6, "gate %s stands on the ground mesh (%s)" % [g, c])

	# Ground: gate to gate, across the map.
	var a: Vector3 = gates[0]
	var b: Vector3 = gates[gates.size() / 2]
	var p: PackedVector3Array = nav.path(a, b)
	_check(p.size() >= 2, "ground: a route from gate 0 to gate %d (%d points)" % [gates.size() / 2, p.size()])
	if p.size() >= 2:
		_check(p[p.size() - 1].distance_to(b) < ARRIVE + 0.5, "ground: it arrives (%.2f m off)" % p[p.size() - 1].distance_to(b))
		_check(_length(p) < a.distance_to(b) * 2.0, "ground: %.0f m long for %.0f m straight" % [_length(p), a.distance_to(b)])

	# Into a building: the fire station's first stair marker, a ground-floor room (markers are world points).
	var station: Building = arena.get_node(^"Buildings/FireStation") as Building
	var route: PackedVector3Array = station.stair_route()
	_check(route.size() > 0, "fire station: has a stair route")
	if route.size() > 0:
		var inside: Vector3 = route[0]
		var q: PackedVector3Array = nav.path(a, inside)
		_check(q.size() >= 2 and q[q.size() - 1].distance_to(inside) < ARRIVE, "indoor: a gate route reaches the fire station's stair foot %s (%s)" % [inside, q[q.size() - 1] if q.size() > 0 else Vector3.INF])
		var up: Vector3 = route[route.size() - 1]
		var u: PackedVector3Array = nav.path(a, up)
		_check(u.size() >= 2 and u[u.size() - 1].distance_to(up) < ARRIVE + 0.5, "indoor: the route climbs the stairs to %s (%s)" % [up, u[u.size() - 1] if u.size() > 0 else Vector3.INF])

	# A roof with no way up: the route ends short, on the ground next to the diner.
	var diner: Building = arena.get_node(^"Buildings/Diner") as Building
	var roof: Vector3 = Vector3(diner.global_position.x, diner.roof_height(), diner.global_position.z)
	var r: PackedVector3Array = nav.path(a, roof)
	_check(r.size() >= 2, "roof: a route towards the diner roof %s" % roof)
	if r.size() >= 2:
		var end: Vector3 = r[r.size() - 1]
		_check(end.y < roof.y - 2.0, "roof: it ends short, below the roof (%s)" % end)
		_check(Vector2(end.x - roof.x, end.z - roof.z).length() < 15.0, "roof: it ends next to the diner (%.1f m)" % Vector2(end.x - roof.x, end.z - roof.z).length())
	_closest(nav, arena.map_radius())
	arena.queue_free()


## closest() answers what the engine's own search of the whole mesh does, for a fraction of the time.
func _closest(nav: ScrapyardNav, radius: float) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	var at: Array[Vector3] = []
	for i: int in 3000:  # on the streets, in rooms, on roofs, in the air, and past the map's edge
		at.append(Vector3(rng.randf_range(-1.2, 1.2) * radius, rng.randf_range(-2.0, 25.0) if i % 3 == 0 else rng.randf_range(-0.5, 5.0), rng.randf_range(-1.2, 1.2) * radius))
	var slowest: int = 0
	var tiles_from: int = Time.get_ticks_usec()
	nav._cut_tiles()
	print("INFO sorting the mesh into %d tiles: %.1f ms" % [nav._tile_polygons.size(), (Time.get_ticks_usec() - tiles_from) / 1000.0])
	tiles_from = Time.get_ticks_usec()
	for key: Vector2i in nav._tile_polygons.keys():
		var t0: int = Time.get_ticks_usec()
		nav._tile(key)
		slowest = maxi(slowest, Time.get_ticks_usec() - t0)
	print("INFO making them all: %.1f ms, the slowest %.2f ms" % [(Time.get_ticks_usec() - tiles_from) / 1000.0, slowest / 1000.0])
	var whole := PackedVector3Array()
	for p: Vector3 in at:
		whole.append(NavigationServer3D.map_get_closest_point(nav._map, p))
	var worst: float = 0.0
	for i: int in at.size():
		worst = maxf(worst, absf(whole[i].distance_to(at[i]) - nav.closest(at[i]).distance_to(at[i])))
	_check(worst < 0.001, "closest: as near as the whole mesh's nearest point (%.4f m off at worst)" % worst)
	# The points bots and robots ask about: within a step or a hop of the ground.
	for i: int in whole.size():
		whole[i] += Vector3(rng.randf_range(-1.0, 1.0), rng.randf_range(0.0, 1.5), rng.randf_range(-1.0, 1.0))
	var t: int = Time.get_ticks_usec()
	for p: Vector3 in whole:
		NavigationServer3D.map_get_closest_point(nav._map, p)
	var whole_us: int = Time.get_ticks_usec() - t
	t = Time.get_ticks_usec()
	for p: Vector3 in whole:
		nav.closest(p)
	var ours_us: int = Time.get_ticks_usec() - t
	_check(ours_us * 3 < whole_us, "closest: over 3 times faster (%.1f us a point, the whole mesh %.1f)" % [ours_us / 3000.0, whole_us / 3000.0])


func _length(p: PackedVector3Array) -> float:
	var d: float = 0.0
	for i: int in range(1, p.size()):
		d += p[i - 1].distance_to(p[i])
	return d
