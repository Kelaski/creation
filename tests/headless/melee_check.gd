extends MoveTestBase
## Quick melee (docs/decisions/2026-12-19-quick-melee.md) on an offline host: every weapon punches for
## its WeaponStats melee values, about 2 m ahead, one enemy at a time and never through a wall. Never at
## the same time as a shot, a swing or a reload.
##   tests/tools/run_headless.sh melee_check

const SHOOTER_POS: Vector3 = Vector3(50, 0.05, 80)
const PARK: Vector3 = Vector3(-80, 0.05, 80)

var _combat: Combat
var _players: Array[Player] = []
var _next_id: int = 2
var _confirms: Array[Array] = []  ## hit_confirmed: [victim, amount, head, kill]
var _walls: Array[Node] = []


func _ready() -> void:
	await _setup(120.0)
	_combat = Combat.new()
	_combat.name = "Combat"
	add_child(_combat)
	_combat.now_tick = func() -> int: return _tick + 1
	_combat.spawn_points = [PARK]
	_combat.hit_confirmed.connect(func(v: int, a: float, h: bool, k: bool) -> void: _confirms.append([v, a, h, k]))
	_p.input.set_multiplayer_authority(1)
	_players.append(_p)
	_combat.register(_p)
	_key()
	for id: String in Weapons.ORDER:
		_values(id)
		await _hits(id)
	await _reach()
	await _one_enemy()
	await _wall_blocks()
	await _interval()
	await _never_while_shooting()
	await _bat_between_swings()
	await _interrupts_reloads()
	await _kill()
	await _replay_hits_once()
	await _ends_hider_and_protection()
	await _scope_drops()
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
	i.melee_held = false


func _arm(id: String) -> void:
	await _put(_p, SHOOTER_POS)
	_p.weapon.weapon_id = id
	_p.weapon.refill()
	_p.weapon.melee_cd = 0.0
	_p.input.yaw = 0.0
	_p.input.pitch = 0.0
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


## Presses melee for one tick, then runs `after` more.
func _punch(after: int = 0) -> void:
	_p.input.melee_held = true
	await _frame()
	_p.input.melee_held = false
	await _frames(after)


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

func _key() -> void:
	PlayerInput.ensure_interact_action()
	for pair: Array in [[PlayerInput.MELEE_ACTION, KEY_V], [PlayerInput.INSPECT_ACTION, KEY_Y]]:
		_check(InputMap.action_get_events(pair[0]).any(func(e: InputEvent) -> bool: return e is InputEventKey and (e as InputEventKey).keycode == pair[1]), "%s is on its key" % pair[0])
		_check(GameSettings.ACTIONS.has(pair[0]) and GameSettings.ACTION_LABELS.has(pair[0]), "%s can be rebound" % pair[0])


func _values(id: String) -> void:
	var w: WeaponStats = Weapons.of(id)
	_check(is_equal_approx(w.melee_damage, 10.0) and is_equal_approx(w.melee_interval, 0.7) and is_equal_approx(w.melee_reach, 2.0), "%s: 10 damage, every 0.7 s, 2 m" % id)
	for prop: String in ["melee_damage", "melee_interval", "melee_reach", "melee_width", "melee_height", "melee_time", "melee_fire_delay"]:
		_check(DevBalance.keys().any(func(k: String) -> bool: return k.contains(id) and k.ends_with(prop)), "%s: %s is in Dev Balancing" % [id, prop])


func _hits(id: String) -> void:
	var v: Player = await _new_victim(Vector3(0, 0, -1.6))
	await _arm(id)
	await _punch(20)
	_check(_confirms.size() == 1 and is_equal_approx(float(_confirms[0][1]), 10.0) and not _confirms[0][2], "%s: one hit for 10, never a headshot (%s)" % [id, _confirms])
	_check(_p.velocity.length() < 0.5 and v.velocity.length() < 0.5, "%s: nobody is moved" % id)
	await _park(v)


func _reach() -> void:
	var v: Player = await _new_victim(Vector3(0, 0, -3.0))
	await _arm("ar")
	await _punch(20)
	_check(_confirms.is_empty(), "3 m away is out of reach")
	await _put(v, SHOOTER_POS + Vector3(0, 0, 1.5))
	await _arm("ar")
	await _punch(20)
	_check(_confirms.is_empty(), "behind you is not hit")
	await _park(v)


func _one_enemy() -> void:
	var near: Player = await _new_victim(Vector3(0.2, 0, -1.2))
	var far: Player = await _new_victim(Vector3(-0.2, 0, -1.9))
	await _arm("ar")
	await _punch(20)
	_check(_confirms.size() == 1 and int(_confirms[0][0]) == _id(near), "only the nearest of two is hit (%s)" % [_confirms])
	await _park(near)
	await _park(far)


func _wall_blocks() -> void:
	var v: Player = await _new_victim(Vector3(0, 0, -1.6))
	await _arm("ar")
	await _wall(-0.9, 0.1)
	await _punch(20)
	_check(_confirms.is_empty(), "a wall stops it")
	await _clear_walls()
	await _park(v)


