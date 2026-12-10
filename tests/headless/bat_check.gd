extends MoveTestBase
## The reworked bat (docs/decisions/2026-12-10-bat-rework.md) on an offline host: the swing's
## speed boost and redirect, its cooldown, the box that stays live for the whole swing, one hit
## per enemy per swing, walls, and damage from 3D speed. Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/bat_check.tscn

const SHOOTER_POS: Vector3 = Vector3(50, 0.05, 80)
const AIR_POS: Vector3 = Vector3(50, 30.0, 80)
const PARK: Vector3 = Vector3(-80, 0.05, 80)

var _combat: Combat
var _players: Array[Player] = []
var _next_id: int = 2
var _confirms: Array[Array] = []  ## hit_confirmed: [victim, amount, head, kill]
var _walls: Array[Node] = []
var _bat: BatStats


func _ready() -> void:
	await _setup(120.0)
	_bat = Weapons.of("bat") as BatStats
	_combat = Combat.new()
	_combat.name = "Combat"
	add_child(_combat)
	_combat.now_tick = func() -> int: return _tick + 1
	_combat.spawn_points = [PARK]
	_combat.hit_confirmed.connect(func(v: int, a: float, h: bool, k: bool) -> void: _confirms.append([v, a, h, k]))
	_p.input.set_multiplayer_authority(1)
	_players.append(_p)
	_combat.register(_p)
	_values()
	_damage_line()
	_mechanics_fixture()
	await _boost_and_redirect()
	await _ground_carry_info()
	await _cooldown()
	await _box_lasts_the_swing()
	await _one_hit_each()
	await _aim_is_locked()
	await _misses()
	await _wall_blocks()
	await _damage_from_speed()
	await _replay_hits_once()
	await _slide_carries_on()
	_finish()


# ---- helpers

func _new_victim(offset: Vector3) -> Player:
	var v := PLAYER_SCENE.instantiate() as Player
	v.get_node(^"PlayerInput").set_multiplayer_authority(_next_id)
	_next_id += 1
	add_child(v)
	await get_tree().physics_frame
	_players.append(v)
	_combat.register(v)
	await _put(v, SHOOTER_POS + offset)
	return v


func _id(p: Player) -> int:
	return p.input.get_multiplayer_authority()


func _hp(p: Player) -> float:
	return _combat.hp_of(_id(p))


func _put(p: Player, pos: Vector3, vel: Vector3 = Vector3.ZERO) -> void:
	p.motor.reset_state()
	p.global_position = pos
	p.velocity = Vector3.ZERO
	p.motor.refresh_contacts()
	p.velocity = vel
	_neutral(p)
	await get_tree().physics_frame


func _park(p: Player) -> void:
	_combat.register(p)  # full health again
	await _put(p, PARK + Vector3(float(_id(p)) * 3.0, 0, 0))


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


## The swinger, with a fresh bat, at `pos` moving at `vel`, looking along `yaw` / `pitch`.
func _ready_bat(pos: Vector3 = SHOOTER_POS, vel: Vector3 = Vector3.ZERO, yaw: float = 0.0, pitch: float = 0.0) -> void:
	await _put(_p, pos, vel)
	_p.weapon.weapon_id = "bat"
	_p.weapon.refill()
	_p.input.yaw = yaw
	_p.input.pitch = pitch
	_confirms.clear()


## One netfox tick on the host: Combat records where everyone is, then the simulation.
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


## Starts a swing (fire held for one tick), then runs `after` more ticks.
func _swing(after: int = 0) -> void:
	_p.input.fire_held = true
	_p.input.fire_pressed = true
	await _frame()
	_p.input.fire_held = false
	_p.input.fire_pressed = false
	await _frames(after)


## The swinger running forward on the ground (W held), and `v` put `ahead` meters in front of them.
func _run_up(v: Player, ahead: float) -> void:
	await _ready_bat()
	_p.input.move = Vector2(0, -1)
	await _frames(12)
	await _put(v, _p.global_position + Vector3(0, 0, -ahead))
	_confirms.clear()


func _swing_ticks() -> int:
	return ceili(_bat.swing_time / DT)


func _near(a: Vector3, b: Vector3, tol: float = 0.15) -> bool:
	return a.distance_to(b) <= tol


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
	body.global_position = Vector3(SHOOTER_POS.x, 2.0, SHOOTER_POS.z + z)
	_walls.append(body)
	await get_tree().physics_frame
	await get_tree().physics_frame


