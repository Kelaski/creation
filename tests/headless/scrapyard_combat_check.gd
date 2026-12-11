extends MoveTestBase
## Scrapyard combat on an offline host (docs/decisions/2026-12-07-scrapyard-mode.md): weapons hit
## robots (body and head, through Combat's own shots), grenades hurt them, kills count for the
## shooter, teammates take no damage; robots hit players next to them; a dead player stays out
## until the wave is cleared, then comes back at full health; everyone dead ends the run. Plus the
## best wave's save path (nothing saved headless).
##   tests/tools/run_headless.sh scrapyard_combat_check

const SHOOTER_POS: Vector3 = Vector3(50, 0.05, 80)
const PARK: Vector3 = Vector3(-80, 0.05, 80)
const ROBOT_DIST: float = 10.0

var _combat: Combat
var _match: ScrapyardMatch
var _players: Array[Player] = []
var _confirms: Array[Array] = []
var _next_id: int = 2


func _ready() -> void:
	await _setup(240.0)
	_combat = Combat.new()
	_combat.name = "Combat"
	_combat.rules = ScrapyardRules.new()
	add_child(_combat)
	_combat.now_tick = func() -> int: return _tick + 1
	_combat.spawn_points = [SHOOTER_POS + Vector3(4, 0, 0)]
	_combat.hit_confirmed.connect(func(v: int, a: float, h: bool, k: bool) -> void: _confirms.append([v, a, h, k]))
	_p.input.set_multiplayer_authority(1)
	_players.append(_p)
	_combat.register(_p)
	_match = ScrapyardMatch.new()
	_match.name = "ScrapyardMatch"
	_match.first_break_seconds = 100000.0  # waves are started by hand
	add_child(_match)
	_match.use_combat(_combat)
	_match.start()
	_match.swarm.running = false  # robots stand where they are put
	await _put(_p, SHOOTER_POS)
	await _shots()
	await _grenade()
	await _bat()
	await _teammates()
	await _melee_and_wave_revival()
	await _wipe()
	_best()
	_finish()


# ---- helpers (as combat_check)

func _new_player() -> Player:
	var v := PLAYER_SCENE.instantiate() as Player
	v.get_node(^"PlayerInput").set_multiplayer_authority(_next_id)
	_next_id += 1
	add_child(v)
	await get_tree().physics_frame
	_players.append(v)
	_combat.register(v)
	return v


func _id(p: Player) -> int:
	return p.input.get_multiplayer_authority()


func _put(p: Player, pos: Vector3) -> void:
	p.motor.reset_state()
	p.global_position = pos
	p.velocity = Vector3.ZERO
	p.motor.refresh_contacts()
	p.input.move = Vector2.ZERO
	p.input.fire_held = false
	p.input.fire_pressed = false
	await get_tree().physics_frame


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


func _aim(dist: float, height: float, side: float = 0.0) -> void:
	var eye_y: float = SHOOTER_POS.y + _p.motor.tuning.eye_stand
	_p.input.yaw = -atan2(side, dist)  # yaw 0 looks along -z; `side` is meters to the right
	_p.input.pitch = atan2(SHOOTER_POS.y + height - eye_y, dist)


func _equip(id: String) -> void:
	_p.weapon.weapon_id = id
	_p.weapon.refill()
	_p.weapon.ads_t = 1.0
	_p.weapon.swing_t = 0.0


func _fire() -> void:
	_p.input.fire_held = true
	_p.input.fire_pressed = true
	_p.input.ads_held = true
	await _frame()
	_p.input.fire_held = false
	_p.input.fire_pressed = false
	await _frames(30)


## A standing robot `dist` ahead of the shooter (yaw 0 looks along -z).
func _robot(kind: StringName, dist: float) -> Robot:
	var r: Robot = _match.swarm.spawn(kind, SHOOTER_POS + Vector3(0, 0, -dist))
	await _frames(3)  # its history fills
	return r


# ---- checks

