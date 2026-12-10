extends Node
## Spawn anywhere (docs/decisions/2026-12-10-spawn-anywhere.md): SpawnField's floor scan and
## SpawnPicker's rule on a built test yard, then an audit of the small arena's field and picks.
##   tests/tools/run_headless.sh spawn_anywhere_check
## CHECK_VERBOSE=1 prints the audit numbers. Exits 0 on a pass.

const SMALL_ARENA: String = "res://maps/arena_small_01.tscn"
## The yard sits far from the arena (which loads after it).
const O: Vector3 = Vector3(600, 0, 600)
## Random enemy layouts tried on the small arena.
const TRIALS: int = 60

var _failed: int = 0


func _ready() -> void:
	get_tree().create_timer(150.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	await _yard()
	await _rule()
	await _small_arena()
	await _other_arena("res://maps/arena_medium_01.tscn", "medium")
	await _other_arena("res://maps/arena_large_01.tscn", "large")
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _space() -> PhysicsDirectSpaceState3D:
	return get_viewport().find_world_3d().direct_space_state


## A 40 x 40 m yard: open ground; a sealed room (walls, a floor-layer ceiling, no door); a table
## (wall layer) and a car-sized prop on the ground; a roof (floor layer, 6 m up, 8 x 8 m, open to the
## sky); a pillar top (floor layer, 1 x 1 m, 4 m up); a room with a doorway and an upper floor
## reached by a ramp. The field holds ground points, the roof and both floors of the open room, and
## no point in a wall, under the table or prop, in the sealed room or on the pillar.
func _yard() -> void:
	var made: Array[Node] = []
	made.append(_box(O + Vector3(0, -0.5, 0), Vector3(40, 1, 40), Motor.L_SOLID))
	# Sealed room at (-12, -12): 6 x 6 m, walls 3 m, ceiling.
	var sr: Vector3 = O + Vector3(-12, 0, -12)
	made.append(_box(sr + Vector3(0, 1.5, -3), Vector3(6.2, 3, 0.2), Motor.L_WALL))
	made.append(_box(sr + Vector3(0, 1.5, 3), Vector3(6.2, 3, 0.2), Motor.L_WALL))
	made.append(_box(sr + Vector3(-3, 1.5, 0), Vector3(0.2, 3, 6.2), Motor.L_WALL))
	made.append(_box(sr + Vector3(3, 1.5, 0), Vector3(0.2, 3, 6.2), Motor.L_WALL))
	made.append(_box(sr + Vector3(0, 3.1, 0), Vector3(6.4, 0.2, 6.4), Motor.L_FLOOR))
	# Table and prop.
	made.append(_box(O + Vector3(5, 0.375, -12), Vector3(2, 0.75, 1), Motor.L_WALL))
	made.append(_box(O + Vector3(12, 0.75, -12), Vector3(2, 1.5, 4.5), Motor.L_WALL))
	# Roof on four posts at (12, 12).
	made.append(_box(O + Vector3(12, 6, 12), Vector3(8, 0.3, 8), Motor.L_FLOOR))
	# Pillar at (0, 12).
	made.append(_box(O + Vector3(0, 2, 12), Vector3(1, 4, 1), Motor.L_WALL))
	made.append(_box(O + Vector3(0, 4.05, 12), Vector3(1, 0.1, 1), Motor.L_FLOOR))
	# Open room at (-12, 12): 8 x 8 m, a 1.2 m doorway in its east wall, an upper floor at 3 m over
	# its west half reached by a ramp along the north wall.
	var orm: Vector3 = O + Vector3(-12, 0, 12)
	made.append(_box(orm + Vector3(0, 3, -4), Vector3(8.2, 6, 0.2), Motor.L_WALL))
	made.append(_box(orm + Vector3(0, 3, 4), Vector3(8.2, 6, 0.2), Motor.L_WALL))
	made.append(_box(orm + Vector3(-4, 3, 0), Vector3(0.2, 6, 8.2), Motor.L_WALL))
	made.append(_box(orm + Vector3(4, 3, -2.4), Vector3(0.2, 6, 3.4), Motor.L_WALL))
	made.append(_box(orm + Vector3(4, 3, 2.4), Vector3(0.2, 6, 3.4), Motor.L_WALL))
	made.append(_box(orm + Vector3(4, 4.5, 0), Vector3(0.2, 3, 1.4), Motor.L_WALL))
	made.append(_box(orm + Vector3(0, 6.1, 0), Vector3(8.4, 0.2, 8.4), Motor.L_FLOOR))
	made.append(_box(orm + Vector3(-2, 2.9, 0), Vector3(4, 0.2, 8), Motor.L_FLOOR))
	var ramp: StaticBody3D = _box(orm + Vector3(1.5, 1.45, 3), Vector3(3.6, 0.2, 1.8), Motor.L_FLOOR)
	ramp.rotation = Vector3(0, 0, deg_to_rad(-38))
	made.append(ramp)
	await _physics()
	var seeds: Array[Vector3] = [O + Vector3(0, 0, 0)]
	var t0: int = Time.get_ticks_msec()
	var pts: Array[Vector3] = SpawnField.build(_space(), O, 20.0, seeds)
	_check(true, "yard: %d points in %d ms" % [pts.size(), Time.get_ticks_msec() - t0])
	_check(pts.size() > 200, "yard: the open ground fills with points (%d)" % pts.size())
	var bad_wall: int = 0
	for p: Vector3 in pts:
		bad_wall += int(not SpawnClearance.is_free(_space(), p))
	_check(bad_wall == 0, "yard: every point has room for a standing player (%d don't)" % bad_wall)
	_check(_count(pts, sr, 2.8, -1.0, 1.0) == 0, "yard: nothing in the sealed room")
	_check(_count(pts, O + Vector3(5, 0, -12), 0.9, -1.0, 2.0) == 0, "yard: nothing on or under the table")
	_check(_count(pts, O + Vector3(12, 0, -12), 1.0, -1.0, 3.0) == 0, "yard: nothing on or under the prop")
	_check(_count(pts, O + Vector3(12, 6.15, 12), 3.5, -0.5, 0.5) > 4, "yard: the roof has points")
	_check(_count(pts, O + Vector3(0, 4.1, 12), 1.0, -0.5, 0.5) == 0, "yard: nothing on the pillar top")
	_check(_count(pts, orm + Vector3(1.5, 0, -1.5), 2.0, -0.5, 0.5) > 0, "yard: the open room's ground floor has points")
	_check(_count(pts, orm + Vector3(-2, 3.0, -1), 1.8, -0.3, 0.5) > 0, "yard: the open room's upper floor has points")
	_check(_count(pts, orm + Vector3(0, 6.2, 0), 4.0, -0.5, 0.5) > 4, "yard: the open room's roof has points")
	for n: Node in made:
		n.queue_free()
	await _physics()


## The pick rule on open ground, enemy E at the origin looking along +X.
func _rule() -> void:
	var ground: StaticBody3D = _box(O + Vector3(0, -0.5, 0), Vector3(200, 1, 200), Motor.L_SOLID)
	await _physics()
	var sp: PhysicsDirectSpaceState3D = _space()
	var e: Vector3 = O
	var look: Vector3 = Vector3(1, 0, 0)
	_check(SpawnPicker.seen_by(O + Vector3(30, 0, 0), e, look, sp), "rule: a spot in front, in the open, is seen")
	_check(not SpawnPicker.seen_by(O + Vector3(-30, 0, 0), e, look, sp), "rule: a spot behind is not seen")
	_check(not SpawnPicker.seen_by(O + Vector3(10, 0, 30), e, look, sp), "rule: a spot 70 degrees off the aim is not seen")
	_check(SpawnPicker.seen_by(O + Vector3(-8, 0, 0), e, look, sp), "rule: a spot within 12 m is seen whichever way the enemy faces")
	var wall: StaticBody3D = _box(O + Vector3(15, 2, 0), Vector3(1, 4, 10), Motor.L_WALL)
	await _physics()
	_check(not SpawnPicker.seen_by(O + Vector3(30, 0, 0), e, look, _space()), "rule: a wall hides a spot in front")
	wall.queue_free()
	await _physics()
	sp = _space()
	# Candidates on a line: in front of E (seen) out to 60 m, behind E (unseen) out to 50 m.
	var cands: Array[Vector3] = []
	for i: int in range(1, 61):
		cands.append(O + Vector3(i, 0, 0))
	for i: int in range(1, 51):
		cands.append(O + Vector3(-i, 0, 0))
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = 7
	var picks: Dictionary[Vector3, bool] = {}
	var worst: float = INF
	var seen_any: bool = false
	for t: int in 200:
		var p: Vector3 = SpawnPicker.pick(cands, [e], [look], sp, [] as Array[Vector3], rng)
		picks[p] = true
		worst = minf(worst, p.distance_to(e))
		seen_any = seen_any or p.x > O.x
	_check(not seen_any, "rule: never a seen spot while unseen ones are left")
	_check(worst >= 41.0 - 0.01, "rule: always one of the 10 farthest unseen spots (nearest pick %.0f m)" % worst)
	_check(picks.size() >= 6, "rule: the pick varies among them (%d different spots)" % picks.size())
	# The tag at -30 rules out every spot behind E; a line of spots off to the side (z = 60, out of
	# E's cone, unseen) is what's left.
	var side: Array[Vector3] = cands.duplicate()
	for i: int in range(-20, 21):
		side.append(O + Vector3(i, 0, 60))
	var tagged: bool = true
	for t: int in 50:
		var p: Vector3 = SpawnPicker.pick(side, [e], [look], sp, [] as Array[Vector3], rng, O + Vector3(-30, 0, 0), 40.0)
		tagged = tagged and p.distance_to(O + Vector3(-30, 0, 0)) >= 40.0
	_check(tagged, "rule: never within 40 m of the tag")
	var only_near: Array[Vector3] = [O + Vector3(-20, 0, 0)]
	var p_far: Vector3 = SpawnPicker.pick(only_near, [e], [look], sp, [] as Array[Vector3], rng, O + Vector3(-20, 0, 1), 40.0)
	_check(p_far == only_near[0], "rule: the tag's 40 m is dropped when it leaves nothing")
	# Every spot seen: E sees both; a second enemy, looking along -Z, sees only A. B, seen once, wins.
	var e2: Vector3 = O + Vector3(0, 0, 40)
	var south: Vector3 = Vector3(0, 0, -1)
	var both: Array[Vector3] = [O + Vector3(30, 0, 5), O + Vector3(30, 0, 20)]
	_check(SpawnPicker.watchers(both[0], [e, e2], [look, south], sp) == 2 and SpawnPicker.watchers(both[1], [e, e2], [look, south], sp) == 1, "rule: A is seen twice, B once")
	var p_fb: Vector3 = SpawnPicker.pick(both, [e, e2], [look, south], sp, [] as Array[Vector3], rng)
	_check(p_fb == both[1], "rule: all seen: the spot fewest enemies see (B)")
	var occupied: Array[Vector3] = [O + Vector3(-50, 0, 0)]
	var p_occ: Vector3 = SpawnPicker.pick([O + Vector3(-50, 0, 0), O + Vector3(-45, 0, 0)] as Array[Vector3], [e], [look], sp, occupied, rng)
	_check(p_occ.distance_to(occupied[0]) >= SpawnClearance.OCCUPIED_RADIUS, "rule: never on top of another player")
	_check(SpawnPicker.pick(cands, [] as Array[Vector3], [] as Array[Vector3], sp, [] as Array[Vector3], rng) in cands, "rule: no enemies: some spot")
	_check(SpawnPicker.pick([] as Array[Vector3], [e], [look], sp, [] as Array[Vector3], rng) == Vector3.ZERO, "rule: no spots: Vector3.ZERO")
	ground.queue_free()
	await _physics()


## The small arena: the field covers streets, interiors and roofs, every point fits a player and
## is on the map; with 1 to 6 enemies placed at random field points, aiming any way, the pick is
## never seen (when an unseen spot exists) and never within 12 m of one.
func _small_arena() -> void:
	var arena: Node3D = (load(SMALL_ARENA) as PackedScene).instantiate() as Node3D
	add_child(arena)
	await _physics()
	await _physics()
	var seeds: Array[Vector3] = []
	for m: Node in arena.get_node(^"Spawns").get_children():
		if m is Marker3D:
			seeds.append((m as Marker3D).global_position)
	var radius: float = (arena as Arena).map_radius()
	var sp: PhysicsDirectSpaceState3D = _space()
	var t0: int = Time.get_ticks_msec()
	var pts: Array[Vector3] = SpawnField.build(sp, arena.global_position, radius, seeds)
	var ms: int = Time.get_ticks_msec() - t0
	_check(true, "small: %d points in %d ms" % [pts.size(), ms])
	_check(pts.size() > 800, "small: the field covers the map (%d points)" % pts.size())
	var bad: int = 0
	var off: int = 0
	var indoor: int = 0
	var roof: int = 0
	for p: Vector3 in pts:
		bad += int(not SpawnClearance.is_free(sp, p))
		off += int(Vector2(p.x, p.z).length() > radius)
		var up: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(p + Vector3(0, 0.3, 0), p + Vector3(0, 40, 0), Motor.L_FLOOR | Motor.L_WALL | Motor.L_SOLID)
		var covered: bool = not sp.intersect_ray(up).is_empty()
		indoor += int(covered)
		roof += int(not covered and p.y > 2.5)
	_check(bad == 0, "small: every point fits a standing player (%d don't)" % bad)
	_check(off == 0, "small: every point is on the map (%d off it)" % off)
	_check(indoor > 100, "small: points inside buildings (%d)" % indoor)
	_check(roof > 50, "small: points on roofs (%d)" % roof)
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = 11
	var seen_picks: int = 0
	var close_picks: int = 0
	var fallback: int = 0
	var worst_ms: int = 0
	for t: int in TRIALS:
		var enemies: Array[Vector3] = []
		var aims: Array[Vector3] = []
		for k: int in 1 + t % 6:
			enemies.append(pts[rng.randi_range(0, pts.size() - 1)])
			var a: float = rng.randf() * TAU
			aims.append(Vector3(cos(a), 0, sin(a)))
		var t1: int = Time.get_ticks_msec()
		var p: Vector3 = SpawnPicker.pick(pts, enemies, aims, sp, [] as Array[Vector3], rng)
		worst_ms = maxi(worst_ms, Time.get_ticks_msec() - t1)
		if SpawnPicker.watchers(p, enemies, aims, sp) > 0:
			seen_picks += 1
		for en: Vector3 in enemies:
			close_picks += int(en.distance_to(p) < SpawnPicker.SEEN_NEAR)
	_check(seen_picks == 0, "small: %d of %d picks seen by an enemy" % [seen_picks, TRIALS])
	_check(close_picks == 0, "small: %d picks within 12 m of an enemy" % close_picks)
	_check(worst_ms < 50, "small: a pick takes at most %d ms" % worst_ms)
	arena.queue_free()


## Medium and large: the field builds, every point fits a player and is on the map.
func _other_arena(path: String, label: String) -> void:
	var arena: Node3D = (load(path) as PackedScene).instantiate() as Node3D
	add_child(arena)
	await _physics()
	await _physics()
	var seeds: Array[Vector3] = []
	for m: Node in arena.get_node(^"Spawns").get_children():
		if m is Marker3D:
			seeds.append((m as Marker3D).global_position)
	var radius: float = (arena as Arena).map_radius()
	var sp: PhysicsDirectSpaceState3D = _space()
	var t0: int = Time.get_ticks_msec()
	var pts: Array[Vector3] = SpawnField.build(sp, arena.global_position, radius, seeds)
	_check(true, "%s: %d points in %d ms (radius %.0f m)" % [label, pts.size(), Time.get_ticks_msec() - t0, radius])
	var bad: int = 0
	var off: int = 0
	for p: Vector3 in pts:
		bad += int(not SpawnClearance.is_free(sp, p))
		off += int(Vector2(p.x, p.z).length() > radius)
	_check(pts.size() > 1500 and bad == 0 and off == 0, "%s: the field covers the map, every point fits a player and is on it (%d bad, %d off)" % [label, bad, off])
	arena.queue_free()
	await _physics()


## Points of `pts` within `r` (horizontally) of `c`, between c.y + lo and c.y + hi.
func _count(pts: Array[Vector3], c: Vector3, r: float, lo: float, hi: float) -> int:
	var n: int = 0
	for p: Vector3 in pts:
		if Vector2(p.x - c.x, p.z - c.z).length() <= r and p.y >= c.y + lo and p.y <= c.y + hi:
			n += 1
	return n


func _box(pos: Vector3, size: Vector3, layer: int) -> StaticBody3D:
	var body: StaticBody3D = StaticBody3D.new()
	body.collision_layer = layer
	body.collision_mask = 0
	var shape: CollisionShape3D = CollisionShape3D.new()
	var box: BoxShape3D = BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	add_child(body)
	body.global_position = pos
	return body


func _physics() -> void:
	await get_tree().physics_frame
	await get_tree().physics_frame
