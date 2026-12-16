class_name InspectRelay
extends Node
## The inspect key (V; docs/decisions/2026-12-15-animation-redo.md): plays it on your own gun at once
## (or the bat's twirl, on Reload) and asks the host to tell the others, who see it on the gun you hold. Only drawn, outside rollback,
## as SprayLayer's sprays; each game cancels it from the state it already has (shots, aim, reloads).

const COOLDOWN_MS: int = 400  ## the host passes on no more than this often from one player

@export var combat: Combat

var _host_last: Dictionary[int, int] = {}  ## host: peer id -> msec of their last inspect


func _unhandled_input(event: InputEvent) -> void:
	var twirl: bool = event.is_action_pressed(&"reload")
	if not (twirl or event.is_action_pressed(PlayerInput.INSPECT_ACTION)) or event.is_echo() or PlayerInput.menu_open or combat == null:
		return
	var me: Player = combat.player_of(multiplayer.get_unique_id())
	if me != null and (me.view_model.twirl() if twirl else me.view_model.inspect()):
		req_inspect.rpc_id(Lobby.HOST_ID, twirl)
		if not twirl:
			get_viewport().set_input_as_handled()


@rpc("any_peer", "call_local", "reliable")
func req_inspect(twirl: bool = false) -> void:
	if not multiplayer.is_server() or combat == null:
		return
	var id: int = multiplayer.get_remote_sender_id()
	if id == 0:
		id = multiplayer.get_unique_id()
	var p: Player = combat.player_of(id)
	var now: int = Time.get_ticks_msec()
	if p == null or not combat.is_alive(p) or (_host_last.has(id) and now - _host_last[id] < COOLDOWN_MS):
		return
	_host_last[id] = now
	_ev_inspect.rpc(id, twirl)


@rpc("authority", "call_local", "reliable")
func _ev_inspect(id: int, twirl: bool) -> void:
	var p: Player = combat.player_of(id) if combat != null else null
	if p != null:
		p.world_model.inspect(twirl)
