extends Node
## PlayerInput: presses latched between ticks, toggle crouch, mouse look. Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/player_input_check.tscn

var _failed: int = 0


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):  # PASS lines only on request: printing is slow
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _fresh() -> PlayerInput:
	var p := PlayerInput.new()
	add_child(p)
	return p


func _ready() -> void:
	test_press_latched_once()
	test_press_used_by_one_tick_only()
	test_held_survives_gather()
	test_move_copied_on_gather()
	test_toggle_crouch_flips_held()
	test_jump_clears_crouch_toggle()
	test_camera_yaw_updates_per_frame()
	test_default_sensitivity_matches_tagrush()
	test_pitch_clamped()
	test_fire_press_and_release_in_one_tick()
	test_fire_press_goes_to_first_tick_only()
	test_ads_reload_and_held()
	test_no_fire_without_captured_mouse()
	test_recapture_click_is_swallowed()
	test_view_tick_is_gathered_tick_on_host()
	test_shown_tick_follows_newest_state()
	test_shown_tick_follows_last_received()
	test_shown_tick_not_past_now()
	test_shown_view_interpolates()
	test_joiner_view_is_shown_view()
	test_ticks_only_in_the_tree()
	test_mouse_strafe_turn()
	test_net_input_round_trip()
	test_net_input_is_compact()
	test_net_input_rejects_other_data()
	await test_wheel_binding_presses()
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


## netfox runs two (or more) ticks in a frame below 60 fps and gathers before each: a press
## must reach only the first of them.
func test_press_used_by_one_tick_only() -> void:
	var p := _fresh()
	p._latch(true, true, false, true, Vector2.ZERO)
	p.gather()
	_check(p.jump_pressed and p.crouch_pressed and p.ability_pressed, "first tick of the frame gets the presses")
	p.gather()
	_check(not p.jump_pressed and not p.crouch_pressed and not p.ability_pressed, "second tick in the same frame doesn't")
	_check(p.jump_held and p.crouch_held and p.ability_held, "held keys still held on the second tick")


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
	p.mouse_sensitivity = 1.0
	p.add_look(Vector2(10, 0))
	_check(absf(p.yaw - deg_to_rad(-10.0)) < 0.0001, "yaw turns at once, without a tick (got %f)" % p.yaw)


## TagRush: 0.10 degrees per pixel by default (Settings "sensitivity").
func test_default_sensitivity_matches_tagrush() -> void:
	var p := _fresh()
	p.add_look(Vector2(100, 0))
	_check(absf(p.yaw - deg_to_rad(-10.0)) < 0.0001, "100 px turns 10 degrees (got %.3f deg)" % rad_to_deg(p.yaw))


func test_pitch_clamped() -> void:
	var p := _fresh()
	p.mouse_sensitivity = 1.0
	p.add_look(Vector2(0, -100000))
	_check(absf(p.pitch - deg_to_rad(89.0)) < 0.0001, "pitch clamped at 89 up (got %f)" % p.pitch)
	p.add_look(Vector2(0, 100000))
	_check(absf(p.pitch - deg_to_rad(-89.0)) < 0.0001, "pitch clamped at 89 down (got %f)" % p.pitch)


## Fire pressed and released between two ticks still shoots, on exactly one tick.
func test_fire_press_and_release_in_one_tick() -> void:
	var p := _fresh()
	p._latch(false, false, false, false, Vector2.ZERO, true)
	p._latch(false, false, false, false, Vector2.ZERO, false)
	p.gather(1)
	_check(p.fire_pressed and not p.fire_held, "fire tapped between ticks reaches the tick, not held")
	p.clear_presses()
	p.gather(2)
	_check(not p.fire_pressed, "fire press is used once")


