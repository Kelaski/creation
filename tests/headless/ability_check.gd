extends MoveTestBase
## AbilitySlots and the movement abilities, with TagRush's numbers. Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/ability_check.tscn

const DOUBLE_JUMP: String = "res://abilities/passive/double_jump.tres"
const WALLHUGGER: String = "res://abilities/passive/wallhugger.tres"
const AERODYNAMIC: String = "res://abilities/passive/aerodynamic.tres"
const UNSTOPPABLE: String = "res://abilities/passive/unstoppable.tres"
const MOONWALKER: String = "res://abilities/passive/moonwalker.tres"
const TRACKSTAR: String = "res://abilities/passive/trackstar.tres"
const RELOADER: String = "res://abilities/passive/reloader.tres"
const COOLDOWN_KILL: String = "res://abilities/passive/cooldownkill.tres"
const KILLSTREAK: String = "res://abilities/passive/killstreak.tres"
const ROCKET_JUMP: String = "res://abilities/active/rocket_jump.tres"
const GRAPPLE: String = "res://abilities/active/grapple.tres"
const WARP: String = "res://abilities/active/warp.tres"
const MAGNET: String = "res://abilities/active/magnet.tres"
const PHANTOM: String = "res://abilities/active/phantom.tres"
const BUBBLE: String = "res://abilities/active/bubble.tres"
const HIDER: String = "res://abilities/active/hider.tres"
const UAV: String = "res://abilities/active/uav.tres"
const INTERLINK: String = "res://abilities/active/interlink.tres"

var _mate: Player  ## a second player, for Magnet


func _ready() -> void:
	await _setup()
	await _double_jump_redirects_to_camera()
	await _double_jump_resets_on_land()
	await _rocket_jump_height()
	await _wallhugger_extra_kicks()
	await _unstoppable_raises_cap()
	await _moonwalker_gravity()
	await _aerodynamic_air_accel()
	await _trackstar_sprint()
	await _grapple_pulls_to_point()
	await _grapple_miss_cooldown()
	await _grapple_ends_on_release()
	await _warp_moves_once()
	await _warp_stops_at_walls()
	await _phantom_walks_through_walls()
	await _phantom_drops_through_floor()
	await _magnet_pulls_teammate()
	await _replay_through_phantom_matches()
	await _magnet_pull_survives_replays()
	await _bubble_lasts_then_cools()
	await _bubble_break_request_once()
	await _reloader_refills_once_per_window()
	await _reloader_waits_for_a_new_click()
	await _cooldown_kill_resets_cooldown()
	await _cooldown_kill_covers_a_running_ability()
	await _killstreak_stacks_and_resets()
	await _trackstar_weapon_hooks()
	await _kill_bonus_applies_once_across_replays()
	await _magnet_refuses_a_bubbled_teammate()
	await _hider_lasts_and_firing_ends_it()
	await _uav_reveals_then_cools()
	await _grapple_hooks_a_player()
	await _support_cooldowns_survive_death()
	_finish()


## Presses the ability key for one tick.
func _use_ability(move: Vector2, yaw: float, pitch: float = 0.0) -> void:
	_set_input(move, yaw)
	_p.input.pitch = pitch
	_p.input.ability_pressed = true
	_p.input.ability_held = true
	await _step()


func _grapple_pulls_to_point() -> void:
	_equip(GRAPPLE, "")
	await _place(Vector3(-14, 0.05, -20), Vector3.ZERO, -PI * 0.5)  # facing +X, the long wall 20 m away
	await _use_ability(Vector2.ZERO, -PI * 0.5, 0.15)
	var attached: bool = false
	var cd_on_latch: float = -1.0
	var ended_at: int = -1
	var end_vy: float = 0.0
	for i: int in 200:
		_set_input(Vector2.ZERO, -PI * 0.5)
		_p.input.pitch = 0.15
		_p.input.ability_held = true  # held: the grapple lasts while the key is down
		await _step()
		if _p.slots.grapple_state == AbilitySlots.GrappleState.ATTACHED:
			if not attached:
				cd_on_latch = _p.slots.active_cd
			attached = true
		elif attached and _p.slots.grapple_state == AbilitySlots.GrappleState.NONE:
			ended_at = i
			end_vy = _p.velocity.y
			break
	_check(attached, "grapple hook latches onto the wall")
	_check(absf(cd_on_latch - 6.5) < 0.05, "grapple cooldown starts on latching (%.2f)" % cd_on_latch)
	_check(ended_at >= 0 and ended_at <= 150, "arrives within 2.5 s (tick %d)" % ended_at)
	_check(_p.global_position.x > 3.0, "pulled to the wall (x %.2f)" % _p.global_position.x)
	_check(end_vy >= 6.49, "pops up at the end (vy %.2f)" % end_vy)


func _grapple_miss_cooldown() -> void:
	_equip(GRAPPLE, "")
	await _place(Vector3(0, 0.05, 60))
	await _use_ability(Vector2.ZERO, 0.0, 1.3)  # at the sky
	for i: int in 30:
		_set_input(Vector2.ZERO, 0.0)
		_p.input.ability_held = true
		await _step()
	_check(_p.slots.grapple_state == AbilitySlots.GrappleState.NONE, "a miss reels back in")
	_check(_p.slots.active_cd > 0.4 and _p.slots.active_cd <= 1.0, "only the short miss cooldown (%.2f)" % _p.slots.active_cd)


