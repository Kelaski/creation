class_name Combat
extends Node
## Hits, damage, kills, healing and respawns, decided by the host and announced to everyone.
## Ported from TagRush (game_damage.gd report_hit / _hurt / _hurt_one / _heal / _server_kill,
## game.gd respawns and regen, player_weapons.gd per-weapon damage and _hitscan) with its
## numbers unchanged.
##
## Every player's PlayerWeapon emits `shot` each time a tick with a shot is simulated, replays
## included. The host resolves the first one it sees for each (player, tick) and ignores the
## rest: the host simulates the shooter's weapon itself (ammo and cooldown are its own), so a
## shot it simulated is a shot that happened. Hits are tested against where players were at the
## shooter's view tick (LagCompensation), and walls with real ray casts.
##
## Health lives here on the host (_hp) and reaches every game's Health through the _ev_* events.
## Deaths and respawns reach each player's (rewound) Life as tick-stamped requests.
## Must sit at the same node path on every game (it's in the map scene) so its RPCs arrive.

## Your shot hit someone (on the shooter's game only).
signal hit_confirmed(victim: int, amount: float, head: bool, kill: bool)
## Someone died (on every game).
signal kill_feed(killer: int, victim: int, weapon: String, head: bool)
## Someone died (on every game), for the death screen: {victim, killer, weapon, head, respawn (s),
## killer_hp and killer_max (the killer's health as they killed, from the host; -1 without a
## killer)}. Render-only facts: nothing reads them back into the simulation.
signal died(info: Dictionary)
## You were hurt (on the victim's game only).
signal damaged_me(amount: float, from_pos: Vector3)
## A player was added (on every game): Effects hooks up its events.
signal registered(p: Player)
## Host: `victim` took a hit from `attacker` (bots turn to face who is shooting them).
signal hurt_by(victim: int, attacker: int)
## The host's end points for someone's shot (on every game, for every shot): tracers.
signal shot_fx(shooter: int, ends: PackedVector3Array, weapon: String)
## The host's grenade went off here (on every game).
signal grenade_burst(gid: int, pos: Vector3)
## Interlink: the host told this game `user` linked with `mate` (0: the link ended). Render-only.
signal link_view_changed(user: int, mate: int)

const REGEN_DELAY: float = 8.0  ## TagRush game_state.gd
const REGEN_RATE: float = 50.0
const KILL_HEAL: float = 30.0  ## TagRush game_damage.gd: a kill gives back this much...
const KILL_HEAL_TIME: float = 2.5  ## ...over this long...
const KILL_HEAL_DELAY: float = 0.3  ## ...starting this long after the kill
const THROWN_WINDOW: float = 4.0  ## s after a bat kill that its thrown gun can hit
const THROWN_HITS: int = 2
const WALL_PIERCE_DEPTH: float = 1.0  ## a wall the sniper goes through is at most this thick
## Shots stop at these (Motor's world layers).
const MASK_WALLS: int = Motor.L_FLOOR | Motor.L_WALL | Motor.L_SHOT | Motor.L_DOOR | Motor.L_SOLID | Motor.L_BORDER
## What stops a body (a ragdoll, a spawning player): the simple shapes, gaps and all.
const MASK_BODIES: int = Motor.FLOORS | Motor.WALLS | Motor.L_DOOR | Motor.L_SOLID | Motor.L_BORDER
## Healing is told to everyone at most this often (TagRush synced hp every 0.1 s), and at once
## when it reaches max health.
const HEAL_SEND_S: float = 0.1
## A respawn is announced this long before it happens, so every game has the request before its
## tick comes round (respawn_lead() in ticks).
const RESPAWN_LEAD_S: float = 0.2
## ...and repeated this often (s) through the lead's first half: a lost announcement is only sent
## again by ENet after a round trip or more, too late for its tick, while a repeat still makes it.
const RESPAWN_REPEAT_S: float = 0.045
## A spawn handed out stays claimed this long past its lead (s), so a second respawn or joiner
## picked before the first one lands doesn't get the same spot (SpawnClearance.is_occupied).
const SPAWN_CLAIM_S: float = 1.0
const SEEN_KEEP_S: float = 2.0  ## how long a (player, tick) shot key is remembered
const THROWN_START_UP: float = 1.3  ## a thrown gun leaves from this high above its victim's feet
const BUBBLE_LATENCY: float = 0.1  ## s added to a Bubble on the host, for shots already on their way (TagRush)

## Launch flag: spawns only on the map's Spawns markers, not anywhere on the map (the lobby net
## check, whose scripted shooter walks only at street level).
const MARKER_SPAWNS_FLAG: String = "--marker-spawns"

## Where players respawn: the Marker3D children of this node.
@export var spawn_root: Node3D
## Grenades and thrown guns in flight (at the same path on every game).
@export var projectiles: Projectiles

var rules: MatchRules = FfaRules.new()
## Spawn positions (filled from spawn_root; tests can set them).
var spawn_points: Array[Vector3] = []
## Host: every spot on the map a player may spawn (SpawnField, built on first use from the Arena
## that holds spawn_root), or empty on a map that isn't an Arena (tests, TestArena).
var _field: Array[Vector3] = []
var _field_built: bool = false
var _spawn_rng: RandomNumberGenerator = RandomNumberGenerator.new()
## The host's current tick (NetworkTime.tick; replaceable for tests).
var now_tick: Callable = func() -> int: return NetworkTime.tick
## Host: the loadout a player's next life starts with, peer id -> {weapon, active, passive} (ability
## ids, "" for none), or {} to keep theirs. The map reads it from the lobby roster, where the
## loadout screen's picks land (docs/decisions/2026-12-03-loadout-screen.md).
var loadout_of: Callable = func(_id: int) -> Dictionary: return {}

## Host: what else shots and blasts can hurt (Scrapyard's robots); null for none.
var targets: CombatTargets
var _lag: LagCompensation
var _hazards: CombatHazards = CombatHazards.new(self)  ## blasts, Phantom stuck damage
var _team: CombatTeam = CombatTeam.new(self)  ## Interlink links, Grapple yanks (host)
## UAV's wall highlight of enemies, as this game draws it (render-only).
var scan: UavScan
## Dead bodies and how they blow up (looks only; the host simulates them).
var ragdolls: Ragdolls
var _struck: Vector3 = Vector3.INF  ## where the shot being dealt out landed, from its victim's feet (for the ragdoll)
var _players: Dictionary[int, Player] = {}  ## peer id -> player (on every game)
## Interlink links as the host last told this game: who used it -> their partner. For drawing the
## tether only (LinkBeams): render-only, never rewound; a link shows only while its user's own
## (rewound) state still has it on.
var link_view: Dictionary[int, int] = {}
# --- host only
var _time: float = 0.0  ## host seconds (TagRush _now)
var _hp: Dictionary[int, float] = {}
var _last_hit: Dictionary[int, float] = {}
var _kills: Dictionary[int, int] = {}  ## kills this life (regen_delay)
var _kill_heals: Dictionary[int, Array] = {}  ## id -> [[start time, hp still to give], ...]
var _thrown: Dictionary[int, Array] = {}  ## shooter -> [hits left, until]
var _announced: Array[Dictionary] = []  ## respawns still being repeated: {"from" (tick first sent), "args" (_ev_respawned's)}
var _dead: Dictionary[int, Dictionary] = {}  ## id -> {"respawn_tick", "sent"}
var _held: Dictionary[int, bool] = {}  ## dead players with the loadout screen open: their respawn waits
var _claims: Dictionary[int, Array] = {}  ## id -> [spawn handed out (Vector3), tick the claim ends]
var _bubble: Dictionary[int, Array] = {}  ## id -> [host time it ends, shield health left]
var _bubble_uses: Dictionary[int, int] = {}  ## id -> Bubble uses seen so far (a rise is a new bubble)
var _seen: Dictionary[String, int] = {}  ## "peer@tick" of shots resolved (and "swing<peer>@tick" of bat swing ticks) -> tick
var _punches: Dictionary[int, int] = {}  ## peer id -> the last of their quick melees that landed (melee_count)
var _swings: Dictionary[int, Array] = {}  ## peer id -> [the tick their current bat swing began, {victim id: true} it has hurt]
var _heal_dirty: Dictionary[int, bool] = {}
var _heal_sent: Dictionary[int, int] = {}  ## id -> tick healing was last told
# --- joiners
var _pending_health: Dictionary[int, Array] = {}  ## id -> [hp, max_hp] from the host, before that player spawned
var _pending_loadout: Dictionary[int, Dictionary] = {}  ## id -> loadout from the host, before that player spawned


