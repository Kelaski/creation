extends MoveTestBase
## Combat on an offline host: hits, damage, kills, healing and respawns with TagRush's numbers.
## Players stand still at fixed places; the shooter's weapon fires from scripted input and its
## `shot` signal reaches Combat exactly as in a match. Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/combat_check.tscn

const SHOOTER_POS: Vector3 = Vector3(50, 0.05, 80)
const PARK: Vector3 = Vector3(-80, 0.05, 80)  ## out of every line of fire
const FAR_SPAWN: Vector3 = Vector3(-60, 0.05, -60)
const NEAR_SPAWN: Vector3 = Vector3(52, 0.05, 78)
const JUGGERNAUT: String = "res://abilities/passive/juggernaut.tres"
const SHARPSHOOTER: String = "res://abilities/passive/sharpshooter.tres"
const BUBBLE: String = "res://abilities/active/bubble.tres"
const RELOADER: String = "res://abilities/passive/reloader.tres"
const KILLSTREAK: String = "res://abilities/passive/killstreak.tres"
const INTERLINK: String = "res://abilities/active/interlink.tres"
const GRAPPLE: String = "res://abilities/active/grapple.tres"
const UAV: String = "res://abilities/active/uav.tres"

var _combat: Combat
var _players: Array[Player] = []
var _next_id: int = 2
var _confirms: Array[Array] = []  ## hit_confirmed: [victim, amount, head, kill]
var _feed: Array[Array] = []  ## kill_feed: [killer, victim, weapon, head]
var _deaths: Array[Dictionary] = []  ## died: the death screen's facts
var _walls: Array[Node] = []
var _scores: MatchScores  ## counts Combat's kills (every mode's scoreboard)
var _now_late: int = 0  ## ticks the host is ahead of the shot when it resolves it (late-shot test)


func _ready() -> void:
	await _setup(240.0)
	_combat = Combat.new()
	_combat.name = "Combat"
	add_child(_combat)
	_scores = MatchScores.new()
	_scores.combat = _combat
	add_child(_scores)
	_combat.now_tick = func() -> int: return _tick + 1 + _now_late  # as NetworkTime.tick during netfox's rollback
	_combat.spawn_points = [NEAR_SPAWN, FAR_SPAWN]
	_combat.hit_confirmed.connect(func(v: int, a: float, h: bool, k: bool) -> void: _confirms.append([v, a, h, k]))
	_combat.kill_feed.connect(func(k: int, v: int, w: String, h: bool) -> void: _feed.append([k, v, w, h]))
	_combat.died.connect(func(d: Dictionary) -> void: _deaths.append(d))
	_p.input.set_multiplayer_authority(1)
	_players.append(_p)
	_combat.register(_p)
	await _put(_p, SHOOTER_POS)
	await _ar_damage()
	await _late_shot_ceiling()
	await _shotgun_pellets_sum()
	await _sniper_head_kills_and_pierces_one_wall()
	await _bat_momentum()
	await _no_damage_to_untouchables()
	await _kill_respawn_heal_regen()
	await _replayed_shot_counts_once()
	await _predicted_shot_claims_nothing()
	await _joiner_health_sync()
	await _juggernaut_max_hp()
	await _sharpshooter_headshot()
	await _bubble_soaks_then_breaks()
	await _bubble_times_out()
	await _sniper_head_kills_through_buffs()
	await _kill_reaches_the_killers_state()
	await _interlink_shares_and_dies_together()
	await _interlink_not_in_ffa()
	_ffa_kill_target()
	await _grapple_yanks_an_enemy_once()
	await _uav_pulses_reach_the_team()
	await _no_damage_when_not_live()
	await _respawn_pauses_when_not_live()
	await _rules_spawn_point()
	await _loadout_screen_holds_and_changes()
	await _self_kill()
	await _round_reset_over_pending_respawn()
	await _round_reset_revives_and_heals()
	await _round_reset_ends_links_and_stuck()
	_finish()


# ---- helpers

func _new_victim(dist: float) -> Player:
	var v := PLAYER_SCENE.instantiate() as Player
	v.get_node(^"PlayerInput").set_multiplayer_authority(_next_id)
	_next_id += 1
	add_child(v)
	await get_tree().physics_frame
	_players.append(v)
	_combat.register(v)
	await _put(v, SHOOTER_POS + Vector3(0, 0, -dist))
	return v


func _id(p: Player) -> int:
	return p.input.get_multiplayer_authority()


func _put(p: Player, pos: Vector3) -> void:
	p.motor.reset_state()
	p.global_position = pos
	p.velocity = Vector3.ZERO
	p.motor.refresh_contacts()
	_neutral(p)
	await get_tree().physics_frame


func _neutral(p: Player) -> void:
	var i: PlayerInput = p.input
	i.move = Vector2.ZERO
	i.jump_pressed = false
	i.jump_held = false
	i.crouch_held = false
	i.crouch_pressed = false
	i.crouch_only_pressed = false
	i.ability_pressed = false
	i.ability_held = false
	i.fire_held = false
	i.fire_pressed = false
	i.reload_pressed = false
	i.ads_held = false


## The shooter aims at `height` above a victim's feet `dist` ahead.
func _aim(dist: float, height: float) -> void:
	var eye_y: float = SHOOTER_POS.y + _p.motor.tuning.eye_stand
	_p.input.yaw = 0.0
	_p.input.pitch = atan2(SHOOTER_POS.y + height - eye_y, dist)


func _equip(id: String) -> void:
	_p.weapon.weapon_id = id
	_p.weapon.refill()
	_p.weapon.ads_t = 1.0
	_p.weapon.swing_t = 0.0


## One netfox tick on the host: after_tick (Combat records and heals), then the simulation.
func _frame() -> void:
	await get_tree().physics_frame
	_tick += 1
	_combat.record_history(_tick)
	_combat.host_tick(DT, _tick)
	for p: Player in _players:
		p.input.view_tick = _tick
		p._rollback_tick(DT, _tick, true)


func _frames(n: int) -> void:
	for i: int in n:
		await _frame()


## Fires one shot (fire held for one tick), then lets a tick pass.
func _fire() -> void:
	_p.input.fire_held = true
	_p.input.fire_pressed = true
	_p.input.ads_held = true
	await _frame()
	_p.input.fire_held = false
	_p.input.fire_pressed = false
	await _frame()


func _wall(z: float, thickness: float) -> void:
	var body := StaticBody3D.new()
	body.collision_layer = Motor.L_WALL
	body.collision_mask = 0
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(4, 4, thickness)
	shape.shape = box
	body.add_child(shape)
	add_child(body)
	body.global_position = Vector3(SHOOTER_POS.x, 2.0, z)
	_walls.append(body)
	await get_tree().physics_frame
	await get_tree().physics_frame


func _clear_walls() -> void:
	for w: Node in _walls:
		w.queue_free()
	_walls.clear()
	await get_tree().physics_frame
	await get_tree().physics_frame


func _hp(p: Player) -> float:
	return _combat.hp_of(_id(p))


func _park(p: Player) -> void:
	await _put(p, PARK + Vector3(randf() * 20.0, 0, 0))


# ---- checks

## A shot resolved more than 18 ticks (300 ms) behind the host's tick misses; exactly 18 still hits.
func _late_shot_ceiling() -> void:
	_equip("ar")
	var v: Player = await _new_victim(10.0)
	_aim(10.0, 1.0)
	_now_late = 17  # the host is at S+18 when it resolves a shot viewed at S: rewinds 18
	await _fire()
	_check(is_equal_approx(_hp(v), 80.0), "shot rewound exactly 18 ticks hits (hp %.1f)" % _hp(v))
	_combat.register(v)
	_equip("ar")
	_now_late = 18  # 19 back
	await _fire()
	_check(is_equal_approx(_hp(v), 100.0), "shot rewound 19 ticks misses (hp %.1f)" % _hp(v))
	_now_late = 40
	_equip("ar")
	await _fire()
	_check(is_equal_approx(_hp(v), 100.0), "shot rewound 41 ticks misses (hp %.1f)" % _hp(v))
	_now_late = 0
	_combat.register(v)
	await _park(v)