## Grapple is held: letting go of the key ends it, on the rope (cooldown as on latching) or while
## the hook is still flying (only the miss cooldown, as for a miss).
func _grapple_ends_on_release() -> void:
	_equip(GRAPPLE, "")
	await _place(Vector3(-14, 0.05, -20), Vector3.ZERO, -PI * 0.5)  # facing the long wall 20 m away
	await _use_ability(Vector2.ZERO, -PI * 0.5, 0.15)
	var attached: bool = false
	for i: int in 60:
		_set_input(Vector2.ZERO, -PI * 0.5)
		_p.input.pitch = 0.15
		_p.input.ability_held = true
		await _step()
		if _p.slots.grapple_state == AbilitySlots.GrappleState.ATTACHED:
			attached = true
			break
	_check(attached, "held: the hook latches")
	for i: int in 5:
		_set_input(Vector2.ZERO, -PI * 0.5)
		_p.input.ability_held = true
		await _step()
	_check(_p.slots.grapple_state == AbilitySlots.GrappleState.ATTACHED, "...and stays on while held")
	_set_input(Vector2.ZERO, -PI * 0.5)  # let go
	await _step()
	_check(_p.slots.grapple_state == AbilitySlots.GrappleState.NONE, "letting go ends the grapple")
	_check(absf(_p.slots.active_cd - 6.5) < 0.2, "...with the cooldown from latching (%.2f)" % _p.slots.active_cd)
	_equip(GRAPPLE, "")
	await _place(Vector3(-14, 0.05, -20), Vector3.ZERO, -PI * 0.5)
	await _use_ability(Vector2.ZERO, -PI * 0.5, 0.15)
	_check(_p.slots.grapple_state == AbilitySlots.GrappleState.FLYING, "a new throw flies")
	_set_input(Vector2.ZERO, -PI * 0.5)  # let go before it lands
	await _step()
	_check(_p.slots.grapple_state == AbilitySlots.GrappleState.NONE, "letting go while it flies cancels the throw")
	_check(_p.slots.active_cd > 0.9 and _p.slots.active_cd <= 1.0, "...with only the miss cooldown (%.2f)" % _p.slots.active_cd)


func _warp_moves_once() -> void:
	_equip(WARP, "")
	await _place(Vector3(0, 0.05, 60))
	for i: int in 60:
		_set_input(Vector2(0, -1), 0.0)
		await _step()
	var z0: float = _p.global_position.z
	var speed: float = _hspeed()
	await _use_ability(Vector2(0, -1), 0.0)
	var moved: float = z0 - _p.global_position.z
	_check(moved > 10.0 and moved < 10.0 + speed / 60.0 + 0.05, "warps 10 m ahead (%.2f)" % moved)
	_check(absf(_hspeed() - speed) < 0.2, "keeps your speed (%.2f vs %.2f)" % [_hspeed(), speed])
	_check(absf(_p.slots.active_cd - 8.0) < 0.05, "8 s cooldown (%.2f)" % _p.slots.active_cd)


func _warp_stops_at_walls() -> void:
	_equip(WARP, "")
	await _place(Vector3(3.0, 0.05, -20), Vector3.ZERO, -PI * 0.5)  # 3 m from the long wall, facing it
	await _use_ability(Vector2.ZERO, -PI * 0.5)
	_check(_p.global_position.x < 6.0 - 0.3, "warp stops short of the wall (x %.2f)" % _p.global_position.x)


func _phantom_walks_through_walls() -> void:
	_equip(PHANTOM, "")
	await _place(Vector3(4.5, 0.05, -20), Vector3.ZERO, -PI * 0.5)
	await _use_ability(Vector2(0, -1), -PI * 0.5)
	for i: int in 60:
		_set_input(Vector2(0, -1), -PI * 0.5)
		await _step()
	_check(_p.global_position.x > 7.0, "phasing walks through the wall (x %.2f)" % _p.global_position.x)
	for i: int in 200:
		_set_input(Vector2.ZERO, -PI * 0.5)
		await _step()
	_check(_p.slots.phasing <= 0.0 and absf(_p.slots.active_cd - 10.0) < 3.4, "phase ends, then the cooldown (%.2f)" % _p.slots.active_cd)


func _phantom_drops_through_floor() -> void:
	_equip(PHANTOM, "")
	await _place(Vector3(20, 1.65, -10))  # on top of the 1.6 m block (an interior floor)
	for i: int in 10:
		_set_input(Vector2.ZERO, 0.0)
		await _step()
	await _use_ability(Vector2.ZERO, 0.0)
	_set_input(Vector2.ZERO, 0.0, false, false, true, true)
	await _step()
	_set_input(Vector2.ZERO, 0.0)
	await _step()
	_set_input(Vector2.ZERO, 0.0, false, false, true, true)  # double-tap crouch
	await _step()
	for i: int in 60:
		_set_input(Vector2.ZERO, 0.0)
		await _step()
	_check(_p.global_position.y < 0.3, "double-tap crouch while phasing drops through the floor (y %.2f)" % _p.global_position.y)


func _magnet_pulls_teammate() -> void:
	_equip(MAGNET, "")
	await _place(Vector3(-50, 0.05, 40))
	_mate = PLAYER_SCENE.instantiate() as Player
	add_child(_mate)
	_mate.global_position = Vector3(-50, 0.05, 20)  # 20 m straight ahead
	for i: int in 5:
		_set_input(Vector2.ZERO, 0.0)
		await _step_both()
	await _use_ability_both(0.03)
	for i: int in 40:
		_set_input(Vector2.ZERO, 0.0)
		await _step_both()
	var want: Vector3 = Vector3(-50, 0.05, 40 - 1.5)
	var off: float = Vector2(_mate.global_position.x - want.x, _mate.global_position.z - want.z).length()
	_check(off < 0.3, "teammate pulled to just in front of you (%.2f m off)" % off)
	_check(absf(_p.slots.active_cd - 15.0) < 1.0, "15 s cooldown (%.2f)" % _p.slots.active_cd)
	_mate.queue_free()


