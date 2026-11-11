extends MoveTestBase
## Motor: TagRush's movement, checked in the test arena. Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/movement_check.tscn


func _ready() -> void:
	await _setup()
	await _sprint_top_speed()
	await _bhop_keeps_speed()
	await _air_strafe_gains()
	await _slide_boost_once()
	await _wallrun_starts_and_sinks()
	await _wall_jump_fatigue()
	await _mantle_onto_1_6m()
	await _bounce_pad_double_height()
	await _crouch_under_ceiling_stays_crouched()
	await _oob_reset()
	await _replay_matches()
	await _replay_matches_wallrun()
	await _spawn_freeze_ignores_input()
	await _invalid_state_is_not_simulated()
	_finish()


func _sprint_top_speed() -> void:
	await _place(Vector3(0, 0.05, 40))
	for i: int in 90:
		_set_input(Vector2(0, -1), 0.0)
		await _step()
	_check(absf(_hspeed() - 7.4) <= 0.05, "sprint_top_speed (%.3f)" % _hspeed())


func _bhop_keeps_speed() -> void:
	await _place(Vector3(0, 0.05, 70), Vector3(0, 0, -12))
	var hops_start: int = _p.motor.jump_count
	for i: int in 240:
		_set_input(Vector2(0, -1), 0.0, true, true)
		await _step()
	var hops: int = _p.motor.jump_count - hops_start
	_check(hops >= 5, "bhop: hopped %d times" % hops)
	_check(_hspeed() >= 11.5, "bhop_keeps_speed (%.3f)" % _hspeed())


func _air_strafe_gains() -> void:
	await _place(Vector3(-60, 40, 70), Vector3(0, 0, -9))
	var yaw: float = 0.0
	var peak: float = 0.0
	for i: int in 60:
		yaw -= 2.0 * DT  # turning right with the mouse...
		_set_input(Vector2(1, 0), yaw)  # ...while strafing right
		await _step()
		peak = maxf(peak, _hspeed())
	_check(_hspeed() > 9.2, "air_strafe_gains (%.3f)" % _hspeed())
	_check(peak <= 17.0001, "air strafing stays under 17 m/s (%.3f)" % peak)


func _slide_boost_once() -> void:
	await _place(Vector3(-40, 0.05, 70))
	for i: int in 60:
		_set_input(Vector2(0, -1), 0.0)
		await _step()
	var peak: float = 0.0
	for i: int in 5:
		_set_input(Vector2(0, -1), 0.0, false, false, true, i == 0)
		await _step()
		peak = maxf(peak, _hspeed())
	_check(_p.motor.sliding, "slide started")
	_check(peak >= 10.8 and peak <= 11.05, "slide boost to about 11 m/s (%.3f)" % peak)
	for i: int in 45:
		_set_input(Vector2(0, -1), 0.0)
		await _step()
	var peak2: float = 0.0
	for i: int in 5:
		_set_input(Vector2(0, -1), 0.0, false, false, true, i == 0)
		await _step()
		peak2 = maxf(peak2, _hspeed())
	_check(_p.motor.sliding, "second slide started")
	_check(peak2 <= 7.5, "no second boost within 2 s (%.3f)" % peak2)


func _wallrun_starts_and_sinks() -> void:
	await _place(Vector3(5.4, 2.0, -1), Vector3(0, 2, -8))
	var started_at: int = -1
	var peak: float = 0.0
	var start_tick: int = _tick
	for i: int in 130:
		_set_input(Vector2(0, -1), 0.0)
		await _step()
		if _p.motor.wallrunning:
			if started_at < 0:
				started_at = _tick - start_tick
			peak = maxf(peak, _hspeed())
	_check(started_at >= 0 and started_at <= 10, "wallrun starts (tick %d)" % started_at)
	_check(peak >= 10.0 and peak <= 10.6, "wallrun speeds up towards 10.5 (%.3f)" % peak)
	_check(not _p.motor.wallrunning, "wallrun ends within 1.75 s")


## As TagRush's test: one tall wall on your right, W and D held, jump pressed whenever you're on
## the wall, and the fall held to 4 m/s so the test doesn't run out of wall.
func _wall_jump_fatigue() -> void:
	await _place(Vector3(-20.9, 25, -5), Vector3(0, 2, -9))
	var outs: Array[float] = []
	var last: int = 0
	for i: int in 300:
		_set_input(Vector2(1, -1), 0.0, _p.motor.wallrunning, true)
		_p.velocity.y = maxf(_p.velocity.y, -4.0)
		await _step()
		if _p.motor.wall_jumps > last:
			last = _p.motor.wall_jumps
			outs.append(absf(_p.motor.hvel.x))
		if outs.size() >= 5:
			break
	_check(outs.size() >= 5, "five wall kicks off one wall (%d)" % outs.size())
	if outs.size() >= 5:
		_check(absf(outs[0] - 6.0) <= 0.05, "first kick out at 6.0 (%.3f)" % outs[0])
		_check(absf(outs[4] - 6.0 * 0.5625) <= 0.05, "fifth kick out at 6.0 x 0.75^2 (%.3f)" % outs[4])


func _mantle_onto_1_6m() -> void:
	await _place(Vector3(20, 0.05, -6.5))
	var started: bool = false
	var on_top_at: int = -1
	for i: int in 90:
		_set_input(Vector2(0, -1), 0.0, i == 0, true)
		await _step()
		started = started or _p.motor.mantle_t > 0.0
		if on_top_at < 0 and _p.is_on_floor() and _p.global_position.y >= 1.55 and _p.global_position.z < -8.2:
			on_top_at = i
	_check(started, "mantle started")
	_check(on_top_at >= 0 and on_top_at <= 60, "mantle_onto_1_6m: standing on top by tick %d" % on_top_at)


