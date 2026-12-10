extends Node
## No spawn puts a player inside a wall, a prop, furniture or another player.
##   tests/tools/run_headless.sh spawn_clearance_check
## 1. The safeguard's rules on a test floor far from the arenas: SpawnClearance's capsule test and
##    nudge, FfaSpawns.pick skipping blocked and occupied spawns, TagSpawns.respawn_point skipping
##    occupied points.
## 2. An audit of all three arenas: every Spawns marker has a player-sized capsule of room on the
##    floor under it, every TeamZones marker's ring has room for a full team on distinct free
##    points, and tag respawns (sampled round anchors spread over the map) land on free floor.
## CHECK_VERBOSE=1 prints every PASS too. Exits 0 on a pass.

const ARENAS: Array[Array] = [
	["res://maps/arena_small_01.tscn", "small", 39.0],
	["res://maps/arena_medium_01.tscn", "medium", 52.0],
	["res://maps/arena_large_01.tscn", "large", 73.0],
]
## A Steam lobby holds 10 (SteamLobbies.create): tag's two teams can be uneven by one.
const TEAM_MAX: int = 6
## Tag respawn audit: anchors on this grid (m) out to each arena's floor radius.
const ANCHOR_GRID: float = 9.0
## A marker's floor is at most this far below it (m), so the spawn doesn't drop a player.
const MARKER_FLOOR_GAP: float = 1.0
const ORIGIN: Vector3 = Vector3(600, 0, -600)

var _failed: int = 0


