extends MoveTestBase
## Life (alive / dead / spawn protection, rewound) and Health (the host's hp mirror). Deaths and
## respawns are tick-stamped requests that a replay applies exactly once. Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/life_check.tscn

const GRAPPLE: String = "res://abilities/active/grapple.tres"
const OPEN: Vector3 = Vector3(0, 0.05, 60)  ## open floor in the test arena
const SPAWN: Vector3 = Vector3(10, 0.05, 60)
const LOOK_TINY: float = 0.0005  ## radians: under Life.LOOK_EPS

var _died: int = 0
var _respawned: int = 0


func _ready() -> void:
	await _setup()
	_p.events.died.connect(func() -> void: _died += 1)
	_p.events.respawned.connect(func() -> void: _respawned += 1)
	await _death_on_its_tick()
	await _respawn_once_across_replays()
	await _respawn_clears_abilities_and_weapon()
	await _host_state_names_unknown_request()
	await _protection_ends_on_move()
	await _protection_ends_on_look()
	await _protection_ends_on_shot()
	await _ability_use_and_protection("res://abilities/active/phantom.tres", "Phantom", true)
	await _ability_use_and_protection("res://abilities/active/rocket_jump.tres", "arming Rocket Jump", true)
	await _ability_use_and_protection(GRAPPLE, "firing the Grapple", false)
	await _ability_use_and_protection("res://abilities/active/warp.tres", "Warp", false)
	_p.slots.active = null
	_p.slots.reset_state()
	await _frozen_no_move_but_look()
	await _full_respawn_no_protection()
	await _frozen_no_ability_or_fire()
	await _full_respawn_resets_support()
	await _respawn_with_new_loadout()
	await _view_loadout_at_respawn()
	await _health_mirror()
	_finish()


## As TagRush: only abilities that move you (Grapple, Warp) end spawn protection.
func _ability_use_and_protection(path: String, what: String, keeps: bool) -> void:
	_p.slots.active = load(path) as Ability
	await _fresh_respawn()
	var uses: int = _p.slots.active_use_count
	_set_input(Vector2.ZERO, 0.0)
	_p.input.ability_pressed = true
	await _step()
	_p.input.ability_pressed = false
	_check(_p.slots.active_use_count == uses + 1, "%s used" % what)
	_check(_p.life.is_protected() == keeps, "%s %s protection" % [what, "keeps" if keeps else "ends"])
	for n: int in 3:  # let a hook or a phase run out a little; nothing else changes
		_set_input(Vector2.ZERO, 0.0)
		await _step()
	if keeps:
		_check(_p.life.is_protected(), "%s: still protected a few ticks on" % what)


## netfox state and the request messages travel separately: the host's state can name a death
## this game hasn't been told about yet. Nothing older may be applied again; when the request
## does arrive, a replay from before it applies it once.
func _host_state_names_unknown_request() -> void:
	await _place(OPEN)
	_p.motor.spawn_freeze_left = 0.0
	var snaps: Dictionary = {}
	for n: int in 6:
		_set_input(Vector2.ZERO, 0.0)
		await _step()
		snaps[_tick] = _snapshot()
	_check(_p.life.alive and _p.life.life_tick >= 0, "alive, with older requests applied (last at %d)" % _p.life.life_tick)
	await get_tree().process_frame
	var died0: int = _died
	var resp0: int = _respawned
	var deaths0: int = _p.life.death_count
	var resp_count0: int = _p.life.respawn_count
	var x: int = _tick - 2
	var key: String = "death@%d" % x
	# The host's state for this tick: died on x, from a request we haven't received.
	var host: Dictionary = _snapshot()
	host["Life:alive"] = false
	host["Life:death_count"] = deaths0 + 1
	host["Life:life_key"] = key
	host["Life:life_tick"] = x
	_restore(host)
	var still: Vector3 = _p.global_position
	for n: int in 5:
		_set_input(Vector2.ZERO, 0.0)
		await _step()
	_check(not _p.life.alive and _p.life.death_count == deaths0 + 1 and _p.life.respawn_count == resp_count0, "nothing old re-applied (deaths %d, respawns %d)" % [_p.life.death_count, _p.life.respawn_count])
	_check(_p.global_position.distance_to(still) < 0.0001, "no teleport to an old spawn (%s)" % _p.global_position)
	await get_tree().process_frame
	_check(_died == died0 + 1 and _respawned == resp0, "one died (the host's), no respawned (%d, %d)" % [_died - died0, _respawned - resp0])
	# The request arrives; netfox replays from before x (our own older state).
	_p.life.request_death(key, x)
	var end_tick: int = _tick
	var run: Dictionary = _replay(snaps[x - 2], x - 1, end_tick, Vector2.ZERO)
	var ok: bool = true
	for t: int in run:
		ok = ok and (run[t][1] as bool) == (t < x)
	_check(ok, "replay: the late request applies on its tick")
	_check(_p.life.death_count == deaths0 + 1, "replay: once (%d)" % _p.life.death_count)
	for n: int in 3:
		_set_input(Vector2.ZERO, 0.0)
		await _step()
	await get_tree().process_frame
	_check(_p.life.death_count == deaths0 + 1 and _died == died0 + 1, "and never again (%d, %d)" % [_p.life.death_count, _died - died0])


