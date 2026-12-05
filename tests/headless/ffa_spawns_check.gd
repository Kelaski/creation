extends Node
## FfaSpawns (free-for-all spawn picks, docs/decisions/2026-12-05-ffa-spawn-sight.md): a wall
## test of the rule, then an audit of the small arena's seven Spawns markers (two indoors).
##   tests/tools/run_headless.sh ffa_spawns_check
## CHECK_VERBOSE=1 prints the audit: which spawns see which, and every one- and two-enemy pick.
## Exits 0 on a pass.

const SMALL_ARENA: String = "res://maps/arena_small_01.tscn"
## The rule test's spawns, far from the arena (which loads after it): S0 nearest the enemy and in
## the open, S1 farther and in the open, S2 a little nearer than S1 but behind the wall.
const ORIGIN: Vector3 = Vector3(500, 0, 500)
const ENEMY: Vector3 = ORIGIN
const S0: Vector3 = ORIGIN + Vector3(20, 0, 0)
const S1: Vector3 = ORIGIN + Vector3(40, 0, 0)
const S2: Vector3 = ORIGIN + Vector3(0, 0, 35)
## The roaming audit's grid (m), its reach from the arena's center, and the ray's start height.
const GRID: float = 3.0
const ROAM_RADIUS: float = 40.0
const ROAM_SKY: float = 40.0  ## under the sky barrier (53 m), over every roof (sightline_probe.SKY)
## A standing point this high (m) is above the street: a roof, a balcony or an upper floor.
const ROOF_Y: float = 2.5

var _failed: int = 0


