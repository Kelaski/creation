extends MoveTestBase
## TagSpawns on the test arena: zone and tag spot picks, ring points, respawn points, floor ray.
##   godot --headless --path . res://tests/headless/tag_spawns_check.tscn

## Four zones in a square at z 50 / 90 and four spots on the line x = 0. Every zone pair is far
## enough apart and, for the spots at z = 70, equally far from the tag.
const ZONES: Array[Vector3] = [Vector3(-40, 0.05, 50), Vector3(40, 0.05, 50), Vector3(-40, 0.05, 90), Vector3(40, 0.05, 90)]
const SPOTS: Array[Vector3] = [Vector3(0, 0.05, 70), Vector3(0, 0.05, 60), Vector3(0, 0.05, 80), Vector3(0, 0.05, 65)]
const EYE: Vector3 = Vector3(0, 1.6, 0)

var _tuning: TagTuning
var _wall: StaticBody3D


func _ready() -> void:
	await _setup(60.0)
	_tuning = TagTuning.new()
	_pick_in_the_open()
	_custom_min_zone_dist()
	_too_few_zones()
	await _add_wall()
	_walls_hide_a_pair()
	_picks_are_copies()
	_ring_points()
	_ring_on_free_floor()
	_respawn_near_the_runner()
	_respawn_out_of_sight()
	_respawn_anchors()
	await _remove_wall()
	_respawn_all_seen()
	_floor_ray()
	_finish()


func _space() -> PhysicsDirectSpaceState3D:
	return _p.get_world_3d().direct_space_state


func _spawns(rng_seed: int = 7) -> TagSpawns:
	var s: TagSpawns = TagSpawns.new(_tuning, SPOTS, ZONES)
	s.rng.seed = rng_seed
	return s


## A wall on the x = 0 line from z 20 to z 80 (2 m thick, so its faces are at x = -1 and x = 1):
## the pairs Z0-Z1, Z0-Z3 and Z2-Z1 can't see each other.
func _add_wall() -> void:
	_wall = StaticBody3D.new()
	_wall.collision_layer = Motor.L_WALL
	_wall.collision_mask = 0
	var shape: CollisionShape3D = CollisionShape3D.new()
	var box: BoxShape3D = BoxShape3D.new()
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
	_check(ZONES[zones[0]].distance_to(ZONES[zones[1]]) >= TagSpawns.DEFAULT_MIN_ZONE_DIST, "zones are well apart")


## With the default 30 m spacing, two zones 8 m apart never qualify as a pair; a smaller, custom
## min_zone_dist lets pick_round use them.
func _custom_min_zone_dist() -> void:
	var zones: Array[Vector3] = [Vector3(0, 0.05, 0), Vector3(8, 0.05, 0)]
	var spots: Array[Vector3] = [Vector3(4, 0.05, 20)]
	var s: TagSpawns = TagSpawns.new(_tuning, spots, zones, 5.0)
	var r: Dictionary = s.pick_round(_space())
	var zs: Array = r["zones"]
	_check(r["spot"] == 0 and zs.size() == 2, "a custom min_zone_dist of 5 m picks a round from zones 8 m apart (%s)" % [r])
	_check(zones[zs[0]].distance_to(zones[zs[1]]) >= 5.0, "...those zones are at least the custom 5 m apart")


## A map with fewer than two zones (or no tag spot) has no round to pick: the caller must check.
## (pick_round also logs an error here, which is expected in this run's output.)
func _too_few_zones() -> void:
	var one: Array[Vector3] = [ZONES[0]]
	var s: TagSpawns = TagSpawns.new(_tuning, SPOTS, one)
	var r: Dictionary = s.pick_round(_space())
	_check(r["spot"] == -1 and (r["zones"] as Array).is_empty(), "one zone: no pick, spot -1 and no zones (%s)" % [r])
	var none: Array[Vector3] = []
	s = TagSpawns.new(_tuning, none, ZONES)
	r = s.pick_round(_space())
	_check(r["spot"] == -1 and (r["zones"] as Array).is_empty(), "no tag spots: no pick either (%s)" % [r])