## Respawns at OPEN on the next tick; returns that tick.
func _fresh_respawn() -> int:
	var r: int = _tick + 1
	_p.life.request_respawn("respawn@%d" % r, r, OPEN)
	_set_input(Vector2.ZERO, 0.0)
	await _step()
	for n: int in 10:
		_set_input(Vector2.ZERO, 0.0)
		await _step()
	_check(_p.life.alive and _p.life.is_protected(), "protected after a respawn (%.3f)" % _p.life.protect_left)
	return r


func _protection_ends_on_move() -> void:
	await _fresh_respawn()
	var saved: Dictionary = _snapshot()
	var t0: int = _tick
	_set_input(Vector2(0, -1), 0.0)
	await _step()
	_check(not _p.life.is_protected() and _p.life.protect_left == 0.0, "a move input ends protection on its tick")
	_replay(saved, t0 + 1, t0 + 1, Vector2(0, -1))
	_check(_p.life.protect_left == 0.0, "and the replay agrees")
	_restore(saved)  # undo the step, check one idle tick keeps it
	_tick = t0
	_set_input(Vector2.ZERO, 0.0)
	await _step()
	_check(_p.life.is_protected(), "an idle tick keeps it")


func _protection_ends_on_look() -> void:
	await _fresh_respawn()
	_set_input(Vector2.ZERO, LOOK_TINY)
	await _step()
	_check(_p.life.is_protected(), "a look under half a pixel keeps it")
	_set_input(Vector2.ZERO, 0.01)
	await _step()
	_check(not _p.life.is_protected(), "looking around ends protection")
	_set_input(Vector2.ZERO, 0.0)
	await _step()


func _protection_ends_on_shot() -> void:
	_p.weapon.weapon_id = "ar"
	_p.weapon.refill()
	await _fresh_respawn()
	var shots: int = _p.weapon.shot_count
	_set_input(Vector2.ZERO, 0.0)
	_p.input.fire_held = true
	_p.input.fire_pressed = true
	await _step()
	_p.input.fire_held = false
	_p.input.fire_pressed = false
	_check(_p.weapon.shot_count == shots + 1, "fired")
	_check(not _p.life.is_protected(), "a shot ends protection on its tick")


## Replays as netfox does: from the state saved at the end of `from_tick - 1`, every tick up to
## `to_tick`, all inside one frame (so PlayerEvents never sees the in-between state).
## Returns tick -> [position, alive].
func _replay(saved: Dictionary, from_tick: int, to_tick: int, move: Vector2) -> Dictionary:
	_restore(saved)
	var out: Dictionary = {}
	for t: int in range(from_tick, to_tick + 1):
		_set_input(move, 0.0)
		_tick = t
		_p._rollback_tick(DT, t, false)
		out[t] = [_p.global_position, _p.life.alive]
	return out


