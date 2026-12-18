extends MoveTestBase
## Blood in the air is flown by the GPU (combat/blood_drops.gdshader), the script only looking ahead for
## where it lands: each drop must still land where and when one moved every tick would, and a fight's worth
## of them must cost little.
##   tests/tools/run_headless.sh blood_drops_check

const COUNT: int = 60

var _gore: Gore


func _ready() -> void:
	await _setup()
	_gore = Gore.new()
	add_child(_gore)
	_gore.set_physics_process(false)
	_gore.max_splats = 1000
	for i: int in 5:
		await get_tree().physics_frame
	_lands()
	_goes_away()
	_turns_white()
	_costs()
	_finish()


func _throw(rng: RandomNumberGenerator) -> Array[Vector3]:
	var dir := Vector3(rng.randfn(), absf(rng.randfn()), rng.randfn()).normalized()
	return [Vector3(50, 1.2, 80), dir * rng.randf_range(2.0, 9.0)]


## Where and when a drop moved tick by tick comes down: [place, s], or [] if it never does.
func _tick_by_tick(at: Vector3, v: Vector3) -> Array:
	var space: PhysicsDirectSpaceState3D = _gore.get_world_3d().direct_space_state
	var fine: float = DT / 4.0
	for i: int in int(Gore.DROP_LIFE / fine):
		var to: Vector3 = at + v * fine + Vector3.DOWN * (0.5 * Gore.GRAVITY * fine * fine)
		v.y -= Gore.GRAVITY * fine
		var hit: Dictionary = _gore._ray(space, at, to)
		if not hit.is_empty():
			return [hit.position, (i + 1) * fine]
		at = to
	return []


func _lands() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 3
	var off: float = 0.0
	var late: float = 0.0
	var wrong: int = 0
	var landed: int = 0
	for n: int in COUNT:
		var shot: Array[Vector3] = _throw(rng)
		var want: Array = _tick_by_tick(shot[0], shot[1])
		_gore._drops.clear()
		_gore._splats.clear()
		for pad: int in n % 9:  # its turn to look ahead differs
			_gore._drip(shot[0], Vector3.UP * 20.0, 0.05, false)
		_gore._drip(shot[0], shot[1], 0.05, true)
		var t: float = 0.0
		while _gore.splat_count() == 0 and t < Gore.DROP_LIFE:
			_gore._physics_process(DT)
			t += DT
		if want.is_empty() != (_gore.splat_count() == 0):
			wrong += 1
		elif not want.is_empty():
			landed += 1
			off = maxf(off, ((_gore._splats[0][0] as Decal).global_position - (want[0] as Vector3)).length())
			late = maxf(late, absf(t - float(want[1])))
	_check(wrong == 0 and landed > COUNT / 2, "a drop lands when one moved every tick does (%d of %d landed, %d differ)" % [landed, COUNT, wrong])
	_check(off < 0.06, "in the same place (%.1f cm off at most)" % (off * 100.0))
	_check(late < 0.04, "at the same time (%.0f ms off at most)" % (late * 1000.0))


func _goes_away() -> void:
	_gore._drops.clear()
	for i: int in 40:
		_gore._drip(Vector3(50, 1.2, 80), Vector3(0.0, 60.0 + i, 0.0), 0.05, true)
	for i: int in ceili(Gore.DROP_LIFE / DT) + Gore.DROP_STEPS + 1:
		_gore._physics_process(DT)
	_check(_gore.drop_count() == 0 and _gore._cloud.multimesh.visible_instance_count == 0, "what never lands is gone in time (%d left)" % _gore.drop_count())


func _turns_white() -> void:
	GameSettings.censor_blood = true
	_gore._physics_process(DT)
	_check((_gore._drop_look.get_shader_parameter(&"color") as Color).is_equal_approx(Gore.CENSORED), "censored, the drops turn white")
	GameSettings.censor_blood = false
	_gore._physics_process(DT)
	_check((_gore._drop_look.get_shader_parameter(&"color") as Color).is_equal_approx(Gore.BLOOD), "and red again")


func _costs() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 4
	_gore._drops.clear()
	for i: int in _gore.max_drops:
		_gore._drip(Vector3(50, 1.2, 80), _throw(rng)[1] + Vector3.UP * 6.0, 0.05, false)
	var from: int = Time.get_ticks_usec()
	for i: int in 30:
		_gore._physics_process(DT)
	var us: float = (Time.get_ticks_usec() - from) / 30.0
	_check(_gore.drop_count() > 200 and us < 700.0, "%d drops in the air cost %.0f us a tick" % [_gore.drop_count(), us])
