extends MoveTestBase
## Grenades, blasts, pushes, the thrown gun and Phantom's stuck-in-a-wall damage on an offline
## host, with TagRush's numbers. Players stand still at fixed places; Combat and Projectiles run
## as in a match (NetworkTime isn't started: the test drives their ticks). Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/grenade_check.tscn

const SHOOTER_POS: Vector3 = Vector3(50, 0.05, 80)
const PARK: Vector3 = Vector3(-80, 0.05, 80)  ## out of every blast's reach
const BLASTSHIELD: String = "res://abilities/passive/blastshield.tres"
const BUBBLE: String = "res://abilities/active/bubble.tres"

var _combat: Combat
var _proj: Projectiles
var _players: Array[Player] = []
var _next_id: int = 2
var _feed: Array[Array] = []  ## kill_feed: [killer, victim, weapon, head]
var _walls: Array[Node] = []
var _gl: LauncherStats = Weapons.of("gl") as LauncherStats


func _ready() -> void:
	await _setup(240.0)
	_combat = Combat.new()
	_combat.name = "Combat"
	_proj = Projectiles.new()
	_proj.name = "Projectiles"
	_combat.projectiles = _proj
	_proj.combat = _combat
	add_child(_combat)
	add_child(_proj)
	_combat.now_tick = func() -> int: return _tick + 1  # as NetworkTime.tick during netfox's rollback
	_proj.now_tick = _combat.now_tick
	_combat.kill_feed.connect(func(k: int, v: int, w: String, h: bool) -> void: _feed.append([k, v, w, h]))
	_p.input.set_multiplayer_authority(1)
	_players.append(_p)
	_combat.register(_p)
	await _put(_p, SHOOTER_POS)
	await _blast_hurts_enemies_pushes_everyone()
	await _walls_stop_blasts()
	await _protected_not_pushed()
	await _grenade_jump()
	await _arc_same_everywhere()
	await _drawn_from_muzzle()
	await _push_survives_replay_once()
	await _self_kills_give_nothing()
	await _thrown_gun()
	await _blast_shield_halves_damage()
	await _bubble_blocks_pushes()
	_finish()


# ---- helpers

func _new_player(pos: Vector3) -> Player:
	var v := PLAYER_SCENE.instantiate() as Player
	v.get_node(^"PlayerInput").set_multiplayer_authority(_next_id)
	_next_id += 1
	add_child(v)
	await get_tree().physics_frame
	_players.append(v)
	_combat.register(v)
	await _put(v, pos)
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
	i.yaw = 0.0
	i.pitch = 0.0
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


func _equip(id: String) -> void:
	_p.weapon.weapon_id = id
	_p.weapon.refill()
	_p.weapon.ads_t = 1.0
	_p.weapon.swing_t = 0.0


## One netfox tick on the host: on_tick (projectiles fly), after_tick (Combat), the simulation.
func _frame(only: Array[Player] = []) -> void:
	await get_tree().physics_frame
	_tick += 1
	_proj.step_to(_tick + 1)
	_combat.record_history(_tick)
	_combat.host_tick(DT, _tick)
	for p: Player in (only if not only.is_empty() else _players):
		p.input.view_tick = _tick
		p._rollback_tick(DT, _tick, true)


func _frames(n: int) -> void:
	for i: int in n:
		await _frame()


func _fire() -> void:
	_p.input.fire_held = true
	_p.input.fire_pressed = true
	_p.input.ads_held = true
	await _frame()
	_p.input.fire_held = false
	_p.input.fire_pressed = false
	await _frame()


func _wall(center: Vector3, size: Vector3) -> void:
	var body := StaticBody3D.new()
	body.collision_layer = Motor.L_WALL
	body.collision_mask = 0
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	add_child(body)
	body.global_position = center
	_walls.append(body)
	await get_tree().physics_frame
	await get_tree().physics_frame


func _clear_walls() -> void:
	for w: Node in _walls:
		w.queue_free()
	_walls.clear()
	await get_tree().physics_frame
	await get_tree().physics_frame


## Horizontal speed: players set down by _put fall a hair before touching the floor.
func _hs(p: Player) -> float:
	return Vector2(p.velocity.x, p.velocity.z).length()


func _not_pushed(p: Player) -> bool:
	return _hs(p) < 0.5 and p.velocity.y < 1.0


func _hp(p: Player) -> float:
	return _combat.hp_of(_id(p))