## From full health (100): 3 headshots or 5 body shots kill, one fewer never does (Sharpshooter's
## 1.2 included). Past the falloff: 4 or 7. A magazine holds 25.
func _ar_shots_to_kill() -> void:
	var ar: RifleStats = Weapons.of("ar") as RifleStats
	var hp: float = Weapons.max_hp("ar")
	for c: Array in [["head", ar.head, 3], ["body", ar.body, 5], ["far head", ar.head_far, 4], ["far body", ar.body_far, 7]]:
		var dmg: float = c[1]
		var n: int = c[2]
		_check(ceili(hp / dmg) == n, "AR %s shots to kill: %d (got %d at %.1f damage)" % [c[0], n, ceili(hp / dmg), dmg])
	_check(ar.head * 1.2 * 2.0 < hp, "two Sharpshooter headshots don't kill")
	_check(ar.max_damage >= ar.head, "the host accepts a headshot's damage")
	_check(ar.mag == 25, "AR magazine holds 25 (%d)" % ar.mag)


func _ar_damage() -> void:
	_ar_shots_to_kill()
	_equip("ar")
	var v: Player = await _new_victim(10.0)
	_aim(10.0, 1.0)
	await _fire()
	_check(is_equal_approx(_hp(v), 80.0), "AR body at 10 m does 20 (hp %.1f)" % _hp(v))
	_check(_confirms.size() == 1 and is_equal_approx(_confirms[0][1], 20.0) and not _confirms[0][2], "hit_confirmed 20, body")
	_check(is_equal_approx(v.health.hp, 80.0), "victim's Health got the host's hp (%.1f)" % v.health.hp)
	_combat.register(v)  # back to full
	_equip("ar")
	_aim(10.0, 1.4)  # the head sphere's middle (decision 2026-12-07-player-model-hitboxes)
	await _fire()
	_check(is_equal_approx(_hp(v), 66.0), "AR head at 10 m does 34 (hp %.1f)" % _hp(v))
	_combat.register(v)
	await _put(v, SHOOTER_POS + Vector3(0, 0, -30.0))
	_equip("ar")
	_aim(30.0, 1.0)
	await _fire()
	_check(is_equal_approx(_hp(v), 85.0), "AR body past 25 m does 15 (hp %.1f)" % _hp(v))
	# AR stops at a wall
	_combat.register(v)
	await _wall(SHOOTER_POS.z - 15.0, 0.5)
	_equip("ar")
	_aim(30.0, 1.0)
	await _fire()
	_check(is_equal_approx(_hp(v), 100.0), "AR doesn't go through a wall (hp %.1f)" % _hp(v))
	await _clear_walls()
	await _park(v)


func _shotgun_pellets_sum() -> void:
	_equip("shotgun")
	var v: Player = await _new_victim(3.0)
	_confirms.clear()
	_aim(3.0, 1.1)  # the torso's middle
	# The slim human hitboxes let a 6-degree cone's outer pellets past the body, so the cone is shut
	# here: every pellet lands, and the check is only that they are summed into one hit.
	var sgs: ShotgunStats = Weapons.of("shotgun") as ShotgunStats
	var cone: float = sgs.cone
	sgs.cone = 0.0
	await _fire()
	sgs.cone = cone
	var total: float = 0.0
	for c: Array in _confirms:
		total += float(c[1])
	var sg: ShotgunStats = Weapons.of("shotgun") as ShotgunStats
	_check(_confirms.size() == 1, "shotgun: one hit per victim, pellets summed (%d)" % _confirms.size())
	_check(is_equal_approx(total, sg.pellets * sg.pellet_near), "shotgun up close: %d x %.1f = %.1f (got %.1f)" % [sg.pellets, sg.pellet_near, sg.pellets * sg.pellet_near, total])
	await _frame()
	_check(not v.life.alive, "the shotgun blast killed (Life)")
	await _park(v)


func _sniper_head_kills_and_pierces_one_wall() -> void:
	_equip("sniper")
	var v: Player = await _new_victim(20.0)
	_feed.clear()
	_deaths.clear()
	var shooter_hp: float = _hp(_p)
	_aim(20.0, 1.6)
	await _fire()
	await _frame()
	_check(not v.life.alive and _hp(v) <= 0.0, "sniper headshot kills from full health")
	var d: Dictionary = _deaths[0] if _deaths.size() == 1 else {}
	_check(d.get("victim", 0) == _id(v) and d.get("killer", 0) == 1 and d.get("weapon", "") == "sniper" and d.get("head", false),
			"died: victim, killer, weapon, head for the death screen (%s)" % [d])
	_check(is_equal_approx(float(d.get("killer_hp", -1.0)), shooter_hp) and is_equal_approx(float(d.get("killer_max", -1.0)), _combat.max_hp_of(_p)),
			"died: the killer's health when they killed (%s of %s)" % [d.get("killer_hp"), d.get("killer_max")])
	_check(float(d.get("respawn", 0.0)) > 0.0, "died: the respawn wait (%s s)" % d.get("respawn"))
	_check(_feed.size() == 1 and _feed[0][0] == 1 and _feed[0][1] == _id(v) and _feed[0][2] == "sniper" and _feed[0][3], "kill_feed: shooter, victim, sniper, head (%s)" % [_feed])
	await _park(v)
	# one 0.5 m wall: pierced (body shot: 100 kills a 100 hp player)
	var w: Player = await _new_victim(10.0)
	await _wall(SHOOTER_POS.z - 5.0, 0.5)
	_equip("sniper")
	_aim(10.0, 1.0)
	await _fire()
	_check(_hp(w) <= 0.0, "sniper pierces one 0.5 m wall (hp %.1f)" % _hp(w))
	await _frame()
	await _park(w)
	# two walls: stopped
	var x: Player = await _new_victim(10.0)
	await _wall(SHOOTER_POS.z - 7.0, 0.5)
	_equip("sniper")
	_aim(10.0, 1.0)
	await _fire()
	_check(is_equal_approx(_hp(x), 100.0), "sniper doesn't pierce two walls (hp %.1f)" % _hp(x))
	# a wall thicker than 1 m stops it too
	await _clear_walls()
	await _wall(SHOOTER_POS.z - 5.0, 1.5)
	_equip("sniper")
	await _fire()
	_check(is_equal_approx(_hp(x), 100.0), "sniper doesn't pierce a 1.5 m wall (hp %.1f)" % _hp(x))
	await _clear_walls()
	await _park(x)


func _bat_momentum() -> void:
	# The swing, its box and its speed rules are in bat_check; here: a hit, and the kill's thrown gun.
	var bat: BatStats = Weapons.of("bat") as BatStats
	_equip("bat")
	var v: Player = await _new_victim(0.8)
	_aim(0.8, 1.0)
	await _fire()
	_check(is_equal_approx(_hp(v), 100.0 - bat.dmg), "bat standing still does %.0f (hp %.1f)" % [bat.dmg, _hp(v)])
	await _put(_p, SHOOTER_POS)  # the swing moved the swinger
	_p.motor.hvel = Vector3(15.0, 0, 0)
	_p.velocity = Vector3(15.0, -5.0, 0)
	var fast: float = _combat.bat_damage_for(_p)
	_check(is_equal_approx(fast, bat.damage_at(Vector3(15.0, -5.0, 0).length())) and fast > bat.dmg, "bat damage grows with 3D speed (%.2f)" % fast)
	_p.motor.hvel = Vector3.ZERO
	_p.velocity = Vector3.ZERO
	# a bat kill gives the killer two thrown-gun hits for 4 s
	_combat.hurt(_id(v), 99, _hp(v) - 10.0, false, "ar")
	_equip("bat")
	_aim(0.8, 1.0)
	await _fire()
	await _frame()
	_check(not v.life.alive, "bat finishes the victim")
	await _put(_p, SHOOTER_POS)
	var t: Player = await _new_victim(50.0)
	_check(_combat.thrown_hit(1, _id(t)), "thrown gun: first hit")
	_check(is_equal_approx(_hp(t), 100.0 - bat.thrown_damage), "thrown gun does thrown_damage (hp %.1f)" % _hp(t))
	_combat.register(t)
	_check(_combat.thrown_hit(1, _id(t)), "thrown gun: second hit")
	_combat.register(t)
	_check(not _combat.thrown_hit(1, _id(t)), "thrown gun: no third hit")
	await _park(v)
	await _park(t)


