class_name TagSpawns
extends RefCounted
## Where tag mode puts things, with no nodes and no networking (the host's TagMatch uses it):
## each round's tag spot and the two teams' spawn zones, ring spawn points round a zone, the
## respawn point for a player who dies mid-round, and the floor under a dropped tag.
## Ported from TagRush (game.gd _server_begin_round, world.gd find_respawn / find_spawn_cluster).

## Zones this far apart at least (m), when no per-arena value is given. TagRush's
## Level.MIN_SPAWN_DIST is 30 m on its smallest map ("small"; "medium" 50, "large" 60, "classic"
## 70). Each arena here sets its own (Arena.min_zone_dist, an export on maps/arena.gd: 12/17/24 m
## for small/medium/large), which TagMatch passes to _init; this default is only the fallback.
const DEFAULT_MIN_ZONE_DIST: float = 30.0
## Height of an enemy's eyes above their feet (m): TagRush's world.gd _enemy_eyes.
const EYE_HEIGHT: float = 1.6
## A line of sight aims this far above the target's feet (m): TagRush's _seen_by, its lower ray.
const TARGET_HEIGHT: float = 1.0
## An enemy this close counts as seeing a respawn point, walls or not (TagRush's _seen_by, 12 m).
const SEEN_NEAR: float = 12.0
## Distance between neighboring ring points (m); a ring's radius is its number times this.
const RING_STEP: float = 1.5
## Points of each zone checked for line of sight (TagRush: at least 4 each).
const PROBE_COUNT: int = 4
## With a space, ring gives up looking for free floor after this many rings (24 m out).
const RING_MAX: int = 16
## Respawn points are tried ring by ring round the anchor: rings this far apart (m), this many
## of them (so out to 30 m), each ring's points about 3 m apart.
const RESPAWN_STEP: float = 3.0
const RESPAWN_RINGS: int = 10
## A respawn point is at least this far (m) from the anchor (TagRush's find_respawn, min_d = 6).
const MIN_ANCHOR_DIST: float = 6.0
## ...and this far in the rush and before it, when the anchor is a teammate or the team's zone
## (TagRush's find_respawn, min_d = 8 in RUSH).
const RUSH_ANCHOR_DIST: float = 8.0
## ...and this far when a hunter has no living teammate and the anchor is the runner, an enemy
## (TagRush's find_respawn, min_d = 25).
const LONE_HUNTER_DIST: float = 25.0
## Slack for comparing a ring's radius with a least distance (m).
const DIST_EPSILON: float = 0.01
## Random spread added to a pick's score (TagRush's randf() * 0.5) so equal picks vary.
const SCORE_JITTER: float = 0.5
## TagRush's score steps: last round's zone for a team, a spot already used, an uneven pair.
const LAST_ZONE_PENALTY: float = 4.0
const USED_SPOT_PENALTY: float = 2.0
const UNEVEN_PENALTY: float = 100.0
## floor_below's ray runs from this far above the point to this far below it (m). FLOOR_DOWN
## reaches the ground from anywhere under the sky barrier: it matches arena_contract_check's
## SKY_MAX_HEIGHT (100 m), with real headroom above all three arenas' ceilings (53 m small, 57 m
## medium, 69 m large).
const FLOOR_UP: float = 1.0
const FLOOR_DOWN: float = 100.0
## A standing player's test capsule (SpawnClearance's, kept here for the checks that size by it).
const CAPSULE_RADIUS: float = SpawnClearance.RADIUS
const CAPSULE_HEIGHT: float = SpawnClearance.HEIGHT

## The source of the score jitter. Tests set its seed for a repeatable run.
var rng: RandomNumberGenerator = RandomNumberGenerator.new()
## Zones this far apart at least (m); defaults to DEFAULT_MIN_ZONE_DIST, per-arena from _init.
var min_zone_dist: float = DEFAULT_MIN_ZONE_DIST

var _tuning: TagTuning
var _spots: Array[Vector3]
var _zones: Array[Vector3]
var _used_zones: Array[int] = []
var _used_spots: Array[int] = []
## The zone each team started last round in (index = team). Empty before the first round.
var _last_zones: Array[int] = []
var _last_spot: int = -1


func _init(tuning: TagTuning, spots: Array[Vector3], zones: Array[Vector3], zone_dist: float = DEFAULT_MIN_ZONE_DIST) -> void:
	_tuning = tuning
	_spots = spots
	_zones = zones
	self.min_zone_dist = zone_dist


