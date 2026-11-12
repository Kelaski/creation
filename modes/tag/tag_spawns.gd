class_name TagSpawns
extends RefCounted
## Where tag mode puts things, with no nodes and no networking (the host's TagMatch uses it):
## each round's tag spot and the two teams' spawn zones, ring spawn points round a zone, the
## respawn point for a player who dies mid-round, and the floor under a dropped tag.
## Ported from TagRush (game.gd _server_begin_round, world.gd find_respawn / find_spawn_cluster).

## Zones this far apart at least (m). TagRush's Level.MIN_SPAWN_DIST per map size is 30 m on its
## smallest map ("small"; "medium" 50, "large" 60, "classic" 70); the arena maps here are small.
const MIN_ZONE_DIST: float = 30.0
## Height of an enemy's eyes above their feet (m): TagRush's world.gd _enemy_eyes.
const EYE_HEIGHT: float = 1.6
## A line of sight aims this far above the target's feet (m): TagRush's _seen_by, its lower ray.
const TARGET_HEIGHT: float = 1.0
## An enemy this close counts as seeing a respawn point, walls or not (TagRush's _seen_by, 12 m).
const SEEN_NEAR: float = 12.0
## Distance between neighbouring ring points (m); a ring's radius is its number times this.
const RING_STEP: float = 1.5
## Points of each zone checked for line of sight (TagRush: at least 4 each).
const PROBE_COUNT: int = 4
## Ring points tried round the anchor for a respawn: out to about 9 m.
const RESPAWN_CANDIDATES: int = 127
## A respawn point is at least this far (m) from the anchor.
const MIN_ANCHOR_DIST: float = 3.0
## Random spread added to a pick's score (TagRush's randf() * 0.5) so equal picks vary.
const SCORE_JITTER: float = 0.5
## TagRush's score steps: last round's zone for a team, a spot already used, an uneven pair.
const LAST_ZONE_PENALTY: float = 4.0
const USED_SPOT_PENALTY: float = 2.0
const UNEVEN_PENALTY: float = 100.0
## floor_below's ray runs from this far above the point to this far below it (m).
const FLOOR_UP: float = 1.0
const FLOOR_DOWN: float = 40.0
const CAPSULE_RADIUS: float = 0.42
const CAPSULE_HEIGHT: float = 1.75

## The source of the score jitter. Tests set its seed for a repeatable run.
var rng: RandomNumberGenerator = RandomNumberGenerator.new()

var _tuning: TagTuning
var _spots: Array[Vector3]
var _zones: Array[Vector3]
var _used_zones: Array[int] = []
var _used_spots: Array[int] = []
## The zone each team started last round in (index = team). Empty before the first round.
var _last_zones: Array[int] = []
var _last_spot: int = -1
var _capsule: CapsuleShape3D = CapsuleShape3D.new()


func _init(tuning: TagTuning, spots: Array[Vector3], zones: Array[Vector3]) -> void:
	_tuning = tuning
	_spots = spots
	_zones = zones
	_capsule.radius = CAPSULE_RADIUS
	_capsule.height = CAPSULE_HEIGHT


## Forget the zones and spots used (a new match).
func reset_match() -> void:
	_used_zones.clear()
	_used_spots.clear()
	_last_zones.clear()
	_last_spot = -1


## Picks the next round: {"spot": tag spot index, "zones": [team 0's zone, team 1's zone]}.
## Zones well apart, both within even_distance_tolerance of the same distance to the tag, and no
## point of one zone in sight of the other's. Zones and spots not used yet this match come first,
## never a team's zone of last round if anything else works, and the tag always moves.
## Tries up to spawn_tries pairings, best first, then takes the best one whatever it sees.
func pick_round(space: PhysicsDirectSpaceState3D) -> Dictionary:
	if _zones.size() < 2 or _spots.is_empty():
		return {"spot": 0, "zones": [0, 0]}
	if _used_zones.size() >= _zones.size():
		_used_zones.assign(_used_zones.slice(-2))  # all used: start over
	if _used_spots.size() >= _spots.size():
		_used_spots.assign(_used_spots.slice(-1) if _spots.size() > 1 else [])
	var cands: Array[Array] = []  # [score, zone for team 0, zone for team 1, spot]
	for i: int in _zones.size():
		for j: int in _zones.size():
			if i == j or _zones[i].distance_to(_zones[j]) < MIN_ZONE_DIST:
				continue
			var score: float = float(i in _used_zones) + float(j in _used_zones) + rng.randf() * SCORE_JITTER
			if _last_zones.size() == 2 and (i == _last_zones[0] or j == _last_zones[1]):
				score += LAST_ZONE_PENALTY
			for o: int in _spots.size():
				if _spots.size() > 1 and o == _last_spot:
					continue
				var uneven: float = absf(_spots[o].distance_to(_zones[i]) - _spots[o].distance_to(_zones[j]))
				var extra: float = USED_SPOT_PENALTY if o in _used_spots else 0.0
				if uneven > _tuning.even_distance_tolerance:
					extra += UNEVEN_PENALTY + uneven
				cands.append([score + extra, i, j, o])
	cands.sort_custom(_cand_before)
	var pick: Array = cands[0] if not cands.is_empty() else [0.0, 0, 1, 0]
	var tries: int = mini(_tuning.spawn_tries, cands.size())
	for k: int in tries:
		var c: Array = cands[k]
		if not _zones_see_each_other(c[1] as int, c[2] as int, space):
			pick = c
			break
	var zones: Array[int] = [pick[1] as int, pick[2] as int]
	_used_zones.append_array(zones)
	_last_zones = zones
	_last_spot = pick[3] as int
	_used_spots.append(_last_spot)
	return {"spot": _last_spot, "zones": zones}


