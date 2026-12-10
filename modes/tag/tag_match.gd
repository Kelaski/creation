class_name TagMatch
extends Node
## Tag mode's match, run by the host: it starts rounds, moves the round on every tick, hands the
## tag to whoever reaches it, drops it when the runner dies or leaves, and tells every game.
## The rules of a round are TagRound's (`state`); where things go is TagSpawns'; Combat asks
## `rules` (a TagRules) about teams, respawns and when damage counts.
##
## Every game has this node and its own copy of `state`. The host sends the whole state in one
## reliable event each time it changes (and to a joiner), then the announcements that came with
## the change, so a handler of `announced` already sees the new state.
## Must sit at the same node path on every game (it's in the map scene) so its RPCs arrive.
##
## Scene order: this node must come AFTER Combat in the map scene. Both run on
## NetworkTime.after_tick, in the order they connected (their _ready order, so tree order), and
## Combat's tick can kill (Phantom's stuck damage): a runner who dies on the tick the clock runs
## out must drop the tag before this node moves the clock on. _ready reports the wrong order.

## `state` changed (on every game).
signal state_changed
## Something to tell the players (on every game). See TagRound.announced for a and b.
signal announced(kind: TagRound.Announce, a: int, b: int)

const TUNING_PATH: String = "res://modes/tag/tag_tuning.tres"
## Team names by team index (TagHud and the map's result text read them). Placeholders until the
## game has real team names.
const TEAM_NAMES: Array[String] = ["Red", "Blue"]

## Tag mode's numbers. Left empty: tag_tuning.tres.
@export var tuning: TagTuning
@export var combat: Combat
## Where the tag can start a round: the Marker3D children of this node.
@export var spots_root: Node3D
## Where a team can start a round: the Marker3D children of this node.
@export var zones_root: Node3D

var state: TagRound
## Host: a match is running (start() found a round to play).
var active: bool = false
var rules: TagRules
## Host: a finished match starts a new one after its end screen. False: it stays at MATCH_END
## and rules.match_over(team) tells the map (which sends everyone back to the lobby).
var auto_restart: bool = true
## The host's current tick (NetworkTime.tick; replaceable for tests).
var now_tick: Callable = func() -> int: return NetworkTime.tick
## Tag spot and zone positions (filled from spots_root / zones_root; tests can set them).
var spot_points: Array[Vector3] = []
var zone_points: Array[Vector3] = []
## Host: this round's tag spot.
var spot_pos: Vector3 = Vector3.ZERO
## Zones this far apart at least (m); per-arena, set by code (NetTestMap), never in a .tscn.
var min_zone_dist: float = TagSpawns.DEFAULT_MIN_ZONE_DIST

var _spawns: TagSpawns
var _sent: Dictionary = {}  ## the state last sent (without tag_pos while the tag is carried)
var _announces: Array[Array] = []  ## [kind, a, b] waiting for the next state event
var _warned_ring: bool = false
var _over_told: bool = false  ## Host: match_over went out for this match
## Host: players who left. Their Player can outlive the disconnect by a tick or more (the map
## frees it); it must not take the tag (back) meanwhile.
var _left: Dictionary[int, bool] = {}


## On NetworkTime's tick only while in the tree (out of it, a Match being freed, there is no
## multiplayer to ask). Entering after Combat (it comes first in the scene) keeps it ticking after.
func _enter_tree() -> void:
	NetworkTime.after_tick.connect(_on_after_tick)


func _exit_tree() -> void:
	NetworkTime.after_tick.disconnect(_on_after_tick)


func _ready() -> void:
	if tuning == null:
		tuning = load(TUNING_PATH) as TagTuning
	state = TagRound.new(tuning, NetworkTime.tickrate)
	state.announced.connect(_on_round_announced)
	rules = TagRules.new(self)
	spot_points.append_array(_marker_points(spots_root))
	zone_points.append_array(_marker_points(zones_root))
	multiplayer.peer_disconnected.connect(_on_peer_disconnected)
	if combat != null:
		combat.registered.connect(_on_registered)
		if combat.get_parent() == get_parent() and get_index() < combat.get_index():
			push_error("TagMatch: it must come after Combat in the scene (it has to tick after Combat does)")


## A team's name ("Nobody" for no team).
static func team_name(team: int) -> String:
	return TEAM_NAMES[team] if team >= 0 and team < TEAM_NAMES.size() else "Nobody"


## Host: starts the match with round 1. If the map has no round to play (fewer than two zones,
## or no tag spot) it reports that and the match stays off.
func start() -> void:
	if not multiplayer.is_server() or active:
		return
	_spawns = TagSpawns.new(tuning, spot_points, zone_points, min_zone_dist)
	active = true
	_begin_round(int(now_tick.call()))
	if active:
		_flush()