func _interval() -> void:
	var v: Player = await _new_victim(Vector3(0, 0, -1.6))
	await _arm("ar")
	var count: int = _p.weapon.melee_count
	_p.input.melee_held = true
	await _frames(41)
	_check(_p.weapon.melee_count == count + 1, "no second punch before 0.7 s")
	await _frames(3)
	_check(_p.weapon.melee_count == count + 2, "held, the next one comes after 0.7 s")
	_p.input.melee_held = false
	await _frames(60)
	_check(_p.weapon.melee_count == count + 2 and _confirms.size() == 2, "let go, no more")
	await _park(v)


func _never_while_shooting() -> void:
	for id: String in Weapons.ORDER:
		await _arm(id)
		_check(is_equal_approx(_p.weapon.stats().melee_fire_delay, 0.35), "%s: a punch holds shooting for 0.35 s" % id)
		var shots: int = _p.weapon.shot_count
		_p.input.fire_held = true
		_p.input.melee_held = true
		await _frame()
		_p.input.melee_held = false
		await _frames(19)
		_check(_p.weapon.melee_count > 0 and _p.weapon.shot_count == shots, "%s: no shot during a punch (%d)" % [id, _p.weapon.shot_count - shots])
		await _frames(4)
		_check(_p.weapon.shot_count == shots + 1, "%s: the held trigger fires once it is over (%d)" % [id, _p.weapon.shot_count - shots])
		_neutral(_p)


func _bat_between_swings() -> void:
	await _arm("bat")
	_p.input.fire_held = true
	await _frame()
	_p.input.fire_held = false
	await _punch()
	_check(_p.weapon.swing_t > 0.0 and _p.weapon.melee_cd <= 0.0, "no jab in the middle of a swing")
	await _frames(35)
	var punches: int = _p.weapon.melee_count
	await _punch()
	_check(_p.weapon.fire_cd > 0.0 and _p.weapon.melee_count == punches + 1, "the bat jabs while its swing cools down")


func _interrupts_reloads() -> void:
	await _arm("ar")
	_p.weapon.ammo = 5
	_p.input.reload_pressed = true
	await _frame()
	_p.input.reload_pressed = false
	_check(_p.weapon.reloading > 0.0, "reloading")
	await _punch(60)
	_check(_p.weapon.reloading <= 0.0 and _p.weapon.ammo == 5, "a punch stops the reload for good")
	await _arm("shotgun")
	_p.weapon.ammo = 2
	_p.input.reload_pressed = true
	await _frame()
	_p.input.reload_pressed = false
	await _frames(ceili(_p.weapon.reload_time() / DT) + 3)
	_check(_p.weapon.ammo == 3 and _p.weapon.reloading > 0.0, "one shell in, the next on its way")
	await _punch(5)
	_check(_p.weapon.ammo == 3 and _p.weapon.reloading <= 0.0, "shells already in stay in")
	await _arm("shotgun")
	_p.weapon.ammo = 0
	_p.input.reload_pressed = true
	await _frame()
	_p.input.reload_pressed = false
	_check(_p.weapon.reload_full, "reloading from empty")
	await _punch(5)
	_check(_p.weapon.reloading <= 0.0 and not _p.weapon.reload_full, "from empty too")
	await _frames(45)
	_check(_p.weapon.reloading > 0.0 and _p.weapon.reload_full, "an empty gun reloads by itself after the punch")


func _kill() -> void:
	var v: Player = await _new_victim(Vector3(0, 0, -1.6))
	await _arm("ar")
	_combat._hp[_id(v)] = 5.0
	var died: Array = []
	var seen: Callable = func(info: Dictionary) -> void: died.append(info)
	_combat.died.connect(seen)
	await _punch(5)
	_combat.died.disconnect(seen)
	_check(not _combat.is_alive(v) and died.size() == 1 and str((died[0] as Dictionary).get("weapon")) == "melee", "a punch can kill, as melee (%s)" % [died])
	_check(Weapons.display_name("melee") == "Melee", "the kill feed says Melee")


func _replay_hits_once() -> void:
	var v: Player = await _new_victim(Vector3(0, 0, -1.6))
	await _arm("ar")
	var before: Dictionary = _snapshot()
	await _punch()
	var after: int = _p.weapon.melee_count
	_restore(before)
	_p.input.melee_held = true
	_p._rollback_tick(DT, _tick, false)
	_p.input.melee_held = false
	await _frames(10)
	_check(_p.weapon.melee_count == after and _confirms.size() == 1, "a replayed punch hits once (%s)" % [_confirms])
	await _park(v)


func _ends_hider_and_protection() -> void:
	await _arm("ar")
	_p.slots.invis_t = 5.0
	_p.life.look_yaw = 0.0
	_p.life.look_pitch = 0.0
	_p.life.protect_left = 2.0
	await _frame()
	_check(_p.life.protect_left > 0.0, "protected while still")
	await _punch()
	_check(_p.slots.invis_t <= 0.0, "a punch ends Hider")
	_check(_p.life.protect_left <= 0.0, "and spawn protection")


func _scope_drops() -> void:
	for id: String in ["ar", "sniper"]:
		await _arm(id)
		_p.input.ads_held = true
		await _frames(40)
		_p.input.melee_held = true
		await _frame()
		_p.input.melee_held = false
		_p.input.ads_held = true
		await _frames(16)
		_check((_p.weapon.ads_t < 0.1) == (id == "sniper"), "%s: aim %s for the punch (%.2f)" % [id, "drops" if id == "sniper" else "stays up", _p.weapon.ads_t])
		await _frames(50)
		_check(_p.weapon.ads_t > 0.95, "%s: aimed again after it" % id)
