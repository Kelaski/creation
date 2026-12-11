extends MoveTestBase
## Manual wall runs (decision 2026-12-11-manual-wallrun): with the setting on (sent with each
## tick's input as wallrun_manual), a wall run only starts while A or D is held into the wall.
## Off, walls grab you as before. Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/manual_wallrun_check.tscn


func _ready() -> void:
	await _setup()
	# The test arena's wall on your right (+x) when facing -z: D is into it, A away from it.
	_check(await _runs(false, Vector2(0, -1)), "off: forward alone starts a wall run, as before")
	_check(await _runs(false, Vector2(1, -1)), "off: forward + D starts a wall run")
	_check(not await _runs(true, Vector2(0, -1)), "on: forward alone doesn't start a wall run")
	_check(not await _runs(true, Vector2(-1, -1)), "on: A, away from the wall, doesn't start one")
	_check(not await _runs(true, Vector2.ZERO), "on: no keys doesn't start one")
	_check(await _runs(true, Vector2(1, -1)), "on: forward + D into the wall starts a wall run")
	_check(await _runs(true, Vector2(1, 0)), "on: D alone into the wall starts a wall run")
	_check(await _keeps_running(), "on: a run goes on after D is let go (forward still held)")
	_finish()


## Jumps along the wall for 0.5 s with `move` held: did a wall run start?
func _runs(manual: bool, move: Vector2) -> bool:
	await _place(Vector3(5.4, 2.0, -1), Vector3(0, 2, -8))
	for i: int in 30:
		_set_input(move, 0.0)
		_p.input.wallrun_manual = manual
		await _step()
		if _p.motor.wallrunning:
			return true
	return false


## Starts a manual run with forward + D, then holds forward alone for 0.25 s: still running?
func _keeps_running() -> bool:
	await _place(Vector3(5.4, 2.0, -1), Vector3(0, 2, -8))
	var started: bool = false
	for i: int in 30:
		_set_input(Vector2(0, -1) if started else Vector2(1, -1), 0.0)
		_p.input.wallrun_manual = true
		await _step()
		if _p.motor.wallrunning and not started:
			started = true
			for j: int in 15:
				_set_input(Vector2(0, -1), 0.0)
				_p.input.wallrun_manual = true
				await _step()
			return _p.motor.wallrunning
	return false
