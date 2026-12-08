class_name CombatTeam
extends RefCounted
## The host's side of the abilities that reach other players, for Combat (which owns this):
## Interlink's links, UAV's pulses and Grapple's yank. Ported from TagRush (game_addons.gd
## request_link / _unlink / _linked_mate, uav.gd tick, player_addons.gd _grapple_yank) with its
## numbers. Abilities ask from inside the user's tick through AbilitySlots.host_request; each
## request is acted on once (replays repeat it).

const YANK_MIN_GAP: float = 2.0  ## s between grapple yanks of the same player (TagRush player_addons.gd)
const YANK_UP: float = 3.0  ## upward speed added to a yank
const YANK_RANGE_SLACK: float = 6.0  ## m past the grapple's reach a yank is still honoured
const AIM_RANGE_SLACK: float = 4.0  ## m: the host's view of both players can lag a little (TagRush)
const KEEP_S: float = 2.0  ## how long a request key is remembered

var _c: Combat
var _links: Dictionary[int, int] = {}  ## id -> partner, both ways
var _link_owner: Dictionary[int, int] = {}  ## who used Interlink -> their partner
var _uav_seen: Dictionary[int, int] = {}  ## id -> UAV pulses counted so far
var _last_yank: Dictionary[int, float] = {}  ## id -> host time a grapple last yanked them
var _seen: Dictionary[String, int] = {}  ## request keys acted on -> tick
var _seq: int = 0


func _init(c: Combat) -> void:
	_c = c


## A player was added (first time on this game): listen for its abilities' requests.
func connect_player(p: Player) -> void:
	p.slots.host_request.connect(_on_request.bind(p))


## A player was (re)registered: what it has counted so far is the baseline.
func reset(p: Player, id: int) -> void:
	_uav_seen[id] = p.slots.uav_pulse_count
	_last_yank.erase(id)


func forget(id: int) -> void:
	unlink(id)
	_uav_seen.erase(id)
	_last_yank.erase(id)


func _on_request(kind: StringName, target: Player, tick: int, p: Player) -> void:
	if not _c.multiplayer.is_server() or p.rollback.is_predicting():
		return
	var id: int = _c.id_of(p)
	var key: String = "%s@%d@%d" % [kind, id, tick]
	if _seen.has(key):
		return  # a replay
	_seen[key] = tick
	match kind:
		&"link":
			_request_link(p, id, target, tick)
		&"unlink":
			if _link_owner.has(id):
				unlink(id, false)  # the user's own state has already ended it and started the cooldown
		&"yank":
			_yank(p, id, target)


# ---- Interlink

## Who `id` is linked with (0: nobody).
func link_of(id: int) -> int:
	return _links.get(id, 0)


## Everyone who used Interlink and is linked now.
func link_owners() -> Array[int]:
	return _link_owner.keys()


func _request_link(p: Player, id: int, target: Player, tick: int) -> void:
	var il: InterlinkAbility = p.slots.active as InterlinkAbility
	var mid: int = _c.id_of(target) if target != null else 0
	if il == null or not _link_ok(p, id, target, mid, il):
		# refused: the user's state ends its link (no cooldown, as TagRush's refusal)
		_c._ev_link_broke.rpc(id, _c.now_tick.call(), "link_no@%d@%d" % [id, tick], false)
		return
	_links[id] = mid
	_links[mid] = id
	_link_owner[id] = mid
	_c._ev_link_view.rpc(id, mid)  # the tether everyone sees (render-only)


## TagRush request_link: neither already linked, a living teammate within pick_reach, in sight.
func _link_ok(p: Player, id: int, target: Player, mid: int, il: InterlinkAbility) -> bool:
	if target == null or mid == id or _links.has(id) or _links.has(mid):
		return false
	if not _c.is_alive(p) or not _c.is_alive(target) or _c.rules.team_of(id) != _c.rules.team_of(mid):
		return false
	var eye: Vector3 = p.motor.eye_position()
	var chest: Vector3 = target.global_position + Vector3(0, 1.1, 0)
	if eye.distance_to(chest) > il.pick_reach + AIM_RANGE_SLACK:
		return false
	var space: PhysicsDirectSpaceState3D = p.get_world_3d().direct_space_state
	return space.intersect_ray(PhysicsRayQueryParameters3D.create(eye, chest, Combat.MASK_WALLS)).is_empty()


