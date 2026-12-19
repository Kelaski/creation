extends MoveTestBase
## Working doors (decision 2026-12-01) in the small arena. Exits 0 on a pass:
##   tests/tools/run_headless.sh door_check
## (a) The buildings' DoorSlot markers become doors: as many as the working doorways recorded
##     (library's double doors two leaves), all shut, bodies on L_DOOR, each able to open at least
##     half way to one side.
## (b) Interact (F) on a shut door opens it away from you, fully in about swing_time; a capsule then
##     walks through; Interact again shuts it.
## (c) A player standing in the swing stops the leaf (never shoved); stepping away lets it finish.
## (d) Running into a shut door (walk speed or faster) flings it open before you touch it, but only
##     close to it (door_fling_ahead, decision 2026-12-10), and you run on through; creeping into one
##     does not. A fast run (14 m/s) isn't slowed by the leaf either.
## (k) Running at a shut door from 45° off straight leaves it shut: it stops you like a wall.
## (l) Running straight into an open leaf's face (along the wall) flings it away from you, through
##     shut and open onto the far side; so does running straight at a doorway whose leaf stands part
##     open on your side.
## (e) Rewinding door_frac / door_target (as netfox does) puts the leaves back.
## (f) Every door has a full swing (DoorSystem.FULL_SWING) to at least one side, measured with the
##     whole leaf, so none stops part open against stairs or furniture.
## (g) No door can shut anyone in: at every door, for each side it can open to, a player standing in
##     the shutting leaf's path makes it swing back open; the player is never moved, and walks away.
## (h) Every leaf, working or dressing (DecoDoor), is door.glb's mesh built for its own size, never
##     the default leaf stretched to fit (kit.py door_set).
## (i) No gap through a shut doorway: rays straight through it every GAP_STEP across its width, at
##     knee, waist and head height, all meet the leaf or its frame (a double door's leaves meet).
## (m) Every door swings fully open to BOTH sides (decision 2026-12-10-direct-run-doors).
## (j) Once the match ends (Lobby ENDING) the host sends no more door state, so no peer's receipt for
##     one is still on its way when the host frees the map at back-to-lobby.

const ARENA: PackedScene = preload("res://maps/arena_small_01.tscn")
const WORKING_LEAVES: int = 14  ## the working doorways in the six buildings. proud records, all single leaves
const GAP_STEP: float = 0.01
const MASK_THROUGH: int = 1 | 2 | 8 | 16  ## floor, wall, door, solid: what closes a doorway

var _doors: DoorSystem
var _restore_door: Door
var _restore_max: PackedFloat32Array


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
	_exact_leaves()
	_no_gaps()
	var d: Door = _pick_door()
	await _interact_opens(d)
	await _player_blocks(d)
	await _slam(d)
	await _fast_run(d)
	await _angled(d)
	await _slam_open(d)
	_rewind(d)
	_full_swing()
	await _no_trap()
	_quiet_at_end()
	_finish()


func _quiet_at_end() -> void:
	var f: PeerVisibilityFilter = _doors.rollback.visibility_filter
	_check(f.default_visibility, "(j) door state goes out during the match")
	Lobby.phase = Lobby.Phase.ENDING
	Lobby.changed.emit()
	_check(not f.default_visibility and f.get_visible_peers().is_empty(),
			"(j) no door state goes out once the match ends")
	Lobby.phase = Lobby.Phase.LOBBY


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


## A ground-floor single door that swings fully both ways and has the tests' run-ups free: 4.3 m
## straight out of each face, and the walk along its +Z face into the open leaf (else the first
## full-swing ground door, else the first).
func _pick_door() -> Door:
	var fallback: Door = null
	for d: Door in _doors.doors:
		if d.global_position.y < 0.5 and d.max_open[0] >= 0.99 and d.max_open[1] >= 0.99:
			if fallback == null:
				fallback = d
			if _run_ups_free(d):
				print("INFO door %d at %s drives the run tests" % [d.index, d.global_position.snapped(Vector3(0.01, 0.01, 0.01))])
				return d
	return fallback if fallback != null else _doors.doors[0]


func _run_ups_free(d: Door) -> bool:
	var space: PhysicsDirectSpaceState3D = get_viewport().world_3d.direct_space_state
	var up: Vector3 = Vector3(0.0, 0.9, 0.0)
	var mask: int = 1 | 2 | 16  # floor, wall, solid: not the doors
	var rays: Array[PackedVector3Array] = []
	for side: int in [1, -1]:
		for off: float in [-0.3, 0.3]:
			var along: Vector3 = d.global_basis.x * off
			rays.append(PackedVector3Array([_front_of(d, side, 0.5) + along + up, _front_of(d, side, 4.3) + along + up]))
	rays.append(PackedVector3Array([d.global_transform * Vector3(-1.7, 0.95, d.width * 0.6), d.global_transform * Vector3(d.width, 0.95, d.width * 0.6)]))
	for r: PackedVector3Array in rays:
		if not space.intersect_ray(PhysicsRayQueryParameters3D.create(r[0], r[1], mask)).is_empty():
			return false
	return true


