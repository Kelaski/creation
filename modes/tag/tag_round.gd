@tool
class_name TagRound
extends RefCounted
## Tag mode's round rules, with no nodes and no networking (the host's TagMatch drives it, and
## every game keeps a copy filled by apply_dict). Times are network ticks: the clock is stored
## as the tick it runs out at (end_tick), so every game works the time left out for itself.
##
## PREROUND (frozen countdown) -> RUSH (tag on its spot, clock not started) -> HELD <-> DROPPED
## -> ROUND_END or MATCH_END. The clock starts at the first pickup and keeps running while the
## tag is on the ground. If it runs out there, it's overtime: the next pickup wins the round.

enum Phase { IDLE, PREROUND, RUSH, HELD, DROPPED, ROUND_END, MATCH_END }
enum Announce { PICKUP, DROP, RUNNER_KILL, OVERTIME, ROUND_WON, MATCH_WON }

## PICKUP: a = player id, b = team. DROP: a = the old holder, b = its team. RUNNER_KILL: a = the
## runner, b = its team. OVERTIME: nothing. ROUND_WON / MATCH_WON: a = the winning team.
signal announced(kind: Announce, a: int, b: int)

var phase: Phase = Phase.IDLE
## PREROUND: the tick RUSH starts. ROUND_END / MATCH_END: the tick the next round may start.
var phase_end_tick: int = 0
## HELD / DROPPED: the tick the clock runs out.
var end_tick: int = 0
## Ticks on the clock while it isn't running: the full round in PREROUND / RUSH, and what was
## left when the round was won in ROUND_END / MATCH_END.
var paused_left: int = 0
## Players are frozen from this tick...
var freeze_from_tick: int = 0
## ...until this one (the end of PREROUND).
var freeze_until_tick: int = 0
var round_num: int = 0
var scores: Array[int] = [0, 0]
## The team that won the match (MATCH_END). -1 = none.
var match_winner: int = -1
## The runner's player id. 0 = nobody.
var holder: int = 0
## The team that last held the tag this round (it stays after a drop, for the pickup bonus). -1 = none yet.
var holding_team: int = -1
## Index of this round's tag spot. -1 = none.
var spot: int = -1
## Where the tag lies (its spot, or where it was dropped). Not updated while it's carried.
var tag_pos: Vector3 = Vector3.ZERO
## The overtime announcement went out this round.
var overtime_told: bool = false

var _tuning: TagTuning
var _round_ticks: int
var _preround_ticks: int
var _round_end_ticks: int
var _match_end_ticks: int
var _enemy_bonus_ticks: int
var _team_bonus_ticks: int
var _runner_kill_ticks: int
var _highlight_ticks: int


func _init(tuning: TagTuning, tickrate: int) -> void:
	_tuning = tuning
	_round_ticks = roundi(tuning.round_time * tickrate)
	_preround_ticks = roundi(tuning.preround_time * tickrate)
	_round_end_ticks = roundi(tuning.round_end_time * tickrate)
	_match_end_ticks = roundi(tuning.match_end_time * tickrate)
	_enemy_bonus_ticks = roundi(tuning.enemy_pickup_bonus * tickrate)
	_team_bonus_ticks = roundi(tuning.team_pickup_bonus * tickrate)
	_runner_kill_ticks = roundi(tuning.runner_kill_reward * tickrate)
	_highlight_ticks = roundi(tuning.highlight_time * tickrate)
	paused_left = _round_ticks


## Starts the next round's countdown at start_tick, with the tag on spot_index at pos.
func begin_round(start_tick: int, spot_index: int, pos: Vector3) -> void:
	phase = Phase.PREROUND
	freeze_from_tick = start_tick
	freeze_until_tick = start_tick + _preround_ticks
	phase_end_tick = freeze_until_tick
	end_tick = 0
	paused_left = _round_ticks
	round_num += 1
	holder = 0
	holding_team = -1
	spot = spot_index
	tag_pos = pos
	overtime_told = false


## Moves the round on to tick t. The host calls it every tick, after that tick's deaths
## (a runner who dies on the tick the clock runs out drops the tag first: overtime, not a win).
func advance(t: int) -> void:
	match phase:
		Phase.PREROUND:
			if t >= phase_end_tick:
				phase = Phase.RUSH
		Phase.HELD:
			if t >= end_tick:
				_round_won(holding_team, t)
		Phase.DROPPED:
			if t >= end_tick and not overtime_told:
				overtime_told = true
				announced.emit(Announce.OVERTIME, 0, 0)


## True once the round-end (or match-end) wait is over and the next round should begin.
## After a match it also clears the scores and the round number, for a new match.
func wants_new_round(t: int) -> bool:
	if phase != Phase.ROUND_END and phase != Phase.MATCH_END:
		return false
	if t < phase_end_tick:
		return false
	if phase == Phase.MATCH_END:
		scores = [0, 0]
		round_num = 0
		match_winner = -1
	return true