func _clear_walls() -> void:
	for w: Node in _walls:
		w.queue_free()
	_walls.clear()
	await get_tree().physics_frame
	await get_tree().physics_frame


# ---- checks

func _values() -> void:
	# keter's playtest values, 2026-12-10: a 0.5 s swing, a 3 x 2 x 2 m box, a 300 damage thrown gun.
	_check(is_equal_approx(_bat.dmg, 25.0) and is_equal_approx(_bat.reach, 3.0), "base damage 25, box 3 m long (%.1f, %.2f)" % [_bat.dmg, _bat.reach])
	_check(is_equal_approx(_bat.get("box_width"), 2.0) and is_equal_approx(_bat.get("box_height"), 2.0), "box 2 m wide and 2 m tall")
	_check(is_equal_approx(_bat.get("swing_time"), 0.5) and is_equal_approx(_bat.get("swing_cooldown"), 1.25), "swing 0.5 s, cooldown 1.25 s")
	_check(is_equal_approx(_bat.get("boost"), 5.0) and is_equal_approx(_bat.get("boost_cap"), 15.0), "boost 5 m/s up to 15 m/s")
	_check(is_equal_approx(_bat.get("dmg_speed_min"), 12.0) and is_equal_approx(_bat.get("dmg_per_mps"), 12.5), "12.5 damage per m/s above 12 m/s")
	_check(is_equal_approx(_bat.max_hp, 100.0) and is_equal_approx(_bat.speed_mult, 1.0), "normal health and run speed (%.0f, %.2f)" % [_bat.max_hp, _bat.speed_mult])
	_check(is_equal_approx(_bat.thrown_damage, 300.0) and is_equal_approx(Weapons.max_damage("thrown"), 300.0), "the thrown gun does 300 (%.0f)" % _bat.thrown_damage)
	var keys: Array[String] = DevBalance.keys()
	for prop: String in ["dmg", "reach", "box_width", "box_height", "swing_time", "swing_cooldown", "boost", "boost_cap", "dmg_speed_min", "dmg_per_mps", "max_damage"]:
		_check("weapon/bat:" + prop in keys and DevBalanceInfo.of("weapon/bat:" + prop).size() == 2, "Dev Balancing lists and names the bat's %s" % prop)
	_check(not "weapon/bat:rps" in keys, "the bat's unused fire rate is hidden")
	_check("weapon/ar:rps" in keys, "...but not the guns'")


## The mechanics checks below place targets around a 1 x 0.5 x 0.5 m box live for 0.25 s (the
## rework's first numbers): they test how the box works, not keter's tuning, so they set it.
func _mechanics_fixture() -> void:
	_bat.reach = 1.0
	_bat.box_width = 0.5
	_bat.box_height = 0.5
	_bat.swing_time = 0.25


func _damage_line() -> void:
	for pair: Array in [[0.0, 25.0], [12.0, 25.0], [15.0, 62.5], [18.0, 100.0], [30.0, 250.0], [100.0, 300.0]]:
		var got: float = Weapons.bat_damage(pair[0])
		_check(is_equal_approx(got, pair[1]), "%.0f m/s does %.1f (%.1f)" % [pair[0], pair[1], got])