func test_fire_press_goes_to_first_tick_only() -> void:
	var p := _fresh()
	p._latch(false, false, false, false, Vector2.ZERO, true, false, true)
	p.gather(1)
	_check(p.fire_pressed and p.reload_pressed, "first tick of the frame gets fire and reload presses")
	p.gather(2)
	_check(not p.fire_pressed and not p.reload_pressed, "second tick in the same frame doesn't")
	_check(p.fire_held, "fire still held on the second tick")


func test_ads_reload_and_held() -> void:
	var p := _fresh()
	p._latch(false, false, false, false, Vector2.ZERO, false, true, false)
	p.gather(1)
	_check(p.ads_held and not p.reload_pressed, "ads is a held state")
	_check(PlayerInput.INPUT_PROPS.has("view_tick") and PlayerInput.INPUT_PROPS.has("fire_pressed"), "new props are sent")


## On the host (or offline) view_tick is the tick being gathered.
func test_view_tick_is_gathered_tick_on_host() -> void:
	var p := _fresh()
	p.gather(42)
	_check(p.view_tick == 42, "view_tick is the gathered tick (got %d)" % p.view_tick)


## A joiner shows the other players at the last state the host sent, and TickInterpolator blends
## from the previous loop's shown state to it.
func test_shown_tick_follows_newest_state() -> void:
	var p := _fresh()
	p.note_shown(100, 105)
	p.note_shown(103, 106)
	_check(p.shown_view(0.0) == 100 and p.shown_view(1.0) == 103,
		"shown view goes from the previous state tick to the newest (got %d..%d)" % [p.shown_view(0.0), p.shown_view(1.0)])


## netfox displays the LAST state received (get_last_known_state), even when an older packet arrives
## after a newer one: its rollback re-records the ticks after that state from it. Measured in
## combat-lag: TickInterpolator's target matched get_last_known_state, not the newest tick received.
func test_shown_tick_follows_last_received() -> void:
	var p := _fresh()
	p.note_shown(103, 106)
	p.note_shown(101, 107)
	_check(p.shown_view(0.0) == 103 and p.shown_view(1.0) == 101,
		"an older state arriving later is what is shown next (got %d..%d)" % [p.shown_view(0.0), p.shown_view(1.0)])


## A state newer than this game's tick isn't displayed yet.
func test_shown_tick_not_past_now() -> void:
	var p := _fresh()
	p.note_shown(120, 110)
	_check(p.shown_view(1.0) == 110, "view never past the current tick (got %d)" % p.shown_view(1.0))


func test_shown_view_interpolates() -> void:
	var p := _fresh()
	p.note_shown(100, 110)
	p.note_shown(104, 111)
	_check(p.shown_view(0.5) == 102 and p.shown_view(0.2) == 101,
		"view blends by the frame's tick fraction (got %d, %d)" % [p.shown_view(0.5), p.shown_view(0.2)])


## On a joiner the gathered view_tick is what was on screen when the input was latched, not the
## joiner's own player's state tick (which trails it by the trip the joiner's input makes to the host).
func test_joiner_view_is_shown_view() -> void:
	var p := _fresh()
	p.note_shown(200, 210)
	p.note_shown(205, 211)
	p._latch(false, false, false, false, Vector2.ZERO)
	var expected: int = p.shown_view(NetworkTime.tick_factor)
	_check(p.view_for(300, false) == expected, "joiner sends the shown view (got %d, expected %d)" % [p.view_for(300, false), expected])
	_check(p.view_for(300, true) == 300, "host sends the tick it gathers (got %d)" % p.view_for(300, true))


## A click while the mouse is free (refocusing the window, a menu, after Esc) is not a shot: firing
## would end spawn protection. Headless never captures the mouse, so this goes through _process.
func test_no_fire_without_captured_mouse() -> void:
	var p := _fresh()
	_check(Input.mouse_mode != Input.MOUSE_MODE_CAPTURED, "headless: the mouse is not captured")
	Input.action_press(&"fire")
	Input.action_press(&"ads")
	p._process(0.0)
	p.gather(1)
	Input.action_release(&"fire")
	Input.action_release(&"ads")
	_check(not p.fire_pressed and not p.fire_held, "fire is not read while the mouse is free")
	_check(not p.ads_held, "nor is aim down sights")


