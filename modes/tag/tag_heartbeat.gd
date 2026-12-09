class_name TagHeartbeat
extends Node
## The runner's heartbeat (docs/decisions/2026-12-05-runner-heartbeat.md): audio only, no HUD or
## visual cue. While the tag is held and its runner is alive, a heartbeat plays from the runner
## as this game displays them, heard in 3D by the other team only: the runner and their
## teammates don't hear it (keter, 2026-12-08).
## It beats faster as the round clock runs down: the clock is in the match's state, so every game
## hears the same tempo with no new networked state.
##
## Sound only: it reads TagMatch's state every frame and keeps its own time between beats in
## frame time, outside netfox rollback. TagView adds it as a child.

## A beat goes out on this game (only on the other team's). Sfx plays it; the checks listen here.
signal beat(pos: Vector3)

@export var tag_match: TagMatch
## Seconds between beats with the clock full.
@export var slow_interval: float = 1.0
## Seconds between beats with the clock at 0.
@export var fast_interval: float = 0.4

## Who this game is (their player id). Unset: this game's own peer id. The checks set it.
var listener: Callable = Callable()

## Seconds until the next beat (0: the next frame with a runner beats at once).
var until_next: float = 0.0


func _process(delta: float) -> void:
	step(delta)


## Moves `delta` seconds on; beats when it is time.
func step(delta: float) -> void:
	var runner: Player = _runner()
	if runner == null:
		until_next = 0.0  # a fresh pickup beats straight away
		return
	until_next -= delta
	if until_next > 0.0:
		return
	until_next = interval(_clock_fraction())
	if not _hears():
		return
	beat.emit(runner.global_position)
	Sfx.play_at("heartbeat", runner.global_position + Vector3(0.0, 1.2, 0.0))


## Seconds between beats with `fraction` of the round clock left (1 full, 0 run out).
func interval(fraction: float) -> float:
	return lerpf(fast_interval, slow_interval, clampf(fraction, 0.0, 1.0))


## The runner while the tag is held and they are alive and in this game; else null.
func _runner() -> Player:
	if tag_match == null or tag_match.state == null or tag_match.combat == null:
		return null
	var state: TagRound = tag_match.state
	if state.phase != TagRound.Phase.HELD or state.holder == 0:
		return null
	var p: Player = tag_match.combat.player_of(state.holder)
	return p if p != null and p.life.alive else null


## Whether this game hears the heartbeat: not on the holding team (the runner included). A game
## whose own team isn't known yet hears it.
func _hears() -> bool:
	var me: int = int(listener.call()) if listener.is_valid() else multiplayer.get_unique_id()
	if me == tag_match.state.holder:
		return false
	if tag_match.rules == null:
		return true
	return tag_match.rules.team_of(me) != tag_match.state.holding_team


func _clock_fraction() -> float:
	var full: float = tag_match.tuning.round_time if tag_match.tuning != null else 120.0
	var left: float = float(tag_match.state.time_left_ticks(int(tag_match.now_tick.call()))) / float(NetworkTime.tickrate)
	return left / full if full > 0.0 else 0.0