func _no_damage_to_untouchables() -> void:
	var behind: Player = await _new_victim(20.0)  # an enemy...
	var mate: Player = await _new_victim(10.0)  # ...behind the shooter's teammate
	# teammate: --teams=2 alternates teams 0 / 1 by join order; shots pass through teammates
	var teams := FfaRules.new()
	teams.teams = 2
	var t1: int = teams.team_of(1)
	var t_b: int = teams.team_of(_id(behind))
	var t_m: int = teams.team_of(_id(mate))
	_check(t1 == 0 and t_b == 1 and t_m == 0, "teams=2: join order gives 0, 1, 0 (%d %d %d)" % [t1, t_b, t_m])
	_combat.rules = teams
	_equip("ar")
	_aim(10.0, 1.0)
	await _fire()
	_check(is_equal_approx(_hp(mate), 100.0), "no damage to a teammate (hp %.1f)" % _hp(mate))
	_check(_hp(behind) < 100.0, "the shot passes through the teammate to the enemy behind (hp %.1f)" % _hp(behind))
	await _park(mate)
	var v: Player = await _new_victim(10.0)
	var alt := FfaRules.new()
	alt.teams = 2
	_check(alt.team_of(5) == 0 and alt.team_of(9) == 1 and alt.team_of(7) == 0 and alt.team_of(5) == 0, "teams=2 alternates 0/1 by join order")
	var ffa := FfaRules.new()
	_check(ffa.team_of(7) == 7 and is_equal_approx(ffa.respawn_time(7), 3.0), "FFA: own team, 3 s respawn")
	_combat.rules = ffa
	await _park(behind)
	# protected
	v.life.protect_left = 2.0
	_equip("ar")
	await _fire()
	_check(is_equal_approx(_hp(v), 100.0), "no damage to a protected player (hp %.1f)" % _hp(v))
	v.life.protect_left = 0.0
	# phasing
	v.slots.phasing = 2.0
	_equip("ar")
	await _fire()
	_check(is_equal_approx(_hp(v), 80.0), "a phasing (Phantom) player takes damage like anyone else (hp %.1f)" % _hp(v))
	v.slots.phasing = 0.0
	# dead
	v.life.alive = false
	_equip("ar")
	await _fire()
	_check(is_equal_approx(_hp(v), 80.0), "no damage to a dead player (hp %.1f)" % _hp(v))
	v.life.alive = true
	_equip("ar")
	await _fire()
	_check(is_equal_approx(_hp(v), 60.0), "...and normal damage again after (hp %.1f)" % _hp(v))
	await _park(v)


func _kill_respawn_heal_regen() -> void:
	_combat.register(_p)
	# Earlier checks' victims still dead would respawn onto both spawn points during this one (and
	# the ones alive may stand on them): let them respawn, then park them all, so the shooter next
	# to NEAR_SPAWN is the enemy that decides, not a tie between bodies standing on each spawn.
	for n: int in 300:
		if _players.all(func(q: Player) -> bool: return _combat.is_alive(q)):
			break
		await _frame()
	for q: Player in _players:
		if q != _p:
			await _park(q)
	var v: Player = await _new_victim(20.0)
	_combat.hurt(1, _id(v), 60.0, false, "ar")  # the shooter is hurt: 40 left
	var hurt_tick: int = _tick
	var kills_before: int = _scores.kills_of(1)
	_check(is_equal_approx(_hp(_p), 40.0), "shooter hurt to 40 (%.1f)" % _hp(_p))
	await _frames(3)
	_equip("sniper")
	_aim(20.0, 1.6)
	_p.input.fire_held = true
	_p.input.ads_held = true
	await _frame()
	_p.input.fire_held = false
	var kill_tick: int = _tick
	_check(_scores.kills_of(1) == kills_before + 1 and _scores.deaths_of(_id(v)) == 1, "MatchScores counts Combat's kill (%d kills, %d deaths)" % [_scores.kills_of(1), _scores.deaths_of(_id(v))])
	_check(_scores.ids().has(1), "MatchScores lists a registered player")
	# respawn
	var dead_at: int = -1
	var alive_at: int = -1
	var protected_at_respawn: bool = false
	var hp_at: Dictionary = {}
	for n: int in 600:
		await _frame()
		if dead_at < 0 and not v.life.alive:
			dead_at = _tick
		if dead_at >= 0 and alive_at < 0 and v.life.alive:
			alive_at = _tick
			protected_at_respawn = v.life.is_protected()
		hp_at[_tick] = _hp(_p)
		if alive_at >= 0 and _tick - hurt_tick > 8 * 60 + 30:
			break
	_check(dead_at >= 0 and alive_at >= 0 and absi(alive_at - dead_at - 180) <= 2, "victim respawns after 3.0 s (%d ticks)" % (alive_at - dead_at))
	_check(is_equal_approx(_hp(v), 100.0) and is_equal_approx(v.health.hp, 100.0), "victim back at full health (%.1f / %.1f)" % [_hp(v), v.health.hp])
	_check(v.global_position.distance_to(FAR_SPAWN) < 0.5, "respawned at the spawn farthest from enemies (%s)" % v.global_position)
	_check(protected_at_respawn, "respawned with spawn protection")
	# kill heal: 30 over 2.5 s, starting 0.3 s after the kill
	var at_start: float = hp_at.get(kill_tick + 15, -1.0)
	var mid: float = hp_at.get(kill_tick + 18 + 75, -1.0)
	var done: float = hp_at.get(kill_tick + 18 + 150 + 5, -1.0)
	var later: float = hp_at.get(hurt_tick + 7 * 60, -1.0)
	_check(is_equal_approx(at_start, 40.0), "kill heal waits 0.3 s (%.2f)" % at_start)
	_check(absf(mid - 55.0) < 1.0, "kill heal halfway after 1.25 s (%.2f)" % mid)
	_check(absf(done - 70.0) < 0.01, "kill heal: +30 in 2.5 s (%.2f)" % done)
	_check(absf(later - 70.0) < 0.01, "no more healing before the regen delay (%.2f)" % later)
	# regen: 8.0 s after the last hit, 50 hp/s
	var before_regen: float = hp_at.get(hurt_tick + 8 * 60 - 3, -1.0)
	var after_regen: float = hp_at.get(hurt_tick + 8 * 60 + 12, -1.0)
	_check(absf(before_regen - 70.0) < 0.01, "regen not started at 7.95 s (%.2f)" % before_regen)
	_check(after_regen > 75.0, "regen running at 8.2 s (%.2f)" % after_regen)
	await _frames(60)
	_check(is_equal_approx(_hp(_p), 100.0) and is_equal_approx(_p.health.hp, 100.0), "regen stops at max health; Health told (%.1f / %.1f)" % [_hp(_p), _p.health.hp])
	await _park(v)


func _replayed_shot_counts_once() -> void:
	var v: Player = await _new_victim(10.0)
	_equip("ar")
	_aim(10.0, 1.0)
	_p.input.fire_held = true
	_p.input.ads_held = true
	await get_tree().physics_frame
	_tick += 1
	_combat.record_history(_tick)
	_combat.host_tick(DT, _tick)
	var before: Dictionary = _snapshot(_p)
	var shots: Array[int] = [0]
	var count: Callable = func(_t: int, _d: PackedVector3Array) -> void: shots[0] += 1
	_p.weapon.shot.connect(count)
	for p: Player in _players:
		p.input.view_tick = _tick
		p._rollback_tick(DT, _tick, true)
	for r: int in 3:  # the input arrives again: netfox replays the tick
		_restore(before, _p)
		_p._rollback_tick(DT, _tick, false)
	_p.weapon.shot.disconnect(count)
	_p.input.fire_held = false
	await _frame()
	_check(shots[0] == 4, "the shot's tick was simulated four times (%d)" % shots[0])
	_check(is_equal_approx(_hp(v), 80.0), "a replayed shot deals damage once (hp %.1f)" % _hp(v))
	await _park(v)