## Ends `id`'s link, if any (TagRush _unlink). With `notify`, the user's state hears of it on this
## tick and its cooldown starts.
func unlink(id: int, notify: bool = true) -> void:
	if not _links.has(id):
		return
	var mate: int = _links[id]
	_links.erase(id)
	_links.erase(mate)
	var user: int = id if _link_owner.has(id) else mate
	_link_owner.erase(user)
	_c._ev_link_view.rpc(user, 0)
	if notify and _c.player_of(user) != null:
		_seq += 1
		_c._ev_link_broke.rpc(user, _c.now_tick.call(), "unlink@%d@%d" % [user, _seq], true)


## The partner sharing damage, healing and death with `id` right now: 0 if not linked or either is
## dead. Distance doesn't matter (TagRush's _linked_mate had a 25 m reach).
func linked_mate(id: int) -> int:
	if not _links.has(id):
		return 0
	var mate: int = _links[id]
	var a: Player = _c.player_of(id)
	var b: Player = _c.player_of(mate)
	if a == null or b == null or not _c.is_alive(a) or not _c.is_alive(b):
		return 0
	return mate


## Respawn time after a death that Interlink shares (the user's Interlink).
func shared_respawn_time(id: int) -> float:
	var il: InterlinkAbility = _link_ability(id)
	return il.respawn_time if il != null else _c.rules.respawn_time(id)


func _link_ability(id: int) -> InterlinkAbility:
	var user: int = id if _link_owner.has(id) else _links.get(id, 0)
	var u: Player = _c.player_of(user)
	return u.slots.active as InterlinkAbility if u != null else null


# ---- UAV

## Once per host tick: each new pulse in a UAV user's (host-simulated) state goes to their team.
func tick(tick: int) -> void:
	for key: String in _seen.keys():
		if _seen[key] < tick - roundi(KEEP_S * NetworkTime.tickrate):
			_seen.erase(key)
	for id: int in _c.player_ids():
		var p: Player = _c.player_of(id)
		var n: int = p.slots.uav_pulse_count
		var seen: int = _uav_seen.get(id, n)
		_uav_seen[id] = n
		if n > seen and p.slots.active is UavAbility and _c.is_alive(p):
			_send_pulse(id, p.global_position, p.slots.uav_left == 0)


## Who a pulse from `user` goes to: their team (in free-for-all, just them).
func uav_recipients(user: int) -> Array[int]:
	var team: int = _c.rules.team_of(user)
	var out: Array[int] = []
	for id: int in _c.player_ids():
		if _c.rules.team_of(id) == team:
			out.append(id)
	return out


func _send_pulse(user: int, origin: Vector3, last: bool) -> void:
	var team: int = _c.rules.team_of(user)
	var to: Array[int] = uav_recipients(user)
	_c.uav_sent.emit(user, origin, last, to)
	var me: int = _c.multiplayer.get_unique_id()
	var peers: PackedInt32Array = _c.multiplayer.get_peers()
	for id: int in to:
		if id == me:
			_c._ev_uav_pulse(origin, last, team)
		elif id in peers:
			_c._ev_uav_pulse.rpc_id(id, origin, last, team)


# ---- Grapple

## TagRush _grapple_yank: a hooked enemy (alive, not in a Bubble, within reach) is pulled towards
## the hook's thrower, at most once every YANK_MIN_GAP s, through a push request on the host's tick.
func _yank(p: Player, id: int, v: Player) -> void:
	var g: GrappleAbility = p.slots.active as GrappleAbility
	if g == null or v == null:
		return
	var vid: int = _c.id_of(v)
	if vid == id or _c.rules.team_of(vid) == _c.rules.team_of(id) or not _c.is_alive(v) or not _c.is_alive(p):
		return
	if _c.bubble_up(vid) or v.slots.bubble_t > 0.0:
		return
	if _c.host_time() - _last_yank.get(vid, -100.0) < YANK_MIN_GAP:
		return
	var to: Vector3 = p.global_position - v.global_position
	if to.length() > g.reach + YANK_RANGE_SLACK or to.length() < 0.01:
		return
	_last_yank[vid] = _c.host_time()
	_seq += 1
	_c._ev_yanked.rpc(vid, to.normalized() * g.yank + Vector3.UP * YANK_UP, _c.now_tick.call(), "yank@%d@%d" % [id, _seq])
