class_name LagCompensation
extends Node
## Host-side lag compensation. The host records every player's position and crouch each netfox
## tick, and tests a shot's ray against where players were at the tick the shooter was seeing
## (their view_tick, at most MAX_REWIND_TICKS back). Nothing is moved and no physics state is
## touched: this is an analytic ray-versus-capsule test. Walls are checked separately by Combat.

const MAX_REWIND_TICKS: int = 12  ## 200 ms at 60 Hz
## Late-shot ceiling (user decision, 2026-11-12, docs/decisions/2026-11-11-combat.md): a shot is never
## rewound more than 300 ms behind the host's current tick; past that it misses (not clamped forward).
const MAX_LATE_TICKS: int = 18
const HISTORY_TICKS: int = 64
const HEAD_STAND: float = 1.232  ## a hit above feet + this is a head shot, standing (TagRush's 1.4, 12% smaller body)
const HEAD_CROUCH: float = 0.722  ## and crouched (TagRush's 0.82)

## tick -> { player instance id -> { "player": Player, "pos": Vector3, "crouched": bool, "alive": bool } }
var _history: Dictionary = {}


## Call on the host once per tick (NetworkTime.after_tick) with every player.
func record(tick: int, players: Array[Player]) -> void:
	var entries: Dictionary = {}
	for p: Player in players:
		if not is_instance_valid(p):
			continue
		entries[p.get_instance_id()] = {
			"player": p,
			"pos": p.global_position,
			"crouched": p.motor.crouching,
			"alive": p.life.alive,
		}
	_history[tick] = entries
	for t: int in _history.keys():
		if t <= tick - HISTORY_TICKS:
			_history.erase(t)


## The tick to rewind to for a shot fired on `shot_tick` by a shooter who was seeing `view_tick`.
## The cap bounds how stale the shooter's VIEW may be, so it is measured from the shot's own tick,
## not from the host's tick when the shot arrives: the shot's travel time must not eat the allowance.
## HISTORY_TICKS covers shot_tick - MAX_REWIND_TICKS for a shot resolved up to ~50 ticks late.
func rewind_tick(shot_tick: int, view_tick: int) -> int:
	return clampi(view_tick, shot_tick - MAX_REWIND_TICKS, shot_tick)


## True when rewinding to `at_tick` would reach more than MAX_LATE_TICKS behind the host's `now_tick`:
## the shot then misses (no damage, no hit). Exactly MAX_LATE_TICKS back is still allowed.
func is_too_late(at_tick: int, now_tick: int) -> bool:
	return now_tick - at_tick > MAX_LATE_TICKS


## Players the ray passes through at `at_tick`, nearest first: {player, dist, point, head, low}.
## `skip(player) -> bool` excludes the shooter, teammates, the dead and the protected. Without
## `pierce` only the nearest is returned. A player recorded dead at that tick is never hit.
func ray_players(from: Vector3, dir: Vector3, max_dist: float, at_tick: int, skip: Callable, pierce: bool) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var entries: Dictionary = _entries_at(at_tick)
	var d: Vector3 = dir.normalized()
	for id: int in entries:
		var e: Dictionary = entries[id]
		var who: Variant = e.player  # untyped first: a player who has left is a freed instance here
		if not is_instance_valid(who) or not e.alive:
			continue
		var p: Player = who
		if skip.call(p):
			continue
		var feet: Vector3 = e.pos
		var h: float = _height(p, e.crouched)
		var t: float = CapsuleRay.hit(from, d, feet, h, p.motor.tuning.radius, max_dist)
		if t < 0.0:
			continue
		var point: Vector3 = from + d * t
		var rel: float = point.y - feet.y
		out.append({
			"player": p,
			"dist": t,
			"point": point,
			"head": rel > (HEAD_CROUCH if e.crouched else HEAD_STAND),
			"low": rel < h * 0.5,
		})
	out.sort_custom(func(x: Dictionary, y: Dictionary) -> bool: return x.dist < y.dist)
	if not pierce and out.size() > 1:
		out.resize(1)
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
	for t: int in range(tick, tick - HISTORY_TICKS, -1):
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
			"crouched": p.motor.crouching,
			"alive": p.life.alive,
		}
	return entries