func _park(p: Player) -> void:
	await _put(p, PARK + Vector3(randf() * 20.0, 0, randf() * 20.0))


func _heal_all() -> void:
	for p: Player in _players:
		_combat.register(p)


# ---- checks

## What a blast at `at` should do to `v` right now: the stats' damage at the body's gap from it.
func _expected_dmg(v: Player, at: Vector3) -> float:
	var c: Vector3 = _combat.lag().body_point_near(v, _combat.now_tick.call(), at)
	return _gl.damage_at(c.distance_to(at) - v.motor.tuning.radius)


func _blast_hurts_enemies_pushes_everyone() -> void:
	var teams := FfaRules.new()
	teams.teams = 2
	_combat.rules = teams
	var enemy: Player = await _new_player(SHOOTER_POS + Vector3(1.5, 0, 0))
	var mate: Player = await _new_player(SHOOTER_POS + Vector3(-1.5, 0, 0))
	_check(teams.team_of(1) == 0 and teams.team_of(_id(enemy)) == 1 and teams.team_of(_id(mate)) == 0, "teams: shooter 0, enemy 1, mate 0")
	await _frame()  # lag compensation records where everyone stands
	var at: Vector3 = SHOOTER_POS + Vector3(0, 0.6, -1.0)
	var want: float = _expected_dmg(enemy, at)
	_combat.blast(101, 1, at)
	var push_tick: int = _tick + 1
	_check(want > 0.0 and is_equal_approx(_hp(enemy), 100.0 - want), "blast hurts an enemy by the stats' damage at its distance (hp %.1f, %.1f dealt)" % [_hp(enemy), want])
	_check(is_equal_approx(_hp(mate), 100.0), "blast doesn't hurt a teammate (hp %.1f)" % _hp(mate))
	_check(is_equal_approx(_hp(_p), 100.0), "blast doesn't hurt the shooter (hp %.1f)" % _hp(_p))
	await _frame()
	_check(_tick == push_tick, "the push tick was simulated")
	_check(enemy.velocity.x > 3.0 and enemy.velocity.y > 3.0, "enemy pushed away and up (%s)" % enemy.velocity)
	_check(mate.velocity.x < -3.0 and mate.velocity.y > 3.0, "teammate pushed away and up (%s)" % mate.velocity)
	_check(_p.velocity.z > 3.0 and _p.velocity.y > 1.0, "shooter pushed away and up (%s)" % _p.velocity)
	_check(_p.velocity.length() < enemy.velocity.length() * 0.6, "...about half as hard as the enemy (%.2f, %.2f)" % [_p.velocity.length(), enemy.velocity.length()])
	# out of reach: neither
	_combat.rules = FfaRules.new()
	_heal_all()
	await _put(enemy, SHOOTER_POS + Vector3(maxf(_gl.blast_radius, _gl.damage_radius) + 1.0, 0, 0))
	await _put(_p, PARK)
	await _put(mate, PARK + Vector3(5, 0, 0))
	await _frame()
	_combat.blast(102, 1, SHOOTER_POS + Vector3(0, 0.6, 0))
	await _frame()
	_check(is_equal_approx(_hp(enemy), 100.0) and _not_pushed(enemy), "nothing past the damage radius (hp %.1f, v %s)" % [_hp(enemy), enemy.velocity])
	await _park(enemy)
	await _park(mate)
	await _put(_p, SHOOTER_POS)


func _walls_stop_blasts() -> void:
	var v: Player = await _new_player(SHOOTER_POS + Vector3(1.8, 0, 0))
	await _put(_p, PARK)
	await _wall(SHOOTER_POS + Vector3(0.9, 1.0, 0), Vector3(0.3, 4, 4))
	await _frame()
	_combat.blast(103, 1, SHOOTER_POS + Vector3(0, 0.6, 0))
	await _frame()
	_check(is_equal_approx(_hp(v), 100.0), "a wall stops the blast's damage (hp %.1f)" % _hp(v))
	_check(_not_pushed(v), "a wall stops the blast's push (%s)" % v.velocity)
	await _clear_walls()
	await _frame()
	_combat.blast(104, 1, SHOOTER_POS + Vector3(0, 0.6, 0))
	await _frame()
	_check(_hp(v) < 100.0 and v.velocity.x > 3.0, "...and without the wall it reaches (hp %.1f, v %s)" % [_hp(v), v.velocity])
	await _park(v)
	await _put(_p, SHOOTER_POS)