## Exactly-once relies on the host never simulating a tick it has no input for: netfox only does
## that with prediction on. If prediction is ever turned on, this fails first.
func _predicted_shot_claims_nothing() -> void:
	var fresh := PLAYER_SCENE.instantiate() as Player
	_check(not fresh.get_node(^"RollbackSynchronizer").enable_prediction and not _p.rollback.enable_prediction, "Player's RollbackSynchronizer has prediction off")
	fresh.free()
	# a shot simulated from guessed input is ignored, and doesn't block the real one on that tick
	var v: Player = await _new_victim(10.0)
	_equip("ar")
	_aim(10.0, 1.0)
	_p.input.fire_held = true
	_p.input.ads_held = true
	await get_tree().physics_frame
	_tick += 1
	_combat.record_history(_tick)
	_combat.host_tick(DT, _tick)
	var before: Dictionary = _snapshot(_p)
	_p.input.view_tick = _tick
	_p.rollback._is_predicted_tick = true  # as netfox sets it on a tick with no input
	_p._rollback_tick(DT, _tick, true)
	_p.rollback._is_predicted_tick = false
	_check(is_equal_approx(_hp(v), 100.0), "a shot from predicted input does nothing (hp %.1f)" % _hp(v))
	_restore(before, _p)
	_p._rollback_tick(DT, _tick, false)  # the real input arrives: the tick is simulated again
	_p.input.fire_held = false
	await _frame()
	_check(is_equal_approx(_hp(v), 80.0), "...and the real shot on that tick still counts (hp %.1f)" % _hp(v))
	await _park(v)


## A joining game gets everyone's current health from the host (Task 8 covers the real join).
func _joiner_health_sync() -> void:
	var v: Player = await _new_victim(30.0)
	_combat.hurt(_id(v), 1, 35.0, false, "ar")
	var snap: Array[Array] = _combat.health_snapshot()
	var entry: Array = []
	for e: Array in snap:
		if e[0] == _id(v):
			entry = e
	_check(entry.size() == 3 and is_equal_approx(entry[1], 65.0) and is_equal_approx(entry[2], 100.0), "health snapshot has the victim's hp and max (%s)" % [entry])
	_check(snap.size() == _players.size(), "health snapshot has every player (%d)" % snap.size())
	_combat._ev_health_sync(_id(v), 42.0, 150.0)
	_check(is_equal_approx(v.health.hp, 42.0) and is_equal_approx(v.health.max_hp, 150.0), "health sync sets Health (%.1f / %.1f)" % [v.health.hp, v.health.max_hp])
	# told before that player has spawned here: applied when it registers
	var late_id: int = _next_id
	_combat._ev_health_sync(late_id, 12.0, 100.0)
	var late: Player = await _new_victim(40.0)
	_check(_id(late) == late_id and is_equal_approx(late.health.hp, 12.0), "health sync before spawning applies on register (%.1f)" % late.health.hp)
	# ...and their loadout: the spawner replays the one they first spawned with, so a joiner drew a
	# Hider picked since as the old ability (never hidden there).
	var lo: Dictionary = {"weapon": "sniper", "active": "hider", "passive": ""}
	var v_was: Dictionary = v.current_loadout()
	_combat._ev_loadout_sync(_id(v), lo)
	_check(v.weapon.weapon_id == "sniper" and v.slots.active is HiderAbility, "loadout sync swaps in the host's loadout (%s, %s)" % [v.weapon.weapon_id, v.slots.active])
	_check(v.current_loadout() == lo, "current_loadout reads it back (%s)" % [v.current_loadout()])
	var late_lo_id: int = _next_id
	_combat._ev_loadout_sync(late_lo_id, lo)
	var late2: Player = await _new_victim(50.0)
	_check(_id(late2) == late_lo_id and late2.slots.active is HiderAbility, "loadout sync before spawning applies on register (%s)" % late2.slots.active)
	_combat._ev_loadout_sync(_id(v), {"weapon": "nope", "active": "hider", "passive": ""})
	_check(v.weapon.weapon_id == "sniper", "an invalid loadout sync is ignored (%s)" % v.weapon.weapon_id)
	v.apply_loadout(str(v_was["weapon"]), str(v_was["active"]), str(v_was["passive"]))
	late2.apply_loadout(str(v_was["weapon"]), str(v_was["active"]), str(v_was["passive"]))
	await _park(v)
	await _park(late)
	await _park(late2)




# ---- Task 11: health and damage perks

## Gives a player abilities and puts them back at full health (max health may change).
func _give(p: Player, active_path: String, passive_path: String) -> void:
	p.slots.active = load(active_path) as Ability if active_path != "" else null
	p.slots.passive = load(passive_path) as Ability if passive_path != "" else null
	p.slots.reset_state()
	_combat.register(p)


func _juggernaut_max_hp() -> void:
	var v: Player = await _new_victim(10.0)
	_give(v, "", JUGGERNAUT)
	var want: float = Weapons.max_hp(v.weapon.weapon_id) + 25.0
	_check(is_equal_approx(_combat.max_hp_of(v), want), "Juggernaut: max health = weapon's + 25 (%.1f)" % _combat.max_hp_of(v))
	_check(is_equal_approx(_hp(v), want) and is_equal_approx(v.health.max_hp, want), "...and it spawns with it (hp %.1f, Health max %.1f)" % [_hp(v), v.health.max_hp])
	_give(v, "", "")
	await _park(v)


func _sharpshooter_headshot() -> void:
	_p.slots.passive = load(SHARPSHOOTER) as Ability
	_equip("ar")
	var v: Player = await _new_victim(10.0)
	_aim(10.0, 1.6)
	_confirms.clear()
	await _fire()
	var ar: RifleStats = Weapons.of("ar") as RifleStats
	_check(is_equal_approx(_hp(v), 100.0 - ar.head * 1.2), "Sharpshooter AR headshot does 34 x 1.2 (hp %.1f)" % _hp(v))
	_check(not _confirms.is_empty() and _confirms[0][2] and is_equal_approx(_confirms[0][1], ar.head * 1.2), "hit_confirmed carries the multiplied head damage")
	_p.slots.passive = null
	await _park(v)


## One AR body shot at 10 m, with time to fire again after.
func _body_shot() -> void:
	_equip("ar")
	_aim(10.0, 1.0)
	await _fire()
	await _frames(15)


func _use_bubble(v: Player) -> void:
	v.input.ability_pressed = true
	await _frame()
	v.input.ability_pressed = false
	await _frame()  # the host's tick after the use sees it


func _bubble_soaks_then_breaks() -> void:
	var v: Player = await _new_victim(10.0)
	_give(v, BUBBLE, "")
	await _use_bubble(v)
	var b: BubbleAbility = v.slots.active as BubbleAbility
	_check(v.slots.bubble_t > b.time - 0.2, "using Bubble starts it (%.2f s left)" % v.slots.bubble_t)
	_confirms.clear()
	await _body_shot()
	_check(is_equal_approx(_hp(v), 100.0), "a hit the Bubble soaks takes no health (hp %.1f)" % _hp(v))
	_check(_confirms.size() == 1 and is_equal_approx(_confirms[0][1], 0.0), "...but the shooter still gets hit_confirmed, with 0 (%s)" % [_confirms])
	await _body_shot()
	_check(is_equal_approx(_hp(v), 100.0) and v.slots.bubble_t > 0.0, "40 of its 50 absorbed, still up (hp %.1f)" % _hp(v))
	await _body_shot()
	_check(is_equal_approx(_hp(v), 90.0), "the hit that breaks it lets the rest through: 10 of 20 (hp %.1f)" % _hp(v))
	_check(is_equal_approx(v.slots.bubble_t, 0.0), "a break reaches the player's own state (%.2f)" % v.slots.bubble_t)
	_check(v.slots.active_cd > b.cd - 1.0 and v.slots.active_cd <= b.cd, "...and the cooldown starts then (%.2f of %.0f)" % [v.slots.active_cd, b.cd])
	await _body_shot()
	_check(is_equal_approx(_hp(v), 70.0), "after the break hits do full damage (hp %.1f)" % _hp(v))
	var uses: int = v.slots.active_use_count
	await _use_bubble(v)
	_check(v.slots.active_use_count == uses and is_equal_approx(v.slots.bubble_t, 0.0), "can't use it again during the cooldown")
	_give(v, "", "")
	await _park(v)


