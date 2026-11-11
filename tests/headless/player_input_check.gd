extends Node
## PlayerInput: presses latched between ticks, toggle crouch, mouse look. Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/player_input_check.tscn

var _failed: int = 0


func _check(ok: bool, what: String) -> void:
	print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _fresh() -> PlayerInput:
	var p := PlayerInput.new()
	add_child(p)
	return p


func _ready() -> void:
	test_press_latched_once()
	test_held_survives_gather()
	test_move_copied_on_gather()
	test_toggle_crouch_flips_held()
	test_jump_clears_crouch_toggle()
	test_camera_yaw_updates_per_frame()
	test_pitch_clamped()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


## Pressed and released between two ticks: still exactly one jump.
func test_press_latched_once() -> void:
	var p := _fresh()
	p._latch(true, false, false, false, Vector2.ZERO)
	p._latch(false, false, false, false, Vector2.ZERO)
	p.gather()
	_check(p.jump_pressed and not p.jump_held, "press between ticks reaches the tick")
	p.clear_presses()
	p.gather()
	_check(not p.jump_pressed, "press is used once")


func test_held_survives_gather() -> void:
	var p := _fresh()
	p._latch(true, false, false, true, Vector2.ZERO)
	p.gather()
	p.clear_presses()
	p._latch(true, false, false, true, Vector2.ZERO)
	p.gather()
	_check(p.jump_held and p.ability_held, "held keys stay held")
	_check(not p.jump_pressed and not p.ability_pressed, "holding is not a new press")


func test_move_copied_on_gather() -> void:
	var p := _fresh()
	p._latch(false, false, false, false, Vector2(0.5, -1.0))
	_check(p.move == Vector2.ZERO, "move waits for the tick")
	p.gather()
	_check(p.move == Vector2(0.5, -1.0), "move copied on gather")


func test_toggle_crouch_flips_held() -> void:
	var p := _fresh()
	p.toggle_crouch = true
	p._latch(false, true, false, false, Vector2.ZERO)
	p._latch(false, false, false, false, Vector2.ZERO)
	p.gather()
	_check(p.crouch_held and p.crouch_pressed, "first tap crouches")
	p.clear_presses()
	p.gather()
	_check(p.crouch_held, "stays crouched after letting go")
	p._latch(false, false, true, false, Vector2.ZERO)
	p._latch(false, false, false, false, Vector2.ZERO)
	p.gather()
	_check(not p.crouch_held and p.crouch_only_pressed, "crouch-only tap toggles back")


## TagRush: jumping out of a toggled crouch stands you up and clears the toggle.
func test_jump_clears_crouch_toggle() -> void:
	var p := _fresh()
	p.toggle_crouch = true
	p._latch(false, true, false, false, Vector2.ZERO)
	p._latch(false, false, false, false, Vector2.ZERO)
	p.gather()
	p.clear_presses()
	p._latch(true, false, false, false, Vector2.ZERO)
	p.gather()
	_check(not p.crouch_held, "jump clears the crouch toggle")


func test_camera_yaw_updates_per_frame() -> void:
	var p := _fresh()
	p.mouse_sensitivity = 0.01
	p.add_look(Vector2(10, 0))
	_check(absf(p.yaw - (-0.1)) < 0.0001, "yaw turns at once, without a tick (got %f)" % p.yaw)


func test_pitch_clamped() -> void:
	var p := _fresh()
	p.mouse_sensitivity = 0.01
	p.add_look(Vector2(0, -100000))
	_check(absf(p.pitch - PI * 0.5) < 0.0001, "pitch clamped up (got %f)" % p.pitch)
	p.add_look(Vector2(0, 100000))
	_check(absf(p.pitch + PI * 0.5) < 0.0001, "pitch clamped down (got %f)" % p.pitch)