func _bounce_pad_double_height() -> void:
	await _place(Vector3(-10, 3, 10))
	var before: int = _p.motor.bounce_count
	var vy: float = 0.0
	for i: int in 60:
		_set_input(Vector2.ZERO, 0.0)
		await _step()
		if _p.motor.bounce_count > before:
			vy = _p.velocity.y
			break
	_check(absf(vy - 6.4 * 1.4142) <= 0.01, "bounce_pad_double_height (vy %.3f)" % vy)


func _crouch_under_ceiling_stays_crouched() -> void:
	await _place(Vector3(10, 0.05, 20))
	for i: int in 20:
		_set_input(Vector2.ZERO, 0.0, false, false, true, i == 0)
		await _step()
	for i: int in 20:
		_set_input(Vector2.ZERO, 0.0)
		await _step()
	_check(_p.motor.crouching, "still crouched under the low ceiling")
	_check(_p.global_position.y < 0.2, "not pushed up into it (y %.2f)" % _p.global_position.y)


func _oob_reset() -> void:
	await _place(Vector3(150, -24, 0))
	var reset: bool = false
	for i: int in 60:
		var was_low: bool = _p.global_position.y < -20.0
		_set_input(Vector2.ZERO, 0.0)
		await _step()
		if was_low and _p.global_position.y > 1.9:
			reset = _p.velocity == Vector3.ZERO and is_equal_approx(_p.global_position.y, 2.0)
			break
	_check(reset, "oob_reset to y = 2 with no velocity")


## What netfox does on a correction: put a saved state back and run the same inputs again. The
## replay must end exactly where the first run did, across a landing (floor contact is part of
## the saved state, not left over from a later move).
func _replay_matches() -> void:
	await _place(Vector3(-30, 1.5, 40), Vector3(0, 0, -6))
	var props: Array[String] = []
	for prop: String in Motor.STATE_PROPS:
		props.append(prop)
	var saved_xform: Transform3D = _p.global_transform
	var saved_vel: Vector3 = _p.velocity
	var saved: Dictionary = {}
	for prop: String in props:
		saved[prop] = _p.motor.get(prop)
	var first: Array[Vector3] = []
	for i: int in 40:
		_set_input(Vector2(0, -1), 0.0)
		await _step()
		first.append(_p.global_position)
	_check(_p.is_on_floor(), "replay run ends standing (so the restored air state is a real test)")
	_p.global_transform = saved_xform
	_p.velocity = saved_vel
	for prop: String in props:
		_p.motor.set(prop, saved[prop])
	var worst: float = 0.0
	for i: int in 40:
		_set_input(Vector2(0, -1), 0.0)
		await _step()
		worst = maxf(worst, _p.global_position.distance_to(first[i]))
	_check(worst < 0.0001, "replay_matches: a replayed landing ends where it did (%.4f m)" % worst)


## Same, through a sprint beside the long wall, a jump into a wall run and a kick off it, with the
## saved state put back at several points (netfox replays from wherever the host's state is).
func _replay_matches_wallrun() -> void:
	var inputs: Array = []
	for i: int in 120:
		inputs.append([Vector2(0, -1), i == 50 or i == 100])
	for restore_at: int in [45, 55, 60, 98, 102]:
		await _place(Vector3(5.4, 0.05, 5))
		var first: Array[Vector3] = []
		var saved: Dictionary = {}
		var saved_xform: Transform3D
		var saved_vel: Vector3
		for i: int in 120:
			if i == restore_at:
				saved_xform = _p.global_transform
				saved_vel = _p.velocity
				for prop: String in Motor.STATE_PROPS:
					saved[prop] = _p.motor.get(prop)
			_set_input(inputs[i][0], 0.0, inputs[i][1], inputs[i][1])
			await _step()
			first.append(_p.global_position)
		_p.global_transform = saved_xform
		_p.velocity = saved_vel
		for prop: String in Motor.STATE_PROPS:
			_p.motor.set(prop, saved[prop])
		var worst: float = 0.0
		for i: int in range(restore_at, 120):
			_set_input(inputs[i][0], 0.0, inputs[i][1], inputs[i][1])
			await _step()
			worst = maxf(worst, _p.global_position.distance_to(first[i]))
		_check(worst < 0.0001, "replay from tick %d through a wall run matches (%.4f m)" % [restore_at, worst])


## Just after spawning, movement keys do nothing for spawn_freeze seconds (0.5), then work.
func _spawn_freeze_ignores_input() -> void:
	await _place(Vector3(0, 0.05, 40))
	_p.motor.spawn_freeze_left = 0.5
	for i: int in 25:
		_set_input(Vector2(0, -1), 0.0, i == 5)
		await _step()
	_check(_hspeed() < 0.01 and _p.motor.jump_count == 0, "spawn freeze: no moving or jumping (%.3f m/s)" % _hspeed())
	for i: int in 20:
		_set_input(Vector2(0, -1), 0.0)
		await _step()
	_check(_hspeed() > 5.0, "moves once the freeze is over (%.3f m/s)" % _hspeed())


## A state from netfox with nothing in it (it decodes to valid = false) isn't simulated, and the
## player keeps the last good transform instead of jumping to the origin.
func _invalid_state_is_not_simulated() -> void:
	await _place(Vector3(0, 0.05, 40))
	for i: int in 5:
		_set_input(Vector2(0, -1), 0.0)
		await _step()
	var good: Vector3 = _p.global_position
	_p.global_transform = Transform3D()  # what an empty state restores
	_p.motor.valid = false
	_set_input(Vector2(0, -1), 0.0)
	await _step()
	_check(_p.global_position.distance_to(good) < 0.0001, "keeps the last good position (%s)" % _p.global_position)