func _protected_not_pushed() -> void:
	var v: Player = await _new_player(SHOOTER_POS + Vector3(1.5, 0, 0))
	await _put(_p, PARK)
	v.life.protect_left = 2.0
	await _frame()
	_combat.blast(105, 1, SHOOTER_POS + Vector3(0, 0.6, 0))
	await _frame()
	_check(is_equal_approx(_hp(v), 100.0) and _not_pushed(v), "a spawn-protected player is neither hurt nor pushed (hp %.1f, v %s)" % [_hp(v), v.velocity])
	_check(v.life.is_protected(), "...and is still protected")
	# a push asked for while protected (it came back on that tick) is ignored by the Motor too
	v.motor.request_push("push@test@%d" % _id(v), _tick + 1, Vector3(0, 10, 0))
	await _frame()
	_check(_not_pushed(v), "Motor ignores a push on a tick it's protected (%s)" % v.velocity)
	v.life.protect_left = 0.0
	await _park(v)
	await _put(_p, SHOOTER_POS)


## Fires the launcher at your own feet: the grenade hits the floor, the host's blast launches you.
func _grenade_jump() -> void:
	_heal_all()
	await _put(_p, SHOOTER_POS)
	_equip("gl")
	_p.input.pitch = -PI * 0.49
	var before: int = _proj.grenade_count()
	await _fire()
	var best_vy: float = _p.velocity.y
	for i: int in 10:
		best_vy = maxf(best_vy, _p.velocity.y)
		await _frame()
	_check(before == 0 and _proj.grenade_count() == 0, "the grenade went off and is gone (%d)" % _proj.grenade_count())
	var full: float = _gl.knockback_speed + _gl.knockback_lift  # straight up, what it gives anyone else
	_check(best_vy >= _gl.knockback_lift * 0.5 - 0.1 and best_vy <= full * 0.5 + 0.1, "grenade jump: your own blast lifts you at half strength (%.2f, half of at most %.2f)" % [best_vy, full])
	_check(is_equal_approx(_hp(_p), 100.0), "your own grenade doesn't hurt you (hp %.1f)" % _hp(_p))
	await _frames(90)
	await _put(_p, SHOOTER_POS)


## Two games stepping the same grenade (one from its spawn, one catching up late) agree exactly.
func _arc_same_everywhere() -> void:
	var start: Vector3 = PARK + Vector3(0, 30, -40)
	var vel: Vector3 = Vector3(3.0, 12.0, -20.0)
	var t0: int = _tick + 1
	_proj.spawn_grenade(900, 1, start, vel)
	await _frames(30)
	var live: Vector3 = _proj.grenade_pos(900)
	_proj.spawn_grenade(901, 1, start, vel, t0)  # heard 30 ticks late: catches up
	var late: Vector3 = _proj.grenade_pos(901)
	_check(live != start and live == late, "the arc is the same from the start or caught up late (%s / %s)" % [live, late])
	var y_drop: float = start.y + vel.y * 30 * DT - 0.5 * _gl.grenade_gravity * pow(30 * DT, 2)
	_check(absf(live.y - y_drop) < 0.2, "the arc falls with grenade_gravity (%.2f vs %.2f)" % [live.y, y_drop])
	_combat._ev_grenade_burst(900, live)
	_combat._ev_grenade_burst(901, live)
	_check(not _proj.has_grenade(900) and not _proj.has_grenade(901), "a burst removes the grenade")


## A grenade's model leaves the shooter's barrel (your view model's muzzle for you), then eases onto
## its true path, which starts on the aim line ahead of the eye and stays the same on every game.
func _drawn_from_muzzle() -> void:
	await _put(_p, SHOOTER_POS)
	var start: Vector3 = _p.motor.eye_position() + Vector3(0, 0, -1.2)
	_proj.spawn_grenade(910, _id(_p), start, Vector3(0, 2, -20))
	var muzzle: Node3D = _p.shot_muzzle() if _p.has_method("shot_muzzle") else null
	var from: Vector3 = _p.shot_from() if _p.has_method("shot_from") else Vector3.INF
	var g: Grenade = _proj.get_node_or_null(^"Grenade910") as Grenade
	var drawn: Vector3 = g.model_position() if g != null and g.has_method("model_position") else Vector3.INF
	_check(muzzle != null and muzzle == _p.view_model.muzzle(), "your own shots come from your view model's muzzle")
	_check(drawn.distance_to(from) < 0.01, "the grenade is drawn leaving the barrel where you see it (%s vs %s)" % [drawn, from])
	_check(g != null and g.pos.distance_to(start) < 0.5, "its true path still starts on the aim line (%s)" % [g.pos if g != null else Vector3.ZERO])
	if g != null and g.has_method("model_position"):
		g._process(Grenade.FROM_MUZZLE_TIME + 0.01)
		_check(g.model_position().distance_to(g.global_position) < 0.001, "then it is drawn on its true path (%s vs %s)" % [g.model_position(), g.global_position])
	_combat._ev_grenade_burst(910, _proj.grenade_pos(910))