func _ready() -> void:
	get_tree().create_timer(60.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	await _rule()
	await _small_arena()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _space() -> PhysicsDirectSpaceState3D:
	return get_viewport().find_world_3d().direct_space_state


## A floor and a wall between ENEMY and S2: S2 wins though S1 is farther, because S1 is seen.
func _rule() -> void:
	var ground: StaticBody3D = _box(ORIGIN + Vector3(0, -0.5, 0), Vector3(200, 1, 200))
	var spawns: Array[Vector3] = [S0, S1, S2]
	var enemies: Array[Vector3] = [ENEMY]
	await _physics()
	_check(FfaSpawns.pick(spawns, enemies, _space()) == S1, "open ground: the farthest spawn (S1)")
	var wall: StaticBody3D = _box(ORIGIN + Vector3(0, 2, 15), Vector3(10, 4, 1))
	await _physics()
	_check(not FfaSpawns.sees(_space(), ENEMY, S2), "the wall hides S2 from the enemy")
	_check(FfaSpawns.pick(spawns, enemies, _space()) == S2, "an unseen spawn beats a farther seen one (S2 over S1)")
	_check(FfaSpawns.pick(spawns, enemies, null) == S1, "no space: distance only (S1)")
	_check(FfaSpawns.pick(spawns, [] as Array[Vector3], _space()) == S0, "no enemies: the first spawn")
	_check(FfaSpawns.pick([] as Array[Vector3], enemies, _space()) == Vector3.ZERO, "no spawns: Vector3.ZERO")
	var near: Array[Vector3] = [S2 + Vector3(0, 0, 5)]
	_check(FfaSpawns.seen(S2, near, _space()), "an enemy within SEEN_NEAR sees a spawn, walls or not")
	var both: Array[Vector3] = [ENEMY, ORIGIN + Vector3(40, 0, 30)]
	_check(FfaSpawns.pick(spawns, both, _space()) == S2, "every spawn seen: the farthest from the nearest enemy (S2, 35 m)")
	wall.queue_free()
	ground.queue_free()
	await _physics()


## The small arena's spawns (the only map in play): one enemy anywhere on a spawn always leaves an
## unseen spawn to pick, and the pick is it. Two enemies on spawns: the audit lists the picks, and
## counts the pairs that leave no unseen spawn (the fallback, the farthest).
func _small_arena() -> void:
	var arena: Node3D = (load(SMALL_ARENA) as PackedScene).instantiate() as Node3D
	add_child(arena)
	await _physics()
	var spawns: Array[Vector3] = []
	var names: Array[String] = []
	for m: Node in arena.get_node(^"Spawns").get_children():
		if m is Marker3D:
			spawns.append((m as Marker3D).global_position)
			names.append(String(m.name))
	_check(spawns.size() == 7, "small: 7 spawns (%d)" % spawns.size())
	var space: PhysicsDirectSpaceState3D = _space()
	for i: int in spawns.size():
		var row: PackedStringArray = PackedStringArray()
		for j: int in spawns.size():
			if j != i:
				row.append("%s %.0f m %s" % [names[j], spawns[i].distance_to(spawns[j]), "SEEN" if FfaSpawns.sees(space, spawns[i], spawns[j]) else "hidden"])
		_check(true, "small audit: from %s: %s" % [names[i], ", ".join(row)])
	for i: int in spawns.size():
		var enemies: Array[Vector3] = [spawns[i]]
		var at: Vector3 = FfaSpawns.pick(spawns, enemies, space)
		var k: int = spawns.find(at)
		_check(not FfaSpawns.seen(at, enemies, space), "small: an enemy on %s -> %s (%.0f m), unseen" % [names[i], names[k], at.distance_to(spawns[i])])
	var exposed: int = 0
	var cases: int = 0
	for i: int in spawns.size():
		for j: int in range(i + 1, spawns.size()):
			var enemies: Array[Vector3] = [spawns[i], spawns[j]]
			var at: Vector3 = FfaSpawns.pick(spawns, enemies, space)
			var k: int = spawns.find(at)
			var hidden: bool = not FfaSpawns.seen(at, enemies, space)
			cases += 1
			if not hidden:
				exposed += 1
			_check(true, "small audit: enemies on %s and %s -> %s (%s, nearest %.0f m)" % [names[i], names[j], names[k], "unseen" if hidden else "SEEN, no unseen spawn left", FfaSpawns.nearest_enemy(at, enemies)])
	_check(true, "small audit: %d of %d two-enemy cases leave no unseen spawn" % [exposed, cases])
	_roaming(spawns, names, space)
	arena.queue_free()


## One enemy anywhere a player can stand (every GRID m, streets and roofs): how often each spawn
## is seen, how often the old farthest-only rule picked a seen spawn, and how often the new rule
## still has to (every spawn seen). The new rule must never pick a seen spawn while an unseen one
## is left.
func _roaming(spawns: Array[Vector3], names: Array[String], space: PhysicsDirectSpaceState3D) -> void:
	var seen_by: Array[int] = []
	seen_by.resize(spawns.size())
	seen_by.fill(0)
	var points: int = 0
	var old_seen: int = 0
	var new_seen: int = 0
	var wrong: int = 0
	var masks: Array[int] = []  ## per point: bit i set when spawn i is seen from it
	var longest: Array[float] = []
	longest.resize(spawns.size())
	longest.fill(0.0)
	var from_roof: Array[int] = []
	from_roof.resize(spawns.size())
	from_roof.fill(0)
	var n: int = ceili(ROAM_RADIUS / GRID)
	for gx: int in range(-n, n + 1):
		for gz: int in range(-n, n + 1):
			var top: Vector3 = Vector3(gx * GRID, ROAM_SKY, gz * GRID)
			if Vector2(top.x, top.z).length() > ROAM_RADIUS:
				continue
			var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(top, top - Vector3(0, ROAM_SKY + 5.0, 0), Combat.MASK_WALLS))
			if hit.is_empty() or (hit["normal"] as Vector3).y < 0.7:
				continue
			var at: Vector3 = hit["position"] as Vector3
			var enemies: Array[Vector3] = [at]
			points += 1
			var any_unseen: bool = false
			var far: Vector3 = spawns[0]
			var far_d: float = -1.0
			var mask: int = 0
			for i: int in spawns.size():
				var s: bool = FfaSpawns.seen(spawns[i], enemies, space)
				seen_by[i] += int(s)
				if s:
					mask |= 1 << i
					longest[i] = maxf(longest[i], at.distance_to(spawns[i]))
					from_roof[i] += int(at.y > ROOF_Y)
				any_unseen = any_unseen or not s
				if spawns[i].distance_to(at) > far_d:
					far_d = spawns[i].distance_to(at)
					far = spawns[i]
			old_seen += int(FfaSpawns.seen(far, enemies, space))
			var pick_seen: bool = FfaSpawns.seen(FfaSpawns.pick(spawns, enemies, space), enemies, space)
			new_seen += int(pick_seen)
			wrong += int(pick_seen and any_unseen)
			masks.append(mask)
	_check(points > 300, "small audit: %d standing points sampled" % points)
	for i: int in spawns.size():
		_check(true, "small audit: %s is seen from %d of %d points (%.0f%%, %d of them above the street), the longest line %.0f m" % [names[i], seen_by[i], points, 100.0 * seen_by[i] / points, from_roof[i], longest[i]])
	var all: int = (1 << spawns.size()) - 1
	var pairs: int = 0
	var boxed: int = 0
	for a: int in masks.size():
		for b: int in range(a + 1, masks.size()):
			pairs += 1
			boxed += int((masks[a] | masks[b]) == all)
	_check(true, "small audit: two enemies anywhere: %d of %d pairs of points see every spawn (%.2f%%)" % [boxed, pairs, 100.0 * boxed / pairs])
	_check(true, "small audit: farthest-only rule picks a seen spawn from %d points; the new rule from %d" % [old_seen, new_seen])
	_check(wrong == 0, "small: never a seen spawn while an unseen one is left (%d points)" % wrong)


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