func _death_on_its_tick() -> void:
	await _place(OPEN)
	_p.motor.spawn_freeze_left = 0.0
	var move := Vector2(0, -1)  # walking: a dead player must stop
	var snaps: Dictionary = {}  ## tick -> state at the end of it
	var pos: Dictionary = {}
	for n: int in 20:
		_set_input(move, 0.0)
		await _step()
		snaps[_tick] = _snapshot()
		pos[_tick] = _p.global_position
	var t_death: int = _tick - 2  # asked for late, as on a client: two ticks already simulated
	_check(_p.life.alive and _p.life.death_count == 0, "alive before any request")
	_p.life.request_death("death@%d" % t_death, t_death)
	_set_input(move, 0.0)
	await _step()  # fresh tick after the request's tick: applies now
	_check(not _p.life.alive and _p.life.death_count == 1, "dead on the first tick at or after the request")
	_check(_p.global_position.distance_to(pos[_tick - 1]) < 0.0001, "no movement on the tick it died")
	var end_tick: int = _tick
	# netfox replays from T-5: alive up to T, dead from T on.
	var run: Dictionary = _replay(snaps[t_death - 6], t_death - 5, end_tick, move)
	var alive_ok: bool = true
	var frozen_ok: bool = true
	var before_ok: bool = true
	for t: int in run:
		var alive: bool = run[t][1]
		alive_ok = alive_ok and alive == (t < t_death)
		if t >= t_death:
			frozen_ok = frozen_ok and (run[t][0] as Vector3).distance_to(pos[t_death - 1]) < 0.0001
		else:
			before_ok = before_ok and (run[t][0] as Vector3).distance_to(pos[t]) < 0.0001
	_check(alive_ok, "replay: alive before T, dead from T on")
	_check(before_ok, "replay: same movement before T")
	_check(frozen_ok, "replay: no movement from T on (frozen where it was at T-1)")
	_check(_p.life.death_count == 1, "replay: still one death (%d)" % _p.life.death_count)
	var still: Vector3 = _p.global_position
	for n: int in 30:
		_set_input(move, 0.0)
		await _step()
	_check(not _p.life.alive and _p.global_position.distance_to(still) < 0.0001, "stays dead and still")
	_check(_p.life.protect_left == 0.0 and not _p.life.is_protected(), "no protection while dead")
	await get_tree().process_frame
	await get_tree().process_frame
	_check(_died == 1, "died emitted once (%d)" % _died)


func _respawn_once_across_replays() -> void:
	var r: int = _tick + 3
	_p.life.request_respawn("respawn@%d" % r, r, SPAWN)
	var snaps: Dictionary = {}
	var pos: Dictionary = {}
	snaps[_tick] = _snapshot()
	var start_tick: int = _tick
	for n: int in 8:
		_set_input(Vector2.ZERO, 0.0)
		await _step()
		snaps[_tick] = _snapshot()
		pos[_tick] = _p.global_position
	var end_tick: int = _tick
	_check(not (snaps[r - 1]["Life:alive"] as bool), "still dead before R")
	_check(snaps[r]["Life:alive"] as bool, "alive on R")
	_check(_p.life.respawn_count == 1, "one respawn (%d)" % _p.life.respawn_count)
	_check((pos[r] as Vector3).distance_to(SPAWN) < 0.1, "teleported to the spawn on R (%s)" % pos[r])
	_check(_p.velocity.length() < 0.5, "no speed carried over (%.3f)" % _p.velocity.length())
	_check(absf(float(snaps[r]["Life:protect_left"]) - (3.0 - DT)) < 0.0001, "3 s protection, counting from R (%.4f)" % float(snaps[r]["Life:protect_left"]))
	var teleports: int = 0
	var prev: Vector3 = snaps[start_tick][":transform"].origin
	for t: int in range(start_tick + 1, end_tick + 1):
		if (pos[t] as Vector3).distance_to(prev) > 1.0:
			teleports += 1
		prev = pos[t]
	_check(teleports == 1, "one teleport in the first run (%d)" % teleports)
	# Two replays, both from before R: the same single respawn each time.
	for from_back: int in [3, 1]:
		var run: Dictionary = _replay(snaps[r - from_back], r - from_back + 1, end_tick, Vector2.ZERO)
		var worst: float = 0.0
		teleports = 0
		prev = (snaps[r - from_back][":transform"] as Transform3D).origin
		for t: int in run:
			worst = maxf(worst, (run[t][0] as Vector3).distance_to(pos[t]))
			if (run[t][0] as Vector3).distance_to(prev) > 1.0:
				teleports += 1
			prev = run[t][0]
		_check(worst < 0.0001, "replay from R-%d: same positions (%.4f m)" % [from_back - 1, worst])
		_check(teleports == 1, "replay from R-%d: one teleport (%d)" % [from_back - 1, teleports])
		_check(_p.life.respawn_count == 1, "replay from R-%d: still one respawn (%d)" % [from_back - 1, _p.life.respawn_count])
	# Protection counts down while alive and ends after 3 s (180 ticks counting R).
	for n: int in 60:
		_set_input(Vector2.ZERO, 0.0)
		await _step()
	_check(_p.life.is_protected() and absf(_p.life.protect_left - (3.0 - (_tick - r + 1) * DT)) < 0.001, "protection counts down (%.3f)" % _p.life.protect_left)
	var ended_at: int = -1
	for n: int in 200:
		_set_input(Vector2.ZERO, 0.0)
		await _step()
		if not _p.life.is_protected():
			ended_at = _tick
			break
	_check(ended_at - r + 1 >= 180 and ended_at - r + 1 <= 181, "protection lasts 3 s (%d ticks)" % (ended_at - r + 1))
	await get_tree().process_frame
	await get_tree().process_frame
	_check(_respawned == 1, "respawned emitted once (%d)" % _respawned)


