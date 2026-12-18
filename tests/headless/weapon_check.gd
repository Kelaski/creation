extends MoveTestBase
## PlayerWeapon: firing, ammo and reloading with TagRush's numbers, and replays that repeat
## exactly. Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/weapon_check.tscn

var _shots: Dictionary = {}  ## tick -> dirs, from the shot signal (latest run)


func _ready() -> void:
	await _setup()
	_p.weapon.shot.connect(_on_shot)
	_gl_damage_falloff()
	await _ar_empties_and_reloads()
	await _shotgun_reload_canceled_by_firing()
	await _ar_reload_canceled_by_firing()
	await _shotgun_empty_full_reload()
	await _sniper_unscopes_and_rescopes()
	await _bat_uses_no_ammo()
	await _ads_moves_towards_one()
	await _replay_repeats_shots()
	await _events_fire_once()
	_finish()


func _on_shot(tick: int, dirs: PackedVector3Array) -> void:
	_shots[tick] = dirs


func _equip(id: String) -> void:
	_p.weapon.weapon_id = id
	_p.weapon.refill()
	_p.weapon.ads_t = 0.0
	_p.weapon.swing_t = 0.0


## Standing still on the floor, with the weapon keys as given (presses last one tick).
func _weapon_input(fire_held: bool, fire_pressed: bool = false, ads: bool = false, reload: bool = false) -> void:
	_set_input(Vector2.ZERO, 0.0)
	var i: PlayerInput = _p.input
	i.fire_held = fire_held
	i.fire_pressed = fire_pressed
	i.ads_held = ads
	i.reload_pressed = reload


func _gl_damage_falloff() -> void:
	var g: LauncherStats = Weapons.of("gl") as LauncherStats
	_check(g.damage_radius > g.blast_radius, "the damage radius is a bit wider than the knockback radius")
	_check(g.damage_at(0.0) == 100.0 and g.damage_at(g.direct_radius) == 100.0, "a direct hit does 100")
	_check(g.damage_at(g.direct_radius + 0.01) <= g.dmg, "just past a direct hit it is the splash damage")
	_check(is_equal_approx(g.damage_at(g.damage_radius), g.dmg * g.edge_dmg_frac), "at the damage edge only some damage")
	_check(g.damage_at(g.damage_radius + 0.1) == 0.0, "past the damage radius none")
	_check(g.damage_at(1.0) > g.damage_at(2.5), "damage falls off with distance")


func _ar_empties_and_reloads() -> void:
	_equip("ar")
	await _place(Vector3(0, 0.05, 60))
	var w: PlayerWeapon = _p.weapon
	var mag: int = Weapons.of("ar").mag
	var start_count: int = w.shot_count
	var shot_ticks: Array[int] = []  ## held-tick number of each shot
	var held: int = 0
	for n: int in 7 * mag + 60:
		_weapon_input(true, n == 0)
		var before: int = w.shot_count
		await _step()
		held += 1
		if w.shot_count > before:
			shot_ticks.append(held)
		if shot_ticks.size() == mag and held - shot_ticks[mag - 1] >= 7:
			break  # past where one more shot would go
	var last: int = shot_ticks[shot_ticks.size() - 1] if not shot_ticks.is_empty() else -1
	_check(w.shot_count - start_count == mag, "AR fires the whole magazine, no more (%d shots)" % (w.shot_count - start_count))
	_check(not shot_ticks.is_empty() and shot_ticks[0] == 1, "first shot on the first tick held (%s)" % [shot_ticks.slice(0, 1)])
	# As TagRush: fire_cd = 1 / 9.5 s on a shot, counted down to 0 each 60 Hz tick, so a shot
	# every 7 ticks (about 8.57 a second), not 9.5.
	var gaps_ok: bool = shot_ticks.size() == mag
	for i: int in range(1, shot_ticks.size()):
		gaps_ok = gaps_ok and shot_ticks[i] - shot_ticks[i - 1] == 7
	_check(gaps_ok, "a shot every 7 ticks (%s)" % [shot_ticks])
	_check(last == 1 + 7 * (mag - 1), "shot %d on tick %d (%d)" % [mag, 1 + 7 * (mag - 1), last])
	_check(w.ammo == 0, "magazine empty (%d)" % w.ammo)
	# The last shot started the reload on its own tick. 2.2 s counted down by 1/60 per tick and
	# compared with 0 (as TagRush) lands just above 0 after 132 ticks, so the gun is full on the 133rd.
	var full_at: int = -1
	var since_last: int = held - last
	for n: int in 200:
		if w.ammo == mag:
			full_at = since_last
			break
		_weapon_input(false)  # let go: held, the full gun would fire again on the same tick
		await _step()
		since_last += 1
	if w.ammo == mag and full_at < 0:
		full_at = since_last
	_check(full_at == 133, "auto-reload fills it 133 ticks after the last shot (%d)" % full_at)
	_check(w.reloading == 0.0, "reload finished")