## On NetworkTime's tick only while in the tree: out of it (a Match being freed) there is no
## multiplayer to ask.
func _enter_tree() -> void:
	NetworkTime.after_tick.connect(_on_after_tick)
	NetworkRollback.after_prepare_tick.connect(_on_after_prepare_tick)


func _exit_tree() -> void:
	NetworkTime.after_tick.disconnect(_on_after_tick)
	NetworkRollback.after_prepare_tick.disconnect(_on_after_prepare_tick)


func _ready() -> void:
	multiplayer.peer_connected.connect(_on_peer_connected)
	_lag = LagCompensation.new()
	_lag.name = "LagCompensation"
	add_child(_lag)
	scan = UavScan.new()
	scan.name = "UavScan"
	scan.combat = self
	add_child(scan)
	ragdolls = Ragdolls.new()
	ragdolls.name = "Ragdolls"
	add_child(ragdolls)
	if spawn_root != null:
		for n: Node in spawn_root.get_children():
			if n is Marker3D:
				spawn_points.append((n as Marker3D).global_position)
	if projectiles != null and projectiles.combat == null:
		projectiles.combat = self
	_spawn_rng.randomize()


## Call on every game for each player once it's ready (and to put it back at full health).
func register(p: Player) -> void:
	var id: int = id_of(p)
	if _players.get(id) != p:
		p.weapon.shot.connect(_on_shot.bind(p))
		p.weapon.swinging.connect(_on_swing.bind(p))
		p.weapon.punching.connect(_on_punch.bind(p))
		p.tree_exiting.connect(unregister.bind(p), CONNECT_ONE_SHOT)
		_team.connect_player(p)
		_players[id] = p
		registered.emit(p)
		ragdolls.prepare(p)
	_players[id] = p
	var m: float = max_hp_of(p)
	_hp[id] = m
	for d: Dictionary in [_last_hit, _kills, _kill_heals, _dead, _heal_dirty, _bubble]:
		d.erase(id)
	_bubble_uses[id] = p.slots.active_use_count
	_team.reset(p, id)
	p.health.apply(m, m)
	if _pending_health.has(id):  # the host told us this player's health before it spawned here
		var s: Array = _pending_health[id]
		_pending_health.erase(id)
		p.health.apply(s[0], s[1])
	if _pending_loadout.has(id):  # the host told us this player's loadout before it spawned here
		_apply_view_loadout(p, _pending_loadout[id])
		_pending_loadout.erase(id)
	if multiplayer.is_server() and id in multiplayer.get_peers():
		for entry: Array in health_snapshot():  # a joiner: everyone's health as it is now
			_ev_health_sync.rpc_id(id, entry[0], entry[1], entry[2])
		# ...and everyone's loadout as it is now: the spawner replays each player's spawn data,
		# which is the loadout they first spawned with, not one picked since (a Hider picked on the
		# loadout screen was drawn as the old ability, so never hidden, on a mid-match joiner's game).
		for other: int in _players:
			if other != id:
				_ev_loadout_sync.rpc_id(id, other, _players[other].current_loadout())


## Every registered player's [id, hp, max_hp] as the host has them (sent to a joiner).
func health_snapshot() -> Array[Array]:
	var out: Array[Array] = []
	for id: int in _players:
		out.append([id, _hp.get(id, 0.0), max_hp_of(_players[id])])
	return out


func unregister(p: Player) -> void:
	var id: int = id_of(p)
	if _players.get(id) == p:
		_players.erase(id)
		for d: Dictionary in [_hp, _last_hit, _kills, _kill_heals, _thrown, _dead, _held, _heal_dirty, _heal_sent, _bubble, _bubble_uses]:
			d.erase(id)
		_hazards.forget(id)
		_team.forget(id)
		_swings.erase(id)
		_punches.erase(id)
		link_view.erase(id)


func id_of(p: Player) -> int:
	return p.input.player_id()


func player_of(id: int) -> Player:
	return _players.get(id)


func player_ids() -> Array[int]:
	var out: Array[int] = []
	out.assign(_players.keys())
	return out


func lag() -> LagCompensation:
	return _lag


## Who `id` is linked with by Interlink (host; 0: nobody).
func link_of(id: int) -> int:
	return _team.link_of(id)


## Host seconds (TagRush _now).
func host_time() -> float:
	return _time


## The host's hp for a player.
func hp_of(id: int) -> float:
	return _hp.get(id, 0.0)


## Max health: the weapon's, plus the passive's bonus (TagRush max_hp_of).
func max_hp_of(p: Player) -> float:
	var bonus: float = p.slots.passive.bonus_hp() if p.slots.passive != null else 0.0
	return Weapons.max_hp(p.weapon.weapon_id) + bonus


## Max health with a loadout from loadout_of ({} for the player's current one).
func max_hp_with(p: Player, loadout: Dictionary) -> float:
	if loadout.is_empty():
		return max_hp_of(p)
	var passive_id: String = str(loadout["passive"])
	var passive: Ability = load(Loadout.PASSIVE_DIR + passive_id + ".tres") as Ability if passive_id != "" else null
	return Weapons.max_hp(str(loadout["weapon"])) + (passive.bonus_hp() if passive != null else 0.0)


## Host: whether this player is dead and waiting to respawn (the loadout screen may change their loadout).
func is_waiting_respawn(id: int) -> bool:
	return _dead.has(id) and not bool(_dead[id].sent)


## A player opened (true) or closed (false) the loadout screen. While it is open and they are dead,
## their respawn waits; the timer still counts, so closing it after the time is up respawns them
## at once (TagRush set_respawn_hold).
@rpc("any_peer", "call_local", "reliable")
func req_respawn_hold(hold: bool) -> void:
	if not multiplayer.is_server():
		return
	var id: int = multiplayer.get_remote_sender_id()
	set_hold(id if id != 0 else multiplayer.get_unique_id(), hold)