## A sniper headshot kills whatever the victim has: here a bat (150) with Juggernaut (+25) behind a
## fresh Bubble, which a 150 headshot would not get through otherwise.
func _sniper_head_kills_through_buffs() -> void:
	var v: Player = await _new_victim(20.0)
	v.weapon.weapon_id = "bat"
	_give(v, BUBBLE, JUGGERNAUT)
	await _use_bubble(v)
	_check(v.slots.bubble_t > 0.0 and _hp(v) > 150.0, "victim: Bubble up, %.0f health" % _hp(v))
	_deaths.clear()
	_confirms.clear()
	_equip("sniper")
	_aim(20.0, 1.6)
	await _fire()
	await _frame()
	_check(not v.life.alive and _hp(v) <= 0.0, "sniper headshot kills through Bubble and Juggernaut (hp %.1f)" % _hp(v))
	_check(_deaths.size() == 1 and _deaths[0].get("head", false), "...as a headshot death (%s)" % [_deaths])
	_check(_confirms.size() == 1 and is_equal_approx(_confirms[0][1], 175.0), "...dealing the health it had left (%s)" % [_confirms])
	v.weapon.weapon_id = "ar"
	_give(v, "", "")
	await _park(v)


func _bubble_times_out() -> void:
	var v: Player = await _new_victim(10.0)
	_give(v, BUBBLE, "")
	var b: BubbleAbility = v.slots.active as BubbleAbility
	await _use_bubble(v)
	await _frames(roundi((b.time + 0.3) * 60.0))
	_check(is_equal_approx(v.slots.bubble_t, 0.0), "Bubble lasts `time` (%.2f s left)" % v.slots.bubble_t)
	_check(v.slots.active_cd > b.cd - 1.0, "its cooldown starts when it ends (%.2f)" % v.slots.active_cd)
	await _body_shot()
	_check(is_equal_approx(_hp(v), 80.0), "an expired Bubble soaks nothing (hp %.1f)" % _hp(v))
	_give(v, "", "")
	await _park(v)


# ---- Task 12: kill perks

## A kill the host counts reaches the killer's own rewound state, once, through the kill bonus request.
func _kill_reaches_the_killers_state() -> void:
	_give(_p, "", RELOADER)
	_equip("ar")
	var v: Player = await _new_victim(10.0)
	_p.weapon.ammo = 4
	_combat.hurt(_id(v), _id(_p), 500.0, false, "ar")
	await _frames(3)
	_check(_p.weapon.ammo == Weapons.of("ar").mag, "Reloader: killing refills the killer's magazine (ammo %d)" % _p.weapon.ammo)
	await _park(v)
	_give(_p, "", KILLSTREAK)
	var v2: Player = await _new_victim(10.0)
	_combat.hurt(_id(v2), _id(_p), 500.0, false, "ar")
	await _frames(3)
	_check(_p.slots.streak == 1, "Killstreak: the kill stacks on the killer (%d)" % _p.slots.streak)
	await _frames(30)
	_check(_p.slots.streak == 1, "...once")
	var ks: KillstreakAbility = _p.slots.passive as KillstreakAbility
	_check(is_equal_approx(ks.regen_delay(_combat._kills.get(_id(_p), 0)), ks.regen_delay_per_kill), "...and the host counts it, so regen waits %.0f s longer" % ks.regen_delay_per_kill)
	_give(_p, "", "")
	await _park(v2)


# ---- Task 13: Interlink, Grapple yank, UAV

## Teams set by hand: rules.team_of and Player.team agree (everyone not listed is on their own).
class TestTeams extends MatchRules:
	var of: Dictionary[int, int] = {}

	func team_of(id: int) -> int:
		return of.get(id, id)


func _set_teams(teams: Dictionary) -> void:
	var r := TestTeams.new()
	for p: Player in _players:
		r.of[_id(p)] = 1000 + _id(p)
		p.team = 1000 + _id(p)
	for p: Player in teams:
		r.of[_id(p)] = teams[p]
		p.team = teams[p]
	_combat.rules = r


## Back to free-for-all (team = peer id everywhere).
func _ffa() -> void:
	_combat.rules = FfaRules.new()
	for p: Player in _players:
		p.team = _id(p)


func _press(p: Player) -> void:
	p.input.ability_pressed = true
	await _frame()
	p.input.ability_pressed = false
	await _frame()


## The shooter looks at `height` above `target`'s feet.
func _aim_at(target: Player, height: float) -> void:
	var to: Vector3 = target.global_position + Vector3(0, height, 0) - _p.motor.eye_position()
	_p.input.yaw = atan2(-to.x, -to.z)
	_p.input.pitch = atan2(to.y, Vector2(to.x, to.z).length())


func _interlink_shares_and_dies_together() -> void:
	await _put(_p, SHOOTER_POS)
	var mate: Player = await _new_victim(10.0)
	var enemy: Player = await _new_victim(10.0)
	await _put(enemy, SHOOTER_POS + Vector3(6, 0, -10))
	_set_teams({_p: 0, mate: 0, enemy: 1})
	_give(_p, INTERLINK, "")
	_combat.register(mate)
	_combat.register(enemy)
	var il: InterlinkAbility = _p.slots.active as InterlinkAbility
	_check(il != null and is_equal_approx(il.pick_reach, 40.0) and is_equal_approx(il.aim_cone, 8.0) \
		and is_equal_approx(il.respawn_time, 10.0) and is_equal_approx(il.cd, 20.0) and is_equal_approx(il.time, 24.0), "Interlink has its numbers")
	var me: int = _id(_p)
	var m: int = _id(mate)
	# only a teammate near the crosshair
	_p.input.yaw = PI * 0.5
	_p.input.pitch = 0.0
	await _press(_p)
	_check(_combat.link_of(me) == 0 and not _p.slots.link_on, "Interlink: nobody in the cone, no link")
	_aim_at(enemy, 1.1)
	await _press(_p)
	_check(_combat.link_of(me) == 0 and not _p.slots.link_on, "...an enemy can't be linked")
	_aim_at(mate, 1.1)
	await _press(_p)
	_check(_combat.link_of(me) == m and _combat.link_of(m) == me and _p.slots.link_on, "aimed at a teammate: linked both ways (%d)" % _combat.link_of(me))
	_check(_p.slots.active_cd == 0.0, "...no cooldown while linked")
	# damage and healing halved and shared while linked
	_combat.hurt(m, _id(enemy), 40.0, false, "ar")
	_check(is_equal_approx(_hp(mate), 80.0) and is_equal_approx(_hp(_p), 80.0), "damage is halved and shared (%.1f / %.1f)" % [_hp(mate), _hp(_p)])
	_combat.hurt(me, _id(enemy), 20.0, false, "ar")
	_check(is_equal_approx(_hp(mate), 70.0) and is_equal_approx(_hp(_p), 70.0), "...either way (%.1f / %.1f)" % [_hp(mate), _hp(_p)])
	_combat._heal(_p, me, 20.0)
	_check(is_equal_approx(_hp(mate), 80.0) and is_equal_approx(_hp(_p), 80.0), "healing is halved and shared (%.1f / %.1f)" % [_hp(mate), _hp(_p)])
	await _put(mate, SHOOTER_POS + Vector3(0, 0, -(il.pick_reach + 20.0)))
	_combat.hurt(m, _id(enemy), 20.0, false, "ar")
	_check(is_equal_approx(_hp(mate), 70.0) and is_equal_approx(_hp(_p), 70.0), "far apart it is still shared (%.1f / %.1f)" % [_hp(mate), _hp(_p)])
	_check(_combat.link_of(me) == m, "...and the link stays")
	# a death takes the partner too, however far apart they are, and both wait respawn_time
	_combat.hurt(m, _id(enemy), 500.0, false, "ar")
	_check(not _combat.is_alive(mate) and not _combat.is_alive(_p), "a death takes the partner too, however far apart")
	_check(_combat.link_of(me) == 0 and _combat.link_of(m) == 0, "...and ends the link")
	var dead_at: Dictionary = {}
	var back_at: Dictionary = {}
	for n: int in roundi(il.respawn_time * 60.0) + 60:
		await _frame()
		for p: Player in [_p, mate]:
			if not dead_at.has(p) and not p.life.alive:
				dead_at[p] = _tick
			if dead_at.has(p) and not back_at.has(p) and p.life.alive:
				back_at[p] = _tick
	var ok: bool = back_at.size() == 2
	for p: Player in back_at:
		ok = ok and absi(int(back_at[p]) - int(dead_at[p]) - roundi(il.respawn_time * 60.0)) <= 2
	_check(ok, "both respawn after respawn_time (%s / %s)" % [dead_at.values(), back_at.values()])
	_check(not _p.slots.link_on, "the user's link is off after respawning")
	_check(_p.slots.active_cd > il.cd - 1.0, "...and its cooldown, started by the break at death, carried through it (Support) (%.2f)" % _p.slots.active_cd)
	# switching it off: pressing again unlinks and starts the cooldown
	_p.life.protect_left = 0.0
	_p.slots.active_cd = 0.0
	await _put(_p, SHOOTER_POS)
	await _put(mate, SHOOTER_POS + Vector3(0, 0, -10))
	_aim_at(mate, 1.1)
	await _press(_p)
	_check(_combat.link_of(me) == m, "linked again")
	_check(_p.slots.active_time > il.time - 0.2, "the link's time limit is running (%.2f)" % _p.slots.active_time)
	# the time limit: the link ends by itself and the cooldown starts
	for n: int in roundi((il.time - 1.0) * 60.0):
		await _frame()
	_check(_combat.link_of(me) == m and _p.slots.link_on, "still linked a second before the limit")
	for n: int in 70:
		await _frame()
	_check(_combat.link_of(me) == 0 and _combat.link_of(m) == 0 and not _p.slots.link_on, "after its time limit the link ends (%d)" % _combat.link_of(me))
	_check(_p.slots.active_cd > il.cd - 0.5 and _p.slots.active_time == 0.0, "...and the cooldown starts (%.2f)" % _p.slots.active_cd)
	_p.slots.active_cd = 0.0
	_aim_at(mate, 1.1)
	await _press(_p)
	_check(_combat.link_of(me) == m, "linked once more")
	await _press(_p)
	_check(_combat.link_of(me) == 0 and not _p.slots.link_on, "pressing again unlinks")
	_check(_p.slots.active_cd > il.cd - 0.1 and _p.slots.active_time == 0.0, "...and the cooldown starts when the link breaks (%.2f)" % _p.slots.active_cd)
	# out of pick reach
	_p.slots.active_cd = 0.0
	await _put(mate, SHOOTER_POS + Vector3(0, 0, -(il.pick_reach + 5.0)))
	_aim_at(mate, 1.1)
	await _press(_p)
	_check(_combat.link_of(me) == 0, "a teammate beyond pick_reach can't be linked")
	_give(_p, "", "")
	_ffa()
	await _park(mate)
	await _park(enemy)


