extends MoveTestBase
## AbilitySlots and the movement abilities, with TagRush's numbers. Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/ability_check.tscn

const DOUBLE_JUMP: String = "res://abilities/passive/double_jump.tres"
const WALLHUGGER: String = "res://abilities/passive/wallhugger.tres"
const AERODYNAMIC: String = "res://abilities/passive/aerodynamic.tres"
const UNSTOPPABLE: String = "res://abilities/passive/unstoppable.tres"
const MOONWALKER: String = "res://abilities/passive/moonwalker.tres"
const TRACKSTAR: String = "res://abilities/passive/trackstar.tres"
const ROCKET_JUMP: String = "res://abilities/active/rocket_jump.tres"
const GRAPPLE: String = "res://abilities/active/grapple.tres"
const WARP: String = "res://abilities/active/warp.tres"
const MAGNET: String = "res://abilities/active/magnet.tres"
const PHANTOM: String = "res://abilities/active/phantom.tres"
const BUBBLE: String = "res://abilities/active/bubble.tres"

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
	await _warp_moves_once()
	await _warp_stops_at_walls()
	await _phantom_walks_through_walls()
	await _phantom_drops_through_floor()
	await _magnet_pulls_teammate()
	await _replay_through_phantom_matches()
	await _magnet_pull_survives_replays()
	await _bubble_lasts_then_cools()
	await _bubble_break_request_once()
	_finish()


## Presses the ability key for one tick.
func _use_ability(move: Vector2, yaw: float, pitch: float = 0.0) -> void:
	_set_input(move, yaw)
	_p.input.pitch = pitch
	_p.input.ability_pressed = true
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
		await _step()
	_check(_p.slots.grapple_state == AbilitySlots.GrappleState.NONE, "a miss reels back in")
	_check(_p.slots.active_cd > 0.4 and _p.slots.active_cd <= 1.0, "only the short miss cooldown (%.2f)" % _p.slots.active_cd)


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
	_check(absf(_hspeed() - 30.0) < 0.01, "speed cap 30 without it (%.2f)" % _hspeed())
	_equip("", UNSTOPPABLE)
	await _place(Vector3(-60, 40, 70), Vector3(0, 0, -50))
	_set_input(Vector2.ZERO, 0.0)
	await _step()
	_check(absf(_hspeed() - 40.0) < 0.01, "speed cap 40 with Unstoppable (%.2f)" % _hspeed())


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