## Host: req_respawn_hold for `id` (only a dead player's respawn can be held).
func set_hold(id: int, hold: bool) -> void:
	if hold and is_waiting_respawn(id):
		_held[id] = true
	else:
		_held.erase(id)


## A player asks to die now (K, or the pause menu's Kill yourself): dev builds only
## (DevBalance.enabled), so a live build's host refuses it.
@rpc("any_peer", "call_local", "reliable")
func req_self_kill() -> void:
	if not multiplayer.is_server():
		return
	var id: int = multiplayer.get_remote_sender_id()
	self_kill(id if id != 0 else multiplayer.get_unique_id())


## Host: req_self_kill for `id`. A suicide with no credit, only while alive and while combat is
## live (not in a countdown or between rounds). An Interlink partner dies too, as with any death.
func self_kill(id: int) -> void:
	var p: Player = _players.get(id)
	if not DevBalance.enabled() or p == null or not is_alive(p) or not rules.combat_live():
		return
	_kill(id, id, "suicide", false)


## Whether this player's respawn is held by the loadout screen (host).
func is_held(id: int) -> bool:
	return _held.has(id)


## Bat momentum damage from the speed (vertical included) the host sees the swinger moving at.
func bat_damage_for(p: Player) -> float:
	return Weapons.bat_damage(p.motor.velocity_now().length())


# ---- Host: shots

func _on_shot(tick: int, dirs: PackedVector3Array, p: Player) -> void:
	if not multiplayer.is_server():
		return
	if p.rollback.is_predicting():
		return  # stale (guessed) input: must not claim the key the real input's shot needs
	var id: int = id_of(p)
	var key: String = "%d@%d" % [id, tick]
	if _seen.has(key):
		return  # a replay, or the same input again
	_seen[key] = tick
	if not is_alive(p):
		return
	var at: int = _lag.rewind_tick(tick, p.input.view_tick)
	# Late-shot ceiling: a hitscan shot resolved over 300 ms behind the host's tick misses outright
	# (grenades are not rewound, so they still launch).
	if _lag.is_too_late(at, int(now_tick.call())) and p.weapon.weapon_id != "gl":
		return
	var origin: Vector3 = p.motor.eye_position()
	var space: PhysicsDirectSpaceState3D = p.get_world_3d().direct_space_state
	var skip: Callable = _skip_for(id)
	var w: WeaponStats = p.weapon.stats()
	var hits: Dictionary = {}  ## victim id -> [damage, head]
	var ends := PackedVector3Array()
	match p.weapon.weapon_id:
		"ar":
			var ar: RifleStats = w as RifleStats
			for h: Dictionary in _hitscan(space, origin, dirs[0], ar.max_range, 0, false, at, skip, ends):
				var far: bool = float(h.dist) > ar.falloff
				var dmg: float = (ar.head_far if far else ar.head) if h.head else (ar.body_far if far else ar.body)
				_acc(hits, p, h, dmg)
		"shotgun":
			for i: int in dirs.size():
				var pellet_ends := PackedVector3Array()
				for h: Dictionary in _hitscan(space, origin, dirs[i], w.max_range, 0, false, at, skip, pellet_ends):
					_acc(hits, p, h, Weapons.shotgun_pellet_damage(h.dist))
				if i % 3 == 0:
					ends.append_array(pellet_ends)
		"sniper":
			var sn: SniperStats = w as SniperStats
			for h: Dictionary in _hitscan(space, origin, dirs[0], sn.max_range, 1, true, at, skip, ends):
				_acc(hits, p, h, sn.dmg_head if h.head else (sn.dmg_low if h.low else sn.dmg))
		"bat":
			pass  # the swing only shows here; its hit box is tested tick by tick (_on_swing)
		"gl":
			_hazards.launch_grenade(p, id, origin, dirs[0].normalized(), space)
			return
		_:
			return
	var weapon: String = p.weapon.weapon_id
	_ev_shot_fx.rpc(id, ends, weapon)
	for e: Vector3 in ends:
		ragdolls.shot(origin, e, weapon)  # before the hits: a body falls after the shot that made it
	for vid: int in hits:
		var head: bool = hits[vid][1]
		var cap: float = Weapons.max_damage(weapon) * (_head_mult(p) if head else 1.0)
		if vid < 0:
			targets.hurt(-vid, id, clampf(hits[vid][0], 0.0, cap), head, weapon, head and weapon == "sniper")
			continue
		# A sniper headshot always kills: past Bubble, Juggernaut's extra health and any other buff.
		_struck = hits[vid][2]
		hurt(vid, id, clampf(hits[vid][0], 0.0, cap), head, weapon, head and weapon == "sniper")
		_struck = Vector3.INF


## The bat's swing is live on `tick` (PlayerWeapon.swinging): whoever its box touches, as the
## swinger saw them, is hurt once per swing, with damage from the swinger's speed on this tick.
## The box starts at the eye and keeps the aim `dir` the swing began with on `start_tick`. A wall
## between the eye and the body part touched stops the hit (on this tick: a later one may land).
func _on_swing(tick: int, dir: Vector3, start_tick: int, p: Player) -> void:
	if not multiplayer.is_server():
		return
	if p.rollback.is_predicting():
		return  # stale (guessed) input, as _on_shot
	var id: int = id_of(p)
	var key: String = "swing%d@%d" % [id, tick]
	if _seen.has(key):
		return  # a replay
	_seen[key] = tick
	var bat: BatStats = p.weapon.stats() as BatStats
	if bat == null or dir.is_zero_approx() or not is_alive(p):
		return
	var at: int = _lag.rewind_tick(tick, p.input.view_tick)
	if _lag.is_too_late(at, int(now_tick.call())):
		return
	var swing: Array = _swings.get(id, [])
	if swing.is_empty() or int(swing[0]) != start_tick:
		swing = [start_tick, {}]
		_swings[id] = swing
	var hurt_already: Dictionary = swing[1]
	var fwd: Vector3 = dir.normalized()
	var basis: Basis = _aim_basis(p, fwd)
	var origin: Vector3 = p.motor.eye_position()
	var half := Vector3(bat.box_width, bat.box_height, bat.reach) * 0.5
	var space: PhysicsDirectSpaceState3D = p.get_world_3d().direct_space_state
	var dmg: float = clampf(bat_damage_for(p), 0.0, Weapons.max_damage("bat"))
	if not hurt_already.has("body") and ragdolls.swing(origin + fwd * half.z, basis, half, fwd):
		hurt_already["body"] = true  # once per swing
	var touched: Array[Dictionary] = _lag.box_players(origin + fwd * half.z, basis, half, at, _skip_for(id))
	if targets != null:
		touched.append_array(targets.box(origin + fwd * half.z, basis, half, _target_rewind(at)))
	for h: Dictionary in touched:
		var vid: int = -int(h.target) if h.has("target") else id_of(h.player)  # targets: negative keys
		if hurt_already.has(vid):
			continue
		if not space.intersect_ray(PhysicsRayQueryParameters3D.create(origin, h.point, MASK_WALLS)).is_empty():
			continue
		hurt_already[vid] = true
		if vid < 0:
			targets.hurt(-vid, id, dmg, false, "bat", false)
		else:
			hurt(vid, id, dmg, false, "bat")