## True once the map's collision is in the physics world: there is floor under the first tag
## spot. A scene's collision (CSG) gets there a physics frame or two after the scene loads; a
## round picked before that finds no walls and no floor. The map waits for this before start().
func world_ready() -> bool:
	if spot_points.is_empty():
		return true
	return TagSpawns.floor_below(_space(), spot_points[0]) != null


## Host: the tick a round announced but not yet started begins on, or -1. Players move to their
## zones on that tick; a joiner spawned before it would be put by where their team stood in the
## old round and miss the move, so the map holds their spawn until it has passed.
func pending_round_tick() -> int:
	if active and int(now_tick.call()) <= state.freeze_from_tick:
		return state.freeze_from_tick
	return -1


## Once per tick on the host (NetworkTime.after_tick), after that tick's deaths.
func host_tick(tick: int) -> void:
	if not active or not multiplayer.is_server():
		return
	if state.holder != 0:
		var runner: Player = combat.player_of(state.holder)
		if runner != null:
			state.tag_pos = runner.global_position  # the host's copy only: where a leaver drops it
		else:
			_drop_at(state.tag_pos, tick)  # the runner's player is gone
	state.advance(tick)
	var ended: bool = state.phase == TagRound.Phase.MATCH_END
	if not ended or auto_restart:
		if state.wants_new_round(tick):
			if ended:
				_spawns.reset_match()
			_begin_round(tick)
	_pickups(tick)
	_tell_match_over()
	_flush()


## Host (from TagRules): a kill. The runner's death drops the tag where they died (on the floor
## below, or back on its spot if there is none); a kill by the runner takes time off the clock.
func on_kill(victim: int, killer: int) -> void:
	if not active or not multiplayer.is_server() or state.holder == 0:
		return
	var t: int = int(now_tick.call())
	if victim == state.holder:
		var p: Player = combat.player_of(victim)
		_drop_at(p.global_position if p != null else state.tag_pos, t)
	elif killer == state.holder:
		state.runner_kill(t)
	_flush()


## Host: where `id` respawns now. Live: anywhere on the map no living enemy sees, far from them and
## at least tuning.respawn_tag_clear from the tag (Combat.pick_safe_spawn; no pull toward teammates
## or the runner, docs/decisions/2026-12-10-spawn-anywhere.md). In the PREROUND freeze, or on a map
## with no spawn field: TagSpawns.respawn_point (near the team), with everyone's place, team and life.
func respawn_point(id: int) -> Vector3:
	if state.phase != TagRound.Phase.PREROUND:
		var safe: Variant = combat.pick_safe_spawn(id, tag_point(), tuning.respawn_tag_clear)
		if safe is Vector3:
			return safe
	var positions: Dictionary[int, Vector3] = {}
	var teams: Dictionary[int, int] = {}
	var alive: Dictionary[int, bool] = {}
	for pid: int in combat.player_ids():
		if _left.has(pid):
			continue  # gone: nobody to respawn near or hide from
		var p: Player = combat.player_of(pid)
		positions[pid] = p.global_position
		teams[pid] = rules.team_of(pid)
		alive[pid] = combat.is_alive(p)
	return _spawns.respawn_point(id, rules.team_of(id), state, positions, teams, alive, _space(), combat.occupied_points(id))


## Host: where the tag is now: on its runner, or where it lies.
func tag_point() -> Vector3:
	if state.holder != 0:
		var p: Player = combat.player_of(state.holder)
		if p != null:
			return p.global_position
	return state.tag_pos


## The whole state, as the state event carries it.
func snapshot() -> Dictionary:
	return state.to_dict()


## Host: gives a joining game the state (the map calls it before that player spawns).
func send_snapshot_to(id: int) -> void:
	if multiplayer.is_server() and active:
		_ev_state.rpc_id(id, snapshot())


# ---- Host

func _on_after_tick(_delta: float, tick: int) -> void:
	host_tick(tick)


## A player left. If it was the runner, the tag drops where they last stood.
func _on_peer_disconnected(id: int) -> void:
	rules.forget(id)
	if not multiplayer.is_server():
		return
	if active and state.holder != 0 and state.holder == id:
		_drop_at(state.tag_pos, int(now_tick.call()))
	_left[id] = true
	if active:
		_flush()


