class_name LagCompensation
extends Node
## Host-side lag compensation. The host records every player's position and crouch each netfox
## tick, and tests a shot's ray against where players were at the tick the shooter was seeing
## (their view_tick, at most MAX_REWIND_S back). Nothing is moved and no physics state is
## touched: the ray is tested analytically against the player's per-part hitboxes (PlayerHitboxes: head, torso, legs; a gap misses). Walls are
## checked separately by Combat.

## Limits are in seconds and turned into ticks at the tick rate in use (128 Hz since 2026-12-02).
const MAX_REWIND_S: float = 0.2  ## how stale a shooter's view may be
## Late-shot ceiling (user decision, 2026-11-12, docs/decisions/2026-11-11-combat.md): a shot is never
## rewound more than 300 ms behind the host's current tick; past that it misses (not clamped forward).
const MAX_LATE_S: float = 0.3
const HISTORY_S: float = 1.0  ## how long positions are kept

## tick -> { player instance id -> { "player": Player, "pos": Vector3, "yaw": float, "crouched": bool,
## "alive": bool, "lag": float } }
var _history: Dictionary = {}
var _oldest: int = 0  ## no tick before this one is kept


static func max_rewind_ticks() -> int:
	return roundi(MAX_REWIND_S * NetworkTime.tickrate)


static func max_late_ticks() -> int:
	return roundi(MAX_LATE_S * NetworkTime.tickrate)


static func history_ticks() -> int:
	return roundi(HISTORY_S * NetworkTime.tickrate)


## Call on the host for every tick netfox prepares (NetworkRollback.after_prepare_tick), with every
## player: a tick replayed because a joiner's input came late is recorded again, so the history ends
## up holding where everyone really was, not where a late joiner had been left standing.
func record(tick: int, players: Array[Player]) -> void:
	var entries: Dictionary = {}
	for p: Player in players:
		if not is_instance_valid(p):
			continue
		entries[p.get_instance_id()] = {
			"player": p,
			"pos": p.global_position,
			"yaw": p.rotation.y,
			"crouched": p.motor.crouching,
			"alive": p.life.alive,
			"lag": p.remote_view.lag_ticks if p.remote_view.active else 0.0,
		}
	_oldest = tick if _history.is_empty() else mini(_oldest, tick)
	_history[tick] = entries
	var gone: int = tick - history_ticks()
	while _oldest <= gone:
		_history.erase(_oldest)
		_oldest += 1


## The tick to rewind to for a shot fired on `shot_tick` by a shooter who was seeing `view_tick`.
## The cap bounds how stale the shooter's VIEW may be, so it is measured from the shot's own tick,
## not from the host's tick when the shot arrives: the shot's travel time must not eat the allowance.
## HISTORY_S covers shot_tick - MAX_REWIND_S for a shot resolved up to 0.8 s late.
func rewind_tick(shot_tick: int, view_tick: int) -> int:
	return clampi(view_tick, shot_tick - max_rewind_ticks(), shot_tick)


## True when rewinding to `at_tick` would reach more than MAX_LATE_S behind the host's `now_tick`:
## the shot then misses (no damage, no hit). Exactly MAX_LATE_S back is still allowed.
func is_too_late(at_tick: int, now_tick: int) -> bool:
	return now_tick - at_tick > max_late_ticks()