## The box a swing or a punch hits with, turned along `fwd`.
func _aim_basis(p: Player, fwd: Vector3) -> Basis:
	var right: Vector3 = fwd.cross(Vector3.UP)
	right = right.normalized() if right.length() > 0.001 else Basis(Vector3.UP, p.rotation.y).x  # aiming straight up or down
	return Basis(right, right.cross(fwd), -fwd)


## The quick melee `count` can land on `tick` (PlayerWeapon.punching): it hurts the nearest enemy its box
## touches, as the puncher saw them, with no wall in between; one enemy per punch
## (docs/decisions/2026-12-19-quick-melee.md).
func _on_punch(tick: int, dir: Vector3, count: int, p: Player) -> void:
	if not multiplayer.is_server() or p.rollback.is_predicting():
		return
	var id: int = id_of(p)
	var key: String = "punch%d@%d" % [id, tick]
	if _seen.has(key) or _punches.get(id, -1) == count or not is_alive(p):
		return  # a replay, or this punch has landed
	_seen[key] = tick
	var at: int = _lag.rewind_tick(tick, p.input.view_tick)
	if _lag.is_too_late(at, int(now_tick.call())):
		return
	var w: WeaponStats = p.weapon.stats()
	var fwd: Vector3 = dir.normalized()
	var basis: Basis = _aim_basis(p, fwd)
	var origin: Vector3 = p.motor.eye_position()
	var half := Vector3(w.melee_width, w.melee_height, w.melee_reach) * 0.5
	var touched: Array[Dictionary] = _lag.box_players(origin + fwd * half.z, basis, half, at, _skip_for(id))
	if targets != null:
		touched.append_array(targets.box(origin + fwd * half.z, basis, half, _target_rewind(at)))
	var space: PhysicsDirectSpaceState3D = p.get_world_3d().direct_space_state
	var hit: Dictionary = {}
	var nearest: float = INF
	for h: Dictionary in touched:
		var d: float = origin.distance_to(h.point)
		if d < nearest and space.intersect_ray(PhysicsRayQueryParameters3D.create(origin, h.point, MASK_WALLS)).is_empty():
			hit = h
			nearest = d
	if hit.is_empty():
		return
	_punches[id] = count
	if hit.has("target"):
		targets.hurt(int(hit.target), id, w.melee_damage, false, "melee", false)
	else:
		hurt(id_of(hit.player), id, w.melee_damage, false, "melee")


## How long ago (s) a shooter who was seeing tick `at` saw the targets: their view is as late as
## their players' plus RobotSwarm's interpolation delay.
func _target_rewind(at: int) -> float:
	return maxf(float(int(now_tick.call()) - at), 0.0) / float(NetworkTime.tickrate) + RobotSwarm.INTERP_DELAY


## Players a ray hits, nearest first, up to where walls stop it. `wall_pierce` walls up to
## WALL_PIERCE_DEPTH thick are gone through (TagRush _hitscan); with `pierce_players` every
## player before that point is hit, otherwise only the first. Appends the ray's end to `ends`.
func _hitscan(space: PhysicsDirectSpaceState3D, from: Vector3, dir: Vector3, max_dist: float,
		wall_pierce: int, pierce_players: bool, at: int, skip: Callable, ends: PackedVector3Array) -> Array[Dictionary]:
	var d: Vector3 = dir.normalized()
	var limit: float = _wall_limit(space, from, d, max_dist, wall_pierce)
	var hits: Array[Dictionary] = _lag.ray_players(from, d, limit, at, skip, pierce_players)
	if targets != null:
		hits.append_array(targets.ray(from, d, limit, _target_rewind(at), pierce_players))
		hits.sort_custom(func(x: Dictionary, y: Dictionary) -> bool: return x.dist < y.dist)
		if not pierce_players and hits.size() > 1:
			hits.resize(1)
	ends.append(hits[0].point if not hits.is_empty() and not pierce_players else from + d * limit)
	return hits


## How far a shot goes before a wall stops it.
func _wall_limit(space: PhysicsDirectSpaceState3D, from: Vector3, d: Vector3, max_dist: float, wall_pierce: int) -> float:
	var start: Vector3 = from
	var end: Vector3 = from + d * max_dist
	var walls: int = 0
	for i: int in 8:
		var r: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(start, end, MASK_WALLS))
		if r.is_empty():
			return max_dist
		var hit: Vector3 = r.position
		if walls >= wall_pierce:
			return from.distance_to(hit)
		# where the ray leaves this wall: looking back from WALL_PIERCE_DEPTH further on
		var back: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(hit + d * WALL_PIERCE_DEPTH, hit, MASK_WALLS))
		if back.is_empty():
			return from.distance_to(hit)  # thicker than a wall
		walls += 1
		start = (back.position as Vector3) + d * 0.02
	return from.distance_to(start)


## Shots skip the shooter, teammates, and anyone dead or spawn-protected. Phantom's phase goes
## through walls, not bullets: a phasing player is hit like anyone else.
func _skip_for(shooter: int) -> Callable:
	var team: int = rules.team_of(shooter)
	return func(v: Player) -> bool:
		var vid: int = id_of(v)
		return vid == shooter or rules.team_of(vid) == team or not _hittable(v)


func _hittable(v: Player) -> bool:
	return is_alive(v) and not v.life.is_protected()


func is_alive(p: Player) -> bool:
	return p.life.alive and not _dead.has(id_of(p))


# ---- Host: grenades, blasts and the thrown gun

## The host's grenade `gid` went off at `pos` (Projectiles calls this): everyone sees the burst,
## then CombatHazards hurts and pushes whoever it reaches.
func blast(gid: int, shooter: int, pos: Vector3) -> void:
	if not multiplayer.is_server():
		return
	_ev_grenade_burst.rpc(gid, pos)
	ragdolls.blast_at = pos
	_hazards.blast(gid, shooter, pos)
	ragdolls.blast(pos)  # whoever it just killed too
	if targets != null and is_inside_tree():
		targets.blast(shooter, pos, get_viewport().find_world_3d().direct_space_state)


## An enemy of `shooter` is within `radius` of `pos` (sets a grenade off).
func enemy_near(shooter: int, pos: Vector3, radius: float) -> bool:
	return _hazards.enemy_near(shooter, pos, radius) or (targets != null and targets.near(pos, radius))


func _head_mult(p: Player) -> float:
	return p.slots.passive.head_mult() if p.slots.passive != null else 1.0


## Adds a hit to the victim's total (TagRush _acc: head hits are multiplied by head_mult).
func _acc(hits: Dictionary, shooter: Player, h: Dictionary, dmg: float) -> void:
	var vid: int = -int(h.target) if h.has("target") else id_of(h.player)  # targets: negative keys
	if h.head:
		dmg *= _head_mult(shooter)
	if not hits.has(vid):
		hits[vid] = [0.0, false, (h.point as Vector3) - (h.feet as Vector3) if h.has("feet") else Vector3.INF]
	hits[vid][0] += dmg
	hits[vid][1] = hits[vid][1] or h.head