func _shots() -> void:
	_equip("ar")
	var ar: RifleStats = Weapons.of("ar") as RifleStats
	var r: Robot = await _robot(&"heavy", ROBOT_DIST)
	var hp0: float = r.hp
	_aim(ROBOT_DIST, 1.0)
	_confirms.clear()
	await _fire()
	_check(is_equal_approx(hp0 - r.hp, ar.body), "AR body shot: the robot loses %.0f (%.1f)" % [ar.body, hp0 - r.hp])
	_check(_confirms.size() == 1 and int(_confirms[0][0]) == -r.id and not bool(_confirms[0][2]), "the shooter gets a body hit marker (%s)" % [_confirms])
	# The heavy's fists stick out past its body: a shot at one counts as a body shot.
	var fist_x: float = 0.62
	_aim(ROBOT_DIST, 0.66, fist_x)
	_confirms.clear()
	var hpf: float = r.hp
	await _fire()
	_check(is_equal_approx(hpf - r.hp, ar.body), "AR shot at the heavy's fist (%.2f m out): %.0f (%.1f)" % [fist_x, ar.body, hpf - r.hp])
	_aim(ROBOT_DIST, 0.66, 1.0)
	var hpm: float = r.hp
	await _fire()
	_check(is_equal_approx(hpm, r.hp), "a shot just past the fist misses (%.1f)" % (hpm - r.hp))
	_aim(ROBOT_DIST, 1.6)  # its head, between the shoulders
	_confirms.clear()
	var hp1: float = r.hp
	await _fire()
	_check(is_equal_approx(hp1 - r.hp, ar.head), "AR head shot: %.0f (%.1f)" % [ar.head, hp1 - r.hp])
	_check(_confirms.size() == 1 and bool(_confirms[0][2]), "...a head hit marker (%s)" % [_confirms])
	_aim(ROBOT_DIST, 1.0)
	var id: int = r.id
	for i: int in 40:
		if _match.swarm.robot(id) == null:
			break
		await _fire()
	_check(_match.swarm.robot(id) == null, "enough shots kill it")
	_check(_match.kills_of(1) == 1, "the kill counts for the shooter (%d)" % _match.kills_of(1))
	_check(not _confirms.is_empty() and bool(_confirms[_confirms.size() - 1][3]), "the last hit marker is a kill")
	# A robot kill is a kill for the killer's kill bonuses (Cooldown on Kill, Reloader, Killstreak).
	var bonus: bool = _p.slots._kill_requests.any(func(q: Dictionary) -> bool: return String(q["key"]).begins_with("robot@%d@" % id))
	_check(bonus, "the robot kill asks for the shooter's kill bonuses (%s)" % [_p.slots._kill_requests])
	# Sniper headshot: always a kill.
	var h: Robot = await _robot(&"heavy", ROBOT_DIST)
	var hid: int = h.id
	_equip("sniper")
	_aim(ROBOT_DIST, 1.6)
	await _fire()
	_check(_match.swarm.robot(hid) == null, "a sniper headshot kills a heavy outright")
	_equip("ar")


func _grenade() -> void:
	var r: Robot = await _robot(&"heavy", ROBOT_DIST)
	var id: int = r.id
	var hp0: float = r.hp
	_check(_combat.enemy_near(1, r.global_position + Vector3(0, 0.5, 0.8), 1.0), "a robot nearby sets a grenade off")
	_check(not _combat.enemy_near(1, r.global_position + Vector3(0, 0.5, 6.0), 1.0), "...one far off does not")
	_combat.blast(1, 1, r.global_position + Vector3(0, 0.3, 0.5))
	_check(r.hp < hp0, "a grenade next to a robot hurts it (%.1f -> %.1f)" % [hp0, r.hp])
	_match.robot_hit(id, 1, 100000.0)


## The bat's swing hurts a robot in its box, once a swing, and none out of reach.
func _bat() -> void:
	await _put(_p, SHOOTER_POS)
	_equip("bat")
	var bat: BatStats = Weapons.of("bat") as BatStats
	var r: Robot = await _robot(&"heavy", 1.6)
	var far: Robot = await _robot(&"heavy", bat.reach + 6.0)
	_aim(1.6, 1.2)
	_p.input.ads_held = false
	_confirms.clear()
	await _fire()
	await _frames(roundi(bat.swing_time * 60.0))
	var dealt: float = r.kind.max_hp - r.hp
	_check(dealt >= bat.dmg and dealt <= Weapons.max_damage("bat"), "a bat swing hurts the robot in front (%.1f)" % dealt)
	_check(_confirms.size() == 1 and int(_confirms[0][0]) == -r.id and not bool(_confirms[0][2]), "...once, as a body hit (%s)" % [_confirms])
	_check(is_equal_approx(far.hp, far.kind.max_hp), "...and not one out of reach (%.1f)" % far.hp)
	_match.robot_hit(r.id, 1, 100000.0)
	_match.robot_hit(far.id, 1, 100000.0)
	_equip("ar")
	await _put(_p, SHOOTER_POS)


