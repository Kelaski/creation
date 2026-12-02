extends Node
## PlayerEvents: turns changes in the rewound state (counters and flags) into signals, once.
## Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/player_events_check.tscn

var _failed: int = 0
var _got: Array[String] = []


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):  # PASS lines only on request: printing is slow
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


## A Motor and AbilitySlots that aren't in a scene: only their fields are used.
func _fresh() -> Array:
	var motor := Motor.new()
	var slots := AbilitySlots.new()
	var ev := PlayerEvents.new()
	add_child(ev)
	ev.bind(motor, slots)
	_got.clear()
	ev.jumped.connect(func(kind: int) -> void: _got.append("jumped:%d" % kind))
	ev.landed.connect(func(fall: float) -> void: _got.append("landed:%.1f" % fall))
	ev.slide_started.connect(func() -> void: _got.append("slide_started"))
	ev.slide_ended.connect(func() -> void: _got.append("slide_ended"))
	ev.wallrun_started.connect(func(side: int) -> void: _got.append("wallrun_started:%d" % side))
	ev.wallrun_ended.connect(func() -> void: _got.append("wallrun_ended"))
	ev.mantle_started.connect(func() -> void: _got.append("mantle_started"))
	ev.bounced.connect(func() -> void: _got.append("bounced"))
	ev.crouch_changed.connect(func(c: bool) -> void: _got.append("crouch:%s" % c))
	ev.ability_used.connect(func(slot: int, _a: Ability) -> void: _got.append("ability:%d" % slot))
	ev.grapple_changed.connect(func(state: int) -> void: _got.append("grapple:%d" % state))
	return [motor, slots, ev]


func _ready() -> void:
	test_jump_count_emits_once()
	test_same_value_after_replay_emits_nothing()
	test_wallrun_flag_edges()
	test_landed_carries_speed()
	test_counter_going_back_emits_nothing()
	test_ability_and_grapple()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func test_jump_count_emits_once() -> void:
	var t: Array = _fresh()
	var motor: Motor = t[0]
	var ev: PlayerEvents = t[2]
	motor.jump_count += 1
	motor.last_jump_kind = Motor.JumpKind.WALL
	ev.poll()
	_check(_got == ["jumped:%d" % Motor.JumpKind.WALL], "one jump, one signal with its kind (%s)" % [_got])
	_got.clear()
	ev.poll()
	_check(_got.is_empty(), "a second poll emits nothing (%s)" % [_got])


## A replay that changes a field and puts it back within one frame shows nothing.
func test_same_value_after_replay_emits_nothing() -> void:
	var t: Array = _fresh()
	var motor: Motor = t[0]
	var ev: PlayerEvents = t[2]
	motor.sliding = true
	motor.sliding = false
	motor.jump_count += 1
	motor.jump_count -= 1
	ev.poll()
	_check(_got.is_empty(), "changed and restored: nothing (%s)" % [_got])


func test_wallrun_flag_edges() -> void:
	var t: Array = _fresh()
	var motor: Motor = t[0]
	var ev: PlayerEvents = t[2]
	motor.wallrunning = true
	motor.wall_side = -1
	ev.poll()
	motor.wallrunning = false
	ev.poll()
	_check(_got == ["wallrun_started:-1", "wallrun_ended"], "wall run start and end (%s)" % [_got])


func test_landed_carries_speed() -> void:
	var t: Array = _fresh()
	var motor: Motor = t[0]
	var ev: PlayerEvents = t[2]
	motor.land_count += 1
	motor.last_land_speed = 12.5
	ev.poll()
	_check(_got == ["landed:12.5"], "landing carries the fall speed (%s)" % [_got])


## A correction can move a counter back (a predicted jump that didn't happen): no signal.
func test_counter_going_back_emits_nothing() -> void:
	var t: Array = _fresh()
	var motor: Motor = t[0]
	var ev: PlayerEvents = t[2]
	motor.jump_count = 5
	ev.poll()
	_got.clear()
	motor.jump_count = 4
	ev.poll()
	_check(_got.is_empty(), "counter going back emits nothing (%s)" % [_got])
	motor.jump_count = 5
	ev.poll()
	_check(_got.size() == 1, "and the next real jump still emits (%s)" % [_got])


func test_ability_and_grapple() -> void:
	var t: Array = _fresh()
	var slots: AbilitySlots = t[1]
	var ev: PlayerEvents = t[2]
	slots.active_use_count += 1
	slots.grapple_state = AbilitySlots.GrappleState.FLYING
	ev.poll()
	_check(_got == ["ability:0", "grapple:%d" % AbilitySlots.GrappleState.FLYING], "ability use and grapple state (%s)" % [_got])