## Thrown gun (Task 7's projectile calls this): after a bat kill the killer's thrown gun can hit
## THROWN_HITS times within THROWN_WINDOW s. True if this hit counted.
func thrown_hit(shooter: int, victim: int, head: bool = false) -> bool:
	if not multiplayer.is_server():
		return false
	var v: Player = _players.get(victim)
	if v == null or _skip_for(shooter).call(v):
		return false
	var t: Array = _thrown.get(shooter, [0, 0.0])
	if int(t[0]) <= 0 or _time > float(t[1]):
		return false
	_thrown[shooter] = [int(t[0]) - 1, t[1]]
	hurt(victim, shooter, Weapons.max_damage("thrown"), head, "thrown")
	return true


# ---- Host: damage, kills, healing

## All damage ends here (host): Interlink shares it (TagRush _hurt), then a Bubble soaks it, then
## hp, then a kill. None while the rules say combat isn't live.
## `lethal`: the hit kills whatever the victim's health or buffs (a sniper headshot); its damage
## is whatever health they had left.
func hurt(victim: int, attacker: int, amount: float, head: bool, weapon: String, lethal: bool = false) -> void:
	if not multiplayer.is_server():
		return
	if not rules.combat_live():
		return
	var v: Player = _players.get(victim)
	if v == null or not is_alive(v):
		return
	var mate: int = _team.linked_mate(victim)
	if mate != 0:
		amount *= 0.5
		_hurt_one(_players[mate], mate, attacker, amount, false, weapon)
		if not is_alive(v):
			return  # the shared death took us both
	_hurt_one(v, victim, attacker, amount, head, weapon, lethal)


func _hurt_one(v: Player, victim: int, attacker: int, amount: float, head: bool, weapon: String, lethal: bool = false) -> void:
	var through: float = maxf(0.0, _hp.get(victim, max_hp_of(v))) if lethal else _soak(victim, amount)
	if through > 0.0:
		_hp[victim] = _hp.get(victim, max_hp_of(v)) - through
		_last_hit[victim] = _time
	var a: Player = _players.get(attacker)
	var from_pos: Vector3 = a.global_position if a != null else v.global_position
	_heal_dirty.erase(victim)
	hurt_by.emit(victim, attacker)
	_ev_damaged.rpc(victim, attacker, maxf(0.0, _hp[victim]), through, head, from_pos)
	if lethal or _hp[victim] <= 0.0:
		_kill(victim, attacker, weapon, head)


## True while this player's Bubble is up on the host (it stops pushes and soaks hits).
func bubble_up(id: int) -> bool:
	return _bubble.has(id) and float(_bubble[id][0]) > _time


## What's left of a hit after the victim's Bubble has taken its share (TagRush _soak). Using it
## up breaks the Bubble: the victim's own state hears of it as a request for this tick.
func _soak(victim: int, amount: float) -> float:
	if not bubble_up(victim):
		return amount
	var taken: float = minf(float(_bubble[victim][1]), amount)
	var left: float = float(_bubble[victim][1]) - taken
	_bubble[victim][1] = left
	if left <= 0.0:
		_bubble.erase(victim)
		_ev_bubble_broke.rpc(victim, now_tick.call())
	return amount - taken


## The host's tick has just simulated everyone: a Bubble use that wasn't there before starts that
## player's shield (once per use, however often the tick was replayed).
func _start_bubbles() -> void:
	for id: int in _players:
		var p: Player = _players[id]
		var n: int = p.slots.active_use_count
		var seen: int = _bubble_uses.get(id, n)
		_bubble_uses[id] = n
		var b: BubbleAbility = p.slots.active as BubbleAbility
		if b != null and n > seen and is_alive(p):
			_bubble[id] = [_time + b.time + BUBBLE_LATENCY, b.health]


## A death. Interlink: it takes a living partner too, however far apart the two are, and both wait the Interlink's respawn time (`shared_respawn` is it, for the partner's death).
func _kill(victim: int, killer: int, weapon: String, head: bool, shared_respawn: float = -1.0) -> void:
	var tick: int = now_tick.call()
	var mate: int = _team.linked_mate(victim)
	var respawn: float = rules.respawn_time(victim)
	if shared_respawn >= 0.0:
		respawn = shared_respawn
	elif mate != 0:
		respawn = _team.shared_respawn_time(victim)
	_team.unlink(victim)
	_hp[victim] = 0.0
	_dead[victim] = {"respawn_tick": tick + roundi(respawn * NetworkTime.tickrate), "sent": false}
	_kill_heals.erase(victim)
	_kills.erase(victim)
	_heal_dirty.erase(victim)
	_bubble.erase(victim)
	_hazards.forget(victim)
	rules.on_kill(victim, killer)
	var k: Player = _players.get(killer)
	if killer != victim and k != null:
		var v: Player = _players.get(victim)
		if weapon == "bat":
			_thrown[killer] = [THROWN_HITS, _time + THROWN_WINDOW]
		if weapon == "bat" and v != null and v.weapon.weapon_id != "bat":  # the victim's gun goes flying
			_ev_thrown_gun.rpc(killer, victim, v.global_position + Vector3.UP * THROWN_START_UP, k.motor.aim_dir() * ThrownGun.SPEED, tick)
		_kills[killer] = _kills.get(killer, 0) + 1
		_ev_kill_bonus.rpc(killer, tick, "kill@%d@%d" % [tick, victim])  # Reloader, Cooldown Kill, Killstreak: in the killer's own tick
		if is_alive(k):
			if not _kill_heals.has(killer):
				_kill_heals[killer] = []
			_kill_heals[killer].append([_time + KILL_HEAL_DELAY, KILL_HEAL])
	var killer_hp: float = -1.0
	var killer_max: float = -1.0
	if killer != victim and k != null:
		killer_hp = _hp.get(killer, 0.0)  # before the kill's heal, which starts KILL_HEAL_DELAY later
		killer_max = max_hp_of(k)
	_drop_body(victim, killer, weapon if shared_respawn < 0.0 else "", head)  # before the death: the pose is still the living one
	_ev_died.rpc(victim, killer, weapon, head, tick, respawn, killer_hp, killer_max)
	var m: Player = _players.get(mate)
	if m != null and is_alive(m):
		_kill(mate, mate if killer == victim else killer, weapon, false, respawn)


## Host: peer `killer` killed something that isn't a player (a Scrapyard robot), named by `key`
## (unique per kill). Their abilities' kill bonuses (Cooldown on Kill, Reloader, Killstreak) apply
## as for a player kill, in their own tick.
func credit_kill(killer: int, key: String) -> void:
	if not multiplayer.is_server():
		return
	var k: Player = _players.get(killer)
	if k == null or not is_alive(k):
		return
	var tick: int = now_tick.call()
	_ev_kill_bonus.rpc(killer, tick, "%s@%d" % [key, tick])


## Healing (host): Interlink shares it (TagRush _heal), each up to their own max health.
func _heal(p: Player, id: int, amount: float) -> void:
	var mate: int = _team.linked_mate(id)
	if mate != 0:
		amount *= 0.5
		_heal_one(_players[mate], mate, amount)
	_heal_one(p, id, amount)