## A magazine reload with rounds left is canceled by firing too (the magazine stays as it was).
func _ar_reload_canceled_by_firing() -> void:
	_equip("ar")
	await _place(Vector3(0, 0.05, 64))
	var w: PlayerWeapon = _p.weapon
	_weapon_input(true, true)
	await _step()
	_check(w.ammo == Weapons.of("ar").mag - 1, "rifle shot (%d)" % w.ammo)
	for n: int in 10:
		_weapon_input(false)
		await _step()
	_weapon_input(false, false, false, true)
	await _step()
	_check(w.reloading > 0.0, "rifle reloading with one shot gone")
	for n: int in 20:
		_weapon_input(false)
		await _step()
	_weapon_input(true, true)
	await _step()
	_check(w.reloading == 0.0 and w.ammo == Weapons.of("ar").mag - 2, "firing cancels the rifle reload and fires (reloading %.3f, ammo %d)" % [w.reloading, w.ammo])
	_weapon_input(false)
	await _step()


func _shotgun_reload_canceled_by_firing() -> void:
	_equip("shotgun")
	await _place(Vector3(0, 0.05, 60))
	var w: PlayerWeapon = _p.weapon
	_weapon_input(true, true)
	await _step()
	_check(w.ammo == 5, "shotgun shot uses a shell (%d)" % w.ammo)
	_check(_shots.has(_tick) and (_shots[_tick] as PackedVector3Array).size() == 13, "13 pellets")
	_weapon_input(false, false, false, true)
	await _step()
	_check(is_equal_approx(w.reloading, 0.8), "reload starts one shell (%.3f)" % w.reloading)
	var loaded: bool = false
	for n: int in 60:
		_weapon_input(false)
		await _step()
		if w.ammo == 6:
			loaded = true
			break
	_check(loaded, "a shell goes in after 0.8 s")
	_check(w.reloading == 0.0, "full: no more shells to load (%.3f)" % w.reloading)
	# Two more shots (ammo 4), reload, and fire while the second shell is loading.
	for shot_n: int in 2:
		for n: int in 61:
			_weapon_input(false)
			await _step()
		_weapon_input(true, true)
		await _step()
	_check(w.ammo == 4, "two more shots (%d)" % w.ammo)
	_weapon_input(false, false, false, true)
	await _step()
	_check(w.reloading > 0.0, "reloading again")
	for n: int in 70:  # one shell in (0.8 s), then the 1 s cooldown ends while the next loads
		_weapon_input(false)
		await _step()
		if w.fire_cd <= 0.0:
			break
	var before: int = w.shot_count
	_check(w.reloading > 0.0 and w.ammo == 5, "still loading the shell (%.3f, ammo %d)" % [w.reloading, w.ammo])
	_weapon_input(true, true)
	await _step()
	_check(w.shot_count == before + 1, "fires while reloading")
	_check(w.reloading == 0.0, "firing cancels the round-by-round reload (%.3f)" % w.reloading)
	_check(w.ammo == 4, "and uses a shell (%d)" % w.ammo)


func _bat_uses_no_ammo() -> void:
	_equip("bat")
	await _place(Vector3(0, 0.05, 60))
	var w: PlayerWeapon = _p.weapon
	var ammo0: int = w.ammo
	var before: int = w.shot_count
	_weapon_input(true, true)
	await _step()
	_check(w.shot_count == before + 1, "bat swings")
	_check(w.ammo == ammo0, "bat uses no ammo (%d)" % w.ammo)
	_check(w.reloading == 0.0, "bat never reloads")
	_check(_shots.has(_tick) and (_shots[_tick] as PackedVector3Array).size() == 1, "one direction: the aim")
	_check(w.swing_t > 0.0, "swing animation starts")
	var bat: BatStats = Weapons.of("bat") as BatStats
	for n: int in roundi(bat.swing_interval() * 60.0) * 2 + 5:
		_weapon_input(true)
		await _step()
	_check(w.shot_count == before + 3, "held, it swings every %.2f s (%d in two intervals)" % [bat.swing_interval(), w.shot_count - before])
	_check(w.ammo == ammo0, "still no ammo used")
	_weapon_input(false, false, false, true)
	await _step()
	_check(w.reloading == 0.0, "reload key does nothing on the bat")
	var ws: WeaponStats = w.stats()
	_check(is_equal_approx(ws.speed_mult, 1.0), "bat has no speed bonus")