## Starts the next round's countdown respawn_lead() ticks after `t`: picks the tag spot and the
## zones, and respawns every player in their team's zone on that tick. Only from a phase that
## isn't live, so no kill can land between the announcement and the start.
func _begin_round(t: int) -> void:
	var space: PhysicsDirectSpaceState3D = _space()
	var pick: Dictionary = _spawns.pick_round(space)
	var spot: int = pick["spot"] as int
	if spot < 0:
		push_error("TagMatch: no tag round can be played on this map (it needs 2 spawn zones and a tag spot); the match is off")
		active = false
		return
	var zones: Array[int] = []
	zones.assign(pick["zones"] as Array)
	spot_pos = spot_points[spot]
	var start_tick: int = t + Combat.respawn_lead()
	var ids: Array[int] = combat.player_ids()
	ids.sort()
	var members: Array[Array] = [[], []]
	for id: int in ids:
		if not _left.has(id):  # a leaver whose Player is still there gets no place
			members[clampi(rules.team_of(id), 0, 1)].append(id)
	_left.clear()  # their Players are freed long before this round's RUSH
	var places: Dictionary[int, Vector3] = {}
	for team: int in 2:
		var count: int = members[team].size()
		if count == 0:
			continue
		var points: Array[Vector3] = _spawns.ring(zone_points[zones[team]], count, space)
		_warn_if_stacked(points, zones[team])
		for i: int in count:
			places[members[team][i] as int] = points[i]
	combat.round_reset(places, start_tick, "round@%d" % start_tick)
	state.begin_round(start_tick, spot, spot_pos)


## Host: the match just ended (a round win reached the target): tell the rules, once.
func _tell_match_over() -> void:
	if state.phase != TagRound.Phase.MATCH_END:
		_over_told = false
	elif not _over_told:
		_over_told = true
		if rules != null:
			rules.match_over.emit(state.match_winner)


## The first living player close enough to the tag takes it.
func _pickups(tick: int) -> void:
	if not state.can_pick_up():
		return
	var ids: Array[int] = combat.player_ids()
	ids.sort()
	for id: int in ids:
		var p: Player = combat.player_of(id)
		if _left.has(id) or not combat.is_alive(p):
			continue
		var d: Vector3 = p.global_position - state.tag_pos
		if Vector2(d.x, d.z).length() <= tuning.pickup_radius and absf(d.y) <= tuning.pickup_height:
			state.pickup(id, rules.team_of(id), tick)
			return


## Drops the tag on the floor below `pos`, or on the round's spot if there is none (a pit).
func _drop_at(pos: Vector3, t: int) -> void:
	var under: Variant = TagSpawns.floor_below(_space(), pos)
	state.drop(under as Vector3 if under != null else spot_pos, t)


## Sends the state if it changed, then the announcements since the last send.
func _flush() -> void:
	var d: Dictionary = state.to_dict()
	var key: Dictionary = d.duplicate()
	if state.holder != 0:
		key.erase("tag_pos")  # follows the runner on the host; nobody needs it until it drops
	if key != _sent:
		_sent = key
		_ev_state.rpc(d)
	var out: Array[Array] = _announces
	_announces = []
	for a: Array in out:
		_ev_announce.rpc(a[0] as int, a[1] as int, a[2] as int)


func _on_round_announced(kind: TagRound.Announce, a: int, b: int) -> void:
	_announces.append([kind, a, b])


## ring() fills up with the zone's marker when it finds too little free floor: players would
## start inside each other. Said once.
func _warn_if_stacked(points: Array[Vector3], zone: int) -> void:
	if _warned_ring:
		return
	for i: int in points.size():
		for j: int in i:
			if points[i].is_equal_approx(points[j]):
				_warned_ring = true
				push_warning("TagMatch: spawn zone %d has too little free floor for %d players; some start on the same point (move its marker)" % [zone, points.size()])
				return


func _space() -> PhysicsDirectSpaceState3D:
	return get_viewport().find_world_3d().direct_space_state


func _marker_points(root: Node3D) -> Array[Vector3]:
	var out: Array[Vector3] = []
	if root != null:
		for n: Node in root.get_children():
			if n is Marker3D:
				out.append((n as Marker3D).global_position)
	return out


# ---- Every game

func _on_registered(p: Player) -> void:
	_left.erase(combat.id_of(p))  # a new player under that id
	_freeze(p)


## The pre-round freeze, from the state's ticks. With no round yet (free-for-all, or before the
## first state arrives) the player keeps what they have: no window.
func _freeze(p: Player) -> void:
	if state.freeze_until_tick <= 0:
		return
	p.frozen_from_tick = state.freeze_from_tick
	p.frozen_until_tick = state.freeze_until_tick


# ---- Events (host -> everyone, the host included)

@rpc("authority", "call_local", "reliable")
func _ev_state(d: Dictionary) -> void:
	state.apply_dict(d)
	if combat != null:
		for id: int in combat.player_ids():
			_freeze(combat.player_of(id))
	state_changed.emit()


@rpc("authority", "call_local", "reliable")
func _ev_announce(kind: int, a: int, b: int) -> void:
	announced.emit(kind as TagRound.Announce, a, b)
