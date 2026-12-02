extends MoveTestBase
## Working doors (decision 2026-12-01) in the small arena. Exits 0 on a pass:
##   tests/tools/run_headless.sh door_check
## (a) The buildings' DoorSlot markers become doors: as many as the working doorways recorded
##     (library's double doors two leaves), all shut, bodies on L_DOOR, each able to open at least
##     half way to one side.
## (b) Interact (F) on a shut door opens it away from you, fully in about swing_time; a capsule then
##     walks through; Interact again shuts it.
## (c) A player standing in the swing stops the leaf (never shoved); stepping away lets it finish.
## (d) Sprinting into a shut door slams it open; walking into one does not.
## (e) Rewinding door_frac / door_target (as netfox does) puts the leaves back.

const ARENA: PackedScene = preload("res://maps/arena_small_01.tscn")
const WORKING_LEAVES: int = 16  ## 15 working doorways in the proud records, the library's double

var _doors: DoorSystem


func _ready() -> void:
	get_tree().create_timer(120.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	add_child(ARENA.instantiate())
	_p = PLAYER_SCENE.instantiate() as Player
	add_child(_p)
	for i: int in 3:
		await get_tree().physics_frame
	_doors = DoorSystem.find(get_tree())
	_check(_doors != null, "(a) the small arena has a DoorSystem")
	if _doors == null:
		_finish()
		return
	_built()
	var d: Door = _pick_door()
	await _interact_opens(d)
	await _player_blocks(d)
	await _slam(d)
	_rewind(d)
	_finish()


func _built() -> void:
	_check(_doors.doors.size() == WORKING_LEAVES, "(a) %d door leaves (%d)" % [WORKING_LEAVES, _doors.doors.size()])
	var shut: bool = true
	var layer: bool = true
	var swing: bool = true
	for d: Door in _doors.doors:
		shut = shut and _doors.door_frac[d.index] == 0.0 and _doors.door_target[d.index] == 0
		layer = layer and d.body.collision_layer == Motor.L_DOOR
		if maxf(d.max_open[0], d.max_open[1]) < 0.5:
			swing = false
			print("INFO door %d at %s opens only %.2f / %.2f" % [d.index, d.global_position, d.max_open[0], d.max_open[1]])
	_check(shut, "(a) every door starts shut")
	_check(layer, "(a) every door body is on L_DOOR")
	_check(swing, "(a) every door opens at least half way to one side")


## A ground-floor single door with room both sides (the house's front door, else the first).
func _pick_door() -> Door:
	for d: Door in _doors.doors:
		if d.global_position.y < 0.5 and d.max_open[0] >= 0.99 and d.max_open[1] >= 0.99:
			return d
	return _doors.doors[0]


func _front_of(d: Door, side: int, dist: float) -> Vector3:
	var mid: Vector3 = d.global_transform * Vector3(d.width * 0.5 + Door.HINGE_IN, 0.0, 0.0)
	return mid + d.global_basis.z * float(side) * dist + Vector3(0, 0.05, 0)


func _yaw_to(from: Vector3, to: Vector3) -> float:
	var v: Vector3 = to - from
	return atan2(-v.x, -v.z)


func _tick_all(n: int, move: Vector2 = Vector2.ZERO, yaw: float = 0.0, interact: bool = false) -> void:
	for i: int in n:
		_set_input(move, yaw)
		_p.input.interact_pressed = interact and i == 0
		await get_tree().physics_frame
		_tick += 1
		_p._rollback_tick(DT, _tick, true)
		_doors._rollback_tick(DT, _tick, true)


func _interact_opens(d: Door) -> void:
	var stand: Vector3 = _front_of(d, 1, 1.2)
	var mid: Vector3 = _front_of(d, 0, 0.0) + Vector3(0, 1.0, 0)
	await _place(stand, Vector3.ZERO, _yaw_to(stand, mid))
	var yaw: float = _yaw_to(stand, mid)
	await _tick_all(1, Vector2.ZERO, yaw, true)
	_check(_doors.door_target[d.index] == -1, "(b) Interact from the +Z side opens it onto -Z, away (%d)" % _doors.door_target[d.index])
	var ticks: int = ceili(_doors.swing_time / DT) + 2
	await _tick_all(ticks, Vector2.ZERO, yaw)
	_check(is_equal_approx(_doors.door_frac[d.index], -d.max_open[0]), "(b) fully open after %d ticks (%.2f)" % [ticks, _doors.door_frac[d.index]])
	# Walk through.
	var far: Vector3 = _front_of(d, -1, 2.0)
	await _tick_all(90, Vector2(0, -1), _yaw_to(stand, far))
	_check(d.side_of(_p.global_position) < 0, "(b) walked through the open doorway (at %s)" % _p.global_position)
	# Back, and shut it.
	var here: Vector3 = _front_of(d, -1, d.width + 0.7)  # outside the swing
	var leaf: Vector3 = d.box_transform_at(_doors.door_frac[d.index]).origin
	await _place(here, Vector3.ZERO, _yaw_to(here, leaf))
	await _tick_all(1, Vector2.ZERO, _yaw_to(here, leaf), true)  # looking at the open leaf
	await _tick_all(ticks, Vector2.ZERO, _yaw_to(here, leaf))
	_check(_doors.door_target[d.index] == 0 and _doors.door_frac[d.index] == 0.0, "(b) Interact again shuts it (%d, %.2f)" % [_doors.door_target[d.index], _doors.door_frac[d.index]])


func _player_blocks(d: Door) -> void:
	# Stand where the leaf swings to on the -Z side, then open it from +Z (it swings onto -Z).
	var in_swing: Vector3 = d.global_transform * Vector3(Door.HINGE_IN + d.width * 0.6, 0.05, -d.width * 0.5)
	await _place(in_swing)
	_doors._set_target(d.index, -1)
	await _tick_all(30)
	var f: float = _doors.door_frac[d.index]
	_check(f > -0.95 and f < 0.0, "(c) a player in the swing stops the leaf part way (%.2f)" % f)
	var moved: float = Vector2(_p.global_position.x - in_swing.x, _p.global_position.z - in_swing.z).length()
	_check(moved < 0.01, "(c) the player isn't shoved (moved %.3f m)" % moved)
	await _place(Vector3(in_swing.x, 0.05, in_swing.z) + d.global_basis.z * -3.0)
	await _tick_all(30)
	_check(is_equal_approx(_doors.door_frac[d.index], -d.max_open[0]), "(c) clear of it, the leaf finishes (%.2f)" % _doors.door_frac[d.index])
	_doors._set_target(d.index, 0)
	await _tick_all(30)


func _slam(d: Door) -> void:
	var start: Vector3 = _front_of(d, 1, 3.0)
	var mid: Vector3 = _front_of(d, 0, 0.0)
	var yaw: float = _yaw_to(start, mid)
	await _place(start, (mid - start).normalized() * 3.0, yaw)
	await _tick_all(60, Vector2(0, -0.4), yaw)  # a walk (well under door_slam_speed)
	_check(_doors.door_target[d.index] == 0, "(d) walking into a shut door leaves it shut")
	await _place(start, (mid - start).normalized() * 8.0, yaw)
	await _tick_all(40, Vector2(0, -1), yaw)
	_check(_doors.door_target[d.index] == -1, "(d) sprinting into it slams it open away from you (%d)" % _doors.door_target[d.index])
	_doors._set_target(d.index, 0)
	await _tick_all(30)


func _rewind(d: Door) -> void:
	var f0: PackedFloat32Array = _doors.door_frac.duplicate()
	var t0: PackedInt32Array = _doors.door_target.duplicate()
	var rot0: float = (d.get_node(^"Hinge") as Node3D).rotation.y
	var f: PackedFloat32Array = f0.duplicate()
	f[d.index] = 0.7
	_doors.door_frac = f
	_check(not is_equal_approx((d.get_node(^"Hinge") as Node3D).rotation.y, rot0), "(e) a new door_frac swings the leaf")
	_doors.door_frac = f0
	_doors.door_target = t0
	_check(is_equal_approx((d.get_node(^"Hinge") as Node3D).rotation.y, rot0), "(e) rewinding door_frac puts it back")