## Review Focus 2 and 3: nothing from the life you died in comes back after a respawn.
func _respawn_clears_abilities_and_weapon() -> void:
	var s: AbilitySlots = _p.slots
	var w: PlayerWeapon = _p.weapon
	s.active = load(GRAPPLE) as Ability
	s.reset_state()
	await _place(OPEN)
	_p.motor.spawn_freeze_left = 0.0
	w.weapon_id = "ar"
	w.refill()
	# Pulled by a Magnet...
	var pull_tick: int = _tick + 1
	s.request_pull("mate@%d" % pull_tick, pull_tick, OPEN + Vector3(0, 0, -20), 0.5)
	_set_input(Vector2.ZERO, 0.0)
	await _step()
	# ...while (forced, as one ability can't do both) grappling and phasing, mid-reload.
	s.grapple_state = AbilitySlots.GrappleState.ATTACHED
	s.grapple_point = OPEN + Vector3(0, 10, 0)
	s.grapple_t = 2.0
	s.hook_pos = OPEN
	s.hook_dir = Vector3.FORWARD
	s.hook_dist = 5.0
	s.rope_len = 9.0
	s.phasing = 2.0
	s.floor_phase = 0.3
	w.ammo = 3
	w.reloading = 1.0
	_check(s.pull_t > 0.0, "being pulled (%.3f)" % s.pull_t)
	var d: int = _tick + 1
	_p.life.request_death("death@%d" % d, d)
	await _step()
	_check(not _p.life.alive, "died mid-pull")
	# A pull asked for while dead must not yank the respawned player either.
	var late_pull: int = _tick + 1
	s.request_pull("mate@%d" % late_pull, late_pull, OPEN + Vector3(0, 0, -30), 0.5)
	await _step()
	var r: int = _tick + 2
	_p.life.request_respawn("respawn@%d" % r, r, SPAWN)
	for n: int in 3:
		_set_input(Vector2.ZERO, 0.0)
		await _step()
	_check(_p.life.alive, "respawned")
	_check(s.grapple_state == AbilitySlots.GrappleState.NONE, "rope NONE")
	_check(s.grapple_point == Vector3.ZERO and s.hook_pos == Vector3.ZERO and s.hook_dir == Vector3.ZERO and s.hook_dist == 0.0 and s.rope_len == 0.0 and s.grapple_t == 0.0, "grapple fields cleared")
	_check(s.phasing == 0.0 and s.floor_phase == 0.0, "phasing == 0")
	_check(s.pull_t == 0.0, "pull_t == 0")
	_check(s.pull_from == Vector3.ZERO and s.pull_to == Vector3.ZERO, "pull positions cleared")
	_check(w.ammo == w.stats().mag and w.reloading == 0.0, "ammo full, not reloading (%d, %.2f)" % [w.ammo, w.reloading])
	for n: int in 30:
		_set_input(Vector2.ZERO, 0.0)
		await _step()
	_check(s.pull_t == 0.0 and _p.global_position.distance_to(SPAWN) < 0.1, "no old pull comes back after the respawn (%s)" % _p.global_position)
	s.active = null
	s.reset_state()