func _boost_and_redirect() -> void:
	# standing still on the ground: 5 m/s where you look
	await _ready_bat()
	await _frames(12)  # settle on the floor
	await _swing()
	_check(_near(_p.velocity, Vector3(0, 0, -5)), "from a standstill: 5 m/s forward (%s)" % _p.velocity)
	# in the air at 10 m/s sideways: 15 m/s, all of it forward
	await _ready_bat(AIR_POS, Vector3(10, 0, 0))
	await _swing()
	_check(_near(_p.velocity, Vector3(0, 0, -15)), "10 m/s sideways becomes 15 m/s forward (%s)" % _p.velocity)
	# 13 m/s only gets the 2 m/s up to the cap
	await _ready_bat(AIR_POS, Vector3(13, 0, 0))
	await _swing()
	_check(_near(_p.velocity, Vector3(0, 0, -15)), "13 m/s is boosted to the 15 m/s cap only (%s)" % _p.velocity)
	# above the cap: speed kept, still redirected
	await _ready_bat(AIR_POS, Vector3(20, 0, 0))
	await _swing()
	_check(_near(_p.velocity, Vector3(0, 0, -20), 0.3), "20 m/s keeps its speed, redirected (%s)" % _p.velocity)
	# aiming up: vertical too
	await _ready_bat(AIR_POS, Vector3(10, 0, 0), 0.0, deg_to_rad(45.0))
	await _swing()
	var up: Vector3 = Vector3(0, sin(deg_to_rad(45.0)), -cos(deg_to_rad(45.0))) * 15.0
	_check(_near(_p.velocity, up, 0.3), "aiming 45 degrees up sends you up too (%s)" % _p.velocity)
	# a fall turned sideways is trimmed by the global cap
	await _ready_bat(AIR_POS, Vector3(0, -30, 0))
	await _swing()
	var cap: float = _p.motor.tuning.speed_cap
	_check(absf(_hspeed() - cap) < 0.2 and absf(_p.velocity.y) < 0.5, "a 30 m/s fall aimed level: the %.0f m/s cap holds (%.2f, y %.2f)" % [cap, _hspeed(), _p.velocity.y])
	# on the ground aiming down: along the ground
	await _ready_bat(SHOOTER_POS, Vector3.ZERO, 0.0, deg_to_rad(-60.0))
	await _frames(12)
	await _swing()
	_check(_near(_p.velocity, Vector3(0, 0, -5), 0.3), "aiming down on the ground: along it (%s)" % _p.velocity)
	# once per swing: turning during the swing changes nothing
	await _ready_bat(AIR_POS, Vector3(10, 0, 0))
	await _swing()
	_p.input.yaw = PI
	await _frame()
	_check(_p.velocity.z < -14.0, "the redirect happens once, at the start (%s)" % _p.velocity)


func _ground_carry_info() -> void:
	# How far a swing carries you on the ground (friction acts as on any other speed): for the notes.
	for held: Vector2 in [Vector2.ZERO, Vector2(0, -1)]:
		await _ready_bat()
		_p.input.move = held
		await _frames(20)
		var z0: float = _p.global_position.z
		var v0: float = _hspeed()
		await _swing(_swing_ticks())
		print("INFO ground swing, forward %s: %.2f m/s before, %.2f m in the swing, %.2f m/s after" % ["held" if held != Vector2.ZERO else "not held", v0, z0 - _p.global_position.z, _hspeed()])


func _cooldown() -> void:
	await _ready_bat()
	var w: PlayerWeapon = _p.weapon
	var before: int = w.shot_count
	_p.input.fire_held = true
	var active: int = 0
	for n: int in 89:
		await _frame()
		if w.swing_t > 0.0:
			active += 1
	_check(w.shot_count == before + 1, "held for 1.48 s: one swing (%d)" % (w.shot_count - before))
	_check(absi(active - _swing_ticks()) <= 1, "the swing lasts 0.25 s (%d ticks)" % active)
	await _frames(3)
	_check(w.shot_count == before + 2, "the next swing comes after 1.5 s (%d)" % (w.shot_count - before))
	_p.input.fire_held = false
	_check(w.ammo == w.stats().mag and w.reloading == 0.0, "no ammo, no reload")


func _box_lasts_the_swing() -> void:
	# 2 m ahead is out of the 1 m box when the swing starts; the lunge carries the box onto it.
	var v: Player = await _new_victim(Vector3(0, 0, -30.0))
	await _run_up(v, 2.0)
	await _swing()
	_check(is_equal_approx(_hp(v), 100.0), "2 m ahead is out of reach on the swing's first tick (hp %.1f)" % _hp(v))
	await _frames(_swing_ticks() + 2)
	_check(is_equal_approx(_hp(v), 100.0 - _bat.dmg), "...and is hit once as the swing carries you in (hp %.1f)" % _hp(v))
	_check(_confirms.size() == 1 and not _confirms[0][2], "one hit, never a headshot (%s)" % [_confirms])
	await _park(v)


func _one_hit_each() -> void:
	var a: Player = await _new_victim(Vector3(-0.2, 0, -0.7))
	var b: Player = await _new_victim(Vector3(0.2, 0, -0.7))
	await _ready_bat()
	await _swing(_swing_ticks() + 2)
	_check(is_equal_approx(_hp(a), 100.0 - _bat.dmg) and is_equal_approx(_hp(b), 100.0 - _bat.dmg), "two enemies in the box take one hit each (hp %.1f, %.1f)" % [_hp(a), _hp(b)])
	await _park(a)
	await _park(b)