func _step_both() -> void:
	await get_tree().physics_frame
	_tick += 1
	_p._rollback_tick(DT, _tick, true)
	_mate._rollback_tick(DT, _tick, true)


func _use_ability_both(pitch: float) -> void:
	_set_input(Vector2.ZERO, 0.0)
	_p.input.pitch = pitch
	_p.input.ability_pressed = true
	_p.input.ability_held = true
	await _step_both()


func _equip(active_path: String, passive_path: String) -> void:
	_p.slots.active = load(active_path) as Ability if active_path != "" else null
	_p.slots.passive = load(passive_path) as Ability if passive_path != "" else null
	_p.slots.reset_state()


func _double_jump_redirects_to_camera() -> void:
	_equip("", DOUBLE_JUMP)
	await _place(Vector3(0, 30, 70), Vector3(0, 0, -10))
	for i: int in 5:
		_set_input(Vector2.ZERO, 0.0)
		await _step()
	var jumps: int = _p.motor.jump_count
	_set_input(Vector2.ZERO, PI * 0.5, true)  # now looking along -X
	await _step()
	var dir: Vector3 = Vector3(_p.velocity.x, 0, _p.velocity.z).normalized()
	_check(_p.motor.jump_count == jumps + 1 and _p.motor.last_jump_kind == Motor.JumpKind.DOUBLE, "double jump counted as DOUBLE")
	_check(dir.dot(Vector3(-1, 0, 0)) > 0.99, "speed turns the way you look (%s)" % dir)
	_check(absf(_hspeed() - 10.0) < 0.05, "and keeps its size (%.3f)" % _hspeed())
	_check(absf(_p.velocity.y - 7.0) < 0.01, "jumps at 7 m/s (%.3f)" % _p.velocity.y)
	_set_input(Vector2.ZERO, PI * 0.5, true)
	await _step()
	_check(_p.motor.jump_count == jumps + 1, "only one air jump")


func _double_jump_resets_on_land() -> void:
	for i: int in 300:
		_set_input(Vector2.ZERO, 0.0)
		await _step()
		if _p.is_on_floor():
			break
	await _step()
	_check(_p.motor.dj_ready, "double jump ready again after landing")


func _rocket_jump_height() -> void:
	_equip(ROCKET_JUMP, "")
	await _place(Vector3(40, 0.05, 40))
	_set_input(Vector2.ZERO, 0.0)
	await _step()
	var uses: int = _p.slots.active_use_count
	_p.input.ability_pressed = true
	await _step()
	_check(_p.slots.rocket_armed and _p.slots.active_use_count == uses + 1, "rocket armed by the ability key")
	var y0: float = _p.global_position.y
	_set_input(Vector2.ZERO, 0.0, true)
	await _step()
	_check(_p.motor.last_jump_kind == Motor.JumpKind.ROCKET, "next jump is a rocket jump")
	_check(absf(_p.slots.active_cd - 10.0) < 0.05, "cooldown 10 s starts (%.2f)" % _p.slots.active_cd)
	var top: float = y0
	for i: int in 120:
		_set_input(Vector2.ZERO, 0.0)
		await _step()
		top = maxf(top, _p.global_position.y)
	_check(absf(top - y0 - 8.0) <= 0.2, "rocket jump rises 8 m (%.2f)" % (top - y0))


func _kick_outs(count: int) -> Array[float]:
	await _place(Vector3(-20.9, 25, -5), Vector3(0, 2, -9))
	var outs: Array[float] = []
	var last: int = 0
	for i: int in 400:
		_set_input(Vector2(1, -1), 0.0, _p.motor.wallrunning, true)
		_p.velocity.y = maxf(_p.velocity.y, -4.0)
		# Keep the speed along the wall down so the 22 m/s speed cap never trims a kick's push out.
		_p.velocity.z = clampf(_p.velocity.z, -8.0, 8.0)
		_p.motor.hvel.z = clampf(_p.motor.hvel.z, -8.0, 8.0)
		await _step()
		if _p.motor.wall_jumps > last:
			last = _p.motor.wall_jumps
			outs.append(absf(_p.motor.hvel.x))
		if outs.size() >= count:
			break
	return outs


func _wallhugger_extra_kicks() -> void:
	_equip("", WALLHUGGER)
	var outs: Array[float] = await _kick_outs(7)
	_check(outs.size() >= 7, "seven wall kicks (%d)" % outs.size())
	if outs.size() >= 7:
		_check(absf(outs[5] - 6.0) <= 0.05, "6th kick still at full speed with Wallhugger (%.3f)" % outs[5])
		_check(absf(outs[6] - 4.5) <= 0.05, "7th kick tires (%.3f)" % outs[6])


func _unstoppable_raises_cap() -> void:
	_equip("", "")
	await _place(Vector3(-60, 40, 70), Vector3(0, 0, -50))
	_set_input(Vector2.ZERO, 0.0)
	await _step()
	_check(absf(_hspeed() - 22.0) < 0.01, "speed cap 22 without it (%.2f)" % _hspeed())
	_equip("", UNSTOPPABLE)
	await _place(Vector3(-60, 40, 70), Vector3(0, 0, -50))
	_set_input(Vector2.ZERO, 0.0)
	await _step()
	_check(absf(_hspeed() - 32.0) < 0.01, "speed cap 32 with Unstoppable (%.2f)" % _hspeed())


func _moonwalker_gravity() -> void:
	_equip("", MOONWALKER)
	await _place(Vector3(-60, 40, 70))
	_set_input(Vector2.ZERO, 0.0)
	await _step()
	_check(absf(_p.velocity.y + 16.0 * 0.7 / 60.0) < 0.001, "gravity x0.7 (%.4f)" % _p.velocity.y)


