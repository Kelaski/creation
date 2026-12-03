extends Node
## The netfox patches behind RollbackSynchronizer.replay_only_on_mismatch (docs/decisions/
## 2026-12-02-tickrate-128.md): a state that matches the prediction raises no mismatch, one that
## differs (or has no prediction) does; a newest state is carried over the copies after it, up to a
## tick this game changed.
##   godot --headless --path . res://tests/headless/replay_skip_check.tscn

var _failed: int = 0


func _check(ok: bool, what: String) -> void:
	if not ok:
		_failed += 1
		print("FAIL ", what)
	elif OS.get_environment("CHECK_VERBOSE") != "":
		print("PASS ", what)


func _snap(x: float) -> _PropertySnapshot:
	return _PropertySnapshot.new({":transform": Transform3D(Basis(), Vector3(x, 0, 0)), ":velocity": Vector3.ZERO})


func _ready() -> void:
	var tx := _RollbackHistoryTransmitter.new()
	tx._state_history = _PropertyHistoryBuffer.new()
	tx.take_state_mismatch()  # starts true: nothing predicted yet
	_check(not tx.take_state_mismatch(), "cleared once taken")
	tx._check_prediction(_snap(1.0), _snap(1.0))
	_check(not tx.take_state_mismatch(), "a state equal to the prediction: no mismatch")
	tx._check_prediction(_snap(1.0), _snap(1.000001))
	_check(tx.take_state_mismatch(), "a state off by a hair: mismatch")
	tx._check_prediction(null, _snap(1.0))
	_check(tx.take_state_mismatch(), "no prediction for the tick: mismatch")

	# ticks 10..15: 10 the old state, 11-13 copies of it, 14 changed here (a door opened), 15 a copy of 14
	var h: _PropertyHistoryBuffer = tx._state_history
	var old := _snap(0.0)
	for t: int in range(10, 14):
		h.set_snapshot(t, old)
	h.set_snapshot(14, _snap(5.0))
	h.set_snapshot(15, h.get_snapshot(14))
	var fresh := _snap(2.0)
	h.set_snapshot(10, fresh)
	tx._carry_forward(10, old, fresh, 15)
	_check(h.get_snapshot(11).equals(fresh) and h.get_snapshot(13).equals(fresh), "copies after the new state now carry it")
	_check(h.get_snapshot(14).equals(_snap(5.0)) and h.get_snapshot(15).equals(_snap(5.0)), "the tick changed here and after it are kept")
	h.set_snapshot(20, old)
	h.set_snapshot(21, old)
	h.set_snapshot(22, old)
	tx._carry_forward(20, old, fresh, 21)
	_check(h.get_snapshot(21).equals(fresh) and h.get_snapshot(22).equals(old), "nothing past `until` (the current tick)")
	tx.free()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(0 if _failed == 0 else 1)