func _ready() -> void:
	get_tree().create_timer(170.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	await _rules()
	for a: Array in ARENAS:
		await _arena(a[0] as String, a[1] as String, a[2] as float)
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _space() -> PhysicsDirectSpaceState3D:
	return get_viewport().find_world_3d().direct_space_state


## A floor with a crate (furniture) on spawn A, a wall beside spawn W, and open floor at B and C.
func _rules() -> void:
	var ground: StaticBody3D = _box(ORIGIN + Vector3(0, -0.5, 0), Vector3(120, 1, 120))
	var a: Vector3 = ORIGIN + Vector3(-20, 0, 0)
	var b: Vector3 = ORIGIN + Vector3(20, 0, 0)
	var c: Vector3 = ORIGIN + Vector3(0, 0, 25)
	var crate: StaticBody3D = _box(a + Vector3(0, 0.6, 0), Vector3(1.2, 1.2, 1.2))
	var w: Vector3 = ORIGIN + Vector3(0, 0, -25)
	var wall: StaticBody3D = _box(w + Vector3(0.3, 2, 0), Vector3(0.4, 4, 8))  # 0.1 m off the marker
	await _physics()
	var space: PhysicsDirectSpaceState3D = _space()
	var none: Array[Vector3] = []
	_check(not SpawnClearance.is_free(space, a), "a spawn inside a crate is not free")
	_check(SpawnClearance.is_free(space, b), "a spawn on open floor is free")
	_check(not SpawnClearance.is_free(space, w), "a spawn touching a wall is not free")
	_check(SpawnClearance.is_occupied(b, [b + Vector3(0.5, 0, 0)] as Array[Vector3]), "a player 0.5 m off occupies a spawn")
	_check(not SpawnClearance.is_occupied(b, [b + Vector3(3, 0, 0)] as Array[Vector3]), "a player 3 m off doesn't")
	_check(not SpawnClearance.is_occupied(b, [b + Vector3(0, 4, 0)] as Array[Vector3]), "a player on the floor above doesn't")
	var na: Variant = SpawnClearance.settle(space, a, none)
	_check(na is Vector3 and SpawnClearance.is_free(space, na as Vector3) and (na as Vector3).distance_to(a) <= SpawnClearance.NUDGE_REACH + 0.01, "a blocked spawn is nudged to free floor nearby (%s)" % na)
	var nw: Variant = SpawnClearance.settle(space, w, none)
	_check(nw is Vector3 and (nw as Vector3).x < w.x, "a spawn touching a wall is nudged away from it, not through it (%s)" % nw)
	var nb: Variant = SpawnClearance.settle(space, b, [b] as Array[Vector3])
	_check(nb is Vector3 and not SpawnClearance.is_occupied(nb as Vector3, [b] as Array[Vector3]), "an occupied spawn is nudged off the player (%s)" % nb)
	_check(SpawnClearance.settle(space, b, none) == b, "a free spawn stays where it is")
	# FfaSpawns.pick: A (in the crate) is farthest from the enemy, but blocked: its nudged point or another.
	var spawns: Array[Vector3] = [a, b, c]
	var enemy: Array[Vector3] = [ORIGIN + Vector3(40, 0, 0)]
	var p1: Vector3 = FfaSpawns.pick(spawns, enemy, space)
	_check(SpawnClearance.is_free(space, p1), "FFA never picks a blocked spot (%s)" % p1)
	var p2: Vector3 = FfaSpawns.pick([b, c] as Array[Vector3], [] as Array[Vector3], space, [b] as Array[Vector3])
	_check(not SpawnClearance.is_occupied(p2, [b] as Array[Vector3]), "FFA never spawns a player on another (%s)" % p2)
	var p3: Vector3 = FfaSpawns.pick([b] as Array[Vector3], [] as Array[Vector3], space, [b] as Array[Vector3])
	_check(not SpawnClearance.is_occupied(p3, [b] as Array[Vector3]) and SpawnClearance.is_free(space, p3), "FFA nudges off the only spawn when someone stands on it (%s)" % p3)
	# Tag: a respawn near a teammate anchor never lands on a player or a pending respawn.
	var ts: TagSpawns = TagSpawns.new(TagTuning.new(), [ORIGIN] as Array[Vector3], [ORIGIN, ORIGIN + Vector3(0, 0, 40)] as Array[Vector3])
	var st: TagRound = TagRound.new(TagTuning.new(), 30)
	st.tag_pos = ORIGIN
	var pos: Dictionary[int, Vector3] = {1: ORIGIN, 2: ORIGIN}
	var teams: Dictionary[int, int] = {1: 0, 2: 0}
	var alive: Dictionary[int, bool] = {1: false, 2: true}
	var first: Vector3 = ts.respawn_point(1, 0, st, pos, teams, alive, space)
	var second: Vector3 = ts.respawn_point(1, 0, st, pos, teams, alive, space, [first] as Array[Vector3])
	_check(not SpawnClearance.is_occupied(second, [first] as Array[Vector3]), "tag respawn skips a point already handed out (%s vs %s)" % [second, first])
	crate.queue_free()
	wall.queue_free()
	ground.queue_free()
	await _physics()


func _arena(path: String, size_name: String, radius: float) -> void:
	var arena: Node3D = (load(path) as PackedScene).instantiate() as Node3D
	add_child(arena)
	await _physics()
	await _physics()
	var space: PhysicsDirectSpaceState3D = _space()
	for m: Node in arena.get_node(^"Spawns").get_children():
		if m is Marker3D:
			var at: Vector3 = (m as Marker3D).global_position
			var f: Variant = TagSpawns.floor_below(space, at)
			var ok: bool = f != null and at.y - (f as Vector3).y <= MARKER_FLOOR_GAP and SpawnClearance.is_free(space, f as Vector3)
			_check(ok, "%s: Spawns/%s at %s has room for a player%s" % [size_name, m.name, at, _blocker(space, f)])
	var tuning: TagTuning = load("res://modes/tag/tag_tuning.tres") as TagTuning
	var zones: Array[Vector3] = []
	var spots: Array[Vector3] = []
	for m: Node in arena.get_node(^"TeamZones").get_children():
		if m is Marker3D:
			zones.append((m as Marker3D).global_position)
	for m: Node in arena.get_node(^"TagSpots").get_children():
		if m is Marker3D:
			spots.append((m as Marker3D).global_position)
	var ts: TagSpawns = TagSpawns.new(tuning, spots, zones)
	for i: int in zones.size():
		var f: Variant = TagSpawns.floor_below(space, zones[i])
		_check(f != null and SpawnClearance.is_free(space, f as Vector3), "%s: TeamZones marker %d at %s has room for a player%s" % [size_name, i, zones[i], _blocker(space, f)])
		var pts: Array[Vector3] = ts.ring(zones[i], TEAM_MAX, space)
		var bad: Array[String] = []
		for j: int in pts.size():
			if not SpawnClearance.is_free(space, pts[j]):
				bad.append("%s blocked" % pts[j])
			for k: int in j:
				if SpawnClearance.is_occupied(pts[j], [pts[k]] as Array[Vector3]):
					bad.append("%s on %s" % [pts[j], pts[k]])
		_check(bad.is_empty(), "%s: TeamZones marker %d starts %d players on distinct free floor%s" % [size_name, i, TEAM_MAX, "" if bad.is_empty() else " (" + ", ".join(bad.slice(0, 3)) + ")"])
	# Tag respawns: anchors spread over the map (the tag dropped there), one enemy far off.
	var st: TagRound = TagRound.new(TagTuning.new(), 30)
	var bad_respawns: Array[String] = []
	var tried: int = 0
	var n: int = int(radius / ANCHOR_GRID)
	for gx: int in range(-n, n + 1):
		for gz: int in range(-n, n + 1):
			var anchor: Vector3 = Vector3(gx * ANCHOR_GRID, 1.0, gz * ANCHOR_GRID)
			if Vector2(anchor.x, anchor.z).length() > radius:
				continue
			var under: Variant = TagSpawns.floor_below(space, anchor)
			if under == null or not SpawnClearance.is_free(space, under as Vector3):
				continue
			st.tag_pos = under as Vector3
			var pos: Dictionary[int, Vector3] = {1: st.tag_pos, 2: st.tag_pos + Vector3(radius, 0, 0)}
			var teams: Dictionary[int, int] = {1: 0, 2: 1}
			var alive: Dictionary[int, bool] = {1: false, 2: true}
			var r: Vector3 = ts.respawn_point(1, 0, st, pos, teams, alive, space)
			tried += 1
			if not SpawnClearance.is_free(space, r):
				bad_respawns.append(str(r))
	_check(tried > 10 and bad_respawns.is_empty(), "%s: %d sampled tag respawns all land on free floor%s" % [size_name, tried, "" if bad_respawns.is_empty() else " (%d blocked: %s)" % [bad_respawns.size(), ", ".join(bad_respawns.slice(0, 4))]])
	arena.queue_free()
	await _physics()


## " (blocked by <collider>)" for a failing spot, for the FAIL line.
func _blocker(space: PhysicsDirectSpaceState3D, f: Variant) -> String:
	if f == null:
		return " (no floor under it)"
	var hits: Array[Dictionary] = SpawnClearance.overlaps(space, f as Vector3)
	if hits.is_empty():
		return ""
	var names: Array[String] = []
	for h: Dictionary in hits:
		var o: Object = h.get("collider")
		names.append(str((o as Node).get_path()) if o is Node else str(o))
	return " (blocked by %s)" % ", ".join(names)


func _box(pos: Vector3, size: Vector3) -> StaticBody3D:
	var body: StaticBody3D = StaticBody3D.new()
	body.collision_layer = Motor.L_WALL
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