func _aerodynamic_air_accel() -> void:
	_equip("", AERODYNAMIC)
	await _place(Vector3(-60, 40, 70))
	_set_input(Vector2(0, -1), 0.0)
	await _step()
	_check(absf(_hspeed() - 19.2 * 1.5 / 60.0) < 0.001, "air control x1.5 (%.4f)" % _hspeed())


func _trackstar_sprint() -> void:
	_equip("", TRACKSTAR)
	await _place(Vector3(0, 0.05, 40))
	for i: int in 90:
		_set_input(Vector2(0, -1), 0.0)
		await _step()
	_check(absf(_hspeed() - 7.4 * 1.25) <= 0.05, "sprint x1.25 with Trackstar (%.3f)" % _hspeed())
	_equip("", "")


## netfox replays from a saved tick. Starting a replay while phasing through a wall, after the
## phase has ended in the first run, must go exactly the same way.
func _replay_through_phantom_matches() -> void:
	_equip(PHANTOM, "")
	await _place(Vector3(4.5, 0.05, -20), Vector3.ZERO, -PI * 0.5)
	await _use_ability(Vector2(0, -1), -PI * 0.5)
	var saved: Dictionary
	var first: Array[Vector3] = []
	var inside_at: int = -1
	for i: int in 240:
		_set_input(Vector2(0, -1) if i < 12 else Vector2.ZERO, -PI * 0.5)
		await _step()
		first.append(_p.global_position)
		if inside_at < 0 and _p.global_position.x > 5.9 and _p.global_position.x < 6.4:
			inside_at = i
			saved = _snapshot()
	_check(inside_at >= 0 and _p.slots.phasing <= 0.0, "first run went into the wall and the phase ended (tick %d)" % inside_at)
	if inside_at < 0:
		return
	_restore(saved)
	var worst: float = 0.0
	for i: int in range(inside_at + 1, 240):
		_set_input(Vector2(0, -1) if i < 12 else Vector2.ZERO, -PI * 0.5)
		await _step()
		worst = maxf(worst, _p.global_position.distance_to(first[i]))
	_check(worst < 0.0001, "replay from inside the wall while phasing matches (%.4f m)" % worst)


## netfox can replay the teammate from before the pull (their input came in late) and can replay
## the puller's press tick again. Either way the teammate is pulled once, the same way.
func _magnet_pull_survives_replays() -> void:
	_equip(MAGNET, "")
	await _place(Vector3(-50, 0.05, 40))
	var mate := PLAYER_SCENE.instantiate() as Player
	add_child(mate)
	mate.global_position = Vector3(-50, 0.05, 20)
	mate.motor.spawn_freeze_left = 0.0
	_mate = mate
	for i: int in 5:
		_set_input(Vector2.ZERO, 0.0)
		await _step_both()
	var mate_before: Dictionary = _snapshot(mate)
	var me_before: Dictionary = _snapshot()
	var tick_before: int = _tick
	await _use_ability_both(0.03)
	var first: Array[Vector3] = []
	for i: int in 40:
		_set_input(Vector2.ZERO, 0.0)
		await _step_both()
		first.append(mate.global_position)
	var want: Vector3 = first[39]
	_check(Vector2(want.x + 50, want.z - 38.5).length() < 0.3, "first run: teammate pulled in front of you")
	# Replay only the teammate from before the press (its input arrived late).
	_restore(mate_before, mate)
	_tick = tick_before
	var worst: float = 0.0
	mate.input.ability_pressed = false
	for i: int in 41:
		await get_tree().physics_frame
		_tick += 1
		mate._rollback_tick(DT, _tick, false)
		if i >= 1:
			worst = maxf(worst, mate.global_position.distance_to(first[i - 1]))
	_check(worst < 0.0001, "teammate replayed from before the pull is still pulled the same way (%.4f m)" % worst)
	# Replay the puller's press tick too (both from before it): still exactly one pull.
	_restore(mate_before, mate)
	_restore(me_before)
	_tick = tick_before
	await _use_ability_both(0.03)
	worst = 0.0
	for i: int in 40:
		_set_input(Vector2.ZERO, 0.0)
		await _step_both()
		worst = maxf(worst, mate.global_position.distance_to(first[i]))
	_check(worst < 0.0001, "replaying the press again pulls once, the same way (%.4f m)" % worst)
	mate.queue_free()




# ---- Task 11: Bubble's own state (the soak is Combat's; see combat_check)

func _bubble_lasts_then_cools() -> void:
	_equip(BUBBLE, "")
	var b: BubbleAbility = _p.slots.active as BubbleAbility
	await _place(Vector3(0, 0.05, 0))
	await _use_ability(Vector2.ZERO, 0.0)
	_check(_p.slots.active_use_count == 1 and absf(_p.slots.bubble_t - b.time) < 0.05, "Bubble starts for `time` (%.2f of %.1f)" % [_p.slots.bubble_t, b.time])
	await _use_ability(Vector2.ZERO, 0.0)
	_check(_p.slots.active_use_count == 1, "pressing again while it's up does nothing")
	for i: int in roundi(b.time * 60.0) + 5:
		_set_input(Vector2.ZERO, 0.0)
		await _step()
	_check(_p.slots.bubble_t == 0.0, "it ends after `time`")
	_check(absf(_p.slots.active_cd - b.cd) < 0.2, "the cooldown starts when it ends (%.2f of %.1f)" % [_p.slots.active_cd, b.cd])