## Healing one player, capped at max health. Everyone hears of it within HEAL_SEND_TICKS.
func _heal_one(p: Player, id: int, amount: float) -> void:
	var before: float = _hp.get(id, 0.0)
	_hp[id] = minf(max_hp_of(p), before + amount)
	if _hp[id] != before:
		_heal_dirty[id] = true


func _on_after_tick(delta: float, tick: int) -> void:
	host_tick(delta, tick)


static func respawn_lead() -> int:
	return roundi(RESPAWN_LEAD_S * NetworkTime.tickrate)


## Every tick netfox prepares, on the host: lag compensation's history (see LagCompensation.record).
func _on_after_prepare_tick(tick: int) -> void:
	if multiplayer.is_server():
		record_history(tick)


func record_history(tick: int) -> void:
	var list: Array[Player] = []
	list.assign(_players.values())
	_lag.record(tick, list)


## Once per tick on the host (NetworkTime.after_tick): respawns, kill heals, regen.
func host_tick(delta: float, tick: int) -> void:
	if not multiplayer.is_server():
		return
	_time += delta
	var keep: int = roundi(SEEN_KEEP_S * NetworkTime.tickrate)
	for key: String in _seen.keys():
		if _seen[key] < tick - keep:
			_seen.erase(key)
	_start_bubbles()
	_team.tick(tick)
	_repeat_announcements(tick)
	_tick_respawns(tick)
	_tick_kill_heals(delta)
	_hazards.tick_stuck(delta)
	for id: int in _players:
		var p: Player = _players[id]
		if not is_alive(p) or _hp.get(id, 0.0) >= max_hp_of(p):
			continue
		var wait: float = REGEN_DELAY + (p.slots.passive.regen_delay(_kills.get(id, 0)) if p.slots.passive != null else 0.0)
		if _time - _last_hit.get(id, -100.0) >= wait:
			_heal(p, id, REGEN_RATE * delta)
	for id: int in _heal_dirty.keys():
		var p: Player = _players.get(id)
		if p == null:
			_heal_dirty.erase(id)
		elif _hp[id] >= max_hp_of(p) or tick - _heal_sent.get(id, -1000000) >= roundi(HEAL_SEND_S * NetworkTime.tickrate):
			_heal_dirty.erase(id)
			_heal_sent[id] = tick
			_ev_healed.rpc(id, _hp[id])


## While the rules say combat isn't live, countdowns not yet announced stand still (an announced
## respawn still lands on its tick).
func _tick_respawns(tick: int) -> void:
	var live: bool = rules.combat_live()
	for id: int in _dead.keys():
		var d: Dictionary = _dead[id]
		var p: Player = _players.get(id)
		if p == null:
			_dead.erase(id)
			continue
		if not live and not d.sent:
			d.respawn_tick = int(d.respawn_tick) + 1
		elif _held.has(id) and not d.sent and tick >= int(d.respawn_tick) - respawn_lead():
			d.respawn_tick = tick + respawn_lead() + 1  # the loadout screen is open: due, but held
		if not d.sent and tick >= int(d.respawn_tick) - respawn_lead():
			d.sent = true
			_held.erase(id)
			var lo: Dictionary = _loadout_change(p, id)
			var m: float = max_hp_with(p, lo)
			_hp[id] = m
			_last_hit.erase(id)
			_announce_respawn(tick, id, find_spawn(id), int(d.respawn_tick), m, "respawn@%d" % int(d.respawn_tick), false, lo)
		if tick >= int(d.respawn_tick):
			_dead.erase(id)


## Host: tells every game about a respawn, and has host_tick repeat it (RESPAWN_REPEAT_S).
func _announce_respawn(now: int, id: int, pos: Vector3, tick: int, max_hp: float, key: String, full: bool, loadout: Dictionary) -> void:
	_ev_respawned.rpc(id, pos, tick, max_hp, key, full, loadout)
	_announced.append({"from": now, "args": [id, pos, tick, max_hp, key, full, loadout]})


func _repeat_announcements(tick: int) -> void:
	var every: int = maxi(1, roundi(RESPAWN_REPEAT_S * NetworkTime.tickrate))
	for a: Dictionary in _announced.duplicate():
		var since: int = tick - int(a["from"])
		if since * 2 > respawn_lead():
			_announced.erase(a)
		elif since > 0 and since % every == 0:
			_ev_respawn_repeat.rpc.callv(a["args"])


## Host: the loadout `p`'s next life starts with, if it differs from theirs ({} if not).
func _loadout_change(p: Player, id: int) -> Dictionary:
	var lo: Dictionary = loadout_of.call(id)
	if lo.is_empty() or not Loadout.is_valid(str(lo.get("weapon", "")), str(lo.get("active", "")), str(lo.get("passive", ""))):
		return {}
	var now: Dictionary = p.current_loadout()
	var want: Dictionary = {"weapon": str(lo["weapon"]), "active": str(lo["active"]), "passive": str(lo["passive"])}
	return {} if want == now else want


## Host: a new round starts on `tick`. Nobody is dead or waiting to respawn any more, everyone is
## at full health with nothing carried over from the last round, and each player in `spawns`
## (peer id -> position) gets a full respawn there on that tick, alive or dead, their Interlink
## link and Phantom stuck damage ended. `key` names the
## request ("round@3"): it sorts after a "respawn@..." already announced for the same tick, so the
## round's position is the one that stands. Announce it Combat.respawn_lead() ticks ahead.
func round_reset(spawns: Dictionary[int, Vector3], tick: int, key: String) -> void:
	if not multiplayer.is_server():
		return
	var was_dead: Dictionary[int, Dictionary] = _dead.duplicate()
	_dead.clear()
	_held.clear()
	_kill_heals.clear()
	_kills.clear()
	_thrown.clear()
	_bubble.clear()
	for id: int in _players:
		# Only the dead may have picked a new loadout (and not yet been sent their respawn).
		var lo: Dictionary = _loadout_change(_players[id], id) 			if spawns.has(id) and was_dead.has(id) and not bool(was_dead[id].sent) else {}
		var m: float = max_hp_with(_players[id], lo)
		var changed: bool = _hp.get(id, m) != m
		_hp[id] = m
		if spawns.has(id):
			# A fresh life: the Interlink link ends. The respawn switches it off in the players' own
			# state with no cooldown; only a partner who isn't respawning has to be told.
			var mate: int = _team.link_of(id)
			_team.unlink(id, mate != 0 and not spawns.has(mate))
			_hazards.forget(id)  # ...and so does Phantom's stuck damage
			_last_hit.erase(id)  # regen starts fresh
			_heal_dirty.erase(id)  # the respawn event carries the health
			_announce_respawn(int(now_tick.call()), id, spawns[id], tick, m, key, true, lo)
		elif changed:
			_heal_dirty[id] = true  # not respawned: everyone hears of the health the usual way


