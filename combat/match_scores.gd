class_name MatchScores
extends Node
## Every mode's scoreboard numbers: kills, deaths and ping per player, kept by the host and sent to
## every game in one reliable event when they change (and to a joiner before their player spawns).
## The top bar, the Tab scoreboard and the end screen read them; FfaMatch hears kill_counted.
## Not rollback state: a kill only counts once the host has decided it.
## Must sit at the same node path on every game (it's in the map scene) so its RPCs arrive.

## The numbers changed (on every game).
signal changed
## Host: a kill was counted (killer == victim for a self-kill; killer 0 for none).
signal kill_counted(killer: int, victim: int)

## Seconds between a game's ping reports.
const PING_EVERY: float = 2.0
## Pings above this (ms) show as this.
const MAX_PING: int = 999

## Host: counts the kills in its kill feed, and adds every player it registers.
@export var combat: Combat

var _scores: Dictionary[int, Array] = {}  ## peer id -> [kills, deaths, ping ms]
var _ping_left: float = PING_EVERY


func _ready() -> void:
	if combat != null and multiplayer.is_server():
		combat.kill_feed.connect(_on_kill_feed)
		combat.registered.connect(_on_registered)
	multiplayer.peer_disconnected.connect(_on_peer_disconnected)


## Each joined game reports its ping to the host every PING_EVERY seconds while the match runs. Its
## map can be up before the host's is loaded and after the host's is gone: a report would find no node.
func _process(delta: float) -> void:
	if multiplayer.is_server() or multiplayer.multiplayer_peer == null or Lobby.phase != Lobby.Phase.IN_MATCH:
		return
	_ping_left -= delta
	if _ping_left <= 0.0:
		_ping_left = PING_EVERY
		req_ping.rpc_id(1, roundi(NetworkTime.remote_rtt * 1000.0))


# ---- Reading (every game)

func ids() -> Array[int]:
	return _scores.keys()


func kills_of(id: int) -> int:
	return _field(id, 0)


func deaths_of(id: int) -> int:
	return _field(id, 1)


func ping_of(id: int) -> int:
	return _field(id, 2)


## Kills by peer id (FfaRound's input).
func kills() -> Dictionary[int, int]:
	var out: Dictionary[int, int] = {}
	for id: int in _scores:
		out[id] = kills_of(id)
	return out


## The scoreboard: {id, name, team, kills, deaths, ping} per player, most kills first, then fewer
## deaths, then id.
func rows(team_of: Callable, name_of: Callable) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for id: int in _scores:
		out.append({"id": id, "name": str(name_of.call(id)), "team": int(team_of.call(id)),
				"kills": kills_of(id), "deaths": deaths_of(id), "ping": ping_of(id)})
	out.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		if a["kills"] != b["kills"]:
			return a["kills"] > b["kills"]
		if a["deaths"] != b["deaths"]:
			return a["deaths"] < b["deaths"]
		return a["id"] < b["id"])
	return out


## The whole state, as the state event carries it.
func state() -> Dictionary:
	var out: Dictionary = {}
	for id: int in _scores:
		out[id] = _scores[id].duplicate()
	return out


## Takes the host's state (also tests). Anything that isn't a non-negative int becomes 0.
func apply_state(d: Dictionary) -> void:
	_scores.clear()
	for key: Variant in d:
		if not key is int:
			continue
		var e: Array = d[key] if d[key] is Array else []
		var nums: Array = []
		for i: int in 3:
			var v: Variant = e[i] if i < e.size() else 0
			nums.append(v if v is int and v >= 0 else 0)
		_scores[key as int] = nums
	changed.emit()


# ---- Host

## A player is in the match: they show with 0 / 0.
func add_player(id: int) -> void:
	if _scores.has(id):
		return
	_scores[id] = [0, 0, 0]
	_send()


## A kill (killer == victim: a self-kill, a death only; killer 0: no killer).
func note_kill(killer: int, victim: int) -> void:
	if victim != 0:
		add_player(victim)
		_scores[victim][1] += 1
	if killer != 0 and killer != victim:
		add_player(killer)
		_scores[killer][0] += 1
	_send()
	kill_counted.emit(killer, victim)


func set_ping(id: int, ms: int) -> void:
	if not _scores.has(id):
		return
	var v: int = clampi(ms, 0, MAX_PING)
	if _scores[id][2] == v:
		return
	_scores[id][2] = v
	_send()


func forget(id: int) -> void:
	if _scores.erase(id):
		_send()


## Gives a joining game the scores (the map calls it before that player spawns).
func send_snapshot_to(id: int) -> void:
	if multiplayer.is_server():
		_ev_state.rpc_id(id, state())


func _on_kill_feed(killer: int, victim: int, _weapon: String, _head: bool) -> void:
	note_kill(killer, victim)


func _on_registered(p: Player) -> void:
	add_player(combat.id_of(p))


func _on_peer_disconnected(id: int) -> void:
	if multiplayer.is_server():
		forget(id)


func _send() -> void:
	if multiplayer.is_server() and multiplayer.multiplayer_peer != null and is_inside_tree():
		_ev_state.rpc(state())
	else:
		changed.emit()


func _field(id: int, i: int) -> int:
	var e: Array = _scores.get(id, [])
	return int(e[i]) if i < e.size() else 0


# ---- Network

## A game's own ping (ms), to the host.
@rpc("any_peer", "call_remote", "unreliable")
func req_ping(ms: int) -> void:
	if multiplayer.is_server():
		set_ping(multiplayer.get_remote_sender_id(), ms)


@rpc("authority", "call_local", "reliable")
func _ev_state(d: Dictionary) -> void:
	if multiplayer.is_server():
		changed.emit()  # the host's own numbers are already current
		return
	apply_state(d)