## Free-for-all ends on a kill target: the first to reach it wins, once; self-kills don't count.
func _ffa_kill_target() -> void:
	var r := FfaRules.new()
	var won: Array[int] = []
	r.match_over.connect(func(winner: int) -> void: won.append(winner))
	r.on_kill(2, 1)
	_check(won.is_empty(), "no kill target (0): kills never end the match")
	r.reset()
	r.kill_target = 2
	r.on_kill(1, 1)
	r.on_kill(1, 1)
	_check(won.is_empty() and r.kills.get(1, 0) == 0, "a self-kill doesn't count")
	r.on_kill(2, 1)
	_check(won.is_empty() and r.kills.get(1, 0) == 1, "one kill of two: the match goes on")
	r.on_kill(3, 1)
	_check(won == [1], "the second kill emits match_over(killer) (%s)" % [won])
	r.on_kill(3, 1)
	r.on_kill(1, 2)
	r.on_kill(1, 2)
	_check(won == [1], "after the match is over, kills are ignored (%s)" % [won])
	r.reset()
	r.on_kill(1, 2)
	r.on_kill(1, 2)
	_check(won == [1, 2], "reset() clears the counts and the ending (%s)" % [won])


func _interlink_not_in_ffa() -> void:
	await _put(_p, SHOOTER_POS)
	var other: Player = await _new_victim(10.0)
	_ffa()
	_give(_p, INTERLINK, "")
	_aim_at(other, 1.1)
	var uses: int = _p.slots.active_use_count
	await _press(_p)
	_check(_p.slots.active_use_count == uses and _combat.link_of(_id(_p)) == 0, "free-for-all: Interlink can't be used (no teammates)")
	_give(_p, "", "")
	await _park(other)


## Throws the shooter's grapple at `target`'s chest; true once it latches onto them.
func _hook(target: Player) -> bool:
	_p.slots.end_grapple()
	_p.slots.active_cd = 0.0
	await _put(_p, SHOOTER_POS)
	_aim_at(target, 1.0)
	_p.input.ability_pressed = true
	_p.input.ability_held = true  # held until the test lets go
	await _frame()
	_p.input.ability_pressed = false
	for i: int in 20:
		await _frame()
		if _p.slots.grapple_state == AbilitySlots.GrappleState.ATTACHED:
			return _p.slots.grapple_target == _id(target)
	return false


func _grapple_yanks_an_enemy_once() -> void:
	await _put(_p, SHOOTER_POS)
	var e: Player = await _new_victim(15.0)
	var mate: Player = await _new_victim(15.0)
	await _put(mate, SHOOTER_POS + Vector3(10, 0, -15))
	_set_teams({_p: 0, e: 1, mate: 0})
	_give(_p, GRAPPLE, "")
	var g: GrappleAbility = _p.slots.active as GrappleAbility
	_check(is_equal_approx(g.yank, 11.0), "Grapple yank speed is TagRush's (%.1f)" % g.yank)
	var before: int = e.motor.push_count
	var hooked: bool = await _hook(e)
	await _frame()
	_check(hooked, "the hook latches onto an enemy")
	_check(e.motor.push_count == before + 1, "hooking an enemy yanks them (%d pushes)" % (e.motor.push_count - before))
	var to_me: Vector3 = (SHOOTER_POS - e.global_position)
	_check(Vector2(e.velocity.x, e.velocity.z).dot(Vector2(to_me.x, to_me.z).normalized()) > 8.0, "...towards the shooter (%s)" % e.velocity)
	# TagRush _grapple_yank (and push): a yank ends the victim's slide, on its own tick
	e.motor.request_push("yank@slide", _tick + 5, Vector3(5, 0, 0))
	e.motor.sliding = true
	_check(e.motor.tick_pushes(_tick + 5, true) and not e.motor.sliding, "a yank ends the victim's slide")
	await _frames(20)
	await _put(e, SHOOTER_POS + Vector3(0, 0, -15))  # (resets push_count)
	hooked = await _hook(e)
	await _frames(2)
	_check(hooked and e.motor.push_count == 0, "hooked again within 2 s: no second yank (%d)" % e.motor.push_count)
	await _frames(120)
	await _put(e, SHOOTER_POS + Vector3(0, 0, -15))
	hooked = await _hook(e)
	await _frames(2)
	_check(hooked and e.motor.push_count == 1, "...but yanked again after it (%d)" % e.motor.push_count)
	var mate_pushes: int = mate.motor.push_count
	hooked = await _hook(mate)
	await _frames(2)
	_check(hooked and mate.motor.push_count == mate_pushes, "a hooked teammate isn't yanked")
	_p.input.ability_held = false
	_p.slots.end_grapple()
	_give(_p, "", "")
	_ffa()
	await _put(_p, SHOOTER_POS)
	await _park(e)
	await _park(mate)