## A break the host asks for is applied on its tick, once, in a replay from before it too.
func _bubble_break_request_once() -> void:
	_equip(BUBBLE, "")
	var b: BubbleAbility = _p.slots.active as BubbleAbility
	await _place(Vector3(0, 0.05, 0))
	await _use_ability(Vector2.ZERO, 0.0)
	for i: int in 10:
		_set_input(Vector2.ZERO, 0.0)
		await _step()
	var before: Dictionary = _snapshot()
	var from_tick: int = _tick
	_p.slots.request_bubble_break("break@test", _tick + 3)
	var first: Array[float] = []
	for i: int in 8:
		_set_input(Vector2.ZERO, 0.0)
		await _step()
		first.append(_p.slots.bubble_t)
	_check(first[1] > 0.0 and first[2] == 0.0, "the break lands on its own tick (%s)" % [first])
	_check(absf(_p.slots.active_cd - b.cd) < 0.3, "...and starts the cooldown (%.2f)" % _p.slots.active_cd)
	_restore(before)
	_tick = from_tick
	var again: Array[float] = []
	var cds: Array[float] = []
	for i: int in 8:
		_set_input(Vector2.ZERO, 0.0)
		await _step()
		again.append(_p.slots.bubble_t)
		cds.append(_p.slots.active_cd)
	_check(again == first, "a replay from before the break breaks it on the same tick (%s)" % [again])
	var cd_ok: bool = true
	for i: int in range(2, 8):
		cd_ok = cd_ok and cds[i] < b.cd and cds[i] > b.cd - 0.2
	_check(cd_ok, "...and the cooldown isn't started twice (%s)" % [cds])


# ---- Task 12: weapon and kill perks

## A kill bonus the host asked for, applied on its tick, then `n` ticks run.
func _kill_and_run(key: String, n: int = 3) -> void:
	_p.slots.request_kill_bonus(key, _tick + 1)
	for i: int in n:
		_set_input(Vector2.ZERO, 0.0)
		await _step()


func _reloader_refills_once_per_window() -> void:
	_equip("", RELOADER)
	_p.weapon.weapon_id = "ar"
	_p.weapon.refill()
	await _place(Vector3(0, 0.05, 0))
	var r: ReloaderAbility = _p.slots.passive as ReloaderAbility
	_p.weapon.ammo = 5
	_p.weapon.reloading = 1.0
	await _kill_and_run("r1")
	_check(_p.weapon.ammo == Weapons.of("ar").mag and _p.weapon.reloading == 0.0, "Reloader: a kill refills the magazine and cancels the reload (ammo %d)" % _p.weapon.ammo)
	_check(is_zero_approx(r.cd) and _p.slots.passive_cd == 0.0, "...with no cooldown (keter, 2026-12-10: cd %.1f, left %.2f)" % [r.cd, _p.slots.passive_cd])
	_p.weapon.ammo = 5
	await _kill_and_run("r2")
	_check(_p.weapon.ammo == Weapons.of("ar").mag, "the very next kill refills again (ammo %d)" % _p.weapon.ammo)
	_check(not r.describe().contains("cooldown"), "its description names no cooldown (%s)" % r.describe())
	_p.weapon.weapon_id = "bat"
	_p.slots.passive_cd = 0.0
	_p.weapon.ammo = 0
	await _kill_and_run("r4")
	_check(_p.weapon.ammo == 0 and _p.slots.passive_cd == 0.0, "the bat never reloads")
	_p.weapon.weapon_id = "ar"
	_p.weapon.refill()
	_equip("", "")


## TagRush _fresh_click: after a refill on a gun that isn't the AR, a held trigger waits for a new click.
func _reloader_waits_for_a_new_click() -> void:
	_equip("", RELOADER)
	_p.weapon.weapon_id = "shotgun"
	_p.weapon.refill()
	await _place(Vector3(0, 0.05, 0))
	_p.weapon.ammo = 1
	_p.input.fire_held = true
	_p.slots.request_kill_bonus("fc1", _tick + 1)
	var shots: int = _p.weapon.shot_count
	for i: int in 4:
		await _step()
	_check(_p.weapon.shot_count == shots and _p.weapon.fresh_click, "Reloader: a held trigger doesn't fire the refilled shotgun (shots %d)" % (_p.weapon.shot_count - shots))
	_p.input.fire_held = false
	await _step()
	_check(not _p.weapon.fresh_click, "...letting go clears the wait")
	_p.input.fire_held = true
	await _step()
	_check(_p.weapon.shot_count == shots + 1, "...and the next click fires")
	_p.input.fire_held = false
	await _step()
	# the AR keeps firing while held
	_p.weapon.weapon_id = "ar"
	_p.weapon.refill()
	_p.slots.passive_cd = 0.0
	_p.weapon.ammo = 3
	_p.input.fire_held = true
	_p.slots.request_kill_bonus("fc2", _tick + 1)
	await _step()
	await _step()
	_check(not _p.weapon.fresh_click and _p.weapon.ammo < Weapons.of("ar").mag, "the AR is exempt: it fires on (ammo %d)" % _p.weapon.ammo)
	_p.input.fire_held = false
	await _step()
	_p.weapon.weapon_id = "ar"
	_p.weapon.refill()
	_equip("", "")


func _cooldown_kill_resets_cooldown() -> void:
	_equip(WARP, COOLDOWN_KILL)
	await _place(Vector3(0, 0.05, 0))
	_p.slots.active_cd = 12.0
	await _kill_and_run("c1")
	_check(_p.slots.active_cd == 0.0, "Cooldown on Kill: a kill resets the whole cooldown (%.2f left)" % _p.slots.active_cd)
	_equip("", "")