func _ads_moves_towards_one() -> void:
	_equip("ar")
	await _place(Vector3(0, 0.05, 60))
	var w: PlayerWeapon = _p.weapon
	_weapon_input(false, false, true)
	await _step()
	_check(is_equal_approx(w.ads_t, 1.0 / (0.15 * 60.0)), "the rifle's ads_t rises over its 0.15 s (%.4f after one tick)" % w.ads_t)
	for n: int in 10:
		_weapon_input(false, false, true)
		await _step()
	_check(w.ads_t == 1.0, "ads_t reaches 1 (%.3f)" % w.ads_t)
	_weapon_input(false)
	await _step()
	_check(w.ads_t < 1.0, "and falls when released (%.3f)" % w.ads_t)
	# Every gun's own aim-in time (docs/decisions/2026-12-13-aiming-view-model-standards.md).
	var times: Dictionary[String, float] = {"shotgun": 0.12, "ar": 0.15, "gl": 0.20, "sniper": 0.25}
	for id: String in times:
		_equip(id)
		w.ads_t = 0.0
		var ticks: int = 0
		while w.ads_t < 1.0 and ticks < 60:
			_weapon_input(false, false, true)
			await _step()
			ticks += 1
		var least: int = ceili(times[id] * 60.0 - 0.001)
		_check(ticks == least or ticks == least + 1, "%s: fully aimed after %.2f s (%d ticks at 60/s)" % [id, times[id], ticks])


func _replay_repeats_shots() -> void:
	_equip("ar")
	await _place(Vector3(0, 0.05, 60))
	var w: PlayerWeapon = _p.weapon
	var snap: Dictionary = _snapshot()
	var t0: int = _tick
	_shots.clear()
	for n: int in 30:
		_weapon_input(true, n == 0)
		_p.input.yaw = n * 0.01
		_p.input.pitch = 0.1
		await _step()
	var first_ammo: int = w.ammo
	var first_count: int = w.shot_count
	var first_shots: Dictionary = _shots.duplicate()
	_restore(snap)
	_tick = t0
	_shots.clear()
	for n: int in 30:
		_weapon_input(true, n == 0)
		_p.input.yaw = n * 0.01
		_p.input.pitch = 0.1
		await _step()
	_check(first_shots.size() >= 4, "shots in the first run (%d)" % first_shots.size())
	_check(w.ammo == first_ammo, "replay: same ammo (%d / %d)" % [w.ammo, first_ammo])
	_check(w.shot_count == first_count, "replay: same shot count (%d / %d)" % [w.shot_count, first_count])
	_check(_shots.keys() == first_shots.keys(), "replay: shots on the same ticks")
	var same: bool = true
	for t: int in first_shots:
		if not _shots.has(t) or _shots[t] != first_shots[t]:
			same = false
	_check(same, "replay: identical shot directions")
	var spread: bool = false
	for t: int in first_shots:
		var aim: Basis = Basis(Vector3.UP, (t - t0 - 1) * 0.01) * Basis(Vector3.RIGHT, 0.1)
		var d: Vector3 = (first_shots[t] as PackedVector3Array)[0]
		if d.angle_to(-aim.z) > 0.0001:
			spread = true
		_check(d.angle_to(-aim.z) <= deg_to_rad(2.0) + 0.0001, "AR hip spread within 2 degrees (tick %d)" % t)
	_check(spread, "hip fire spreads")
	var dirs_a: PackedVector3Array = w.shot_dirs(500, Basis.IDENTITY)
	var dirs_b: PackedVector3Array = w.shot_dirs(500, Basis.IDENTITY)
	var dirs_c: PackedVector3Array = w.shot_dirs(501, Basis.IDENTITY)
	_check(dirs_a == dirs_b, "shot_dirs is the same for the same tick")
	_check(dirs_a != dirs_c, "and differs between ticks")