func _front_of(d: Door, side: int, dist: float) -> Vector3:
	var mid: Vector3 = d.global_transform * Vector3(d.width * 0.5 + Door.HINGE_GAP, 0.0, 0.0)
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
	var in_swing: Vector3 = d.global_transform * Vector3(Door.HINGE_GAP + d.width * 0.6, 0.05, -d.width * 0.5)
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
	await _place(start, (mid - start).normalized() * 2.0, yaw)
	await _tick_all(60, Vector2(0, -0.4), yaw)  # a creep (well under door_slam_speed)
	_check(_doors.door_target[d.index] == 0, "(d) creeping into a shut door leaves it shut")
	# A plain run (walk speed, no sprint): it flings open before you reach it and you run on through.
	await _place(start, (mid - start).normalized() * _p.motor.tuning.walk, yaw)
	var opened_at: float = -1.0
	var slowest: float = INF
	for i: int in 60:
		await _tick_all(1, Vector2(0, -1), yaw)
		var gap: float = absf((d.global_transform.affine_inverse() * _p.global_position).z)
		if opened_at < 0.0 and _doors.door_target[d.index] != 0:
			opened_at = gap
		if gap < 1.5:
			slowest = minf(slowest, Vector2(_p.velocity.x, _p.velocity.z).length())
	_check(_doors.door_target[d.index] == -1, "(d) running into it flings it open away from you (%d)" % _doors.door_target[d.index])
	_check(opened_at > _p.motor.tuning.radius + 0.1, "(d) it flings open before you touch it (%.2f m out)" % opened_at)
	_check(opened_at < _p.motor.tuning.radius + 0.45, "(d) ...but only once you're close (%.2f m out)" % opened_at)
	_check(slowest > 4.0, "(d) you run on through without being stopped (slowest %.2f m/s)" % slowest)
	_check(d.side_of(_p.global_position) < 0, "(d) ...and come out the other side (at %s)" % _p.global_position)
	_doors._set_target(d.index, 0)
	await _tick_all(30)


func _fast_run(d: Door) -> void:
	var start: Vector3 = _front_of(d, 1, 3.0)
	var mid: Vector3 = _front_of(d, 0, 0.0)
	var yaw: float = _yaw_to(start, mid)
	await _place(start, (mid - start).normalized() * 14.0, yaw)
	var slowest: float = INF
	for i: int in 30:
		await _tick_all(1, Vector2(0, -1), yaw)
		var gap: float = absf((d.global_transform.affine_inverse() * _p.global_position).z)
		if gap < 1.5:
			slowest = minf(slowest, Vector2(_p.velocity.x, _p.velocity.z).length())
	_check(_doors.door_target[d.index] == -1, "(d) a 14 m/s run flings it open (%d)" % _doors.door_target[d.index])
	_check(slowest > 9.0, "(d) ...and the leaf doesn't slow you (slowest %.2f m/s)" % slowest)
	_check(d.side_of(_p.global_position) < 0, "(d) ...and you come out the other side")
	await _shut(d)


func _angled(d: Door) -> void:
	var mid: Vector3 = _front_of(d, 0, 0.0)
	var off: Vector3 = (d.global_basis.z + d.global_basis.x).normalized()
	var start: Vector3 = mid + off * 2.5
	var yaw: float = _yaw_to(start, mid)
	await _place(start, -off * _p.motor.tuning.sprint, yaw)
	await _tick_all(45, Vector2(0, -1), yaw)
	_check(_doors.door_target[d.index] == 0, "(k) running at it from 45 degrees off leaves it shut (%d)" % _doors.door_target[d.index])
	await _shut(d)


func _slam_open(d: Door) -> void:
	# Open onto +Z (fully), then run along the wall on the +Z side into the leaf's face.
	await _set_open(d, 1, d.max_open[1])
	var along: Vector3 = d.global_basis.x
	var start: Vector3 = d.global_transform * Vector3(-1.4, 0.05, d.width * 0.6)
	var yaw: float = _yaw_to(start, start + along)
	await _place(start, along * _p.motor.tuning.walk, yaw)
	await _tick_all(30, Vector2(0, -1), yaw)
	_check(_doors.door_target[d.index] == -1, "(l) running into an open leaf's face flings it the other way (%d)" % _doors.door_target[d.index])
	await _tick_all(20)
	_check(is_equal_approx(_doors.door_frac[d.index], -d.max_open[0]), "(l) ...through shut and open on the far side (%.2f)" % _doors.door_frac[d.index])
	await _shut(d)
	# Part open (45 degrees) onto your side; run straight at the doorway.
	await _set_open(d, 1, 0.5)
	var s2: Vector3 = _front_of(d, 1, 3.0)
	var mid: Vector3 = _front_of(d, 0, 0.0)
	var y2: float = _yaw_to(s2, mid)
	await _place(s2, (mid - s2).normalized() * _p.motor.tuning.walk, y2)
	await _tick_all(40, Vector2(0, -1), y2)
	_check(_doors.door_target[d.index] == -1, "(l) running straight at a part-open leaf on your side flings it through (%d)" % _doors.door_target[d.index])
	await _shut(d)