## Player id (on team) takes the tag at tick t. Ignored unless can_pick_up().
func pickup(id: int, team: int, t: int) -> void:
	if not can_pick_up():
		return
	if is_overtime(t):
		holder = id
		holding_team = team
		announced.emit(Announce.PICKUP, id, team)
		_round_won(team, t)
		return
	if phase == Phase.RUSH:
		end_tick = t + _round_ticks
	else:
		var left: int = maxi(0, end_tick - t)
		var bonus: int = _team_bonus_ticks if team == holding_team else _enemy_bonus_ticks
		end_tick = t + mini(_round_ticks, left + bonus)
	holder = id
	holding_team = team
	phase = Phase.HELD
	announced.emit(Announce.PICKUP, id, team)


## The runner lost the tag (died or left) at tick t; it now lies at pos. The clock keeps running.
func drop(pos: Vector3, _t: int) -> void:
	if phase != Phase.HELD:
		return
	var old: int = holder
	holder = 0
	tag_pos = pos
	phase = Phase.DROPPED
	announced.emit(Announce.DROP, old, holding_team)


## The runner got a kill at tick t: time comes off the clock (never below zero).
func runner_kill(t: int) -> void:
	if phase != Phase.HELD:
		return
	end_tick = maxi(t, end_tick - _runner_kill_ticks)
	announced.emit(Announce.RUNNER_KILL, holder, holding_team)


## Ticks left on the clock at tick t.
func time_left_ticks(t: int) -> int:
	if phase == Phase.HELD or phase == Phase.DROPPED:
		return maxi(0, end_tick - t)
	return paused_left


## How much of the runner's wall-highlight window is left at tick t: 1 as it starts (the last
## highlight_time seconds of a held tag) down to 0 as the clock runs out; -1 when nobody is
## highlighted (the tag isn't held, or more time is left).
func highlight_fraction(t: int) -> float:
	if phase != Phase.HELD or holder == 0 or _highlight_ticks <= 0:
		return -1.0
	var left: int = time_left_ticks(t)
	if left > _highlight_ticks:
		return -1.0
	return float(left) / float(_highlight_ticks)


func is_overtime(t: int) -> bool:
	return phase == Phase.DROPPED and t >= end_tick


## Damage counts and respawn countdowns run only in these phases.
func is_live() -> bool:
	return phase == Phase.RUSH or phase == Phase.HELD or phase == Phase.DROPPED


func can_pick_up() -> bool:
	return phase == Phase.RUSH or phase == Phase.DROPPED


## Seconds a player of victim_team stays dead: longer for the team carrying the tag.
func respawn_time(victim_team: int) -> float:
	if holder != 0 and victim_team == holding_team:
		return _tuning.respawn_time + _tuning.holder_respawn_penalty
	return _tuning.respawn_time


## The whole state, for the host's state event and for joiners.
func to_dict() -> Dictionary:
	return {
		"phase": phase,
		"phase_end_tick": phase_end_tick,
		"end_tick": end_tick,
		"paused_left": paused_left,
		"freeze_from_tick": freeze_from_tick,
		"freeze_until_tick": freeze_until_tick,
		"round_num": round_num,
		"scores": scores.duplicate(),
		"match_winner": match_winner,
		"holder": holder,
		"holding_team": holding_team,
		"spot": spot,
		"tag_pos": tag_pos,
		"overtime_told": overtime_told,
	}


func apply_dict(d: Dictionary) -> void:
	phase = int(d["phase"]) as Phase
	phase_end_tick = int(d["phase_end_tick"])
	end_tick = int(d["end_tick"])
	paused_left = int(d["paused_left"])
	freeze_from_tick = int(d["freeze_from_tick"])
	freeze_until_tick = int(d["freeze_until_tick"])
	round_num = int(d["round_num"])
	scores.assign(d["scores"] as Array)
	match_winner = int(d["match_winner"])
	holder = int(d["holder"])
	holding_team = int(d["holding_team"])
	spot = int(d["spot"])
	tag_pos = d["tag_pos"] as Vector3
	overtime_told = bool(d["overtime_told"])


func _round_won(team: int, t: int) -> void:
	if team < 0 or team >= scores.size():
		return
	paused_left = maxi(0, end_tick - t)
	scores[team] += 1
	holder = 0
	if scores[team] >= _tuning.rounds_to_win:
		phase = Phase.MATCH_END
		match_winner = team
		phase_end_tick = t + _match_end_ticks
		announced.emit(Announce.MATCH_WON, team, 0)
	else:
		phase = Phase.ROUND_END
		phase_end_tick = t + _round_end_ticks
		announced.emit(Announce.ROUND_WON, team, 0)
