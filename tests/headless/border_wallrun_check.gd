extends MoveTestBase
## Wall runs along the curved arena border keep speed like a flat wall, and the border holds.
## A scratch arena: Floor (24-gon, as the arenas) + SkyBarrier/Ceiling + an ArenaBorder, a flat
## 40 m test wall, a building box (outside corner), buildings whose straight 10 m face ends in a 45-
## and a 20-degree bend, round 24-sided towers (r 3 / 3.5 / 4.5 m, as the Rim domes) and a round
## wall of 1 m, 7-degree facets. Built at the medium radius (52 m), then again at the small one
## (39 m, the tightest curve). Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/border_wallrun_check.tscn
## (a) flat-wall run: speed profile; (b) border runs at 2 m and 12 m, from a facet's middle and
## from 0.1 m before a seam: speed never more than 5% under (a) tick for tick, and the run lasts as
## long as a flat run from there (the full wallrun_time at 12 m); then a quarter lap with the run
## held on (wallrun_t and the fall reset each tick, "at wall-run speed"), same 5% rule, never
## losing the wall; (c) a run along a building face ends at its outside corner (no wrap), and at
## either bend exactly as with wall following off; towers' runs end exactly as with following off;
## on the 7-degree wall at most the first turn is followed (the per-metre gate); (d) the ring
## closes the Floor: rays out at 360 directions x 3 heights hit the border's inner face at the
## Floor radius, the ground is flush right up to the ring, and sprinting out never passes it.

const RADII: Array[float] = [52.0, 39.0]
const CEILING_Y: float = 57.0
const SPEED_TOL: float = 0.95
const FLAT_WALL_X: float = -10.0  ## a 1 m thick, 40 m long wall, face at x = -9.5, normal +X
const BUILDING_POS: Vector3 = Vector3(10, 5, -10)  ## 10 x 10 x 10 box: west face x = 5, corner at z = -5
const CHAMFER_POS: Vector3 = Vector3(20, 5, 8)  ## 10 x 10 x 10 box: west face x = 15 up to z = 13, then a 45-degree face
const CHAMFER_LEN: float = 4.0  ## length of a bent building's bend face
const BEND_POS: Vector3 = Vector3(0, 5, 25)  ## 10 x 10 x 10 box: west face x = -5 up to z = 30, then a BEND_DEG face
const BEND_DEG: float = 20.0
## Round 24-sided towers spanning the Rim domes' radii (3-4.5 m): [centre, radius, sides].
const TOWERS: Array[Array] = [[Vector3(-25, 5, -15), 3.5, 24], [Vector3(-25, 5, 0), 3.0, 24], [Vector3(-25, 5, 15), 4.5, 24]]
## A round wall of 1 m facets turning ~7 degrees each (7 deg/m: under the per-step cap, over the
## per-metre gate): 51 sides, corner radius 0.5 / sin(180/51 deg).
const CURVE7_POS: Vector3 = Vector3(0, 5, -26)
const CURVE7_SIDES: int = 51
const CURVE7_R: float = 8.12
const START_SPEED: float = 8.0
const QUARTER_LAP_TICKS_MAX: int = 900

var _r: float = 52.0
var _arena: Node3D
var _border: ArenaBorder
var _border_built: bool = false