## Holds door d open onto `side` at fraction `frac` (target that side, frac fixed by max_open 'frac').
func _set_open(d: Door, side: int, frac: float) -> void:
	await _place(_front_of(d, -side, 4.0))
	var m: PackedFloat32Array = d.max_open.duplicate()
	_doors.door_target = _with(_doors.door_target, d.index, side)
	_doors.door_frac = _with_f(_doors.door_frac, d.index, float(side) * frac)
	if frac < m[0 if side < 0 else 1]:
		d.max_open[0 if side < 0 else 1] = frac  # stays there (as if stopped part way)
		_restore_max = m
		_restore_door = d


func _shut(d: Door) -> void:
	if _restore_door != null:
		_restore_door.max_open = _restore_max
		_restore_door = null
	await _place(_front_of(d, 1, 4.0))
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
	# (m) The rebuilt small map's rule (decision 2026-12-10-direct-run-doors): fully open BOTH ways.
	var one_way: PackedStringArray = []
	for d: Door in _doors.doors:
		if minf(d.max_open[0], d.max_open[1]) < DoorSystem.FULL_SWING:
			one_way.append("%d at %s (%.0f / %.0f degrees)" % [d.index, d.global_position.snapped(Vector3(0.01, 0.01, 0.01)), d.max_open[0] * 90.0, d.max_open[1] * 90.0])
	_check(one_way.is_empty(), "(m) every door swings fully open both ways (short: %s)" % ", ".join(one_way))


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
			var spot: Vector3 = d.global_transform * Vector3(Door.HINGE_GAP + d.width * 0.55, 0.05, float(side) * d.width * 0.45)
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


func _exact_leaves() -> void:
	var stretched: PackedStringArray = []
	for d: Door in _doors.doors:
		var leaf: MeshInstance3D = d.find_child("Leaf", true, false) as MeshInstance3D
		if leaf == null or not leaf.scale.is_equal_approx(Vector3.ONE) or not Door.has_leaf(d.width, d.height, 0, d.style):
			stretched.append("door %d (%s)" % [d.index, Door.leaf_key(d.width, d.height, 0, d.style)])
	var deco: int = 0
	for n: Node in get_tree().root.find_children("DecoDoor*", "Node3D", true, false):
		deco += 1
		var leaf: MeshInstance3D = n.find_child("Leaf", true, false) as MeshInstance3D
		if leaf == null or not leaf.scale.is_equal_approx(Vector3.ONE):
			stretched.append(String(n.get_path()))
	_check(deco > 0 and stretched.is_empty(), "(h) every leaf is built to its size, %d working and %d dressing (stretched: %s)" % [_doors.doors.size(), deco, ", ".join(stretched)])


func _no_gaps() -> void:
	var space: PhysicsDirectSpaceState3D = get_viewport().world_3d.direct_space_state
	var open: PackedStringArray = []
	for d: Door in _doors.doors:
		var span: float = d.width + Door.HINGE_GAP + Door.LATCH_GAP
		# Each GAP_STEP strip at its middle (the 3 mm and 2 mm clearances are the leaf's own).
		var x: float = GAP_STEP * 0.5
		while x < span:
			for y: float in [0.4, 1.0, d.height - 0.2]:
				var a: Vector3 = d.global_transform * Vector3(x, y, -0.4)
				var b: Vector3 = d.global_transform * Vector3(x, y, 0.4)
				if space.intersect_ray(PhysicsRayQueryParameters3D.create(a, b, MASK_THROUGH)).is_empty():
					open.append("door %d at %.2f m, %.1f m up" % [d.index, x, y])
			x += GAP_STEP
	_check(open.is_empty(), "(i) no gap through any shut doorway (%s)" % ("rays every %.0f cm" % (GAP_STEP * 100.0) if open.is_empty() else ", ".join(open.slice(0, 8))))


func _with(a: PackedInt32Array, i: int, v: int) -> PackedInt32Array:
	var b: PackedInt32Array = a.duplicate()
	b[i] = v
	return b


func _with_f(a: PackedFloat32Array, i: int, v: float) -> PackedFloat32Array:
	var b: PackedFloat32Array = a.duplicate()
	b[i] = v
	return b