func _health_mirror() -> void:
	var h: Health = _p.health
	_check(h.hp == Weapons.DEFAULT_MAX_HP and h.max_hp == Weapons.DEFAULT_MAX_HP, "starts full (%.0f / %.0f)" % [h.hp, h.max_hp])
	var seen: Array = []
	h.changed.connect(func(hp: float, max_hp: float) -> void: seen.append([hp, max_hp]))
	h.apply(42.0, 150.0)
	_check(h.hp == 42.0 and h.max_hp == 150.0, "apply sets hp and max_hp")
	_check(seen.size() == 1 and seen[0] == [42.0, 150.0], "changed emitted once with the values (%s)" % [seen])
	_check(not ("Health:hp" in _snapshot()), "hp is not rewound")


# ---- the pre-round freeze and the round respawn (tag mode)

## Alive at OPEN, at rest, on the next tick.
func _ready_at_open() -> void:
	var r: int = _tick + 1
	_p.life.request_respawn("ready@%d" % r, r, OPEN)
	_set_input(Vector2.ZERO, 0.0)
	await _step()
	_p.motor.spawn_freeze_left = 0.0


## Frozen from the round's start tick to the end of the countdown: no moving, jumping or
## crouching, but looking around works; a replay of the ticks before the window moves as it did.
func _frozen_no_move_but_look() -> void:
	await _ready_at_open()
	var move := Vector2(0, -1)
	var snaps: Dictionary = {}
	var pos: Dictionary = {}
	snaps[_tick] = _snapshot()
	for n: int in 8:
		_set_input(move, 0.0)
		await _step()
		snaps[_tick] = _snapshot()
		pos[_tick] = _p.global_position
	_check(_hspeed() > 1.0, "walking before the freeze (%.2f m/s)" % _hspeed())
	var from: int = _tick + 1
	_p.frozen_from_tick = from
	_p.frozen_until_tick = from + 30
	_p.life.request_respawn("round@frozen", from, SPAWN, true)  # the round respawn lands on the freeze's first tick
	var jumps: int = _p.motor.jump_count
	var fastest: float = 0.0
	var farthest: float = 0.0
	var crouched: bool = false
	var yaw_ok: bool = true
	for n: int in 30:
		var yaw: float = 0.02 * (n + 1)
		_set_input(move, yaw, n % 7 == 0, true, n >= 10, n == 10)
		await _step()
		snaps[_tick] = _snapshot()
		pos[_tick] = _p.global_position
		fastest = maxf(fastest, _hspeed())
		farthest = maxf(farthest, Vector2(_p.global_position.x - SPAWN.x, _p.global_position.z - SPAWN.z).length())
		crouched = crouched or _p.motor.crouching or _p.motor.sliding
		yaw_ok = yaw_ok and is_equal_approx(_p.rotation.y, yaw) and is_equal_approx(_p.motor.aim_dir().x, -sin(yaw))
	_check(_tick == _p.frozen_until_tick - 1, "30 frozen ticks run (%d)" % (_tick - from + 1))
	_check(fastest < 0.0001 and farthest < 0.01, "frozen: no horizontal speed, still at the spawn (%.4f m/s, %.4f m)" % [fastest, farthest])
	_check(_p.motor.jump_count == jumps, "frozen: no jump (%d)" % (_p.motor.jump_count - jumps))
	_check(not crouched, "frozen: no crouch or slide")
	_check(yaw_ok, "frozen: looking around still turns the body and the aim")
	_check(_p.life.alive and absf(_p.global_position.y - SPAWN.y) < 0.1, "frozen: alive, on the floor (y %.3f)" % _p.global_position.y)
	# The window still set, netfox replays ticks from before it: they move as they did.
	var end_tick: int = _tick
	var run: Dictionary = _replay(snaps[from - 5], from - 4, from - 1, move)
	var worst: float = 0.0
	for t: int in run:
		worst = maxf(worst, (run[t][0] as Vector3).distance_to(pos[t]))
	_check(worst < 0.0001 and (run[from - 1][0] as Vector3).distance_to(run[from - 4][0]) > 0.05, "replay before the window: moves as it did (%.4f m off)" % worst)
	# ...and a replay into the window is frozen again, the respawn applied once.
	var respawns: int = int(snaps[end_tick]["Life:respawn_count"])
	run = _replay(snaps[from - 2], from - 1, from + 10, move)
	worst = 0.0
	for t: int in range(from, from + 11):
		worst = maxf(worst, (run[t][0] as Vector3).distance_to(pos[t]))
	_check(worst < 0.0001 and _p.life.respawn_count == respawns, "replay into the window: frozen at the spawn again, one respawn (%.4f m off, %d)" % [worst, _p.life.respawn_count - respawns])
	_restore(snaps[end_tick])
	_tick = end_tick
	# The freeze ends on frozen_until_tick itself.
	var before: Vector3 = _p.global_position
	_set_input(move, 0.0)
	await _step()
	_check(_tick == _p.frozen_until_tick and _hspeed() > 0.1, "moving works on the tick the freeze ends (%.2f m/s)" % _hspeed())
	_set_input(move, 0.0, true, true)
	await _step()
	_check(_p.motor.jump_count == jumps + 1 and _p.global_position.distance_to(before) > 0.01, "...and so does jumping (%d)" % (_p.motor.jump_count - jumps))
	_p.frozen_from_tick = -1
	_p.frozen_until_tick = -1