func _teammates() -> void:
	var mate: Player = await _new_player()
	await _put(mate, SHOOTER_POS + Vector3(0, 0, -5))
	var r: Robot = await _robot(&"heavy", ROBOT_DIST)
	var hp0: float = r.hp
	_aim(5.0, 1.3)
	await _fire()
	_check(is_equal_approx(_combat.hp_of(_id(mate)), _combat.max_hp_of(mate)), "a teammate in the way takes nothing (%.1f)" % _combat.hp_of(_id(mate)))
	_check(r.hp < hp0, "the shot goes on to the robot behind (%.1f -> %.1f)" % [hp0, r.hp])
	_match.robot_hit(r.id, 1, 100000.0)
	await _put(mate, PARK)


func _melee_and_wave_revival() -> void:
	var v: Player = _players[1]
	await _put(v, SHOOTER_POS + Vector3(20, 0, 0))
	var r: Robot = _match.swarm.spawn(&"standard", v.global_position + Vector3(0.9, 0.05, 0))
	_match.start_wave(1)  # wave 1's robots queue at the center, far off
	var hp0: float = _combat.hp_of(_id(v))
	await _frames(3)
	_check(is_equal_approx(hp0 - _combat.hp_of(_id(v)), r.kind.damage), "a robot next to a player hits them for %.0f (%.1f)" % [r.kind.damage, hp0 - _combat.hp_of(_id(v))])
	await _frames(roundi(r.kind.attack_interval * 60.0) + 2)
	_check(is_equal_approx(hp0 - _combat.hp_of(_id(v)), r.kind.damage * 2.0), "...again after its attack interval (%.1f)" % (hp0 - _combat.hp_of(_id(v))))
	_combat.hurt(_id(v), 0, 1000.0, false, ScrapyardMatch.ROBOT_WEAPON)
	await _frames(5)
	_check(not _combat.is_alive(v), "the player dies")
	_check(_match.phase == ScrapyardMatch.Phase.WAVE, "one player still up: the run goes on")
	await _frames(600)
	_check(not _combat.is_alive(v) and not v.life.alive, "the dead stay out during the wave (10 s later)")
	for x: Robot in _match.swarm.robots():
		_match.robot_hit(x.id, 1, 100000.0)
	_match._queue.clear()
	_check(not _match.loadout_open(), "no loadout changes during a wave")
	_p.weapon.ammo = 0  # the living shooter ran dry
	var stand: Vector3 = _p.global_position
	await _frames(3)
	_check(_match.phase == ScrapyardMatch.Phase.BREAK, "the wave is cleared: the break")
	await _frames(Combat.respawn_lead() + 4)
	_check(_combat.is_alive(v) and v.life.alive, "the dead player is back in the break")
	_check(is_equal_approx(_combat.hp_of(_id(v)), _combat.max_hp_of(v)), "at full health (%.1f)" % _combat.hp_of(_id(v)))
	_check(_p.weapon.ammo == _p.weapon.stats().mag, "a living player's ammo refills in the break (%d)" % _p.weapon.ammo)
	_check(_p.global_position.distance_to(stand) < 0.2 and _p.life.alive, "...where they stand, still alive (moved %.2f m)" % _p.global_position.distance_to(stand))
	_check(_match.loadout_open(), "the loadout screen may open in the break")
	var kit: Dictionary = _p.current_loadout()
	kit["weapon"] = "sniper" if kit["weapon"] != "sniper" else "shotgun"
	_combat.loadout_of = func(id: int) -> Dictionary: return kit if id == 1 else {}
	await _frames(Combat.respawn_lead() + 20)
	_check(_p.weapon.weapon_id == kit["weapon"], "a loadout picked alive in the break starts in the break (%s)" % _p.weapon.weapon_id)
	_check(_p.weapon.ammo == _p.weapon.stats().mag and _p.global_position.distance_to(stand) < 0.2, "...with a full magazine, where they stand")
	var sent: int = _match.kit_sends
	await _frames(30)
	_check(_match.kit_sends == sent, "and it is sent once (%d more)" % (_match.kit_sends - sent))
	_combat.loadout_of = func(_id2: int) -> Dictionary: return {}


func _wipe() -> void:
	var overs: Array[int] = []
	_match.run_over.connect(func(w: int, _k: Dictionary) -> void: overs.append(w))
	_match.start_wave(2)
	for p: Player in _players:
		_combat.hurt(_id(p), 0, 1000.0, false, ScrapyardMatch.ROBOT_WEAPON)
	await _frames(3)
	_check(_match.phase == ScrapyardMatch.Phase.OVER, "everyone dead at once: the run is over")
	_check(overs == [2], "run_over reports wave 2 (%s)" % [overs])
	_check(_match.kills_of(1) >= 3, "with the shooter's kills (%d)" % _match.kills_of(1))


func _best() -> void:
	_check(ScrapyardBest.path() == "", "headless: the best wave has no save path")
	_check(not ScrapyardBest.record(5) and ScrapyardBest.best() == 0, "headless: nothing saved")
