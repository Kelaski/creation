extends MoveTestBase
## TagSpawns on the test arena: zone and tag spot picks, ring points, respawn points, floor ray.
##   godot --headless --path . res://tests/headless/tag_spawns_check.tscn

## Four zones in a square at z 50 / 90 and four spots on the line x = 0. Every zone pair is far
## enough apart and, for the spots at z = 70, equally far from the tag.
const ZONES: Array[Vector3] = [Vector3(-40, 0.05, 50), Vector3(40, 0.05, 50), Vector3(-40, 0.05, 90), Vector3(40, 0.05, 90)]
const SPOTS: Array[Vector3] = [Vector3(0, 0.05, 70), Vector3(0, 0.05, 60), Vector3(0, 0.05, 80), Vector3(0, 0.05, 65)]

var _tuning: TagTuning
var _wall: StaticBody3D


func _ready() -> void:
	await _setup(60.0)
	_tuning = TagTuning.new()
	await _pick_in_the_open()
	await _walls_hide_a_pair()
	await _ring_points()
	await _respawn_near_the_runner()
	await _floor_ray()
	_finish()


func _space() -> PhysicsDirectSpaceState3D:
	return _p.get_world_3d().direct_space_state


func _spawns() -> TagSpawns:
	var s := TagSpawns.new(_tuning, SPOTS, ZONES)
	s.rng.seed = 7
	return s


## A wall on the x = 0 line from z 20 to z 80: the pairs Z0-Z1, Z0-Z3 and Z2-Z1 can't see each other.
func _add_wall() -> void:
	_wall = StaticBody3D.new()
	_wall.collision_layer = Motor.L_WALL
	_wall.collision_mask = 0
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(2, 20, 60)
	shape.shape = box
	_wall.add_child(shape)
	add_child(_wall)
	_wall.global_position = Vector3(0, 10, 50)
	await get_tree().physics_frame
	await get_tree().physics_frame


func _remove_wall() -> void:
	_wall.queue_free()
	await get_tree().physics_frame
	await get_tree().physics_frame


func _pick_in_the_open() -> void:
	var s: TagSpawns = _spawns()
	var r: Dictionary = s.pick_round(_space())
	var zones: Array = r["zones"]
	var spot: int = r["spot"]
	_check(zones.size() == 2 and zones[0] != zones[1], "two different zones (%s)" % [zones])
	_check(spot >= 0 and spot < SPOTS.size(), "a valid spot (%d)" % spot)
	var d0: float = SPOTS[spot].distance_to(ZONES[zones[0]])
	var d1: float = SPOTS[spot].distance_to(ZONES[zones[1]])
	_check(absf(d0 - d1) <= _tuning.even_distance_tolerance, "zone distances to the tag differ by <= 10 m (%.1f, %.1f)" % [d0, d1])
	_check(ZONES[zones[0]].distance_to(ZONES[zones[1]]) >= TagSpawns.MIN_ZONE_DIST, "zones are well apart")


func _walls_hide_a_pair() -> void:
	await _add_wall()
	var hidden: Array[Array] = [[0, 1], [1, 0], [0, 3], [3, 0], [2, 1], [1, 2]]
	var s: TagSpawns = _spawns()
	var first: Array = (s.pick_round(_space())["zones"] as Array).duplicate()
	_check(first in hidden, "with a wall, a pair that can't see each other is chosen (%s)" % [first])
	var second: Array = (s.pick_round(_space())["zones"] as Array).duplicate()
	_check(second in hidden, "...again the next round (%s)" % [second])
	_check(second[0] != first[0] and second[1] != first[1], "no team gets last round's zone (%s then %s)" % [first, second])
	# the same picks again from a fresh seed's worth of matches: still never a repeat
	s.reset_match()
	var a: Array = (s.pick_round(_space())["zones"] as Array).duplicate()
	_check(a in hidden, "after reset_match a hidden pair again (%s)" % [a])


func _ring_points() -> void:
	var s: TagSpawns = _spawns()
	var c: Vector3 = ZONES[0]
	var pts: Array[Vector3] = s.ring(c, 4)
	_check(pts.size() == 4, "ring gives the 4 points asked for (%d)" % pts.size())
	var near: bool = true
	var apart: bool = true
	for i: int in pts.size():
		near = near and pts[i].distance_to(c) <= 3.0
		for j: int in range(i + 1, pts.size()):
			apart = apart and pts[i].distance_to(pts[j]) >= 1.0
	_check(near, "all within 3 m of the zone")
	_check(apart, "all at least 1 m apart")
	_check(s.ring(c, 20).size() == 20, "a bigger ring still gives what was asked")