func _walls_hide_a_pair() -> void:
	var hidden: Array[Array] = [[0, 1], [1, 0], [0, 3], [3, 0], [2, 1], [1, 2]]
	# Half the pairs are hidden, so one seed could pass by luck: twelve seeds can't.
	var all_hidden: bool = true
	var picks: Array[Array] = []
	for rng_seed: int in range(1, 13):
		var zones: Array = _spawns(rng_seed).pick_round(_space())["zones"]
		picks.append(zones)
		all_hidden = all_hidden and zones in hidden
	_check(all_hidden, "with a wall, twelve seeds all pick a pair that can't see each other (%s)" % [picks])
	var s: TagSpawns = _spawns()
	var first: Array = s.pick_round(_space())["zones"]
	_check(first in hidden, "seed 7 too (%s)" % [first])
	var second: Array = s.pick_round(_space())["zones"]
	_check(second in hidden, "...and again the next round (%s)" % [second])
	_check(second[0] != first[0] and second[1] != first[1], "no team gets last round's zone (%s then %s)" % [first, second])
	# a new match forgets the used zones and last round's: the pick is still a hidden pair
	s.reset_match()
	var a: Array = s.pick_round(_space())["zones"]
	_check(a in hidden, "after reset_match a hidden pair again (%s)" % [a])


## The zones pick_round hands out are the caller's to change: TagSpawns keeps its own.
func _picks_are_copies() -> void:
	var s: TagSpawns = _spawns()
	var zones: Array = s.pick_round(_space())["zones"]
	var own: Vector3 = ZONES[zones[0]]
	zones[0] = zones[1]
	var st: TagRound = _fresh_state(TagRound.Phase.RUSH, 0, -1)
	var pos: Dictionary[int, Vector3] = {9: Vector3.ZERO}
	var teams: Dictionary[int, int] = {9: 0}
	var alive: Dictionary[int, bool] = {9: false}
	var pt: Vector3 = s.respawn_point(9, 0, st, pos, teams, alive, _space())
	_check(pt.distance_to(own) <= 10.0, "before a pickup with no teammates: near the team's own zone, whatever the caller did to the zones it was given (%.1f)" % pt.distance_to(own))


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


## Given a space, ring only returns points a player can stand on. (The wall is up.)
func _ring_on_free_floor() -> void:
	var s: TagSpawns = _spawns()
	var c: Vector3 = Vector3(-2.5, 0.05, 50)  # 1.5 m from the wall's west face
	var limit: float = -1.0 - TagSpawns.CAPSULE_RADIUS  # a capsule east of this touches the wall
	var plain_hits_wall: bool = false
	for p: Vector3 in s.ring(c, 4):
		plain_hits_wall = plain_hits_wall or p.x > limit
	_check(plain_hits_wall, "setup: the plain ring has a point in the wall")
	var pts: Array[Vector3] = s.ring(c, 4, _space())
	_check(pts.size() == 4, "ring with a space gives the 4 points asked for (%d)" % pts.size())
	var free: bool = true
	var on_floor: bool = true
	var apart: bool = true
	for i: int in pts.size():
		free = free and pts[i].x <= limit
		on_floor = on_floor and absf(pts[i].y) < 0.01
		for j: int in range(i + 1, pts.size()):
			apart = apart and pts[i].distance_to(pts[j]) >= 1.0
	_check(free, "...none of them in the wall (%s)" % [pts])
	_check(on_floor, "...each on the floor")
	_check(apart, "...all at least 1 m apart")
	var nowhere: Array[Vector3] = s.ring(Vector3(0, -100, 0), 3, _space())
	_check(nowhere.size() == 3, "no floor anywhere: it gives up and still returns 3 points (%d)" % nowhere.size())


func _fresh_state(phase: TagRound.Phase, holder: int, team: int) -> TagRound:
	var st: TagRound = TagRound.new(_tuning, 60)
	st.phase = phase
	st.holder = holder
	st.holding_team = team
	return st


## True if nothing stands between `eye_from` and a point 1 m above `pos`.
func _clear(pos: Vector3, eye_from: Vector3) -> bool:
	var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(eye_from, pos + Vector3(0, 1.0, 0), Combat.MASK_WALLS)
	return _space().intersect_ray(q).is_empty()