## Host: player `id`, if alive, gets a full magazine on `tick` where they stand, and the loadout
## they picked if it differs from theirs (Scrapyard's break between waves). Announce it
## Combat.respawn_lead() ticks ahead. Returns the loadout sent ({} for none). `key` names it.
func resupply(id: int, tick: int, key: String) -> Dictionary:
	var p: Player = _players.get(id)
	if not multiplayer.is_server() or p == null or not is_alive(p):
		return {}
	var lo: Dictionary = _loadout_change(p, id)
	if not lo.is_empty():
		var m: float = max_hp_with(p, lo)
		if _hp.get(id, m) != m:
			_hp[id] = m
			_heal_dirty[id] = true
	_ev_resupplied.rpc(id, tick, key, lo)
	return lo


## Host: the loadout `id` picked, if it differs from the one they have ({} if not).
func loadout_change_of(id: int) -> Dictionary:
	var p: Player = _players.get(id)
	return {} if p == null else _loadout_change(p, id)


## TagRush _tick_kill_heals: each kill heals KILL_HEAL over KILL_HEAL_TIME once it starts.
func _tick_kill_heals(delta: float) -> void:
	for id: int in _kill_heals.keys():
		var p: Player = _players.get(id)
		if p == null or not is_alive(p):
			_kill_heals.erase(id)
			continue
		var left: Array = []
		for h: Array in _kill_heals[id]:
			if _time < float(h[0]):
				left.append(h)
				continue
			var amount: float = minf(float(h[1]), KILL_HEAL / KILL_HEAL_TIME * delta)
			_heal(p, id, amount)
			if float(h[1]) - amount > 0.001:
				left.append([h[0], float(h[1]) - amount])
		if left.is_empty():
			_kill_heals.erase(id)
		else:
			_kill_heals[id] = left


## Where the rules put this player, or else a spot anywhere on the map no living enemy sees, far
## from them (pick_safe_spawn; docs/decisions/2026-12-10-spawn-anywhere.md); on a map with no
## spawn field, the marker spawn FfaSpawns.pick takes. Never inside a wall, prop or another player
## (SpawnClearance; occupied_points). The spot stays claimed until it lands.
func find_spawn(id: int) -> Vector3:
	var at: Vector3 = _pick_spawn(id)
	_claims[id] = [at, int(now_tick.call()) + respawn_lead() + roundi(SPAWN_CLAIM_S * NetworkTime.tickrate)]
	return at


## Host: where other players stand or are about to spawn: every living player but `except_id`,
## and the spawns handed out to others that haven't landed yet.
func occupied_points(except_id: int) -> Array[Vector3]:
	var out: Array[Vector3] = []
	for oid: int in _players:
		var o: Player = _players[oid]
		if oid != except_id and o.is_inside_tree() and is_alive(o):
			out.append(o.global_position)
	for oid: int in _claims.keys():
		var c: Array = _claims[oid]
		if int(c[1]) < int(now_tick.call()):
			_claims.erase(oid)
		elif oid != except_id:
			out.append(c[0] as Vector3)
	if targets != null:
		out.append_array(targets.points())
	return out


## Host: the map's spawn field (SpawnField.build), built the first time it's asked for. Empty when
## spawn_root's parent isn't an Arena with a floor radius.
func field_points() -> Array[Vector3]:
	if _field_built:
		return _field
	var arena: Arena = spawn_root.get_parent() as Arena if spawn_root != null else null
	if arena == null or not arena.is_inside_tree() or arena.map_radius() <= 0.0:
		return _field
	_field_built = true
	if MARKER_SPAWNS_FLAG in OS.get_cmdline_user_args():
		_field = spawn_points.duplicate()  # scripted net checks: their bots only walk the streets
		return _field
	var t0: int = Time.get_ticks_msec()
	_field = SpawnField.build(arena.get_world_3d().direct_space_state, arena.global_position, arena.map_radius(), spawn_points)
	print("Combat: spawn field of %d points built in %d ms" % [_field.size(), Time.get_ticks_msec() - t0])
	return _field


## Host: a spot on the map's spawn field for `id` that no living enemy sees, far from them
## (SpawnPicker.pick), kept `avoid_radius` from `avoid` when it can be (tag's tag). Null with no
## spawn field.
func pick_safe_spawn(id: int, avoid: Vector3 = Vector3.INF, avoid_radius: float = 0.0) -> Variant:
	var field: Array[Vector3] = field_points()
	if field.is_empty():
		return null
	var team: int = rules.team_of(id)
	var enemies: Array[Vector3] = []
	var aims: Array[Vector3] = []
	for oid: int in _players:
		var o: Player = _players[oid]
		if oid != id and rules.team_of(oid) != team and o.is_inside_tree() and is_alive(o):
			enemies.append(o.global_position)
			aims.append(o.seen_aim_dir())
	var space: PhysicsDirectSpaceState3D = (spawn_root as Node3D).get_world_3d().direct_space_state
	return SpawnPicker.pick(field, enemies, aims, space, occupied_points(id), _spawn_rng, avoid, avoid_radius)


func _pick_spawn(id: int) -> Vector3:
	var chosen: Variant = rules.spawn_point(id)
	if chosen is Vector3:
		return chosen
	var p: Player = _players.get(id)
	if spawn_points.is_empty():
		return p.global_position if p != null else Vector3.ZERO
	var safe: Variant = pick_safe_spawn(id)
	if safe is Vector3:
		return safe
	var team: int = rules.team_of(id)
	var enemies: Array[Vector3] = []
	var space: PhysicsDirectSpaceState3D = null
	for oid: int in _players:
		var o: Player = _players[oid]
		if space == null and o.is_inside_tree():
			space = o.get_world_3d().direct_space_state
		if oid != id and rules.team_of(oid) != team and is_alive(o):
			enemies.append(o.global_position)
	return FfaSpawns.pick(spawn_points, enemies, space, occupied_points(id))


# ---- Events (host -> everyone, the host included)

@rpc("authority", "call_local", "reliable")
func _ev_damaged(victim: int, attacker: int, hp: float, amount: float, head: bool, from_pos: Vector3) -> void:
	var v: Player = _players.get(victim)
	if v != null:
		v.health.apply(hp, v.health.max_hp)
		v.health.strike()
		if v.visuals != null and v.visuals.animator() != null:
			v.visuals.animator().flinch(from_pos, amount, head)
	var me: int = multiplayer.get_unique_id()
	if attacker == me and victim != me:
		hit_confirmed.emit(victim, amount, head, hp <= 0.0)
	if victim == me and amount > 0.0:
		damaged_me.emit(amount, from_pos)


## Host -> a joining peer: a player's current loadout ({weapon, active, passive}, as Loadout lists
## them). Kept until that player spawns there if it hasn't yet. Render-side only on this game.
@rpc("authority", "call_remote", "reliable")
func _ev_loadout_sync(id: int, loadout: Dictionary) -> void:
	if not Loadout.is_valid(str(loadout.get("weapon", "")), str(loadout.get("active", "")), str(loadout.get("passive", ""))):
		return
	var p: Player = _players.get(id)
	if p != null:
		_apply_view_loadout(p, loadout)
	else:
		_pending_loadout[id] = loadout


## A joiner's game, which only draws `p` (the host never sends a joiner its own player's):
## swaps in the host's loadout for it.
func _apply_view_loadout(p: Player, loadout: Dictionary) -> void:
	p.apply_loadout(str(loadout["weapon"]), str(loadout["active"]), str(loadout["passive"]))