## The click that captures the mouse again is used up by that: it doesn't fire (or aim) until the
## button is let go and pressed again.
func test_recapture_click_is_swallowed() -> void:
	var p := _fresh()
	_check(p.has_method(&"_mouse_buttons"), "PlayerInput gates the mouse buttons on capture")
	if not p.has_method(&"_mouse_buttons"):
		return
	var b: Array = p.call(&"_mouse_buttons", true, true, false)
	_check(b == [false, false], "free mouse: fire and ads read as up (%s)" % [b])
	b = p.call(&"_mouse_buttons", true, true, true)
	_check(b == [false, false], "the click that recaptures: still up (%s)" % [b])
	b = p.call(&"_mouse_buttons", true, false, true)
	_check(b == [false, false], "fire still held from that click: still up; ads let go (%s)" % [b])
	b = p.call(&"_mouse_buttons", false, true, true)
	_check(b == [false, true], "fire let go; ads pressed again: ads counts (%s)" % [b])
	b = p.call(&"_mouse_buttons", true, true, true)
	_check(b == [true, true], "a new fire press while captured counts (%s)" % [b])


## Out of the tree (a Match removed, freed at the end of the frame) it hears no ticks: it can't ask
## for its authority there. Back in the tree it hears them again.
func test_ticks_only_in_the_tree() -> void:
	var p := _fresh()
	remove_child(p)
	_check(not NetworkTime.before_tick.is_connected(p._on_before_tick) and not NetworkTime.after_tick_loop.is_connected(p._on_after_tick_loop),
			"out of the tree: not on NetworkTime's tick signals")
	add_child(p)
	_check(NetworkTime.before_tick.is_connected(p._on_before_tick) and NetworkTime.after_tick_loop.is_connected(p._on_after_tick_loop),
			"back in the tree: on them again")
	p.queue_free()


## Mouse strafe: off sends no turn; on, a turn past the deadzone sends its side (right +1, left
## -1), and a slow turn none.
func test_mouse_strafe_turn() -> void:
	var p := _fresh()
	var dt: float = 1.0 / 60.0
	p.yaw = 0.0
	p.gather()
	p.yaw = -0.05
	p.gather()
	_check(p.strafe_turn == 0, "mouse strafe off: no turn sent")
	p.mouse_strafe = true
	_check(p.turn_dir(-0.05, dt) == 1, "turning right strafes right")
	_check(p.turn_dir(0.05, dt) == -1, "turning left strafes left")
	_check(p.turn_dir(deg_to_rad(0.2), dt) == 0, "a turn under the deadzone (12 deg/s) strafes neither way")
	_check(p.turn_dir(angle_difference(PI - 0.01, -PI + 0.01), dt) == -1, "a turn across the yaw wrap keeps its side")
	p.yaw = -0.10
	p.gather()
	_check(p.strafe_turn == 1, "mouse strafe on: gather sends the turn")
	p.queue_free()


func _wheel(button: MouseButton) -> void:
	for pressed: bool in [true, false]:  # a notch: press and release together
		var e := InputEventMouseButton.new()
		e.button_index = button
		e.pressed = pressed
		e.factor = 1.0
		Input.parse_input_event(e)