## Forget the zones and spots used (a new match).
func reset_match() -> void:
	_used_zones.clear()
	_used_spots.clear()
	_last_zones.clear()
	_last_spot = -1


## Picks the next round: {"spot": tag spot index, "zones": [team 0's zone, team 1's zone]}.
## With fewer than two zones or no tag spot there is nothing to pick: it logs an error and
## returns {"spot": -1, "zones": []}, which the caller must check for.
## Zones well apart, both within even_distance_tolerance of the same distance to the tag, and no
## point of one zone in sight of the other's. Zones and spots not used yet this match come first,
## never a team's zone of last round if anything else works, and the tag always moves.
## Tries up to spawn_tries pairings, best first, then takes the best one whatever it sees.
func pick_round(space: PhysicsDirectSpaceState3D) -> Dictionary:
	if _zones.size() < 2 or _spots.is_empty():
		push_error("TagSpawns: a tag round needs 2 zones and 1 tag spot (%d zones, %d spots)" % [_zones.size(), _spots.size()])
		return {"spot": -1, "zones": [] as Array[int]}
	if _used_zones.size() >= _zones.size():
		_used_zones.assign(_used_zones.slice(-2))  # all used: start over
	if _used_spots.size() >= _spots.size():
		_used_spots.assign(_used_spots.slice(-1) if _spots.size() > 1 else [])
	var cands: Array[Array] = []  # [score, zone for team 0, zone for team 1, spot]
	for i: int in _zones.size():
		for j: int in _zones.size():
			if i == j or _zones[i].distance_to(_zones[j]) < min_zone_dist:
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
	var probes: Array[Array] = []  # each zone's probe points, built once
	for z: Vector3 in _zones:
		probes.append(ring(z, PROBE_COUNT, space))
	for k: int in tries:
		var c: Array = cands[k]
		if not _probes_see_each_other(probes[c[1] as int], probes[c[2] as int], space):
			pick = c
			break
	var zones: Array[int] = [pick[1] as int, pick[2] as int]
	_used_zones.append_array(zones)
	_last_zones = zones
	_last_spot = pick[3] as int
	_used_spots.append(_last_spot)
	return {"spot": _last_spot, "zones": zones.duplicate()}


## `count` points round a zone's marker, 1.5 m apart: the marker itself, then rings of 6, 12, 18...
## Given a `space`, only points a player can stand on (floor below, nothing solid in the way),
## each moved down onto its floor: it looks outward ring by ring until it has `count`, and after
## RING_MAX rings fills what is missing with the marker itself.
func ring(center: Vector3, count: int, space: PhysicsDirectSpaceState3D = null) -> Array[Vector3]:
	var out: Array[Vector3] = []
	var r: int = 0
	while out.size() < count and (space == null or r <= RING_MAX):
		for p: Vector3 in _ring_points(center, r, RING_STEP):
			var spot: Variant = p if space == null else _standable(space, p)
			if spot == null:
				continue
			out.append(spot as Vector3)
			if out.size() >= count:
				break
		r += 1
	while out.size() < count:
		out.append(center)
	return out


## Where `id` (on `team`) respawns. The anchor is the runner for the runner's team and the living
## hunter nearest the runner for the hunters (the runner, kept 25 m off, if no hunter lives).
## With nobody holding the tag: before the first pickup a living teammate, or the team's zone if
## there is none; after a drop, the tag.
## Standable points are tried ring by ring outward from the anchor. The nearest ring with a
## point no living enemy sees wins, and in it the point farthest from the nearest living enemy.
## If every point out to 30 m is seen: the one farthest from the nearest living enemy.
## A point one of `occupied` stands on (other players, respawns handed out) is never used.
func respawn_point(id: int, team: int, state: TagRound, positions: Dictionary[int, Vector3], teams: Dictionary[int, int], alive: Dictionary[int, bool], space: PhysicsDirectSpaceState3D, occupied: Array[Vector3] = []) -> Vector3:
	var found: Array = _anchor(id, team, state, positions, teams, alive)
	var anchor: Vector3 = found[0] as Vector3
	var min_dist: float = found[1] as float
	var enemies: Array[Vector3] = []
	for pid: int in positions:
		if pid != id and teams.get(pid, -1) != team and alive.get(pid, false):
			enemies.append(positions[pid])
	var best_seen: Variant = null
	var best_seen_d: float = -1.0
	for r: int in range(1, RESPAWN_RINGS + 1):
		if r * RESPAWN_STEP < min_dist - DIST_EPSILON:
			continue
		var best_unseen: Variant = null
		var best_unseen_d: float = -1.0
		for p: Vector3 in _ring_points(anchor, r, RESPAWN_STEP):
			var f: Variant = _standable(space, p)
			if f == null or SpawnClearance.is_occupied(f as Vector3, occupied):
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
	if under == null:
		return anchor
	var free: Variant = SpawnClearance.settle(space, under as Vector3, occupied)
	return free as Vector3 if free != null else under as Vector3