func _aim_is_locked() -> void:
	var v: Player = await _new_victim(Vector3(0, 0, -30.0))
	await _run_up(v, 2.0)
	await _swing()
	_p.input.yaw = PI  # look away for the rest of the swing
	await _frames(_swing_ticks() + 2)
	_check(is_equal_approx(_hp(v), 100.0 - _bat.dmg), "the box keeps the aim of the swing's start (hp %.1f)" % _hp(v))
	await _park(v)


func _misses() -> void:
	var far: Player = await _new_victim(Vector3(0, 0, -4.0))
	var side: Player = await _new_victim(Vector3(1.1, 0, -0.6))
	await _ready_bat()
	await _swing(_swing_ticks() + 2)
	_check(is_equal_approx(_hp(far), 100.0), "4 m ahead is never reached (hp %.1f)" % _hp(far))
	_check(is_equal_approx(_hp(side), 100.0), "1.1 m to the side is outside the box (hp %.1f)" % _hp(side))
	# after the swing the box is off: walking into someone does nothing
	await _put(_p, SHOOTER_POS + Vector3(0, 0, -3.4))
	await _frames(5)
	_check(is_equal_approx(_hp(far), 100.0), "no box once the swing is over (hp %.1f)" % _hp(far))
	await _park(far)
	await _park(side)


func _wall_blocks() -> void:
	var v: Player = await _new_victim(Vector3(0, 0, -1.3))
	await _wall(-0.85, 0.1)
	await _ready_bat()
	await _swing(_swing_ticks() + 2)
	_check(is_equal_approx(_hp(v), 100.0), "no hit through a wall (hp %.1f)" % _hp(v))
	await _clear_walls()
	await _park(v)


func _damage_from_speed() -> void:
	# 3D speed, vertical included, as the host sees it
	await _ready_bat(AIR_POS)
	await _frame()  # the motor knows it is in the air
	_p.motor.hvel = Vector3.ZERO
	_p.velocity = Vector3(0, -18, 0)
	_check(absf(_combat.bat_damage_for(_p) - 100.0) < 0.01, "an 18 m/s fall counts as 18 m/s (%.2f)" % _combat.bat_damage_for(_p))
	# a real hit at speed: 18 m/s into someone right ahead
	var v: Player = await _new_victim(Vector3(0, 0, -0.8))
	await _ready_bat(SHOOTER_POS, Vector3(0, 0, -18))
	await _swing(2)
	var amount: float = _confirms[0][1] if not _confirms.is_empty() else 0.0
	_check(amount > 90.0 and amount <= 100.5, "a hit at 18 m/s does about 100 (%.1f)" % amount)
	await _park(v)


func _replay_hits_once() -> void:
	var v: Player = await _new_victim(Vector3(0, 0, -0.8))
	await _ready_bat()
	var snap: Dictionary = _snapshot()
	var t0: int = _tick
	await _swing(4)
	_check(is_equal_approx(_hp(v), 100.0 - _bat.dmg), "hit (hp %.1f)" % _hp(v))
	# netfox replays the swing's ticks from saved state
	_restore(snap)
	_p.input.fire_held = true
	for t: int in range(t0 + 1, t0 + 6):
		_p._rollback_tick(DT, t, false)
		_p.input.fire_held = false
	_check(is_equal_approx(_hp(v), 100.0 - _bat.dmg), "replayed swing ticks hit nobody again (hp %.1f)" % _hp(v))
	await _park(v)


func _slide_carries_on() -> void:
	await _ready_bat(SHOOTER_POS, Vector3(12, 0, 0))
	_p.input.crouch_held = true
	_p.input.crouch_pressed = true
	await _frame()
	_p.input.crouch_pressed = false
	await _frames(2)
	_check(_p.motor.sliding, "sliding")
	await _swing()
	_check(_p.motor.sliding and _p.velocity.z < -12.0 and absf(_p.velocity.x) < 0.5, "a swing turns the slide where you aim (%s, sliding %s)" % [_p.velocity, _p.motor.sliding])
	await _frames(3)
	_check(_p.motor.sliding and _p.velocity.z < -11.0 and absf(_p.velocity.x) < 0.5, "...and it stays turned (%s)" % _p.velocity)
	_p.input.crouch_held = false
