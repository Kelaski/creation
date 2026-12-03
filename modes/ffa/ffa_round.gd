class_name FfaRound
extends RefCounted
## Free-for-all's match rules, with no nodes and no networking (the host's FfaMatch drives it, and
## every game keeps a copy filled by apply_dict). Times are network ticks; the clock is stored as
## the tick it runs out at (end_tick), so every game works the time left out for itself.
##
## IDLE -> COUNTDOWN (frozen, no damage) -> LIVE -> OVER, the kill target ending it at once. With a
## time limit, the clock running out gives the most kills the win; a tied lead goes to OVERTIME,
## where the next kill by one of the tied leaders wins (docs/decisions/2026-12-03-ffa-match-flow.md).
## Kills are counted elsewhere (MatchScores) and passed in.

enum Phase { IDLE, COUNTDOWN, LIVE, OVERTIME, OVER }

## Seconds of the frozen countdown before the match goes live (as tag's PREROUND).
const COUNTDOWN_TIME: float = 3.0

## Kills that win. 0: none (only the clock ends it).
var kill_target: int = 0
## Ticks the match lasts once live. 0: no limit.
var limit_ticks: int = 0
var phase: Phase = Phase.IDLE
## Players are frozen from this tick...
var freeze_from_tick: int = 0
## ...until this one (the countdown's end, when the match goes live).
var freeze_until_tick: int = 0
## The tick the clock runs out. 0: no clock.
var end_tick: int = 0
## OVERTIME: the tied leaders, ascending.
var leaders: Array[int] = []
## OVER: the winner's peer id. 0: none.
var winner: int = 0

var _countdown_ticks: int


func _init(tickrate: int) -> void:
	_countdown_ticks = roundi(COUNTDOWN_TIME * tickrate)


## Starts the countdown at start_tick.
func begin(start_tick: int) -> void:
	phase = Phase.COUNTDOWN
	freeze_from_tick = start_tick
	freeze_until_tick = start_tick + _countdown_ticks
	end_tick = freeze_until_tick + limit_ticks if limit_ticks > 0 else 0
	leaders.clear()
	winner = 0


## Kills count and damage lands.
func is_live() -> bool:
	return phase == Phase.LIVE or phase == Phase.OVERTIME


## Moves the match on to tick t (the host, every tick, after that tick's kills). `kills` by peer id,
## `players` the ids still in the match. True when this call ended the match.
func advance(t: int, kills: Dictionary, players: Array[int]) -> bool:
	if phase == Phase.COUNTDOWN and t >= freeze_until_tick:
		phase = Phase.LIVE
	if phase == Phase.LIVE and end_tick > 0 and t >= end_tick:
		return _decide(kills, players)
	return false


## A kill, after `kills` counted it. True when it wins the match.
func on_kill(killer: int, victim: int, kills: Dictionary) -> bool:
	if killer == victim or killer == 0:
		return false
	if phase == Phase.LIVE:
		if kill_target > 0 and int(kills.get(killer, 0)) >= kill_target:
			return _win(killer)
	elif phase == Phase.OVERTIME:
		if killer in leaders:
			return _win(killer)
	return false


## A player left. In OVERTIME they stop being a leader; if that leaves one, they win, and if none,
## the lead is worked out again among `players`. True when this ended the match.
func forget(id: int, kills: Dictionary, players: Array[int]) -> bool:
	if phase != Phase.OVERTIME or not id in leaders:
		return false
	leaders.erase(id)
	if leaders.size() == 1:
		return _win(leaders[0])
	if leaders.is_empty():
		return _decide(kills, players)
	return false


## The whole state, for the host's state event and for joiners.
func to_dict() -> Dictionary:
	return {
		"phase": phase,
		"kill_target": kill_target,
		"limit_ticks": limit_ticks,
		"freeze_from_tick": freeze_from_tick,
		"freeze_until_tick": freeze_until_tick,
		"end_tick": end_tick,
		"leaders": leaders.duplicate(),
		"winner": winner,
	}


func apply_dict(d: Dictionary) -> void:
	phase = int(d["phase"]) as Phase
	kill_target = int(d["kill_target"])
	limit_ticks = int(d["limit_ticks"])
	freeze_from_tick = int(d["freeze_from_tick"])
	freeze_until_tick = int(d["freeze_until_tick"])
	end_tick = int(d["end_tick"])
	leaders.assign(d["leaders"] as Array)
	winner = int(d["winner"])


## The clock ran out: the most kills among `players` wins, a tie goes to OVERTIME. Nobody left:
## the match ends with no winner.
func _decide(kills: Dictionary, players: Array[int]) -> bool:
	var best: int = -1
	var top: Array[int] = []
	for id: int in players:
		var k: int = int(kills.get(id, 0))
		if k > best:
			best = k
			top = [id]
		elif k == best:
			top.append(id)
	top.sort()
	if top.size() == 1:
		return _win(top[0])
	if top.is_empty():
		phase = Phase.OVER
		winner = 0
		return true
	phase = Phase.OVERTIME
	leaders = top
	return false


func _win(id: int) -> bool:
	phase = Phase.OVER
	winner = id
	leaders.clear()
	return true