## The first world point under `pos` (a ray from 1 m above it to 40 m below), or null.
static func floor_below(space: PhysicsDirectSpaceState3D, pos: Vector3) -> Variant:
	var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(pos + Vector3(0, FLOOR_UP, 0), pos - Vector3(0, FLOOR_DOWN, 0), Combat.MASK_BODIES)
	var hit: Dictionary = space.intersect_ray(q)
	if hit.is_empty():
		return null
	return hit["position"] as Vector3


## [the point `id` respawns near (Vector3), the least distance from it (float)].
func _anchor(id: int, team: int, state: TagRound, positions: Dictionary[int, Vector3], teams: Dictionary[int, int], alive: Dictionary[int, bool]) -> Array:
	if state.holder != 0 and positions.has(state.holder):
		var runner: Vector3 = positions[state.holder]
		if team == state.holding_team:
			return [runner, MIN_ANCHOR_DIST]
		var anchor: Vector3 = runner
		var min_dist: float = LONE_HUNTER_DIST
		var best: float = INF
		for pid: int in positions:
			if pid != id and teams.get(pid, -1) == team and alive.get(pid, false):
				var d: float = positions[pid].distance_to(runner)
				if d < best:
					best = d
					anchor = positions[pid]
					min_dist = MIN_ANCHOR_DIST
		return [anchor, min_dist]
	if state.phase == TagRound.Phase.RUSH or state.phase == TagRound.Phase.PREROUND:
		for pid: int in positions:
			if pid != id and teams.get(pid, -1) == team and alive.get(pid, false):
				return [positions[pid], RUSH_ANCHOR_DIST]
		if team >= 0 and team < _last_zones.size():
			return [_zones[_last_zones[team]], RUSH_ANCHOR_DIST]
	return [state.tag_pos, MIN_ANCHOR_DIST]


## Ring number `r` round `center`: the center itself for 0, else 6 * r points at r * step meters.
func _ring_points(center: Vector3, r: int, step: float) -> Array[Vector3]:
	var out: Array[Vector3] = []
	var n: int = maxi(1, r * 6)
	for i: int in n:
		var a: float = TAU * i / n
		out.append(center + Vector3(cos(a), 0.0, sin(a)) * (r * step))
	return out


## The floor point under `pos` if a player can stand there, else null.
func _standable(space: PhysicsDirectSpaceState3D, pos: Vector3) -> Variant:
	var f: Variant = floor_below(space, pos)
	if f == null or not _is_free(space, f as Vector3):
		return null
	return f


## True if a ray from `eye` to just above `pos` meets no wall.
func _sees(space: PhysicsDirectSpaceState3D, eye: Vector3, pos: Vector3) -> bool:
	var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(eye, pos + Vector3(0, TARGET_HEIGHT, 0), Combat.MASK_WALLS)
	return space.intersect_ray(q).is_empty()


func _zones_see_each_other(a: int, b: int, space: PhysicsDirectSpaceState3D) -> bool:
	return _probes_see_each_other(ring(_zones[a], PROBE_COUNT, space), ring(_zones[b], PROBE_COUNT, space), space)


## True if any probe point of one zone has a clear line to any of the other's.
func _probes_see_each_other(pa: Array[Vector3], pb: Array[Vector3], space: PhysicsDirectSpaceState3D) -> bool:
	for from: Vector3 in pa:
		for to: Vector3 in pb:
			if _sees(space, from + Vector3(0, EYE_HEIGHT, 0), to):
				return true
	return false


## No wall or other solid where a player would stand at pos.
func _is_free(space: PhysicsDirectSpaceState3D, pos: Vector3) -> bool:
	return SpawnClearance.is_free(space, pos)


## Best first: lowest score, then lowest zone, zone and spot indices (so ties are by index).
func _cand_before(a: Array, b: Array) -> bool:
	for k: int in 4:
		if a[k] != b[k]:
			return a[k] < b[k]
	return false