## Bubble, Hider, UAV and Interlink cool down after they end: a kill while one runs skips that cooldown.
func _cooldown_kill_covers_a_running_ability() -> void:
	await _place(Vector3(0, 0.05, 0))
	for path: String in [BUBBLE, HIDER, UAV, INTERLINK, PHANTOM]:
		for kills: int in [0, 1, 2]:
			_equip(path, COOLDOWN_KILL)
			_start_running(path)
			for k: int in kills:
				await _kill_and_run("%s %d %d" % [path, kills, k], 2)
			_end_running(path)
			await _step()
			var want: float = _p.slots.active.cd if kills == 0 else 0.0
			_check(absf(_p.slots.active_cd - want) < 0.2, "Cooldown on Kill, %s, %d kills while running: %.2f s cooldown, want %.2f" % [path.get_file(), kills, _p.slots.active_cd, want])
	# Grapple: a kill while the hook is still in the air counts for that throw, hit or miss.
	for hits: bool in [true, false]:
		_equip(GRAPPLE, COOLDOWN_KILL)
		_p.slots.grapple_state = AbilitySlots.GrappleState.FLYING
		_p.slots.skip_cooldown = false
		_p.slots.active.on_kill(_p.slots, _p.input)
		_p.slots.passive.on_kill(_p.slots, _p.input)
		if hits:
			_p.slots.start_cooldown()
			_p.slots.grapple_state = AbilitySlots.GrappleState.NONE
		else:
			_p.slots.end_grapple()
		_check(_p.slots.active_cd == 0.0 and not _p.slots.skip_cooldown, "Cooldown on Kill: a kill while the hook flies skips its cooldown (%s, %.2f)" % ["latched" if hits else "missed", _p.slots.active_cd])
	_equip(INTERLINK, COOLDOWN_KILL)
	# The reset is spent with that use: the next one without a kill cools down in full.
	_p.slots.active_cd = 0.0
	_start_running(INTERLINK)
	_end_running(INTERLINK)
	await _step()
	_check(absf(_p.slots.active_cd - _p.slots.active.cd) < 0.2, "...the next use cools down in full (%.2f)" % _p.slots.active_cd)
	# Firing ends Hider, and the host's kill arrives a few ticks after the shot: it still counts.
	_equip(HIDER, COOLDOWN_KILL)
	_p.weapon.weapon_id = "ar"
	_p.weapon.refill()
	_start_running(HIDER)
	_p.input.fire_held = true
	await _step()
	_p.input.fire_held = false
	for i: int in 6:
		await _step()
	await _kill_and_run("hider shot", 2)
	_check(_p.slots.invis_t == 0.0 and _p.slots.active_cd == 0.0, "...the shot that breaks Hider and kills resets it too (%.2f)" % _p.slots.active_cd)
	_equip("", "")


func _start_running(path: String) -> void:
	match path:
		BUBBLE:
			_p.slots.bubble_t = 1.0
		HIDER:
			_p.slots.invis_t = 1.0
		UAV:
			_p.slots.uav_t = 1.0
		PHANTOM:
			_p.slots.phasing = 1.0
		INTERLINK:
			_p.slots.link_on = true
			_p.slots.active_time = 1.0


## Leaves the running ability a moment from ending; the next tick starts its cooldown.
func _end_running(path: String) -> void:
	match path:
		BUBBLE:
			_p.slots.bubble_t = 0.001
		HIDER:
			_p.slots.invis_t = 0.001
		UAV:
			_p.slots.uav_t = 0.001
		PHANTOM:
			_p.slots.phasing = 0.001
		INTERLINK:
			_p.slots.active_time = 0.001


func _killstreak_stacks_and_resets() -> void:
	_equip("", KILLSTREAK)
	var ks: KillstreakAbility = _p.slots.passive as KillstreakAbility
	await _place(Vector3(0, 0.05, 0))
	for n: int in 7:
		await _kill_and_run("k%d" % n, 2)
	_check(_p.slots.streak == ks.max_stacks, "Killstreak: stacks stop at max_stacks (%d)" % _p.slots.streak)
	_check(absf(_p.slots.speed_mult(_p.motor) - (1.0 + ks.max_stacks * ks.speed)) < 0.0001, "...each adds %.0f%% speed (x%.2f)" % [ks.speed * 100.0, _p.slots.speed_mult(_p.motor)])
	var base: float = Weapons.of("ar").reload
	_p.weapon.weapon_id = "ar"
	_check(absf(_p.weapon.reload_time() - base * (1.0 - ks.max_stacks * ks.reload)) < 0.0001, "...and %.0f%% off reloads (%.3f of %.3f)" % [ks.reload * 100.0, _p.weapon.reload_time(), base])
	_check(is_equal_approx(ks.regen_delay(3), 3.0 * ks.regen_delay_per_kill), "...and %.0f s more regen delay per kill" % ks.regen_delay_per_kill)
	_p.life.request_death("kd@test", _tick + 1)
	await _step()
	await _step()
	_check(_p.slots.streak == 0 and not _p.life.alive, "dying resets the streak")
	_p.life.request_respawn("kr@test", _tick + 1, Vector3(0, 0.05, 0))
	await _step()
	await _step()
	_equip("", "")


func _trackstar_weapon_hooks() -> void:
	_equip("", TRACKSTAR)
	var t: TrackstarAbility = _p.slots.passive as TrackstarAbility
	_p.weapon.weapon_id = "shotgun"
	_check(absf(_p.weapon.shot_interval() - 1.0 / Weapons.of("shotgun").rps * t.reload) < 0.0001, "Trackstar: shotgun re-chambers x%.2f" % t.reload)
	_p.weapon.weapon_id = "sniper"
	_check(absf(_p.weapon.shot_interval() - 1.0 / Weapons.of("sniper").rps * t.sniper_reload) < 0.0001, "...sniper x%.2f" % t.sniper_reload)
	_p.weapon.weapon_id = "ar"
	_check(absf(_p.weapon.shot_interval() - 1.0 / Weapons.of("ar").rps) < 0.0001, "...the AR's fire rate is untouched")
	_check(absf(_p.weapon.reload_time() - Weapons.of("ar").reload * t.reload) < 0.0001, "...AR reloads x%.2f" % t.reload)
	_p.weapon.weapon_id = "sniper"
	_check(absf(_p.weapon.reload_time() - Weapons.of("sniper").reload * t.sniper_reload) < 0.0001, "...sniper reloads x%.2f" % t.sniper_reload)
	_p.weapon.weapon_id = "ar"
	_p.weapon.refill()
	_equip("", "")