## A wheel notch bound to an action is a press (scroll to jump), and back-to-back notches are
## separate presses, though no notch is ever held when the frame polls it.
func test_wheel_binding_presses() -> void:
	var p := _fresh()
	var bind := InputEventMouseButton.new()
	bind.button_index = MOUSE_BUTTON_WHEEL_DOWN
	InputMap.action_add_event(&"jump", bind)
	var up := InputEventMouseButton.new()
	up.button_index = MOUSE_BUTTON_WHEEL_UP
	InputMap.action_add_event(&"ability", up)
	await get_tree().process_frame
	p.gather()
	p.clear_presses()
	# An event parsed now is read at the next frame's start, and an await resumes before that
	# frame's _process: so a notch is seen one frame after it lands.
	_wheel(MOUSE_BUTTON_WHEEL_DOWN)
	await get_tree().process_frame
	await get_tree().process_frame
	p.gather()
	_check(p.jump_pressed, "a wheel-down notch bound to Jump reaches the tick as a jump")
	_check(not p.ability_pressed, "it does not press what wheel up is bound to")
	p.clear_presses()
	await get_tree().process_frame
	p.gather()
	_check(not p.jump_pressed and not p.jump_held, "no scrolling, no jump (%s %s)" % [p.jump_pressed, p.jump_held])
	_wheel(MOUSE_BUTTON_WHEEL_DOWN)
	await get_tree().process_frame
	_wheel(MOUSE_BUTTON_WHEEL_DOWN)
	await get_tree().process_frame
	p.gather()
	p.clear_presses()
	await get_tree().process_frame
	p.gather()
	_check(p.jump_pressed, "a notch on the very next frame is a new jump, not a hold")
	p.clear_presses()
	_wheel(MOUSE_BUTTON_WHEEL_UP)
	await get_tree().process_frame
	await get_tree().process_frame
	p.gather()
	_check(p.ability_pressed and not p.jump_pressed, "wheel up bound to Ability uses the ability")
	InputMap.action_erase_event(&"jump", bind)
	InputMap.action_erase_event(&"ability", up)
	p.queue_free()


## Every sent field as one value (net_input): what a tick's input is on the wire and in netfox's
## history. Unpacking gives back exactly the same fields (the look angles at their full 64 bits).
func test_net_input_round_trip() -> void:
	var a := _fresh()
	a.move = Vector2(-0.70710677, 0.25)
	a.yaw = 1.2345678901234567
	a.pitch = -0.98765432109876543
	a.view_tick = 1234567
	a.strafe_turn = -1
	var bools: PackedStringArray = []
	for prop: String in PlayerInput.INPUT_PROPS:
		if typeof(a.get(prop)) == TYPE_BOOL:
			bools.append(prop)
	_check(bools.size() == 12, "12 buttons are sent (got %d)" % bools.size())
	# each button alone, then all together, then none
	for round: int in bools.size() + 2:
		for i: int in bools.size():
			a.set(bools[i], i == round or round == bools.size())
		var b := _fresh()
		b.net_input = a.net_input
		for prop: String in PlayerInput.INPUT_PROPS:
			if a.get(prop) != b.get(prop):
				_check(false, "net_input keeps %s (round %d: %s became %s)" % [prop, round, a.get(prop), b.get(prop)])
		_check(b.net_input == a.net_input, "packing again gives the same bytes (round %d)" % round)
		b.queue_free()
	a.strafe_turn = 1
	var c := _fresh()
	c.net_input = a.net_input
	_check(c.strafe_turn == 1 and c.yaw == a.yaw and c.pitch == a.pitch, "turn right and exact look angles survive")


func test_net_input_is_compact() -> void:
	var p := _fresh()
	p.yaw = 0.3
	var bytes: PackedByteArray = p.net_input
	_check(bytes.size() <= 32, "one tick's input is at most 32 bytes (got %d)" % bytes.size())
	_check(PlayerInput._NET_BUTTONS.size() + 5 == PlayerInput.INPUT_PROPS.size(),
		"net_input packs every field of INPUT_PROPS (12 buttons, move, yaw, pitch, view_tick, strafe_turn)")


## netfox hands an empty snapshot's null to the setter: nothing changes.
func test_net_input_rejects_other_data() -> void:
	var p := _fresh()
	p.yaw = 0.5
	p.jump_held = true
	p.net_input = null
	p.net_input = PackedByteArray([1, 2, 3])
	_check(p.yaw == 0.5 and p.jump_held, "null and short data leave the input alone")
