class_name RobotChase
extends RefCounted
## Which player one Scrapyard robot chases (docs/decisions/2026-12-07-scrapyard-mode.md, "Smarter
## robots"). It keeps its player until that player is gone (dead or cloaked) or stays out of reach,
## or until another player hurts it or comes much closer. A new player is the one with the fewest
## robots after them, the nearest of those. Server only.

## The player it chases (peer id), 0 for none yet.
var id: int = 0

## It is on a long way round to its player: getting no nearer is no reason to give up.
var patient: bool = false

var _held_t: float = 0.0  ## s since it took this player
var _hurt_by: int = 0
var _hurt_t: float = 0.0  ## s its last hit is still remembered
var _nearest: float = INF  ## the nearest it got to this player (m)
var _no_nearer_t: float = 0.0  ## s since it last got nearer
var _avoid: int = 0  ## a player it gave up on
var _avoid_t: float = 0.0


## Player `by` hurt it.
func hurt(by: int) -> void:
	_hurt_by = by
	_hurt_t = INF  # the next step starts the memory: it knows the number


## `delta` seconds on, the robot at `from`: keeps or changes its player among `at` (peer id ->
## feet). `loads`: how many robots chase each player now.
func step(delta: float, from: Vector3, at: Dictionary, loads: Dictionary[int, int], tactics: RobotTactics) -> void:
	_held_t += delta
	_hurt_t = minf(_hurt_t, tactics.hurt_memory_s + delta) - delta
	_avoid_t = maxf(_avoid_t - delta, 0.0)
	if not at.has(id):
		_take(_pick(from, at, loads))
		return
	var dist: float = from.distance_to(at[id] as Vector3)
	if dist < _nearest - tactics.nearer_by or dist < tactics.fight_range or patient:
		_nearest = dist
		_no_nearer_t = 0.0
	else:
		_no_nearer_t += delta
	if at.size() < 2 or _held_t < tactics.hold_s:
		return
	if _hurt_t > 0.0 and _hurt_by != id and at.has(_hurt_by):
		_take(_hurt_by)
		return
	for other: int in at:
		var d: float = from.distance_to(at[other] as Vector3)
		if other != id and not _avoided(other) and d < dist * tactics.closer_ratio and d < dist - tactics.closer_by:
			_take(other)
			return
	if _no_nearer_t >= tactics.give_up_s:
		_avoid = id
		_avoid_t = tactics.avoid_s
		_take(_pick(from, at, loads))


func _avoided(player: int) -> bool:
	return player == _avoid and _avoid_t > 0.0


## The player with the fewest robots after them, the nearest of those; one it gave up on only when
## there is nobody else. 0 with no players.
func _pick(from: Vector3, at: Dictionary, loads: Dictionary[int, int]) -> int:
	var best: int = 0
	var best_load: int = 0
	var best_d: float = INF
	for other: int in at:
		var n: int = loads.get(other, 0) + (1000 if _avoided(other) else 0)
		var d: float = from.distance_to(at[other] as Vector3)
		if best == 0 or n < best_load or (n == best_load and d < best_d):
			best = other
			best_load = n
			best_d = d
	return best


func _take(player: int) -> void:
	id = player
	_held_t = 0.0
	_hurt_t = 0.0
	_nearest = INF
	_no_nearer_t = 0.0