## A round-start respawn (full) gives no spawn protection.
func _full_respawn_no_protection() -> void:
	await _ready_at_open()
	var d: int = _tick + 1
	_p.life.request_death("death@%d" % d, d)
	_set_input(Vector2.ZERO, 0.0)
	await _step()
	_check(not _p.life.alive, "dead before the round respawn")
	var r: int = _tick + 1
	_p.life.request_respawn("round@noprot", r, SPAWN, true)
	_set_input(Vector2.ZERO, 0.0)
	await _step()
	_check(_p.life.alive and _p.global_position.distance_to(SPAWN) < 0.1, "full respawn: alive at the spawn (%s)" % _p.global_position)
	_check(not _p.life.is_protected() and _p.life.protect_left == 0.0, "full respawn: no spawn protection (%.3f)" % _p.life.protect_left)
	r = _tick + 1
	_p.life.request_respawn("respawn@%d" % r, r, OPEN)
	_set_input(Vector2.ZERO, 0.0)
	await _step()
	_check(_p.life.is_protected(), "an ordinary respawn still protects (%.3f)" % _p.life.protect_left)


## Frozen: the Use Ability and Fire keys do nothing; the same keys work on the tick it ends.
func _frozen_no_ability_or_fire() -> void:
	_p.slots.active = load("res://abilities/active/phantom.tres") as Ability
	_p.weapon.weapon_id = "ar"
	_p.weapon.refill()
	await _ready_at_open()
	var uses: int = _p.slots.active_use_count
	var ammo: int = _p.weapon.ammo
	var shots: int = _p.weapon.shot_count
	_check(_p.slots.active_cd == 0.0 and ammo > 0, "ready to use and fire (cd %.2f, ammo %d)" % [_p.slots.active_cd, ammo])
	_p.frozen_from_tick = _tick + 1
	_p.frozen_until_tick = _tick + 6
	for n: int in 6:
		var frozen: bool = n < 5
		_set_input(Vector2.ZERO, 0.0)
		_p.input.ability_pressed = true
		_p.input.fire_pressed = true
		_p.input.fire_held = true
		await _step()
		if n == 4:
			_check(_p.slots.active_use_count == uses and _p.slots.phasing == 0.0, "frozen: the ability is not used (%d)" % (_p.slots.active_use_count - uses))
			_check(_p.weapon.ammo == ammo and _p.weapon.shot_count == shots, "frozen: no shot (ammo %d, shots %d)" % [_p.weapon.ammo, _p.weapon.shot_count - shots])
		if not frozen:
			_check(_tick == _p.frozen_until_tick and _p.slots.active_use_count == uses + 1, "the freeze over: the ability is used (%d)" % (_p.slots.active_use_count - uses))
			_check(_p.weapon.ammo == ammo - 1 and _p.weapon.shot_count == shots + 1, "...and the gun fires (ammo %d)" % _p.weapon.ammo)
	_p.input.fire_pressed = false
	_p.input.fire_held = false
	_p.input.ability_pressed = false
	_p.frozen_from_tick = -1
	_p.frozen_until_tick = -1
	_p.slots.active = null
	_p.slots.reset_state()