func _fresh_state(phase: TagRound.Phase, holder: int, team: int) -> TagRound:
	var st := TagRound.new(_tuning, 60)
	st.phase = phase
	st.holder = holder
	st.holding_team = team
	return st


func _clear(pos: Vector3, eye_from: Vector3) -> bool:
	var q := PhysicsRayQueryParameters3D.create(eye_from, pos + Vector3(0, 1.0, 0), Combat.MASK_WALLS)
	return _space().intersect_ray(q).is_empty()


func _respawn_near_the_runner() -> void:
	var s: TagSpawns = _spawns()
	# runner id 1 (team 0) west of the wall, hunters 3 (and respawning 4) on team 1 to the east
	var pos: Dictionary[int, Vector3] = {1: Vector3(-15, 0.05, 60), 2: Vector3(-30, 0.05, 60), 3: Vector3(30, 0.05, 60), 4: Vector3(35, 0.05, 80)}
	var teams: Dictionary[int, int] = {1: 0, 2: 0, 3: 1, 4: 1}
	var alive: Dictionary[int, bool] = {1: true, 2: false, 3: true, 4: false}
	var st: TagRound = _fresh_state(TagRound.Phase.HELD, 1, 0)
	var pt: Vector3 = s.respawn_point(2, 0, st, pos, teams, alive, _space())
	_check(pt.distance_to(pos[1]) <= 20.0, "runner's teammate lands within 20 m of the runner (%.1f)" % pt.distance_to(pos[1]))
	_check(not _clear(pt, pos[3] + Vector3(0, 1.6, 0)), "...out of the enemy's sight")
	_check(absf(pt.y) < 0.1, "...on the floor (y %.2f)" % pt.y)
	# hunters respawn near the hunter nearest the runner
	var ph: Vector3 = s.respawn_point(4, 1, st, pos, teams, alive, _space())
	_check(ph.distance_to(pos[3]) <= 20.0, "a hunter lands within 20 m of the nearest hunter (%.1f)" % ph.distance_to(pos[3]))
	_check(not _clear(ph, pos[1] + Vector3(0, 1.6, 0)), "...out of the runner's sight")
	# no wall, enemy in the open: everyone is seen, a point near the anchor comes back anyway
	await _remove_wall()
	var pos2: Dictionary[int, Vector3] = {1: Vector3(-15, 0.05, 60), 2: Vector3(-30, 0.05, 60), 3: Vector3(-15, 0.05, 75)}
	var teams2: Dictionary[int, int] = {1: 0, 2: 0, 3: 1}
	var alive2: Dictionary[int, bool] = {1: true, 2: false, 3: true}
	var pa: Vector3 = s.respawn_point(2, 0, st, pos2, teams2, alive2, _space())
	_check(pa.distance_to(pos2[1]) <= 20.0, "all seen: still a point near the runner (%.1f)" % pa.distance_to(pos2[1]))
	# nothing held, no teammates: the tag's spot... falls back to the anchor's floor
	var st2: TagRound = _fresh_state(TagRound.Phase.DROPPED, 0, 0)
	st2.tag_pos = Vector3(-15, 0.05, 60)
	var pd: Vector3 = s.respawn_point(2, 0, st2, {2: pos2[2]}, {2: 0}, {2: false}, _space())
	_check(pd.distance_to(st2.tag_pos) <= 20.0, "no holder, no teammates: near the tag (%.1f)" % pd.distance_to(st2.tag_pos))


func _floor_ray() -> void:
	var s: TagSpawns = _spawns()
	var hit: Variant = s.floor_below(_space(), Vector3(-30, 0.05, 70))
	_check(hit is Vector3 and absf((hit as Vector3).y) < 0.01, "floor_below over the floor: y ~ 0 (%s)" % [hit])
	hit = s.floor_below(_space(), Vector3(-30, -100.0, 70))
	_check(hit == null, "floor_below at y = -100: null (%s)" % [hit])