## (The wall is up.)
func _respawn_near_the_runner() -> void:
	var s: TagSpawns = _spawns()
	# runner id 1 (team 0) west of the wall, hunters 3 (and respawning 4) on team 1 to the east
	var pos: Dictionary[int, Vector3] = {1: Vector3(-15, 0.05, 60), 2: Vector3(-30, 0.05, 60), 3: Vector3(30, 0.05, 60), 4: Vector3(35, 0.05, 80)}
	var teams: Dictionary[int, int] = {1: 0, 2: 0, 3: 1, 4: 1}
	var alive: Dictionary[int, bool] = {1: true, 2: false, 3: true, 4: false}
	var st: TagRound = _fresh_state(TagRound.Phase.HELD, 1, 0)
	var pt: Vector3 = s.respawn_point(2, 0, st, pos, teams, alive, _space())
	_check(pt.distance_to(pos[1]) <= 20.0, "runner's teammate lands within 20 m of the runner (%.1f)" % pt.distance_to(pos[1]))
	_check(not _clear(pt, pos[3] + EYE), "...out of the enemy's sight")
	_check(absf(pt.y) < 0.1, "...on the floor (y %.2f)" % pt.y)
	# hunters respawn near the hunter nearest the runner
	var ph: Vector3 = s.respawn_point(4, 1, st, pos, teams, alive, _space())
	_check(ph.distance_to(pos[3]) <= 20.0, "a hunter lands within 20 m of the nearest hunter (%.1f)" % ph.distance_to(pos[3]))
	_check(not _clear(ph, pos[1] + EYE), "...out of the runner's sight")
	# the last hunter, with nobody to respawn beside: well away from the runner, behind cover
	var alone: Dictionary[int, bool] = {1: true, 2: false, 3: false, 4: false}
	var pl: Vector3 = s.respawn_point(4, 1, st, pos, teams, alone, _space())
	_check(pl.distance_to(pos[1]) >= 24.9, "a hunter with no living teammate lands at least 25 m from the runner (%.1f)" % pl.distance_to(pos[1]))
	_check(not _clear(pl, pos[1] + EYE), "...and out of the runner's sight")


## The filter itself: points an enemy sees, or is close to, lose to hidden ones. (The wall is up.)
func _respawn_out_of_sight() -> void:
	var s: TagSpawns = _spawns()
	var teams: Dictionary[int, int] = {1: 0, 2: 0, 3: 1}
	var alive: Dictionary[int, bool] = {1: true, 2: false, 3: true}
	var st: TagRound = _fresh_state(TagRound.Phase.HELD, 1, 0)
	# The runner stands just north of the wall's end; the enemy, east of the wall, sees round it.
	# 6 m from the runner, the point farthest from the enemy is one it sees.
	var pos: Dictionary[int, Vector3] = {1: Vector3(-6, 0.05, 88), 2: Vector3(-30, 0.05, 60), 3: Vector3(20, 0.05, 60)}
	var in_sight: Vector3 = Vector3(-9.0, 0.0, 93.2)
	var pt: Vector3 = s.respawn_point(2, 0, st, pos, teams, alive, _space())
	_check(_clear(in_sight, pos[3] + EYE) and in_sight.distance_to(pos[3]) > pt.distance_to(pos[3]), "setup: a point as near the runner and farther from the enemy is in the enemy's sight")
	_check(not _clear(pt, pos[3] + EYE), "the pick is hidden from the enemy instead (%s)" % [pt])
	_check(pt.distance_to(pos[1]) <= 7.0, "...and still beside the runner (%.1f)" % pt.distance_to(pos[1]))
	# An enemy 7 m from the runner, the wall between them: every point 6 m from the runner is
	# hidden, but within 12 m of the enemy, so none of them will do.
	var close: Dictionary[int, Vector3] = {1: Vector3(-3, 0.05, 60), 2: Vector3(-30, 0.05, 60), 3: Vector3(4, 0.05, 60)}
	var pn: Vector3 = s.respawn_point(2, 0, st, close, teams, alive, _space())
	_check(pn.distance_to(close[3]) >= TagSpawns.SEEN_NEAR, "an enemy behind a wall still rules out points within 12 m of it (%.1f)" % pn.distance_to(close[3]))
	_check(not _clear(pn, close[3] + EYE), "...the pick is out of its sight")
	_check(pn.distance_to(close[1]) <= 9.0, "...and near the runner (%.1f)" % pn.distance_to(close[1]))


