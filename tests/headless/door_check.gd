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
## (f) Every door has a full swing (DoorSystem.FULL_SWING) to at least one side, measured with the
##     whole leaf, so none stops part open against stairs or furniture.
## (g) No door can shut anyone in: at every door, for each side it can open to, a player standing in
##     the shutting leaf's path makes it swing back open; the player is never moved, and walks away.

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
	_full_swing()
	await _no_trap()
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


func _full_swing() -> void:
	var short: PackedStringArray = []
	for d: Door in _doors.doors:
		if maxf(d.max_open[0], d.max_open[1]) < DoorSystem.FULL_SWING:
			short.append("%d at %s (%.2f / %.2f)" % [d.index, d.global_position, d.max_open[0], d.max_open[1]])
	_check(short.is_empty(), "(f) every door swings fully open to one side (short: %s)" % ", ".join(short))


func _no_trap() -> void:
	var bad: PackedStringArray = []
	for d: Door in _doors.doors:
		for k: int in 2:
			var side: int = -1 if k == 0 else 1
			var m: float = d.max_open[k]
			if m < DoorSystem.FULL_SWING:
				continue  # never opened to that side
			_doors.door_target = _with(_doors.door_target, d.index, side)
			_doors.door_frac = _with_f(_doors.door_frac, d.index, float(side) * m)
			# In the path the leaf sweeps as it shuts, half a leaf out from the wall.
			var spot: Vector3 = d.global_transform * Vector3(Door.HINGE_IN + d.width * 0.55, 0.05, float(side) * d.width * 0.45)
			await _place(spot)
			_doors._set_target(d.index, 0)
			await _tick_all(40)
			var moved: float = Vector2(_p.global_position.x - spot.x, _p.global_position.z - spot.z).length()
			var reopened: bool = _doors.door_target[d.index] == side
			# ...and walk out, away from the wall.
			var out: Vector3 = d.global_basis.z * float(side)
			var from: Vector3 = _p.global_position
			await _tick_all(30, Vector2(0, -1), atan2(-out.x, -out.z))
			var walked: float = Vector2(_p.global_position.x - from.x, _p.global_position.z - from.z).length()
			if moved > 0.01 or not reopened or walked < 1.0:
				bad.append("door %d side %d (moved %.3f, reopened %s, walked %.2f)" % [d.index, side, moved, reopened, walked])
			_doors.door_target = _with(_doors.door_target, d.index, 0)
			_doors.door_frac = _with_f(_doors.door_frac, d.index, 0.0)
	_check(bad.is_empty(), "(g) no door shuts anyone in (%s)" % ("all %d doors" % _doors.doors.size() if bad.is_empty() else ", ".join(bad)))


func _with(a: PackedInt32Array, i: int, v: int) -> PackedInt32Array:
	var b: PackedInt32Array = a.duplicate()
	b[i] = v
	return b


func _with_f(a: PackedFloat32Array, i: int, v: float) -> PackedFloat32Array:
	var b: PackedFloat32Array = a.duplicate()
	b[i] = v
	return b