func _ready() -> void:
	get_tree().create_timer(175.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	_p = PLAYER_SCENE.instantiate() as Player
	var flat_speeds: PackedFloat32Array = []
	var flat_end: Dictionary = {}
	for r: float in RADII:
		await _build_arena(r)
		_check(_border_built, "r=%.0f: ArenaBorder emitted border_built" % r)
		if flat_speeds.is_empty():
			var flat: Dictionary = await _flat_run()
			flat_speeds = flat["speeds"]
			_check(flat_speeds.size() > 60, "(a) flat-wall run lasts over 1.0 s (%d ticks, %.3f s)" % [flat_speeds.size(), flat["end_t"]])
			print("INFO flat profile: start %.3f, 0.5 s %.3f, 1.0 s %.3f, min %.3f, max %.3f" % [flat_speeds[0], flat_speeds[mini(30, flat_speeds.size() - 1)], flat_speeds[mini(60, flat_speeds.size() - 1)], _min(flat_speeds), _max(flat_speeds)])
			for h: float in [2.0, 12.0]:
				flat_end[h] = (await _flat_run(h))["end_t"]
		for h: float in [2.0, 12.0]:
			# A run low down can land before wallrun_time: it must last as long as a flat-wall run
			# from the same height, and the full wallrun_time where that one does.
			var b: Dictionary = await _border_run(h, false)
			_compare(b, flat_speeds, "(b) r=%.0f border run at %.0f m" % [r, h])
			_check(float(b["end_t"]) >= float(flat_end[h]) - 0.0001, "(b) r=%.0f border run at %.0f m lasts as long as the flat run from there (%.3f s vs %.3f s; wallrun_time %.2f)" % [r, h, b["end_t"], flat_end[h], _p.motor.tuning.wallrun_time])
			if h >= 12.0:
				_check(float(b["end_t"]) >= _p.motor.tuning.wallrun_time - 0.0001, "(b) r=%.0f border run at %.0f m lasts its full wallrun_time (%.3f s)" % [r, h, b["end_t"]])
		# Starting 0.1 m before a seam (the first turn comes at once: it must not wait on the
		# per-metre gate with a stale normal).
		var seam_a: float = PI / float(_border.segments) - 0.1 / r
		for h: float in [2.0, 12.0]:
			var s: Dictionary = await _border_run(h, false, seam_a)
			_compare(s, flat_speeds, "(b) r=%.0f border run at %.0f m from 0.1 m before a seam" % [r, h])
			_check(float(s["end_t"]) >= float(flat_end[h]) - 0.0001, "(b) r=%.0f border run at %.0f m from 0.1 m before a seam lasts as long as the flat run (%.3f s vs %.3f s)" % [r, h, s["end_t"], flat_end[h]])
		for h: float in [2.0, 12.0]:
			var q: Dictionary = await _border_run(h, true)
			_compare(q, flat_speeds, "(b) r=%.0f quarter lap at %.0f m" % [r, h])
			_check(float(q["arc"]) >= PI * 0.5, "(b) r=%.0f quarter lap at %.0f m covers a quarter lap on the wall (%.1f deg)" % [r, h, rad_to_deg(q["arc"])])
		if r == RADII[0]:
			await _corner_run()
			await _chamfer_run()
			await _tower_runs()
		_check_ring_closed()
		await _sprint_out()
	_finish()


# --- scene ---------------------------------------------------------------------------------------

## A fresh scratch arena with Floor radius r (the player stays, re-placed by each run).
func _build_arena(r: float) -> void:
	_r = r
	if _arena != null:
		remove_child(_arena)
		_arena.free()
	_border_built = false
	_arena = Node3D.new()
	_arena.name = "Scratch"
	var floor_cyl: CSGCylinder3D = CSGCylinder3D.new()
	floor_cyl.name = "Floor"
	floor_cyl.radius = r
	floor_cyl.height = 1.0
	floor_cyl.sides = 24
	floor_cyl.position = Vector3(0, -0.5, 0)
	floor_cyl.use_collision = true
	floor_cyl.collision_layer = Motor.L_SOLID
	_arena.add_child(floor_cyl)
	var sky: StaticBody3D = StaticBody3D.new()
	sky.name = "SkyBarrier"
	sky.collision_layer = Motor.L_SKY
	sky.collision_mask = 0
	var ceiling: CollisionShape3D = CollisionShape3D.new()
	ceiling.name = "Ceiling"
	var cyl: CylinderShape3D = CylinderShape3D.new()
	cyl.radius = r + 2.0
	cyl.height = 1.0
	ceiling.shape = cyl
	ceiling.position = Vector3(0, CEILING_Y, 0)
	sky.add_child(ceiling)
	_arena.add_child(sky)
	_arena.add_child(_box("FlatWall", Vector3(FLAT_WALL_X, 15, 0), Vector3(1, 30, 40)))
	_arena.add_child(_box("Building", BUILDING_POS, Vector3(10, 10, 10)))
	_add_bent_building("Chamfered", CHAMFER_POS, 45.0)
	_add_bent_building("Bent", BEND_POS, BEND_DEG)
	for t: Array in TOWERS + [[CURVE7_POS, CURVE7_R, CURVE7_SIDES]]:
		var tower: CSGCylinder3D = CSGCylinder3D.new()
		tower.name = "Tower"
		tower.radius = t[1]
		tower.height = 10.0
		tower.sides = t[2]
		tower.position = t[0]
		tower.use_collision = true
		tower.collision_layer = Motor.L_WALL
		_arena.add_child(tower, true)
	_border = ArenaBorder.new()
	_border.name = "Border"
	_border.border_built.connect(func() -> void: _border_built = true)
	_arena.add_child(_border)
	add_child(_arena)
	if _p.get_parent() == null:
		add_child(_p)
	await get_tree().physics_frame
	await get_tree().physics_frame


## A 10 x 10 x 10 box at pos whose straight 10 m west face (x = pos.x - 5) ends, at
## z = pos.z + 5, in a face turned deg degrees away (convex): local Z along it, local X inward.
func _add_bent_building(n: String, pos: Vector3, deg: float) -> void:
	_arena.add_child(_box(n, pos, Vector3(10, 10, 10)))
	var a: float = deg_to_rad(deg)
	var start: Vector3 = Vector3(pos.x - 5.0, pos.y, pos.z + 5.0)
	var along: Vector3 = Vector3(sin(a), 0, cos(a))
	var inward: Vector3 = Vector3(cos(a), 0, -sin(a))
	var bend: CSGBox3D = _box(n + "Bend", start + along * CHAMFER_LEN * 0.5 + inward * 1.0, Vector3(2, 10, CHAMFER_LEN))
	bend.basis = Basis(Vector3.UP, a)
	_arena.add_child(bend)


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
## every tick spent wall-running. `follow` gives the direction to face each tick; `hold` keeps the
## run on (wallrun_t and the fall reset each tick) for a long, level run. `centre`: the arc is
## measured round this point.
func _record(follow: Callable, max_ticks: int, hold: bool, stop_arc: float = -1.0, centre: Vector3 = Vector3.ZERO) -> Dictionary:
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
		var rel: Vector3 = _p.global_position - centre
		if _p.motor.wallrunning:
			if not started:
				started = true
				start_angle = atan2(rel.z, rel.x)
				start_n = _p.motor.wall_normal
			speeds.append(_hspeed())
			end_t = _p.motor.wallrun_t
			arc = absf(angle_difference(start_angle, atan2(rel.z, rel.x)))
			max_normal_turn = maxf(max_normal_turn, rad_to_deg(start_n.angle_to(_p.motor.wall_normal)))
			if stop_arc > 0.0 and arc >= stop_arc:
				break
		elif started:
			break
	return {"speeds": speeds, "end_t": end_t, "arc": arc, "still_running": _p.motor.wallrunning, "normal_turn": max_normal_turn}


func _flat_run(h: float = 2.0) -> Dictionary:
	await _place(Vector3(FLAT_WALL_X + 0.5 + 0.6, h, 15.0), Vector3(0, 2, -START_SPEED), _yaw_of(Vector3.FORWARD))
	return await _record(func() -> Vector3: return Vector3.FORWARD, 200, false)


## Counter-clockwise tangent round `centre` at the player (+Z first from angle 0).
func _tangent_round(centre: Vector3) -> Vector3:
	var a: float = atan2(_p.global_position.z - centre.z, _p.global_position.x - centre.x)
	return Vector3(-sin(a), 0, cos(a))


## Starts beside the border at angle 0 (x = r - 0.6), running counter-clockwise (+Z first).
func _border_run(h: float, quarter: bool, start_a: float = 0.0) -> Dictionary:
	var out: Vector3 = Vector3(cos(start_a), 0, sin(start_a))
	var along: Vector3 = Vector3(-sin(start_a), 0, cos(start_a))
	await _place(out * (_r - 0.6) + Vector3(0, h, 0), along * START_SPEED + Vector3(0, 2, 0), _yaw_of(along))
	var follow: Callable = _tangent_round.bind(Vector3.ZERO)
	var r: Dictionary
	if quarter:
		r = await _record(follow, QUARTER_LAP_TICKS_MAX, true, PI * 0.5)
	else:
		r = await _record(follow, 200, false)
	var s: PackedFloat32Array = r["speeds"]
	print("INFO r=%.0f border %s at %.0f m from %.3f deg: %d ticks, min %.3f, max %.3f, end_t %.3f, arc %.1f deg, normal turned %.1f deg" % [_r, "quarter lap" if quarter else "run", h, rad_to_deg(start_a), s.size(), _min(s), _max(s), r["end_t"], rad_to_deg(r["arc"]), r["normal_turn"]])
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
	var r: Dictionary = await _face_run(face_x, BUILDING_POS.z - 4.0)
	_check(r["started"], "(c) run along the building face starts")
	_check(float(r["ended_z"]) <= corner_z + 0.5, "(c) run ends at the outside corner (ended at z=%.2f, corner z=%.2f)" % [r["ended_z"], corner_z])
	_check(float(r["worst_n"]) > 0.999, "(c) wall normal stays the building face's during the run (worst dot %.4f)" % r["worst_n"])
	_check(float(r["max_x"]) < face_x, "(c) the run never wraps round the corner (max x %.2f, face x %.2f)" % [r["max_x"], face_x])


## Along the west face (normal -X) of a bent building, into its bend: the 45-degree chamfer, and
## a 20-degree bend after the straight 10 m wall (gentle enough per metre after that run that only
## the wallrun_follow_deg cap stops it).
func _chamfer_run() -> void:
	for b: Array in [[CHAMFER_POS, 45.0], [BEND_POS, BEND_DEG]]:
		var pos: Vector3 = b[0]
		var deg: float = b[1]
		var face_x: float = pos.x - 5.0
		var seam_z: float = pos.z + 5.0
		var r: Dictionary = await _face_run(face_x, pos.z - 4.0)
		var shipped: MoveTuning = _p.motor.tuning
		var off_t: MoveTuning = shipped.duplicate() as MoveTuning
		off_t.wallrun_follow_deg = 0.0
		off_t.wallrun_follow_max_deg_per_m = 0.0
		_p.motor.tuning = off_t
		var off: Dictionary = await _face_run(face_x, pos.z - 4.0)
		_p.motor.tuning = shipped
		_check(r["started"], "(c) run along the %.0f-degree bent building's face starts" % deg)
		# A shallow bend stays in the wall probe's reach a little past its start (slack / tan(deg)),
		# so: exactly where a run with wall following off ends, and within 3 m of the bend.
		_check(absf(float(r["ended_z"]) - float(off["ended_z"])) < 0.01 and float(r["ended_z"]) <= seam_z + 3.0, "(c) run ends at the %.0f-degree bend, as with following off (ended at z=%.2f vs %.2f, bend from z=%.2f)" % [deg, r["ended_z"], off["ended_z"], seam_z])
		_check(float(r["worst_n"]) > 0.999, "(c) wall normal never turns onto the %.0f-degree bend (worst dot %.4f)" % [deg, r["worst_n"]])


## Runs +Z beside a west-facing face at x = face_x from z0, facing +Z.
func _face_run(face_x: float, z0: float) -> Dictionary:
	await _place(Vector3(face_x - 0.6, 3.0, z0), Vector3(0, 2, START_SPEED), _yaw_of(Vector3.BACK))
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
	return {"started": started, "ended_z": ended_z, "worst_n": worst_n, "max_x": max_x}


## Round each tower, facing along it (a player trying to orbit it), from its west side heading
## -Z (counter-clockwise), with the shipped tuning and again with wall following off (the old
## motor's behaviour). Towers whose facets turn more than wallrun_follow_deg must behave exactly
## as with following off; a curve of small facets under the cap (7 degrees every metre) is the
## per-metre gate's: at most the run's first turn (the start allowance) is followed, then it ends.
func _tower_runs() -> void:
	for t: Array in TOWERS + [[CURVE7_POS, CURVE7_R, CURVE7_SIDES]]:
		var pos: Vector3 = t[0]
		var r: float = t[1]
		var sides: int = t[2]
		var facet_deg: float = 360.0 / float(sides)
		var shipped: MoveTuning = _p.motor.tuning
		var on: Dictionary = await _tower_run(pos, r)
		var off_t: MoveTuning = shipped.duplicate() as MoveTuning
		off_t.wallrun_follow_deg = 0.0
		off_t.wallrun_follow_max_deg_per_m = 0.0
		_p.motor.tuning = off_t
		var off: Dictionary = await _tower_run(pos, r)
		_p.motor.tuning = shipped
		var on_s: PackedFloat32Array = on["speeds"]
		var off_s: PackedFloat32Array = off["speeds"]
		var tag: String = "(c) round wall r=%.2f, %d sides (%.2f-degree facets)" % [r, sides, facet_deg]
		print("INFO %s: following on %d ticks, arc %.1f deg, normal turned %.2f deg, %.3f s; off %d ticks, arc %.1f deg" % [tag, on_s.size(), rad_to_deg(on["arc"]), on["normal_turn"], on["end_t"], off_s.size(), rad_to_deg(off["arc"])])
		_check(on_s.size() > 0 and off_s.size() > 0, "%s: runs round it start" % tag)
		if facet_deg > shipped.wallrun_follow_deg:
			_check(float(on["normal_turn"]) < 0.01, "%s: its seams are never followed (normal turned %.2f deg)" % [tag, on["normal_turn"]])
			_check(on_s.size() == off_s.size(), "%s: a run round it lasts exactly as with wall following off (%d vs %d ticks)" % [tag, on_s.size(), off_s.size()])
			# The arc is measured round the centre while the run carries on straight past the seam,
			# so the old motor's run already reads a little over two facets: no further than that.
			_check(float(on["arc"]) <= float(off["arc"]) + deg_to_rad(1.0) and float(on["end_t"]) < shipped.wallrun_time - 0.1, "%s: the run ends at its first seams, as with following off (%.1f vs %.1f deg round it, %.3f s)" % [tag, rad_to_deg(on["arc"]), rad_to_deg(off["arc"]), on["end_t"]])
		else:
			_check(float(on["normal_turn"]) <= facet_deg + 0.1, "%s: the per-metre gate follows at most the first seam (normal turned %.2f deg)" % [tag, on["normal_turn"]])
			# One turn followed means the straight run past the next seams starts one facet later.
			_check(float(on["arc"]) <= float(off["arc"]) + deg_to_rad(2.0 * facet_deg) and float(on["end_t"]) < shipped.wallrun_time - 0.5, "%s: the run ends about a facet past where it does with following off (%.1f vs %.1f deg round it, %.3f s)" % [tag, rad_to_deg(on["arc"]), rad_to_deg(off["arc"]), on["end_t"]])


func _tower_run(pos: Vector3, r: float) -> Dictionary:
	var start: Vector3 = pos + Vector3(-(r + 0.6), 3.0 - pos.y, 0)
	await _place(start, Vector3(0, 2, -START_SPEED), _yaw_of(Vector3.FORWARD))
	return await _record(_tangent_round.bind(pos), 200, false, -1.0, pos)


# --- ring ----------------------------------------------------------------------------------------

func _check_ring_closed() -> void:
	var body: StaticBody3D = _border.body()
	_check(body != null, "(d) r=%.0f: ArenaBorder has a collision body" % _r)
	if body == null:
		return
	var space: PhysicsDirectSpaceState3D = _p.get_world_3d().direct_space_state
	var vertex_r: float = _r / cos(PI / float(_border.segments))
	var bad: Array[String] = []
	for h: float in [0.1, 12.0, CEILING_Y - 1.0]:
		for i: int in 360:
			var a: float = deg_to_rad(float(i) + 0.5)
			var d: Vector3 = Vector3(cos(a), 0, sin(a))
			var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(Vector3(0, h, 0) + d * (_r - 1.0), Vector3(0, h, 0) + d * (_r + 3.0), Motor.MASK_FULL | Motor.L_BORDER)
			var hit: Dictionary = space.intersect_ray(q)
			var hr: float = _xz_len(hit["position"]) if not hit.is_empty() else -1.0
			if hit.is_empty() or hit["collider"] != body or hr < _r - 0.01 or hr > vertex_r + 0.01:
				bad.append("h=%.1f a=%d r=%.3f" % [h, i, hr])
	_check(bad.is_empty(), "(d) r=%.0f: rays out at 360 directions x 3 heights hit the border's inner face at r %.2f..%.2f (%d bad%s)" % [_r, _r, vertex_r, bad.size(), "" if bad.is_empty() else ": " + ", ".join(bad.slice(0, 4))])
	# No moat at the ground: the Floor is a 24-gon whose edges fall ~0.44 m short of the ring, so
	# straight down just inside the ring there must still be ground flush with the Floor's top.
	var holes: Array[String] = []
	for i: int in 720:
		var a: float = deg_to_rad(float(i) * 0.5 + 0.25)
		var d: Vector3 = Vector3(cos(a), 0, sin(a))
		for inset: float in [0.02, 0.2, 0.45]:
			var p: Vector3 = d * (_r - inset)
			var down: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3(0, 1, 0), p + Vector3(0, -2, 0), Motor.MASK_FULL))
			var y: float = (down["position"] as Vector3).y if not down.is_empty() else -INF
			if absf(y) > 0.001:
				holes.append("a=%.2f inset %.2f y=%.3f" % [rad_to_deg(a), inset, y])
	_check(holes.is_empty(), "(d) r=%.0f: ground flush with the Floor's top right up to the ring (720 directions x 3 insets, %d holes%s)" % [_r, holes.size(), "" if holes.is_empty() else ": " + ", ".join(holes.slice(0, 4))])


func _sprint_out() -> void:
	var worst: float = 0.0
	for k: int in 8:
		var a: float = TAU * float(k) / 8.0 + deg_to_rad(1.875) * float(k % 2)  # facet middles and seams
		var d: Vector3 = Vector3(cos(a), 0, sin(a))
		await _place(d * (_r - 3.0) + Vector3(0, 0.05, 0), d * 7.0, _yaw_of(d))
		for i: int in 45:
			_set_input(Vector2(0, -1), _yaw_of(d), i % 15 == 0, true)
			await _step()
			worst = maxf(worst, _xz_len(_p.global_position))
	_check(worst <= _r - _p.motor.tuning.radius + 0.05, "(d) r=%.0f: sprinting and jumping straight out never passes the border (max r %.3f)" % [_r, worst])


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