## Who a respawn is near when nobody holds the tag.
func _respawn_anchors() -> void:
	var s: TagSpawns = _spawns()
	var tag: Vector3 = Vector3(-15, 0.05, 60)
	var pos: Dictionary[int, Vector3] = {2: Vector3(-30, 0.05, 60), 5: Vector3(-60, 0.05, 80)}
	var teams: Dictionary[int, int] = {2: 0, 5: 0}
	var alive: Dictionary[int, bool] = {2: false, 5: true}
	var dropped: TagRound = _fresh_state(TagRound.Phase.DROPPED, 0, 0)
	dropped.tag_pos = tag
	var pd: Vector3 = s.respawn_point(2, 0, dropped, pos, teams, alive, _space())
	_check(pd.distance_to(tag) <= 10.0, "tag dropped: near the tag, not the living teammate (%.1f from the tag)" % pd.distance_to(tag))
	var rush: TagRound = _fresh_state(TagRound.Phase.RUSH, 0, -1)
	rush.tag_pos = tag
	var pr: Vector3 = s.respawn_point(2, 0, rush, pos, teams, alive, _space())
	_check(pr.distance_to(pos[5]) <= 10.0, "before a pickup: near a living teammate (%.1f)" % pr.distance_to(pos[5]))
	var nobody: Dictionary[int, bool] = {2: false, 5: false}
	var pt: Vector3 = s.respawn_point(2, 0, dropped, pos, teams, nobody, _space())
	_check(pt.distance_to(tag) <= 10.0, "tag dropped, no teammates: near the tag (%.1f)" % pt.distance_to(tag))
	# TagRush's find_respawn keeps 6 m off the anchor (8 m in the rush), with no enemy to steer by
	_check(pd.distance_to(tag) >= 6.0 - 0.01, "tag dropped: at least 6 m from the tag (%.1f)" % pd.distance_to(tag))
	_check(pr.distance_to(pos[5]) >= 8.0 - 0.01, "rush: at least 8 m from the teammate anchor (%.1f)" % pr.distance_to(pos[5]))


## No wall, an enemy in the open: every point is seen, so the one farthest from the enemy.
func _respawn_all_seen() -> void:
	var s: TagSpawns = _spawns()
	var pos: Dictionary[int, Vector3] = {1: Vector3(40, 0.05, 70), 2: Vector3(60, 0.05, 60), 3: Vector3(40, 0.05, 85)}
	var teams: Dictionary[int, int] = {1: 0, 2: 0, 3: 1}
	var alive: Dictionary[int, bool] = {1: true, 2: false, 3: true}
	var st: TagRound = _fresh_state(TagRound.Phase.HELD, 1, 0)
	var pa: Vector3 = s.respawn_point(2, 0, st, pos, teams, alive, _space())
	_check(_clear(pa, pos[3] + EYE), "setup: with no cover the enemy sees the pick")
	_check(pa.distance_to(pos[1]) <= 30.5, "all seen: still a point round the runner (%.1f)" % pa.distance_to(pos[1]))
	_check(pa.distance_to(pos[3]) >= 40.0, "...the one farthest from the enemy (%.1f)" % pa.distance_to(pos[3]))


func _floor_ray() -> void:
	var s: TagSpawns = _spawns()
	var hit: Variant = s.floor_below(_space(), Vector3(-30, 0.05, 70))
	_check(hit is Vector3 and absf((hit as Vector3).y) < 0.01, "floor_below over the floor: y ~ 0 (%s)" % [hit])
	hit = s.floor_below(_space(), Vector3(-30, -100.0, 70))
	_check(hit == null, "floor_below at y = -100: null (%s)" % [hit])
	# A death just under the tallest sky-barrier ceiling (the large arena's, at 69 m) still drops to the ground.
	hit = s.floor_below(_space(), Vector3(-30, 68.5, 70))
	_check(hit is Vector3 and absf((hit as Vector3).y) < 0.01, "floor_below from y = 68.5 (under the 69 m large-arena ceiling): y ~ 0 (%s)" % [hit])