func _push_survives_replay_once() -> void:
	var v: Player = await _new_player(SHOOTER_POS + Vector3(1.5, 0, 0))
	await _put(_p, PARK)
	var only: Array[Player] = [v]
	await _frame()
	var early: Dictionary = _snapshot(v)  # state before tick _tick + 1
	var early_tick: int = _tick + 1
	await _frame(only)
	_combat.blast(106, 1, SHOOTER_POS + Vector3(0, 0.6, 0))
	var push_tick: int = _tick + 1
	var before: Dictionary = _snapshot(v)
	await _frame(only)
	var pushed_v: Vector3 = v.velocity
	var after: Dictionary = _snapshot(v)
	await _frame(only)
	var next_v: Vector3 = v.velocity
	_check(pushed_v.x > 3.0, "pushed on its tick (%s)" % pushed_v)
	# replay from just before the push tick, twice
	for r: int in 2:
		_restore(before, v)
		v._rollback_tick(DT, push_tick, false)
		_check(v.velocity.is_equal_approx(pushed_v), "replay %d of the push tick: pushed once (%s vs %s)" % [r, v.velocity, pushed_v])
	# replay from well before it
	_restore(early, v)
	for t: int in range(early_tick, push_tick + 1):
		v._rollback_tick(DT, t, false)
	_check(v.velocity.is_equal_approx(pushed_v), "replay from 2 ticks before: pushed once (%s)" % v.velocity)
	# replay from after it: never again
	_restore(after, v)
	v._rollback_tick(DT, push_tick + 1, false)
	_check(v.velocity.is_equal_approx(next_v), "replay from after the push tick: not pushed again (%s vs %s)" % [v.velocity, next_v])
	# asking again (the same event twice) changes nothing
	_combat._ev_pushed(_id(v), Vector3(9, 9, 9), push_tick, 106)
	_restore(after, v)
	v._rollback_tick(DT, push_tick + 1, false)
	_check(v.velocity.is_equal_approx(next_v), "the same push key twice applies once (%s)" % v.velocity)
	await _frames(60)
	await _park(v)
	await _put(_p, SHOOTER_POS)


func _self_kills_give_nothing() -> void:
	_heal_all()
	_feed.clear()
	# a grenade's own blast never hurts its shooter; a self-kill by any weapon gives no credit
	_combat.hurt(1, 1, 500.0, false, "gl")
	_check(_feed.size() == 1 and _feed[0][0] == 1 and _feed[0][1] == 1 and _feed[0][2] == "gl", "self-kill in the kill feed (%s)" % [_feed])
	_check(not _combat._kill_heals.has(1) and _combat._kills.get(1, 0) == 0, "self-kill: no kill heal, no kill credit")
	await _frames(400)  # respawn
	_check(_p.life.alive, "back after the self-kill")
	_p.life.protect_left = 0.0
	# Phantom: stuck in a wall when the phase ends
	_feed.clear()
	_heal_all()
	var v: Player = await _new_player(SHOOTER_POS + Vector3(4, 0, 0))
	v.slots.active = load("res://abilities/active/phantom.tres") as Ability
	await _wall(v.global_position + Vector3(0, 1.0, 0), Vector3(3, 3, 3))
	v.slots.phasing = 0.01  # the phase is ending, inside the wall
	await _frames(2)
	_check(v.slots.phase_stuck, "Phantom: the phase ended inside a wall (stuck)")
	var start_tick: int = _tick
	await _frames(60)
	_check(absf(_hp(v) - 90.0) <= 3.0, "stuck: about stuck_dps (10) in the first second (hp %.1f)" % _hp(v))
	var died: int = -1
	for i: int in 300:
		await _frame()
		if not v.life.alive:
			died = _tick
			break
	_check(died > 0 and died - start_tick < 5 * 60, "stuck damage doubles each second and kills (%d ticks)" % (died - start_tick))
	_check(_feed.size() == 1 and _feed[0][0] == _id(v) and _feed[0][1] == _id(v) and _feed[0][2] == "stuck", "stuck death is a self-kill (%s)" % [_feed])
	_check(not _combat._kill_heals.has(_id(v)) and _combat._kills.get(_id(v), 0) == 0, "stuck self-kill: no kill heal, no credit")
	await _clear_walls()
	await _park(v)