## `count` points round a zone's marker, 1.5 m apart: the marker itself, then rings of 6, 12, 18...
func ring(center: Vector3, count: int) -> Array[Vector3]:
	var out: Array[Vector3] = []
	var r: int = 0
	while out.size() < count:
		var n: int = maxi(1, r * 6)
		for i: int in n:
			var a: float = TAU * i / n
			out.append(center + Vector3(cos(a), 0.0, sin(a)) * r * RING_STEP)
			if out.size() >= count:
				break
		r += 1
	return out


## Where `id` (on `team`) respawns. The anchor is the runner for the runner's team, the living
## hunter nearest the runner for the hunters, otherwise a living teammate (before a pickup, with
## none left: the team's zone; after a drop: the tag). Of the floor points round the anchor, the
## best is the one farthest from the nearest living enemy among those no living enemy sees (or
## the farthest of all, if every one is seen).
func respawn_point(id: int, team: int, state: TagRound, positions: Dictionary[int, Vector3], teams: Dictionary[int, int], alive: Dictionary[int, bool], space: PhysicsDirectSpaceState3D) -> Vector3:
	var anchor: Vector3 = _anchor(id, team, state, positions, teams, alive)
	var enemies: Array[Vector3] = []
	for pid: int in positions:
		if pid != id and teams.get(pid, -1) != team and alive.get(pid, false):
			enemies.append(positions[pid])
	var best_unseen: Variant = null
	var best_unseen_d: float = -1.0
	var best_seen: Variant = null
	var best_seen_d: float = -1.0
	for p: Vector3 in ring(anchor, RESPAWN_CANDIDATES):
		if p.distance_to(anchor) < MIN_ANCHOR_DIST:
			continue
		var f: Variant = floor_below(space, p)
		if f == null or not _is_free(space, f as Vector3):
			continue
		var pt: Vector3 = f as Vector3
		var nearest: float = INF
		var seen: bool = false
		for e: Vector3 in enemies:
			nearest = minf(nearest, e.distance_to(pt))
			seen = seen or e.distance_to(pt) < SEEN_NEAR or _sees(space, e + Vector3(0, EYE_HEIGHT, 0), pt)
		if seen:
			if nearest > best_seen_d:
				best_seen_d = nearest
				best_seen = pt
		elif nearest > best_unseen_d:
			best_unseen_d = nearest
			best_unseen = pt
	if best_unseen != null:
		return best_unseen as Vector3
	if best_seen != null:
		return best_seen as Vector3
	var under: Variant = floor_below(space, anchor)
	return under as Vector3 if under != null else anchor


## The first world point under `pos` (a ray from 1 m above it to 40 m below), or null.
func floor_below(space: PhysicsDirectSpaceState3D, pos: Vector3) -> Variant:
	var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(pos + Vector3(0, FLOOR_UP, 0), pos - Vector3(0, FLOOR_DOWN, 0), Combat.MASK_WALLS)
	var hit: Dictionary = space.intersect_ray(q)
	if hit.is_empty():
		return null
	return hit["position"] as Vector3


func _anchor(id: int, team: int, state: TagRound, positions: Dictionary[int, Vector3], teams: Dictionary[int, int], alive: Dictionary[int, bool]) -> Vector3:
	if state.holder != 0 and positions.has(state.holder):
		var runner: Vector3 = positions[state.holder]
		if team == state.holding_team:
			return runner
		var anchor: Vector3 = runner
		var best: float = INF
		for pid: int in positions:
			if pid != id and teams.get(pid, -1) == team and alive.get(pid, false):
				var d: float = positions[pid].distance_to(runner)
				if d < best:
					best = d
					anchor = positions[pid]
		return anchor
	for pid: int in positions:
		if pid != id and teams.get(pid, -1) == team and alive.get(pid, false):
			return positions[pid]
	if state.phase == TagRound.Phase.RUSH and team >= 0 and team < _last_zones.size():
		return _zones[_last_zones[team]]
	return state.tag_pos


## True if a ray from `eye` to just above `pos` meets no wall.
func _sees(space: PhysicsDirectSpaceState3D, eye: Vector3, pos: Vector3) -> bool:
	var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(eye, pos + Vector3(0, TARGET_HEIGHT, 0), Combat.MASK_WALLS)
	return space.intersect_ray(q).is_empty()


func _zones_see_each_other(a: int, b: int, space: PhysicsDirectSpaceState3D) -> bool:
	var pa: Array[Vector3] = ring(_zones[a], PROBE_COUNT)
	var pb: Array[Vector3] = ring(_zones[b], PROBE_COUNT)
	for from: Vector3 in pa:
		for to: Vector3 in pb:
			if _sees(space, from + Vector3(0, EYE_HEIGHT, 0), to):
				return true
	return false


## No wall or other solid where a player would stand at pos.
func _is_free(space: PhysicsDirectSpaceState3D, pos: Vector3) -> bool:
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = _capsule
	q.transform = Transform3D(Basis.IDENTITY, pos + Vector3(0, CAPSULE_HEIGHT * 0.5 + 0.075, 0))
	q.collision_mask = Combat.MASK_WALLS
	return space.intersect_shape(q, 1).is_empty()


## Best first: lowest score, then lowest zone, zone and spot indices (so ties are by index).
func _cand_before(a: Array, b: Array) -> bool:
	for k: int in 4:
		if a[k] != b[k]:
			return a[k] < b[k]
	return false