## A Support ability's cooldown carries on through an ordinary respawn, and is reset by a round's.
func _full_respawn_resets_support() -> void:
	_p.slots.active = load("res://abilities/active/magnet.tres") as Ability
	_check(_p.slots.active.is_support(), "Magnet is a Support ability")
	await _ready_at_open()
	_p.slots.active_cd = 10.0
	var r: int = _tick + 1
	_p.life.request_respawn("respawn@%d" % r, r, SPAWN)
	_set_input(Vector2.ZERO, 0.0)
	await _step()
	_check(_p.global_position.distance_to(SPAWN) < 0.1 and absf(_p.slots.active_cd - (10.0 - DT)) < 0.001, "ordinary respawn: the Support cooldown carries on (%.3f)" % _p.slots.active_cd)
	_p.slots.active_cd = 10.0
	r = _tick + 1
	_p.life.request_respawn("round@support", r, OPEN, true)
	_set_input(Vector2.ZERO, 0.0)
	await _step()
	_check(_p.global_position.distance_to(OPEN) < 0.1 and _p.slots.active_cd == 0.0, "full respawn: the Support cooldown is reset (%.3f)" % _p.slots.active_cd)
	_p.slots.active = null
	_p.slots.reset_state()


## Someone else's player (a game that only draws it, never runs its ticks): the host's respawn
## loadout waits until the respawn is seen, then swaps the gun and abilities (WorldModel rebuilds).
func _view_loadout_at_respawn() -> void:
	_p.weapon.weapon_id = "ar"
	_p.life.alive = false
	_p.events.poll()
	await get_tree().process_frame
	_p.set_view_loadout({"weapon": "sniper", "active": "grapple", "passive": "juggernaut"})
	_check(_p.weapon.weapon_id == "ar", "view loadout: the dead player keeps the old gun until the respawn (%s)" % _p.weapon.weapon_id)
	_p.life.alive = true
	_p.life.respawn_count += 1
	_p.events.poll()
	await get_tree().process_frame
	var ok: bool = _p.weapon.weapon_id == "sniper" and _p.slots.active is GrappleAbility
	_check(ok, "view loadout: the respawn swaps to sniper and Grapple (%s, %s)" % [_p.weapon.weapon_id, _p.slots.active])
	_check(_p.world_model._built == "sniper", "view loadout: the third-person gun is rebuilt (%s)" % _p.world_model._built)
	_p.set_view_loadout({"weapon": "bat", "active": "", "passive": ""})
	_check(_p.weapon.weapon_id == "bat", "view loadout: arriving after the respawn was seen, it applies at once (%s)" % _p.weapon.weapon_id)
	_p.slots.active = null
	_p.slots.passive = null


## The loadout screen: a respawn that carries a loadout starts the new life with it (weapon,
## abilities, a full magazine); a Support cooldown does not carry over onto a different ability,
## and a replay of the respawn tick (the swap already made) resets the same way.
func _respawn_with_new_loadout() -> void:
	_p.slots.active = load("res://abilities/active/magnet.tres") as Ability
	_p.slots.passive = null
	await _ready_at_open()
	_p.weapon.weapon_id = "ar"
	_p.weapon.refill()
	var d: int = _tick + 1
	_p.life.request_death("death@%d" % d, d)
	_set_input(Vector2.ZERO, 0.0)
	await _step()
	_p.slots.active_cd = 10.0
	var saved: Dictionary = _snapshot()
	var r: int = _tick + 1
	var lo: Dictionary = {"weapon": "sniper", "active": "grapple", "passive": "juggernaut"}
	_p.life.request_respawn("respawn@%d" % r, r, SPAWN, false, lo)
	_set_input(Vector2.ZERO, 0.0)
	await _step()
	var ok: bool = _p.life.alive and _p.weapon.weapon_id == "sniper" and _p.slots.active is GrappleAbility 		and _p.slots.passive != null and _p.slots.passive.resource_path.ends_with("juggernaut.tres")
	_check(ok, "respawn with a new loadout: sniper, Grapple, Juggernaut (%s, %s)" % [_p.weapon.weapon_id, _p.slots.active])
	_check(_p.weapon.ammo == _p.weapon.stats().mag, "...with a full magazine (%d)" % _p.weapon.ammo)
	_check(_p.slots.active_cd == 0.0, "...and the old Support cooldown does not carry over (%.3f)" % _p.slots.active_cd)
	_replay(saved, r, r, Vector2.ZERO)
	_check(_p.weapon.weapon_id == "sniper" and _p.slots.active_cd == 0.0, "a replay of the respawn tick does the same (cd %.3f)" % _p.slots.active_cd)
	_p.slots.active = null
	_p.slots.passive = null
	_p.slots.reset_state()
	_p.weapon.weapon_id = "ar"
	_p.weapon.refill()
