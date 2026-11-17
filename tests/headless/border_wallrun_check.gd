extends MoveTestBase
## Wall runs along the curved arena border keep speed like a flat wall, and the border holds.
## A scratch arena: Floor (radius 52, as the medium arena) + SkyBarrier/Ceiling + an ArenaBorder,
## a flat 40 m test wall and a building box (outside corner). Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/border_wallrun_check.tscn
## (a) flat-wall run: speed profile; (b) border runs at 2 m and 12 m: speed never more than 5%
## under (a) tick for tick, and the run lasts its full wallrun_time; then a quarter lap with the run
## held on (wallrun_t and the fall reset each tick, "at wall-run speed"), same 5% rule, never
## losing the wall; (c) a run along a building face ends at its outside corner (no wrap);
## (d) the ring closes the Floor: rays out at 360 directions x 3 heights hit the border's inner face
## at the Floor radius, and sprinting straight out never takes you past it.

const R: float = 52.0
const CEILING_Y: float = 57.0
const SPEED_TOL: float = 0.95
const FLAT_WALL_X: float = -10.0  ## a 1 m thick, 40 m long wall, face at x = -9.5, normal +X
const BUILDING_POS: Vector3 = Vector3(10, 5, -10)  ## 10 x 10 x 10 box: west face x = 5, corner at z = -5
const START_SPEED: float = 8.0
const QUARTER_LAP_TICKS_MAX: int = 900

var _border: ArenaBorder
var _border_built: bool = false


func _ready() -> void:
	await _setup_scratch()
	_check(_border_built, "ArenaBorder emitted border_built")
	var flat: Dictionary = await _flat_run()
	var flat_speeds: PackedFloat32Array = flat["speeds"]
	_check(flat_speeds.size() > 60, "(a) flat-wall run lasts over 1.0 s (%d ticks, %.3f s)" % [flat_speeds.size(), flat["end_t"]])
	print("INFO flat profile: start %.3f, 0.5 s %.3f, 1.0 s %.3f, min %.3f, max %.3f" % [flat_speeds[0], flat_speeds[mini(30, flat_speeds.size() - 1)], flat_speeds[mini(60, flat_speeds.size() - 1)], _min(flat_speeds), _max(flat_speeds)])
	for h: float in [2.0, 12.0]:
		# A run low down can land before wallrun_time: it must last as long as a flat-wall run
		# from the same height, and the full wallrun_time where that one does.
		var flat_h: Dictionary = await _flat_run(h)
		var b: Dictionary = await _border_run(h, false)
		_compare(b, flat_speeds, "(b) border run at %.0f m" % h)
		_check(float(b["end_t"]) >= float(flat_h["end_t"]) - 0.0001, "(b) border run at %.0f m lasts as long as the flat run from there (%.3f s vs %.3f s; wallrun_time %.2f)" % [h, b["end_t"], flat_h["end_t"], _p.motor.tuning.wallrun_time])
		if h >= 12.0:
			_check(float(b["end_t"]) >= _p.motor.tuning.wallrun_time - 0.0001, "(b) border run at %.0f m lasts its full wallrun_time (%.3f s)" % [h, b["end_t"]])
	for h: float in [2.0, 12.0]:
		var q: Dictionary = await _border_run(h, true)
		_compare(q, flat_speeds, "(b) quarter lap at %.0f m" % h)
		_check(float(q["arc"]) >= PI * 0.5, "(b) quarter lap at %.0f m covers a quarter lap on the wall (%.1f deg)" % [h, rad_to_deg(q["arc"])])
	await _corner_run()
	_check_ring_closed()
	await _sprint_out()
	_finish()


# --- scene ---------------------------------------------------------------------------------------