func _thrown_gun() -> void:
	_combat.rules = FfaRules.new()
	_heal_all()
	await _put(_p, SHOOTER_POS)
	_p.life.protect_left = 0.0
	var victim: Player = await _new_player(SHOOTER_POS + Vector3(0, 0, -0.8))
	var target: Player = await _new_player(SHOOTER_POS + Vector3(0, 0, -10))
	victim.weapon.weapon_id = "ar"
	await _frame()
	var bat: BatStats = Weapons.of("bat") as BatStats
	# Counted hits are the point here, so a hit that leaves the target alive (keter's 300 kills).
	var tuned: float = bat.thrown_damage
	bat.thrown_damage = 70.0
	_combat.hurt(_id(victim), 99, 95.0, false, "ar")
	_equip("bat")
	_p.input.pitch = 0.0
	await _fire()
	_check(not victim.life.alive or _combat.hp_of(_id(victim)) <= 0.0, "bat kill")
	for i: int in 40:
		await _frame()
	_check(is_equal_approx(_hp(target), 100.0 - bat.thrown_damage), "the victim's gun flies and hits the next enemy (hp %.1f)" % _hp(target))
	_check(_proj.thrown_count() == 0, "the thrown gun is gone after hitting (%d)" % _proj.thrown_count())
	_heal_all()
	var from: Vector3 = target.global_position + Vector3(0, 1.0, 3.0)
	for n: int in 2:
		_proj.spawn_thrown(1, _id(victim), from, Vector3(0, 0, -32))
		await _frames(10)
	_check(is_equal_approx(_hp(target), 100.0 - bat.thrown_damage), "a second thrown hit counts, a third doesn't (hp %.1f)" % _hp(target))
	bat.thrown_damage = tuned
	await _park(target)




# ---- Task 11: Blast Shield and Bubble

func _blast_shield_halves_damage() -> void:
	var v: Player = await _new_player(SHOOTER_POS + Vector3(1.5, 0, 0))
	await _put(_p, PARK)
	v.slots.passive = load(BLASTSHIELD) as Ability
	await _frame()
	var at: Vector3 = SHOOTER_POS + Vector3(0, 0.6, 0)
	var dealt: float = _expected_dmg(v, at) * 0.5
	_combat.blast(110, 1, at)
	_check(is_equal_approx(_hp(v), 100.0 - dealt), "Blast Shield takes blast_mult x grenade damage (hp %.1f of %.1f)" % [_hp(v), 100.0 - dealt])
	v.slots.passive = null
	await _park(v)
	await _put(_p, SHOOTER_POS)


func _bubble_blocks_pushes() -> void:
	var v: Player = await _new_player(SHOOTER_POS + Vector3(1.5, 0, 0))
	await _put(_p, PARK)
	v.slots.active = load(BUBBLE) as Ability
	v.slots.reset_state()
	var only: Array[Player] = [v]
	v.input.ability_pressed = true
	await _frame(only)
	v.input.ability_pressed = false
	await _frame(only)
	_check(v.slots.bubble_t > 0.0, "Bubble is up")
	var at: Vector3 = SHOOTER_POS + Vector3(0, 0.6, 0)
	var dmg: float = _expected_dmg(v, at)
	_combat.blast(111, 1, at)
	await _frame(only)
	var left: float = 100.0 - maxf(0.0, dmg - (v.slots.active as BubbleAbility).health)
	_check(is_equal_approx(_hp(v), left), "the Bubble soaks the blast first (hp %.1f of %.1f)" % [_hp(v), left])
	_check(_not_pushed(v), "...and blocks the push (%s)" % v.velocity)
	v.slots.active = null
	v.slots.reset_state()
	await _park(v)
	await _put(_p, SHOOTER_POS)