## Every bonus lands once, even when netfox replays the ticks it landed on.
func _kill_bonus_applies_once_across_replays() -> void:
	_equip(WARP, KILLSTREAK)
	await _place(Vector3(0, 0.05, 0))
	_p.weapon.weapon_id = "ar"
	_p.weapon.refill()
	_p.slots.active_cd = 12.0
	for i: int in 5:
		_set_input(Vector2.ZERO, 0.0)
		await _step()
	var before: Dictionary = _snapshot()
	var from_tick: int = _tick
	_p.slots.request_kill_bonus("rp@test", _tick + 3)
	var first: Array[int] = []
	for i: int in 8:
		_set_input(Vector2.ZERO, 0.0)
		await _step()
		first.append(_p.slots.streak)
	_check(first[1] == 0 and first[2] == 1 and first[7] == 1, "Killstreak: the stack lands on its tick (%s)" % [first])
	_restore(before)
	_tick = from_tick
	var again: Array[int] = []
	for i: int in 8:
		_set_input(Vector2.ZERO, 0.0)
		await _step()
		again.append(_p.slots.streak)
	_check(again == first, "a replay from before it stacks it on the same tick, once (%s)" % [again])
	_p.slots.request_kill_bonus("rp@test", from_tick + 3)
	_set_input(Vector2.ZERO, 0.0)
	await _step()
	_check(_p.slots.streak == 1, "asking again with the same key adds nothing")
	_equip("", "")


# ---- Task 13: Hider, UAV, Magnet and Bubble, Grapple on players

## TagRush request_magnet: a teammate inside a Bubble can't be pulled (nothing happens, no cooldown).
func _magnet_refuses_a_bubbled_teammate() -> void:
	_equip(MAGNET, "")
	await _place(Vector3(-50, 0.05, 40))
	var mate := PLAYER_SCENE.instantiate() as Player
	add_child(mate)
	mate.global_position = Vector3(-50, 0.05, 20)
	mate.motor.spawn_freeze_left = 0.0
	_mate = mate
	for i: int in 5:
		_set_input(Vector2.ZERO, 0.0)
		await _step_both()
	mate.slots.bubble_t = 3.0
	var uses: int = _p.slots.active_use_count
	await _use_ability_both(0.03)
	for i: int in 40:
		_set_input(Vector2.ZERO, 0.0)
		await _step_both()
	_check(absf(mate.global_position.z - 20.0) < 0.3, "Magnet doesn't pull a teammate in a Bubble (z %.2f)" % mate.global_position.z)
	_check(_p.slots.active_use_count == uses and _p.slots.active_cd == 0.0, "...and isn't used up (cd %.2f)" % _p.slots.active_cd)
	mate.queue_free()


## Hider: invisible for `time`, then the cooldown; firing ends it early (inside the tick) and starts it too.
func _hider_lasts_and_firing_ends_it() -> void:
	_equip(HIDER, "")
	var h: HiderAbility = _p.slots.active as HiderAbility
	_check(h != null and is_equal_approx(h.time, 15.0) and is_equal_approx(h.cd, 11.0) 		and is_equal_approx(h.moving_opacity, 0.15) and is_equal_approx(h.still_opacity, 0.05), "Hider has TagRush's numbers")
	await _place(Vector3(0, 0.05, 0))
	_p.input.fire_held = false
	await _use_ability(Vector2.ZERO, 0.0)
	_check(absf(_p.slots.invis_t - h.time) < 0.05, "Hider: invisible for `time` (%.2f)" % _p.slots.invis_t)
	_check(_p.slots.active_cd == 0.0, "...no cooldown while hidden")
	for i: int in roundi(h.time * 60.0) + 3:
		_set_input(Vector2.ZERO, 0.0)
		await _step()
	_check(_p.slots.invis_t == 0.0, "it ends after `time`")
	_check(absf(_p.slots.active_cd - h.cd) < 0.1, "...then the cooldown starts (%.2f of %.0f)" % [_p.slots.active_cd, h.cd])
	_p.slots.active_cd = 0.0
	_p.weapon.refill()
	await _use_ability(Vector2.ZERO, 0.0)
	for i: int in 10:
		_set_input(Vector2.ZERO, 0.0)
		await _step()
	var shots: int = _p.weapon.shot_count
	_set_input(Vector2.ZERO, 0.0)
	_p.input.fire_held = true
	await _step()
	_p.input.fire_held = false
	_check(_p.weapon.shot_count == shots + 1, "(fired a shot)")
	_check(_p.slots.invis_t == 0.0, "firing ends invisibility")
	_check(absf(_p.slots.active_cd - h.cd) < 0.02, "...and starts the cooldown on that tick (%.2f)" % _p.slots.active_cd)