func _uav_pulses_reach_the_team() -> void:
	await _put(_p, SHOOTER_POS)
	var mate: Player = await _new_victim(10.0)
	var e: Player = await _new_victim(30.0)
	_set_teams({_p: 0, mate: 0, e: 1})
	_give(_p, UAV, "")
	var u: UavAbility = _p.slots.active as UavAbility
	var sent: Array[Array] = []
	var on_sent := func(user: int, origin: Vector3, last: bool, to: Array) -> void: sent.append([user, origin, last, to])
	_combat.uav_sent.connect(on_sent)
	var heard: Array[bool] = []
	var on_heard := func(_o: Vector3, last: bool, _team: int) -> void: heard.append(last)
	_combat.uav_pulse.connect(on_heard)
	await _press(_p)
	await _frames(roundi(u.pulses * u.pulse_interval * 60.0) + 10)
	var to_ok: bool = sent.size() == u.pulses
	for i: int in sent.size():
		var to: Array = sent[i][3].duplicate()
		to.sort()
		to_ok = to_ok and to == [_id(_p), _id(mate)] and bool(sent[i][2]) == (i == u.pulses - 1) \
			and (sent[i][1] as Vector3).distance_to(SHOOTER_POS) < 0.5
	_check(to_ok, "UAV: %d pulses from the user, to the user's team, the last marked last (%s)" % [u.pulses, sent])
	_check(heard.size() == u.pulses, "...the host is on that team and hears them (%d)" % heard.size())
	# free-for-all: to the user only
	sent.clear()
	_ffa()
	_give(_p, UAV, "")
	await _press(_p)
	await _frames(5)
	_check(sent.size() == 1 and sent[0][3] == [_id(_p)], "free-for-all: pulses go to the user only (%s)" % [sent])
	# someone else's UAV, on another team than the host's
	_give(_p, "", "")
	_set_teams({_p: 0, mate: 1, e: 1})
	_give(mate, UAV, "")
	sent.clear()
	heard.clear()
	await _press(mate)
	await _frames(5)
	var to2: Array = sent[0][3].duplicate() if sent.size() == 1 else []
	to2.sort()
	_check(to2 == [_id(mate), _id(e)] and heard.is_empty(), "another team's UAV reaches them, not the host (%s, heard %d)" % [sent, heard.size()])
	_combat.uav_sent.disconnect(on_sent)
	_combat.uav_pulse.disconnect(on_heard)
	_give(mate, "", "")
	_ffa()
	await _park(mate)
	await _park(e)


# ---- Tag mode: what the rules gate (live phases, spawn points)

## Free-for-all teams, with the phase and the spawn point set by hand.
class TestPhase extends MatchRules:
	var live: bool = true
	var spawn: Variant = null

	func combat_live() -> bool:
		return live

	func spawn_point(_id: int) -> Variant:
		return spawn


func _no_damage_when_not_live() -> void:
	await _put(_p, SHOOTER_POS)
	var v: Player = await _new_victim(10.0)
	var r := TestPhase.new()
	r.live = false
	_combat.rules = r
	_equip("ar")
	_aim(10.0, 1.0)
	_confirms.clear()
	await _fire()
	_check(is_equal_approx(_hp(v), 100.0), "not live: a point-blank AR shot does no damage (hp %.1f)" % _hp(v))
	_check(_confirms.is_empty(), "...and no hit_confirmed (%s)" % [_confirms])
	var pushes: int = v.motor.push_count
	_combat.blast(7001, 1, v.global_position + Vector3(1.5, 0.6, 0))
	await _frame()
	_check(is_equal_approx(_hp(v), 100.0), "not live: a grenade blast does no damage (hp %.1f)" % _hp(v))
	_check(v.motor.push_count == pushes + 1 and v.velocity.x < -3.0, "...but it still pushes (%d pushes, v %s)" % [v.motor.push_count - pushes, v.velocity])
	r.live = true
	await _put(v, SHOOTER_POS + Vector3(0, 0, -10.0))
	_equip("ar")
	await _fire()
	_check(is_equal_approx(_hp(v), 80.0), "live again: normal damage (hp %.1f)" % _hp(v))
	_ffa()
	await _park(v)


## Ticks from a kill of `v` (dealt now) to its respawn; `r` is not live for the first `pause` of them.
func _respawn_ticks(v: Player, r: TestPhase, pause: int) -> int:
	_combat.hurt(_id(v), 1, 500.0, false, "ar")
	var dead_at: int = -1
	r.live = pause <= 0
	for n: int in 600:
		await _frame()
		if dead_at < 0 and not v.life.alive:
			dead_at = _tick
		if dead_at >= 0 and v.life.alive:
			return _tick - dead_at
		if n + 1 >= pause:
			r.live = true
	return -1


func _respawn_pauses_when_not_live() -> void:
	var v: Player = await _new_victim(20.0)
	var r := TestPhase.new()
	_combat.rules = r
	var took: int = await _respawn_ticks(v, r, 60)
	_check(absi(took - (360 + 60)) <= 2, "60 ticks not live: the respawn comes 60 ticks later than 6 s (%d ticks)" % took)
	_check(is_equal_approx(_hp(v), 100.0) and v.life.is_protected(), "...at full health, protected (hp %.1f)" % _hp(v))
	_ffa()
	await _park(v)


func _rules_spawn_point() -> void:
	var v: Player = await _new_victim(20.0)
	var r := TestPhase.new()
	r.spawn = Vector3(1, 0.05, 2)
	_combat.rules = r
	_check(_combat.find_spawn(_id(v)).is_equal_approx(Vector3(1, 0.05, 2)), "find_spawn uses the rules' spawn point (%s)" % _combat.find_spawn(_id(v)))
	var took: int = await _respawn_ticks(v, r, 0)
	_check(took > 0 and v.global_position.distance_to(Vector3(1, 0.05, 2)) < 0.5, "the respawn lands on the rules' spawn point (%s)" % v.global_position)
	r.spawn = null
	_check(_combat.find_spawn(_id(v)).is_equal_approx(FAR_SPAWN) or _combat.find_spawn(_id(v)).is_equal_approx(NEAR_SPAWN), "no rules spawn point: one of the map's (%s)" % _combat.find_spawn(_id(v)))
	_ffa()
	await _park(v)


## The loadout screen (docs/decisions/2026-12-03-loadout-screen.md): while a dead player has it
## open their respawn waits past the timer, and closing it respawns them at once with the loadout
## loadout_of gives (here sniper and Juggernaut: 100 + its bonus health).
func _loadout_screen_holds_and_changes() -> void:
	var v: Player = await _new_victim(20.0)
	var vid: int = _id(v)
	var lo: Dictionary = {"weapon": "sniper", "active": "", "passive": "juggernaut"}
	_combat.loadout_of = func(id: int) -> Dictionary: return lo if id == vid else {}
	_combat.set_hold(vid, true)
	_check(not _combat.is_held(vid), "an alive player's respawn can't be held")
	_combat.hurt(vid, 1, 500.0, false, "ar")
	await _frame()
	_check(not v.life.alive and _combat.is_waiting_respawn(vid), "dead and waiting to respawn")
	_combat.set_hold(vid, true)
	var dead_at: int = _tick
	await _frames(480)
	_check(not v.life.alive and _combat.is_held(vid), "held past the respawn timer while the screen is open")
	_combat.set_hold(vid, false)
	var closed_at: int = _tick
	var back_at: int = -1
	for n: int in 60:
		await _frame()
		if v.life.alive:
			back_at = _tick
			break
	var jug: float = (load("res://abilities/passive/juggernaut.tres") as Ability).bonus_hp()
	_check(back_at > 0 and back_at - closed_at <= Combat.respawn_lead() + 2, "closing it respawns at once (%d ticks after closing, %d after dying)" % [back_at - closed_at, back_at - dead_at])
	_check(v.weapon.weapon_id == "sniper" and v.slots.passive != null, "...with the new loadout (%s)" % v.weapon.weapon_id)
	_check(is_equal_approx(_hp(v), 100.0 + jug) and is_equal_approx(v.health.hp, 100.0 + jug), "...and its max health (%.1f / %.1f)" % [_hp(v), v.health.hp])
	_combat.loadout_of = func(_other: int) -> Dictionary: return {}
	v.weapon.weapon_id = "ar"
	v.slots.passive = null
	await _park(v)


## Self-kill, dev builds only: a suicide with no credit, only while alive and while combat is
## live. A live build's host refuses it.
func _self_kill() -> void:
	var v: Player = await _new_victim(20.0)
	var vid: int = _id(v)
	var r := TestPhase.new()
	r.live = false
	_combat.rules = r
	_combat.self_kill(vid)
	await _frame()
	_check(_combat.is_alive(v), "self-kill is refused while combat isn't live")
	r.live = true
	DevBalance.live_for_checks = true
	_combat.self_kill(vid)
	await _frame()
	_check(_combat.is_alive(v), "a live build's host refuses self-kill")
	DevBalance.live_for_checks = false
	_feed.clear()
	_combat.self_kill(vid)
	await _frame()
	_check(not _combat.is_alive(v) and _combat.is_waiting_respawn(vid), "dev self-kill: dead, waiting to respawn")
	_check(_feed.size() == 1 and _feed[0] == [vid, vid, "suicide", false], "...a suicide in the kill feed (%s)" % [_feed])
	_combat.self_kill(vid)
	await _frame()
	_check(_feed.size() == 1, "self-kill while dead does nothing")
	_ffa()
	await _park(v)