func _events_fire_once() -> void:
	_equip("ar")
	await _place(Vector3(0, 0.05, 60))
	var ev: PlayerEvents = _p.events
	var fired: Array[String] = []
	var reloads: Array[int] = [0]
	var on_fired := func(id: String) -> void: fired.append(id)
	var on_reloaded := func() -> void: reloads[0] += 1
	ev.fired.connect(on_fired)
	ev.reloaded.connect(on_reloaded)
	ev.poll()  # baseline
	var snap: Dictionary = _snapshot()
	_weapon_input(true, true)
	await _step()
	ev.poll()
	_check(fired == ["ar"], "fired(\"ar\") once per shot (%s)" % [fired])
	_weapon_input(false, false, false, true)
	await _step()
	ev.poll()
	_check(reloads[0] == 1, "reloaded once when a reload starts (%d)" % reloads[0])
	_restore(snap)  # a correction undoes the shot: counters go back, nothing fires
	ev.poll()
	_weapon_input(true, true)
	await _step()
	ev.poll()
	_check(fired.size() == 2 and reloads[0] == 1, "after counters go back, the next shot fires once more (%d, %d)" % [fired.size(), reloads[0]])
	ev.fired.disconnect(on_fired)
	ev.reloaded.disconnect(on_reloaded)


## From empty the shotgun reloads all 6 shells at once, in 4.5 shells' time, and cannot fire or be
## canceled until it ends; from 1-5 shells it still loads shell by shell.
func _shotgun_empty_full_reload() -> void:
	_equip("shotgun")
	await _place(Vector3(0, 0.05, 56))
	var w: PlayerWeapon = _p.weapon
	for shot_n: int in 6:
		for n: int in 61:
			_weapon_input(false)
			await _step()
		_weapon_input(true, true)
		await _step()
	_check(w.ammo == 0, "shotgun emptied (%d)" % w.ammo)
	var per: float = w.reload_time()
	_check(w.reload_full and is_equal_approx(w.reload_duration(), per * 4.5), "from empty: one full reload of 4.5 shells' time (%.2f s vs %.2f s shell by shell)" % [w.reload_duration(), per * 6.0])
	_check(w.reloading > per * 4.4, "the full reload runs its whole time (%.3f)" % w.reloading)
	var before: int = w.shot_count
	var ticks: int = 0
	while w.reloading > 0.0 and ticks < 400:
		var hammer: bool = w.reloading > 0.05  # hammering the trigger till the very end
		_weapon_input(hammer, hammer and ticks % 2 == 0)
		await _step()
		ticks += 1
	_check(w.shot_count == before, "no shot goes off during the full reload (%d)" % (w.shot_count - before))
	_check(absf(ticks / 60.0 - per * 4.5) < 0.05, "firing does not cancel it: it lasts %.2f s" % (ticks / 60.0))
	_check(w.ammo == 6 and not w.reload_full, "it ends with all 6 shells (%d)" % w.ammo)
	_weapon_input(false)
	await _step()


## The sniper drops its scope while the bolt cycles after a shot and while it reloads, and goes back to
## it by itself if aim is still held; let go of aim and it stays at the hip.
func _sniper_unscopes_and_rescopes() -> void:
	_equip("sniper")
	await _place(Vector3(0, 0.05, 52))
	var w: PlayerWeapon = _p.weapon
	for n: int in 20:
		_weapon_input(false, false, true)
		await _step()
	_check(w.ads_t == 1.0, "sniper scoped in (%.2f)" % w.ads_t)
	_weapon_input(true, true, true)
	await _step()
	_check(w.shot_count > 0 and (w.fire_cd > 0.0 or w.reloading > 0.0), "sniper shot: the bolt cycles and it reloads")
	for n: int in 20:
		_weapon_input(false, false, true)
		await _step()
	_check(w.ads_t == 0.0, "aim held, but the scope drops while it cycles and reloads (%.2f)" % w.ads_t)
	var ticks: int = 0
	while (w.fire_cd > 0.0 or w.reloading > 0.0) and ticks < 400:
		_weapon_input(false, false, true)
		await _step()
		ticks += 1
	_check(w.ads_t < 0.2, "still out of the scope until the cycle and reload end (%.2f)" % w.ads_t)
	for n: int in 20:
		_weapon_input(false, false, true)
		await _step()
	_check(w.ads_t == 1.0, "aim still held: back in the scope by itself (%.2f)" % w.ads_t)
	_weapon_input(true, true, true)
	await _step()
	for n: int in 200:
		_weapon_input(false)
		await _step()
	_check(w.ads_t == 0.0, "aim let go: it stays at the hip after the reload (%.2f)" % w.ads_t)
	# Other guns keep aiming through their shots.
	_equip("ar")
	for n: int in 20:
		_weapon_input(false, false, true)
		await _step()
	_weapon_input(true, true, true)
	await _step()
	_check(w.ads_t == 1.0, "the rifle stays aimed through a shot (%.2f)" % w.ads_t)
	_weapon_input(false)
	await _step()