func _setup_scratch() -> void:
	get_tree().create_timer(170.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	var arena: Node3D = Node3D.new()
	arena.name = "Scratch"
	var floor_cyl: CSGCylinder3D = CSGCylinder3D.new()
	floor_cyl.name = "Floor"
	floor_cyl.radius = R
	floor_cyl.height = 1.0
	floor_cyl.sides = 24
	floor_cyl.position = Vector3(0, -0.5, 0)
	floor_cyl.use_collision = true
	floor_cyl.collision_layer = Motor.L_SOLID
	arena.add_child(floor_cyl)
	var sky: StaticBody3D = StaticBody3D.new()
	sky.name = "SkyBarrier"
	sky.collision_layer = Motor.L_SKY
	sky.collision_mask = 0
	var ceiling: CollisionShape3D = CollisionShape3D.new()
	ceiling.name = "Ceiling"
	var cyl: CylinderShape3D = CylinderShape3D.new()
	cyl.radius = R + 2.0
	cyl.height = 1.0
	ceiling.shape = cyl
	ceiling.position = Vector3(0, CEILING_Y, 0)
	sky.add_child(ceiling)
	arena.add_child(sky)
	arena.add_child(_box("FlatWall", Vector3(FLAT_WALL_X, 15, 0), Vector3(1, 30, 40)))
	arena.add_child(_box("Building", BUILDING_POS, Vector3(10, 10, 10)))
	_border = ArenaBorder.new()
	_border.name = "Border"
	_border.border_built.connect(func() -> void: _border_built = true)
	arena.add_child(_border)
	add_child(arena)
	_p = PLAYER_SCENE.instantiate() as Player
	add_child(_p)
	await get_tree().physics_frame
	await get_tree().physics_frame


func _box(n: String, pos: Vector3, size: Vector3) -> CSGBox3D:
	var b: CSGBox3D = CSGBox3D.new()
	b.name = n
	b.size = size
	b.position = pos
	b.use_collision = true
	b.collision_layer = Motor.L_WALL
	return b


# --- runs ----------------------------------------------------------------------------------------

## Yaw that faces dir (Basis(UP, yaw) * FORWARD == dir).
func _yaw_of(dir: Vector3) -> float:
	return atan2(-dir.x, -dir.z)


## Steps until the run started and then ended (or max ticks). Records the horizontal speed of
## every tick spent wall-running. `follow` gives the tangent to face each tick; `hold` keeps the
## run on (wallrun_t and the fall reset each tick) for a long, level run.
func _record(follow: Callable, max_ticks: int, hold: bool, stop_arc: float = -1.0) -> Dictionary:
	var speeds: PackedFloat32Array = []
	var started: bool = false
	var end_t: float = 0.0
	var start_angle: float = 0.0
	var arc: float = 0.0
	var max_normal_turn: float = 0.0
	var start_n: Vector3 = Vector3.ZERO
	for i: int in max_ticks:
		var t: Vector3 = follow.call() as Vector3
		_set_input(Vector2(0, -1), _yaw_of(t))
		if hold and started:
			_p.motor.wallrun_t = 0.0
			_p.velocity.y = 0.0
		await _step()
		if _p.motor.wallrunning:
			if not started:
				started = true
				start_angle = atan2(_p.global_position.z, _p.global_position.x)
				start_n = _p.motor.wall_normal
			speeds.append(_hspeed())
			end_t = _p.motor.wallrun_t
			arc = absf(angle_difference(start_angle, atan2(_p.global_position.z, _p.global_position.x)))
			max_normal_turn = maxf(max_normal_turn, rad_to_deg(start_n.angle_to(_p.motor.wall_normal)))
			if stop_arc > 0.0 and arc >= stop_arc:
				break
		elif started:
			break
	return {"speeds": speeds, "end_t": end_t, "arc": arc, "still_running": _p.motor.wallrunning, "normal_turn": max_normal_turn}


func _flat_run(h: float = 2.0) -> Dictionary:
	await _place(Vector3(FLAT_WALL_X + 0.5 + 0.6, h, 15.0), Vector3(0, 2, -START_SPEED), _yaw_of(Vector3.FORWARD))
	return await _record(func() -> Vector3: return Vector3.FORWARD, 200, false)


## Starts beside the border at angle 0 (x = R - 0.6), running counter-clockwise (+Z first).
func _border_tangent() -> Vector3:
	var a: float = atan2(_p.global_position.z, _p.global_position.x)
	return Vector3(-sin(a), 0, cos(a))


func _border_run(h: float, quarter: bool) -> Dictionary:
	await _place(Vector3(R - 0.6, h, 0.0), Vector3(0, 2, START_SPEED), _yaw_of(Vector3.BACK))
	var r: Dictionary
	if quarter:
		r = await _record(_border_tangent, QUARTER_LAP_TICKS_MAX, true, PI * 0.5)
	else:
		r = await _record(_border_tangent, 200, false)
	var s: PackedFloat32Array = r["speeds"]
	print("INFO border %s at %.0f m: %d ticks, min %.3f, max %.3f, end_t %.3f, arc %.1f deg, normal turned %.1f deg" % ["quarter lap" if quarter else "run", h, s.size(), _min(s), _max(s), r["end_t"], rad_to_deg(r["arc"]), r["normal_turn"]])
	return r


## Tick for tick against the flat run (past its end, against its last speed).
func _compare(run: Dictionary, flat: PackedFloat32Array, what: String) -> void:
	var s: PackedFloat32Array = run["speeds"]
	_check(s.size() > 0, "%s starts" % what)
	var worst: float = INF
	var worst_at: int = -1
	for k: int in s.size():
		var ref: float = flat[mini(k, flat.size() - 1)]
		var ratio: float = s[k] / ref
		if ratio < worst:
			worst = ratio
			worst_at = k
	_check(worst >= SPEED_TOL, "%s: speed never under %.0f%% of the flat run (worst %.1f%% at tick %d)" % [what, SPEED_TOL * 100.0, worst * 100.0, worst_at])


func _corner_run() -> void:
	var corner_z: float = BUILDING_POS.z + 5.0
	var face_x: float = BUILDING_POS.x - 5.0
	await _place(Vector3(face_x - 0.6, 3.0, BUILDING_POS.z - 4.0), Vector3(0, 2, START_SPEED), _yaw_of(Vector3.BACK))
	var started: bool = false
	var ended_z: float = INF
	var worst_n: float = 1.0
	var max_x: float = -INF
	for i: int in 200:
		_set_input(Vector2(0, -1), _yaw_of(Vector3.BACK))
		await _step()
		if _p.motor.wallrunning:
			started = true
			worst_n = minf(worst_n, _p.motor.wall_normal.dot(Vector3.LEFT))
			max_x = maxf(max_x, _p.global_position.x)
		elif started:
			ended_z = _p.global_position.z
			break
	_check(started, "(c) run along the building face starts")
	_check(ended_z <= corner_z + 0.5, "(c) run ends at the outside corner (ended at z=%.2f, corner z=%.2f)" % [ended_z, corner_z])
	_check(worst_n > 0.999, "(c) wall normal stays the building face's during the run (worst dot %.4f)" % worst_n)
	_check(max_x < face_x, "(c) the run never wraps round the corner (max x %.2f, face x %.2f)" % [max_x, face_x])


# --- ring ----------------------------------------------------------------------------------------

func _check_ring_closed() -> void:
	var body: StaticBody3D = _border.body()
	_check(body != null, "(d) ArenaBorder has a collision body")
	if body == null:
		return
	var space: PhysicsDirectSpaceState3D = _p.get_world_3d().direct_space_state
	var vertex_r: float = R / cos(PI / float(_border.segments))
	var bad: Array[String] = []
	for h: float in [0.1, 12.0, CEILING_Y - 1.0]:
		for i: int in 360:
			var a: float = deg_to_rad(float(i) + 0.5)
			var d: Vector3 = Vector3(cos(a), 0, sin(a))
			var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(Vector3(0, h, 0) + d * (R - 1.0), Vector3(0, h, 0) + d * (R + 3.0), Motor.MASK_FULL)
			var hit: Dictionary = space.intersect_ray(q)
			var hr: float = _xz_len(hit["position"]) if not hit.is_empty() else -1.0
			if hit.is_empty() or hit["collider"] != body or hr < R - 0.01 or hr > vertex_r + 0.01:
				bad.append("h=%.1f a=%d r=%.3f" % [h, i, hr])
	_check(bad.is_empty(), "(d) rays out at 360 directions x 3 heights hit the border's inner face at r %.2f..%.2f (%d bad%s)" % [R, vertex_r, bad.size(), "" if bad.is_empty() else ": " + ", ".join(bad.slice(0, 4))])


func _sprint_out() -> void:
	var worst: float = 0.0
	for k: int in 8:
		var a: float = TAU * float(k) / 8.0 + deg_to_rad(1.875) * float(k % 2)  # facet middles and seams
		var d: Vector3 = Vector3(cos(a), 0, sin(a))
		await _place(d * (R - 3.0) + Vector3(0, 0.05, 0), d * 7.0, _yaw_of(d))
		for i: int in 45:
			_set_input(Vector2(0, -1), _yaw_of(d), i % 15 == 0, true)
			await _step()
			worst = maxf(worst, _xz_len(_p.global_position))
	_check(worst <= R - _p.motor.tuning.radius + 0.05, "(d) sprinting and jumping straight out never passes the border (max r %.3f)" % worst)


func _xz_len(v: Vector3) -> float:
	return Vector2(v.x, v.z).length()


func _min(a: PackedFloat32Array) -> float:
	var m: float = INF
	for x: float in a:
		m = minf(m, x)
	return m


func _max(a: PackedFloat32Array) -> float:
	var m: float = -INF
	for x: float in a:
		m = maxf(m, x)
	return m