# ---- round reset (tag mode)

const ROUND_A: Vector3 = Vector3(0, 0.05, 60)
const ROUND_B: Vector3 = Vector3(10, 0.05, 60)
const ROUND_C: Vector3 = Vector3(20, 0.05, 60)


## A round starts on the very tick an already announced respawn lands: both requests apply on
## that tick, the round's last ("respawn@..." < "round@..."), so the round's position wins.
func _round_reset_over_pending_respawn() -> void:
	_ffa()
	await _put(_p, SHOOTER_POS)
	var v: Player = await _new_victim(20.0)
	var id: int = _id(v)
	_combat.hurt(id, 1, 500.0, false, "ar")
	var sent: bool = false
	for n: int in 600:
		await _frame()
		if _combat._dead.has(id) and bool(_combat._dead[id]["sent"]):
			sent = true
			break
	var r: int = int(_combat._dead[id]["respawn_tick"]) if sent else -1
	_check(sent and not v.life.alive and r > _tick, "the respawn is announced but hasn't happened (in %d ticks)" % (r - _tick))
	var respawns: int = v.life.respawn_count
	var spawns: Dictionary[int, Vector3] = {id: ROUND_A, 1: ROUND_B}
	_combat.round_reset(spawns, r, "round@1")
	_check(not v.life.alive, "still dead until the round's tick")
	while _tick < r - 1:
		await _frame()
	_check(not v.life.alive, "...up to the tick before it")
	await _frame()
	_check(v.life.alive and _combat.is_alive(v), "alive on the round's tick")
	_check(v.life.respawn_count == respawns + 2, "both requests applied on that tick (%d)" % (v.life.respawn_count - respawns))
	_check(v.life.life_key == "round@1" and v.life.life_tick == r, "the round's request last (%s at %d)" % [v.life.life_key, v.life.life_tick])
	_check(v.global_position.distance_to(ROUND_A) < 0.5, "at the round's position, not the respawn's (%s)" % v.global_position)
	_check(not v.life.is_protected(), "no spawn protection at a round start")
	_check(_p.global_position.distance_to(ROUND_B) < 0.5 and _p.life.life_key == "round@1", "the living player is moved too (%s)" % _p.global_position)
	await _frames(40)
	_check(v.life.alive and v.life.respawn_count == respawns + 2 and v.global_position.distance_to(ROUND_A) < 0.5, "and nothing moves them again (%s)" % v.global_position)
	_check(is_equal_approx(_hp(v), 100.0) and is_equal_approx(v.health.hp, 100.0), "full health (%.1f / %.1f)" % [_hp(v), v.health.hp])
	await _put(_p, SHOOTER_POS)
	await _park(v)


## A round start revives the dead and heals the hurt, each at their round position.
func _round_reset_revives_and_heals() -> void:
	_ffa()
	await _put(_p, SHOOTER_POS)
	var a: Player = await _new_victim(20.0)
	var b: Player = await _new_victim(24.0)
	_combat.hurt(_id(a), 1, 500.0, false, "ar")
	_combat.hurt(_id(b), 1, 60.0, false, "ar")
	await _frames(5)
	_check(not a.life.alive and is_equal_approx(_hp(a), 0.0), "one dead (hp %.1f)" % _hp(a))
	_check(b.life.alive and is_equal_approx(_hp(b), 40.0) and is_equal_approx(b.health.hp, 40.0), "one hurt (hp %.1f)" % _hp(b))
	var respawns: int = a.life.respawn_count
	var start: int = _combat.now_tick.call() + Combat.respawn_lead()
	var spawns: Dictionary[int, Vector3] = {_id(a): ROUND_A, _id(b): ROUND_B, 1: ROUND_C}
	_combat.round_reset(spawns, start, "round@2")
	_check(is_equal_approx(_hp(a), 100.0) and is_equal_approx(_hp(b), 100.0), "the host has both at full health (%.1f, %.1f)" % [_hp(a), _hp(b)])
	_check(is_equal_approx(a.health.hp, 100.0) and is_equal_approx(b.health.hp, 100.0), "...and so does everyone's Health (%.1f, %.1f)" % [a.health.hp, b.health.hp])
	_check(not _combat._last_hit.has(_id(b)) and not _combat._heal_dirty.has(_id(b)), "regen starts fresh; no healing left to tell")
	while _tick < start:
		await _frame()
	_check(a.life.alive and b.life.alive and _combat.is_alive(a) and _combat.is_alive(b), "both alive on the round's tick")
	_check(a.global_position.distance_to(ROUND_A) < 0.5 and b.global_position.distance_to(ROUND_B) < 0.5 and _p.global_position.distance_to(ROUND_C) < 0.5, "each at their round position (%s, %s, %s)" % [a.global_position, b.global_position, _p.global_position])
	_check(not a.life.is_protected() and not b.life.is_protected(), "no spawn protection")
	_check(a.life.respawn_count == respawns + 1, "one respawn for the dead one (%d)" % (a.life.respawn_count - respawns))
	await _frames(400)  # past the respawn the dead one was waiting for
	_check(a.life.alive and a.life.respawn_count == respawns + 1 and a.global_position.distance_to(ROUND_A) < 0.5, "the old respawn never comes (%d respawns, at %s)" % [a.life.respawn_count - respawns, a.global_position])
	_check(is_equal_approx(_hp(a), 100.0) and is_equal_approx(_hp(b), 100.0) and is_equal_approx(b.health.hp, 100.0), "still at full health (%.1f, %.1f)" % [_hp(a), _hp(b)])
	await _put(_p, SHOOTER_POS)
	await _park(a)
	await _park(b)


## A new round is a fresh life: the host's Interlink links and Phantom stuck damage end with the
## old one, and the link's user starts the round with no cooldown from it.
func _round_reset_ends_links_and_stuck() -> void:
	await _put(_p, SHOOTER_POS)
	var mate: Player = await _new_victim(10.0)
	var enemy: Player = await _new_victim(10.0)
	await _put(enemy, SHOOTER_POS + Vector3(6, 0, -10))
	_set_teams({_p: 0, mate: 0, enemy: 1})
	_give(_p, INTERLINK, "")
	_combat.register(mate)
	_combat.register(enemy)
	var me: int = _id(_p)
	var m: int = _id(mate)
	var e: int = _id(enemy)
	_p.life.protect_left = 0.0
	_aim_at(mate, 1.1)
	await _press(_p)
	_check(_combat.link_of(me) == m and _combat.link_of(m) == me and _p.slots.link_on, "linked before the round (%d)" % _combat.link_of(me))
	_combat._hazards._stuck[e] = [1.5, 3.0]  # as if stuck in a wall for 1.5 s
	var start: int = _combat.now_tick.call() + Combat.respawn_lead()
	var spawns: Dictionary[int, Vector3] = {me: ROUND_A, m: ROUND_B, e: ROUND_C}
	_combat.round_reset(spawns, start, "round@3")
	_check(_combat.link_of(me) == 0 and _combat.link_of(m) == 0, "round reset: the link is over for both (%d, %d)" % [_combat.link_of(me), _combat.link_of(m)])
	_check(not _combat._hazards._stuck.has(e), "round reset: no stuck damage carried over")
	while _tick < start:
		await _frame()
	_check(not _p.slots.link_on and _p.slots.active_cd == 0.0, "the user's link is off, with no cooldown (%.2f)" % _p.slots.active_cd)
	_check(_p.global_position.distance_to(mate.global_position) < 15.0, "still close together (%.1f m)" % _p.global_position.distance_to(mate.global_position))
	_combat.hurt(m, e, 40.0, false, "ar")
	_check(is_equal_approx(_hp(mate), 60.0) and is_equal_approx(_hp(_p), 100.0), "damage to one is no longer shared (%.1f / %.1f)" % [_hp(mate), _hp(_p)])
	await _frames(20)
	_check(not _combat._hazards._stuck.has(e) and is_equal_approx(_hp(enemy), 100.0), "no stuck damage after the reset (hp %.1f)" % _hp(enemy))
	_give(_p, "", "")
	_ffa()
	await _put(_p, SHOOTER_POS)
	await _park(mate)
	await _park(enemy)