## Host -> a joining peer: a player's current health. Kept until that player spawns there if
## it hasn't yet.
@rpc("authority", "call_remote", "reliable")
func _ev_health_sync(id: int, hp: float, max_hp: float) -> void:
	var p: Player = _players.get(id)
	if p != null:
		p.health.apply(hp, max_hp)
	else:
		_pending_health[id] = [hp, max_hp]


@rpc("authority", "call_local", "reliable")
func _ev_healed(id: int, hp: float) -> void:
	var p: Player = _players.get(id)
	if p != null:
		p.health.apply(hp, p.health.max_hp)


## Host: the victim's ragdoll, the way this kill makes it fall.
func _drop_body(victim: int, killer: int, weapon: String, head: bool) -> void:
	var v: Player = _players.get(victim)
	if v == null:
		return
	var how: DeathStyle = DeathStyle.pick(v, _players.get(killer), weapon, head, ragdolls.blast_at)
	if _struck.is_finite() and weapon != "":  # not a linked partner, who was not hit
		how.at = v.global_position + _struck
	ragdolls.drop(victim, v, how)


@rpc("authority", "call_local", "reliable")
func _ev_died(victim: int, killer: int, weapon: String, head: bool, tick: int, respawn: float,
		killer_hp: float = -1.0, killer_max: float = -1.0) -> void:
	var v: Player = _players.get(victim)
	if v != null:
		v.health.apply(0.0, v.health.max_hp)
		v.life.request_death("death@%d" % tick, tick)
	kill_feed.emit(killer, victim, weapon, head)
	died.emit({"victim": victim, "killer": killer, "weapon": weapon, "head": head, "respawn": respawn,
			"killer_hp": killer_hp, "killer_max": killer_max})


@rpc("authority", "call_local", "reliable")
func _ev_respawned(id: int, pos: Vector3, tick: int, max_hp: float, key: String = "", full: bool = false,
		loadout: Dictionary = {}) -> void:
	var p: Player = _players.get(id)
	if p != null:
		p.health.apply(max_hp, max_hp)
		# The host's loadout is checked against the lists before it is used here.
		var lo: Dictionary = loadout if not loadout.is_empty() and Loadout.is_valid(
			str(loadout.get("weapon", "")), str(loadout.get("active", "")), str(loadout.get("passive", ""))) else {}
		p.life.request_respawn(key if key != "" else "respawn@%d" % tick, tick, pos, full, lo)
		if not lo.is_empty() and not p.simulated():
			p.set_view_loadout(lo)  # Life's requests only run where the player is simulated


## _ev_respawned again, in case that one was lost on the way. Nothing to do where it has arrived.
@rpc("authority", "call_remote", "unreliable")
func _ev_respawn_repeat(id: int, pos: Vector3, tick: int, max_hp: float, key: String, full: bool, loadout: Dictionary) -> void:
	var p: Player = _players.get(id)
	if p != null and not p.life.has_request(key):
		_ev_respawned(id, pos, tick, max_hp, key, full, loadout)


@rpc("authority", "call_local", "reliable")
func _ev_resupplied(id: int, tick: int, key: String, loadout: Dictionary) -> void:
	var p: Player = _players.get(id)
	if p == null:
		return
	var lo: Dictionary = loadout if not loadout.is_empty() and Loadout.is_valid(
		str(loadout.get("weapon", "")), str(loadout.get("active", "")), str(loadout.get("passive", ""))) else {}
	p.life.request_resupply(key, tick, lo)
	if not lo.is_empty() and not p.simulated():
		p.set_view_loadout(lo)


## Tracers and impacts for a shot (Effects draws them). Cosmetic, so unreliable.
@rpc("authority", "call_local", "unreliable")
func _ev_shot_fx(shooter: int, ends: PackedVector3Array, weapon: String) -> void:
	shot_fx.emit(shooter, ends, weapon)


@rpc("authority", "call_local", "reliable")
func _ev_grenade_fired(gid: int, shooter: int, start: Vector3, vel: Vector3, tick: int) -> void:
	if projectiles != null:
		projectiles.spawn_grenade(gid, shooter, start, vel, tick)


## The host's grenade went off: drop it here (Effects draws the blast).
@rpc("authority", "call_local", "reliable")
func _ev_grenade_burst(gid: int, pos: Vector3) -> void:
	if projectiles != null:
		projectiles.burst(gid)
	grenade_burst.emit(gid, pos)


## A blast push reaches the player's (rewound) Motor as a request for its tick, applied once.
@rpc("authority", "call_local", "reliable")
func _ev_pushed(id: int, vel: Vector3, tick: int, gid: int) -> void:
	var p: Player = _players.get(id)
	if p != null:
		p.motor.request_push("push@%d@%d" % [gid, id], tick, vel)


## A player's Bubble broke on `tick`: their (rewound) state ends it and starts the cooldown there.
@rpc("authority", "call_local", "reliable")
func _ev_bubble_broke(id: int, tick: int) -> void:
	var p: Player = _players.get(id)
	if p != null:
		p.slots.request_bubble_break("bubble@%d" % tick, tick)


## A player got a kill on `tick`: their (rewound) state applies its abilities' kill bonuses there, once.
@rpc("authority", "call_local", "reliable")
func _ev_kill_bonus(id: int, tick: int, key: String) -> void:
	var p: Player = _players.get(id)
	if p != null:
		p.slots.request_kill_bonus(key, tick)


@rpc("authority", "call_local", "reliable")
func _ev_thrown_gun(shooter: int, victim: int, start: Vector3, vel: Vector3, tick: int) -> void:
	if projectiles != null:
		projectiles.spawn_thrown(shooter, victim, start, vel, tick)


## A player's Interlink broke (or was refused) on `tick`: their (rewound) state ends it there.
@rpc("authority", "call_local", "reliable")
func _ev_link_broke(id: int, tick: int, key: String, cooldown: bool) -> void:
	var p: Player = _players.get(id)
	if p != null:
		p.slots.request_link_break(key, tick, cooldown)


## Interlink: `user` linked with `mate` (0: the link ended). For the tether everyone sees.
@rpc("authority", "call_local", "reliable")
func _ev_link_view(user: int, mate: int) -> void:
	if mate == 0:
		link_view.erase(user)
	else:
		link_view[user] = mate
	link_view_changed.emit(user, mate)


## Host: sends peer `id` the Interlink links already made (they just joined), so their tethers show.
func catch_up(id: int) -> void:
	for user: int in _team.link_owners():
		_ev_link_known.rpc_id(id, user, _team.link_of(user))


## Interlink: `user` is linked with `mate` from before we joined: the tether, without the link-made
## ring and chime.
@rpc("authority", "call_local", "reliable")
func _ev_link_known(user: int, mate: int) -> void:
	if mate != 0:
		link_view[user] = mate


func _on_peer_connected(id: int) -> void:
	if multiplayer.is_server():
		catch_up(id)


## A grapple yank reaches the hooked player's (rewound) Motor as a push request for its tick.
@rpc("authority", "call_local", "reliable")
func _ev_yanked(id: int, vel: Vector3, tick: int, key: String) -> void:
	var p: Player = _players.get(id)
	if p != null:
		p.motor.request_push(key, tick, vel)