## Players the ray passes through as the shooter saw them, nearest first: {player, dist, point,
## head, low, part}: the part hit (PlayerHitboxes), head for the head, low for a leg. `at_tick` is
## the shooter's view (RemoteView.shown_tick); each player is taken a further
## `lag` ticks back, as RemoteView drew them (their own lateness, recorded at that tick).
## `skip(player) -> bool` excludes the shooter, teammates, the dead and the protected. Without
## `pierce` only the nearest is returned. A player recorded dead at that tick is never hit.
func ray_players(from: Vector3, dir: Vector3, max_dist: float, at_tick: int, skip: Callable, pierce: bool) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var entries: Dictionary = _entries_at(at_tick)
	var d: Vector3 = dir.normalized()
	for id: int in entries:
		var e: Dictionary = entries[id]
		var lag: int = roundi(float(e.get("lag", 0.0)))
		if lag > 0:
			e = _entries_at(at_tick - lag).get(id, e)
		var who: Variant = e.player  # untyped first: a player who has left is a freed instance here
		if not is_instance_valid(who) or not e.alive:
			continue
		var p: Player = who
		if skip.call(p):
			continue
		var feet: Vector3 = e.pos
		var hb: Dictionary = PlayerHitboxes.ray(from, d, feet, float(e.get("yaw", 0.0)), e.crouched, max_dist)
		if hb.is_empty():
			continue
		var t: float = hb.t
		out.append({
			"player": p,
			"dist": t,
			"point": from + d * t,
			"feet": feet,
			"head": hb.zone == PlayerHitboxes.Zone.HEAD,
			"low": hb.zone == PlayerHitboxes.Zone.LEGS,
			"part": hb.part,
		})
	out.sort_custom(func(x: Dictionary, y: Dictionary) -> bool: return x.dist < y.dist)
	if not pierce and out.size() > 1:
		out.resize(1)
	return out


## Players a box touches as the swinger saw them (the bat's swing): {player, point, part}, `point`
## on the body part nearest the box's middle. The box is centered on `center`, turned by `basis`,
## with half sizes `half`. `at_tick`, each player's own lateness and `skip` as ray_players.
func box_players(center: Vector3, basis: Basis, half: Vector3, at_tick: int, skip: Callable) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var entries: Dictionary = _entries_at(at_tick)
	var far: float = half.length() + 3.0  # no part of a body is this far from its feet
	for id: int in entries:
		var e: Dictionary = entries[id]
		var lag: int = roundi(float(e.get("lag", 0.0)))
		if lag > 0:
			e = _entries_at(at_tick - lag).get(id, e)
		var who: Variant = e.player  # untyped first: a player who has left is a freed instance here
		if not is_instance_valid(who) or not e.alive:
			continue
		var p: Player = who
		var feet: Vector3 = e.pos
		if feet.distance_to(center) > far or skip.call(p):
			continue
		var hb: Dictionary = PlayerHitboxes.box(center, basis, half, feet, float(e.get("yaw", 0.0)), e.crouched)
		if not hb.is_empty():
			out.append({"player": p, "point": hb.point, "part": hb.part})
	return out


## The point of the player's body (as it was at `at_tick`) nearest to p, for blasts. If the
## player has no record, their current position is used.
func body_point_near(player: Player, at_tick: int, p: Vector3) -> Vector3:
	var e: Dictionary = _entries_at(at_tick).get(player.get_instance_id(), {})
	var feet: Vector3 = e.get("pos", player.global_position)
	var crouched: bool = e.get("crouched", player.motor.crouching)
	return CapsuleRay.nearest_point(p, feet, _height(player, crouched), player.motor.tuning.radius)


func _height(p: Player, crouched: bool) -> float:
	var t: MoveTuning = p.motor.tuning
	return t.crouch_h if crouched else t.stand_h


## The records for a tick. A tick with no record uses the nearest recorded tick at or before it;
## a tick older than every record uses the oldest record; with no records at all (just after the
## host starts) the players' live positions are used, so a shot never fails open to "nobody".
func _entries_at(tick: int) -> Dictionary:
	if _history.is_empty():
		return _live_entries()
	for t: int in range(tick, tick - history_ticks(), -1):
		if _history.has(t):
			return _history[t]
	var oldest: int = _history.keys().min()
	return _history[oldest]


func _live_entries() -> Dictionary:
	var entries: Dictionary = {}
	for n: Node in get_tree().get_nodes_in_group(Player.GROUP):
		var p: Player = n as Player
		if p == null:
			continue
		entries[p.get_instance_id()] = {
			"player": p,
			"pos": p.global_position,
			"yaw": p.rotation.y,
			"crouched": p.motor.crouching,
			"alive": p.life.alive,
		}
	return entries
