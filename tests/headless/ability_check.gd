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
	_finish()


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