## UAV (keter, 2026-12-10): enemies show through walls for `duration` (5 s) from the use; the
## cooldown (15 s) starts when it ends.
func _uav_reveals_then_cools() -> void:
	_equip(UAV, "")
	var u: UavAbility = _p.slots.active as UavAbility
	_check(u != null and is_equal_approx(u.duration, 5.0) and is_equal_approx(u.cd, 15.0), "UAV: a 5 s reveal, a 15 s cooldown")
	await _place(Vector3(0, 0.05, 0))
	var waves: int = _p.slots.uav_pulse_count
	var uses: int = _p.slots.active_use_count
	var use_tick: int = _tick + 1
	await _use_ability(Vector2.ZERO, 0.0)
	_check(_p.slots.uav_t > u.duration - 0.05, "using it starts the reveal (%.2f s left)" % _p.slots.uav_t)
	_check(_p.slots.uav_pulse_count == waves + 1, "...and sends the HUD's one wave")
	var cd_tick: int = -1
	for i: int in roundi(u.duration * 60.0) + 30:
		if cd_tick < 0 and _p.slots.active_cd > 0.0:
			cd_tick = _tick
		if i == 10:
			_p.input.ability_pressed = true  # pressing again while it runs does nothing
			await _step()
			continue
		_set_input(Vector2.ZERO, 0.0)
		await _step()
	_check(_p.slots.active_use_count == uses + 1, "pressing again while it runs does nothing")
	_check(cd_tick > 0 and absi(cd_tick - use_tick - roundi(u.duration * 60.0)) <= 2, "the cooldown starts when the 5 s are up (after %d ticks)" % (cd_tick - use_tick))
	_check(_p.slots.uav_t == 0.0, "...and the reveal is over")
	_check(absf(_p.slots.active_cd - (u.cd - (_tick - cd_tick) / 60.0)) < 0.05, "...for `cd` (%.2f)" % _p.slots.active_cd)


## The hook latches onto a player and its end point follows them (TagRush _grapple_target).
func _grapple_hooks_a_player() -> void:
	_equip(GRAPPLE, "")
	await _place(Vector3(-50, 0.05, 40))
	var mate := PLAYER_SCENE.instantiate() as Player
	mate.get_node(^"PlayerInput").set_multiplayer_authority(7)
	add_child(mate)
	mate.global_position = Vector3(-50, 0.05, 25)
	mate.motor.spawn_freeze_left = 0.0
	_mate = mate
	for i: int in 3:
		_set_input(Vector2.ZERO, 0.0)
		await _step_both()
	var eye_y: float = 0.05 + _p.motor.tuning.eye_stand
	await _use_ability_both(atan2(0.05 + 1.0 - eye_y, 15.0))
	var hooked: bool = false
	for i: int in 20:
		_set_input(Vector2.ZERO, 0.0)
		_p.input.ability_held = true
		await _step_both()
		if _p.slots.grapple_state == AbilitySlots.GrappleState.ATTACHED:
			hooked = true
			break
	_check(hooked and _p.slots.grapple_target == 7, "the hook latches onto a player (target %d)" % _p.slots.grapple_target)
	var off: Vector3 = _p.slots.grapple_point - mate.global_position
	mate.global_position += Vector3(2, 0, 0)
	_set_input(Vector2.ZERO, 0.0)
	_p.input.ability_held = true
	await _step_both()
	var follow: float = (_p.slots.grapple_point - mate.global_position - off).length()
	_check(not hooked or _p.slots.grapple_state != AbilitySlots.GrappleState.ATTACHED or follow < 0.01, "...and follows them as they move (%.3f m off)" % follow)
	mate.life.alive = false
	_set_input(Vector2.ZERO, 0.0)
	_p.input.ability_held = true
	await _step_both()
	_check(_p.slots.grapple_state == AbilitySlots.GrappleState.NONE, "...and lets go when they die")
	mate.queue_free()


## Dies on the next tick, stays dead `ticks`, then respawns where it is; returns active_cd at death.
func _die_and_respawn(ticks: int) -> float:
	_p.life.request_death("death@t%d" % (_tick + 1), _tick + 1)
	_set_input(Vector2.ZERO, 0.0)
	await _step()
	var at_death: float = _p.slots.active_cd
	for i: int in ticks:
		await _step()
	_p.life.request_respawn("respawn@t%d" % (_tick + 1), _tick + 1, _p.global_position)
	await _step()
	return at_death


## TagRush Addons.is_support: UAV, Magnet and Interlink keep their cooldown through death (it only
## counts down while alive); other actives come back ready.
func _support_cooldowns_survive_death() -> void:
	for path: String in [MAGNET, INTERLINK, UAV]:
		_equip(path, "")
		await _place(Vector3(0, 0.05, 0))
		_p.slots.active_cd = 7.0
		for i: int in 30:
			_set_input(Vector2.ZERO, 0.0)
			await _step()
		var at_death: float = await _die_and_respawn(120)
		var name: String = _p.slots.active.display_name
		_check(_p.slots.active.is_support(), "%s is a Support ability" % name)
		_check(absf(at_death - 6.5) < 0.02 and absf(_p.slots.active_cd - (at_death - 1.0 / 60.0)) < 0.02,
			"%s: the cooldown left at death is still there after respawning, nothing counted while dead (%.2f -> %.2f)" % [name, at_death, _p.slots.active_cd])
	# UAV dying mid-pulses: the pulses stop and the cooldown starts (TagRush set_alive)
	_equip(UAV, "")
	var u: UavAbility = _p.slots.active as UavAbility
	await _place(Vector3(0, 0.05, 0))
	await _use_ability(Vector2.ZERO, 0.0)
	var cd: float = await _die_and_respawn(30)
	_check(absf(cd - u.cd) < 0.02 and _p.slots.uav_t == 0.0, "UAV: dying mid-reveal ends it and starts the cooldown (%.2f)" % cd)
	_check(absf(_p.slots.active_cd - (u.cd - 1.0 / 60.0)) < 0.02, "...which survives the respawn (%.2f)" % _p.slots.active_cd)
	# not Support: back ready
	_equip(GRAPPLE, "")
	await _place(Vector3(0, 0.05, 0))
	_p.slots.active_cd = 5.0
	await _die_and_respawn(30)
	_check(not _p.slots.active.is_support() and _p.slots.active_cd == 0.0, "Grapple isn't Support: it comes back ready (%.2f)" % _p.slots.active_cd)
