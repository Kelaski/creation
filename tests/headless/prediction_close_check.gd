extends Node
## Whether a server state counts as matching a joiner's prediction (PackedState.close,
## Player.value_close): the same within a hair is a match, anything a player could notice is not
## (docs/decisions/2026-12-09-netcode-audit.md). Exits 0 on a pass:
##   tests/tools/run_headless.sh prediction_close_check

var _failed: int = 0
var _made: Array[Motor] = []


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _motor() -> Motor:
	var m := Motor.new()
	m.coyote = 0.25
	m.jump_count = 3
	m.contact_wall = true
	m.contact_wall_normal = Vector3(1.0, 0.0, 0.0)
	m.wall_normal = Vector3(-0.048176, 0.0, -0.998839)
	_made.append(m)
	return m


func _ready() -> void:
	var a := _motor()
	var base: PackedByteArray = a.net_state
	var net: PackedState = Motor._NET
	_check(net.close(a, base, base), "the same bytes are close")

	var b := _motor()
	b.coyote = 0.25 + 0.00001
	b.wall_normal = Vector3(-0.048177, 0.0, -0.998839)
	_check(base != b.net_state and net.close(a, base, b.net_state), "floats and vectors a hair apart are close")

	b = _motor()
	b.contact_wall_normal = Vector3(1.0, 0.0, -0.0)
	_check(net.close(a, base, b.net_state), "-0.0 against 0.0 is close")

	b = _motor()
	b.coyote = 0.0
	a.coyote = 0.0000001
	_check(net.close(a, a.net_state, b.net_state), "a zero (left out of the bytes) against almost zero is close")
	a.coyote = 0.25

	b = _motor()
	b.coyote = 0.26
	_check(not net.close(a, base, b.net_state), "a timer 10 ms apart is not close")

	b = _motor()
	b.jump_count = 4
	_check(not net.close(a, base, b.net_state), "a counter one apart is not close")

	b = _motor()
	b.contact_wall = false
	_check(not net.close(a, base, b.net_state), "a flag that differs is not close")

	b = _motor()
	b.contact_wall_normal = Vector3(0.0, 0.0, 1.0)
	_check(not net.close(a, base, b.net_state), "another wall normal is not close")

	_check(not net.close(a, base, null) and not net.close(a, PackedByteArray([1]), base), "null and short data are not close")

	var t := Transform3D(Basis.from_euler(Vector3(0.0, 0.7, 0.0)), Vector3(4.0, 1.0, -9.0))
	var near := Transform3D(Basis.from_euler(Vector3(0.0, 0.7, 0.0)), Vector3(4.0, 1.0, -9.0002))
	var far := Transform3D(Basis.from_euler(Vector3(0.0, 0.7, 0.0)), Vector3(4.0, 1.0, -9.01))
	var turned := Transform3D(Basis.from_euler(Vector3(0.0, 0.72, 0.0)), Vector3(4.0, 1.0, -9.0))
	_check(Player.value_close(t, near), "a place 0.2 mm away is close")
	_check(not Player.value_close(t, far), "a place 1 cm away is not")
	_check(not Player.value_close(t, turned), "another facing is not")
	_check(Player.value_close(Vector3(0.0, 0.0, -5.428905), Vector3(-0.0, 0.0, -5.428906)), "a velocity a hair apart is close")
	_check(not Player.value_close(Vector3(0.0, 0.0, -5.4), Vector3(0.0, -0.125, -5.4)), "a velocity 0.125 m/s apart is not")
	_check(not Player.value_close(Vector3.ZERO, null) and Player.value_close(7, 7) and not Player.value_close(7, 8), "other values: equal or not")
	for m: Motor in _made:
		m.free()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)
