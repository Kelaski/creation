class_name FfaMatch
extends Node
## Free-for-all's match, run by the host: the frozen countdown, the clock and overtime. The rules
## are FfaRound's (`state`); the kills are MatchScores'; Combat asks `rules` (FfaRules) whether
## damage counts. docs/decisions/2026-12-03-ffa-match-flow.md.
##
## Every game has this node and its own copy of `state`. The host sends the whole state in one
## reliable event each time it changes (and to a joiner before their player spawns); every game
## freezes its players from it.
## Must sit at the same node path on every game (it's in the map scene) so its RPCs arrive.
##
## Scene order: this node must come AFTER Combat in the map scene, as TagMatch does. Both run on
## NetworkTime.after_tick in tree order, and a kill on the clock's last tick must count before
## this node runs the clock out.

## `state` changed (on every game).
signal state_changed

@export var combat: Combat
@export var scores: MatchScores

var state: FfaRound
## Host: a match is running (start() was called). Off on the flag path, where FfaRules counts.
var active: bool = false
## The rules whose match_over this node emits (the map sets it).
var rules: MatchRules
## The host's current tick (NetworkTime.tick; replaceable for tests).
var now_tick: Callable = func() -> int: return NetworkTime.tick

var _sent: Dictionary = {}
var _over_told: bool = false


## On NetworkTime's tick only while in the tree, entering after Combat (it comes first in the scene).
func _enter_tree() -> void:
	NetworkTime.after_tick.connect(_on_after_tick)


func _exit_tree() -> void:
	NetworkTime.after_tick.disconnect(_on_after_tick)


func _ready() -> void:
	state = FfaRound.new(NetworkTime.tickrate)
	multiplayer.peer_disconnected.connect(_on_peer_disconnected)
	if scores != null:
		scores.kill_counted.connect(_on_kill_counted)
	if combat != null:
		combat.registered.connect(_freeze)
		if combat.get_parent() == get_parent() and get_index() < combat.get_index():
			push_error("FfaMatch: it must come after Combat in the scene (it has to tick after Combat does)")


## Host: starts the match: the countdown begins Combat.respawn_lead() ticks from now (so it reaches
## every game before it starts). kill_target 0: none; limit_minutes 0: no clock.
func start(kill_target: int, limit_minutes: int) -> void:
	if not multiplayer.is_server() or active:
		return
	active = true
	_over_told = false
	state.kill_target = kill_target
	state.limit_ticks = limit_minutes * 60 * NetworkTime.tickrate
	state.begin(int(now_tick.call()) + Combat.respawn_lead())
	_flush()


## Kills count and damage lands (FfaRules.combat_live). Not running: always.
func is_live() -> bool:
	return not active or state.is_live()


## Once per tick on the host (NetworkTime.after_tick), after that tick's kills.
func host_tick(tick: int) -> void:
	if not active or not multiplayer.is_server():
		return
	if state.advance(tick, scores.kills(), scores.ids()):
		_tell_over()
	_flush()


## Host: gives a joining game the state (the map calls it before that player spawns).
func send_snapshot_to(id: int) -> void:
	if multiplayer.is_server() and active:
		_ev_state.rpc_id(id, state.to_dict())


# ---- Host

func _on_after_tick(_delta: float, tick: int) -> void:
	host_tick(tick)


func _on_kill_counted(killer: int, victim: int) -> void:
	if not active or not multiplayer.is_server():
		return
	if state.on_kill(killer, victim, scores.kills()):
		_tell_over()
	_flush()


## A tied leader who leaves in overtime may leave the other the win. MatchScores (earlier in the
## scene) has already dropped them.
func _on_peer_disconnected(id: int) -> void:
	if not active or not multiplayer.is_server():
		return
	var left: Array[int] = scores.ids()
	left.erase(id)
	if state.forget(id, scores.kills(), left):
		_tell_over()
	_flush()


func _tell_over() -> void:
	if _over_told:
		return
	_over_told = true
	if rules != null:
		rules.match_over.emit(state.winner)


func _flush() -> void:
	var d: Dictionary = state.to_dict()
	if d != _sent:
		_sent = d
		_ev_state.rpc(d)


# ---- Every game

## The countdown's freeze, from the state's ticks. Before the first state arrives: no window.
func _freeze(p: Player) -> void:
	if state.freeze_until_tick <= 0:
		return
	p.frozen_from_tick = state.freeze_from_tick
	p.frozen_until_tick = state.freeze_until_tick


@rpc("authority", "call_local", "reliable")
func _ev_state(d: Dictionary) -> void:
	state.apply_dict(d)
	if combat != null:
		for id: int in combat.player_ids():
			_freeze(combat.player_of(id))
	state_changed.emit()
