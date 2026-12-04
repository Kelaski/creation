extends MoveTestBase
## Running into small props (cars, benches, news boxes, planters, bus stops, furniture boxes, sign
## carriers) and a plain box wall: the player meets the face and slides along it as the geometry
## says, at any frame rate. Each prop's -X face, sprinting head-on and 30 / 60 / 80 degrees off it,
## twice: ticks in physics frames, and ticks from the process loop at RENDER_FPS (as a match runs
## them: netfox's physics_factor is then tick time / frame time, not 1).
##  (a) the same ticks move the same whatever the frame rate (MATCH meters apart at most);
##  (b) head-on, you reach the face (not held off it) with at most STOP_GO stop-go cycles;
##  (c) glancing, along the face you keep sin(angle) x sprint speed (SLIDE_KEEP of it), with no
##      tick-to-tick speed sawtooth (reversals over WOBBLE m/s) on the way in or along it.
##   godot --headless --path . res://tests/headless/prop_contact_check.tscn

const RENDER_FPS: int = 240
const RUN_TICKS: int = 70
const SPRINT: float = 7.4
const MATCH: float = 0.01
const TOUCH: float = 0.02 + 0.001  ## this close (meters) to the face is touching it: 2 cm plus the body's safe margin
const SLIDE_KEEP: float = 0.9
## Speed reversals over this (m/s) on the way in or along the face are a sawtooth.
const WOBBLE: float = 0.6
## Head-on, you run up to the face and stop there: no stop-go at all. (The old wall look-ahead
## dropped the whole push the tick before contact, leaving you up to 12 cm short and stepping in
## over up to 3 stop-go cycles; with the border held round by the motor it is gone.)
const STOP_GO: int = 0
const ANGLES: Array[float] = [0.0, 30.0, 60.0, 80.0]
const PROPS: PackedStringArray = ["res://props/street/car_a.tscn", "res://props/street/bench.tscn", "res://props/street/news_box.tscn", "res://props/street/planter.tscn", "res://props/street/bus_stop.tscn", "res://props/buildings/signs/monument.tscn"]

var _floor: StaticBody3D
var _process_ticks: bool = false
var _tick_due: bool = false


func _process(_delta: float) -> void:
	if _tick_due:
		_tick_due = false
		_tick += 1
		_p._rollback_tick(DT, _tick, true)


## A tick in a physics frame, or (process mode) from the process loop.
func _step() -> void:
	if not _process_ticks:
		await super()
		return
	_tick_due = true
	while _tick_due:
		await get_tree().process_frame


func _ready() -> void:
	get_tree().create_timer(170.0).timeout.connect(func() -> void:
		Engine.max_fps = 0
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	_floor = StaticBody3D.new()
	_floor.collision_layer = Motor.L_SOLID
	var cs: CollisionShape3D = CollisionShape3D.new()
	var bs: BoxShape3D = BoxShape3D.new()
	bs.size = Vector3(200, 1, 200)
	cs.shape = bs
	cs.position = Vector3(0, -0.5, 0)
	_floor.add_child(cs)
	add_child(_floor)
	_p = PLAYER_SCENE.instantiate() as Player
	add_child(_p)
	await get_tree().physics_frame
	var targets: Array[Node3D] = [_box_wall()]
	for path: String in PROPS:
		targets.append((load(path) as PackedScene).instantiate() as Node3D)
	var furniture: BlockoutBox = BlockoutBox.new()
	furniture.size = Vector3(2.0, 0.9, 1.0)
	furniture.name = "blockout_desk"
	targets.append(furniture)
	for n: Node3D in targets:
		add_child(n)
		await get_tree().physics_frame
		await get_tree().physics_frame
		var bodies: Array[StaticBody3D] = _bodies_of(n)
		for a: float in ANGLES:
			await _check_run(n.name, bodies, a)
		n.queue_free()
		await get_tree().physics_frame
	Engine.max_fps = 0
	_finish()


func _box_wall() -> Node3D:
	var sb: StaticBody3D = StaticBody3D.new()
	sb.name = "box_wall"
	sb.collision_layer = Motor.L_WALL
	sb.collision_mask = 0
	var cs: CollisionShape3D = CollisionShape3D.new()
	var bs: BoxShape3D = BoxShape3D.new()
	bs.size = Vector3(6, 3, 6)
	cs.shape = bs
	cs.position = Vector3(0, 1.5, 0)
	sb.add_child(cs)
	return sb


## The prop's collision bodies (a sign carrier has several).
func _bodies_of(n: Node) -> Array[StaticBody3D]:
	var out: Array[StaticBody3D] = []
	if n is StaticBody3D:
		out.append(n as StaticBody3D)
	for c: Node in n.find_children("*", "StaticBody3D", true, false):
		out.append(c as StaticBody3D)
	return out


## Bounds of the bodies' shapes (world).
func _bounds(bodies: Array[StaticBody3D]) -> AABB:
	var out: AABB = AABB()
	var first: bool = true
	for b: StaticBody3D in bodies:
		for c: Node in b.get_children():
			var cs: CollisionShape3D = c as CollisionShape3D
			if cs != null and cs.shape != null:
				var bb: AABB = cs.global_transform * cs.shape.get_debug_mesh().get_aabb()
				out = bb if first else out.merge(bb)
				first = false
	return out


func _check_run(pname: String, body: Array[StaticBody3D], a: float) -> void:
	var phys: Array = await _run(body, a, false)
	var proc: Array = await _run(body, a, true)
	var label: String = "%s, %.0f deg off head-on" % [pname, a]
	var far: float = 0.0
	for i: int in mini((phys[0] as PackedVector3Array).size(), (proc[0] as PackedVector3Array).size()):
		far = maxf(far, (phys[0] as PackedVector3Array)[i].distance_to((proc[0] as PackedVector3Array)[i]))
	_check(far <= MATCH, "(a) %s: ticks at %d fps move as in physics frames (%.3f m apart at most, physics_factor %.2f)" % [label, RENDER_FPS, far, proc[3]])
	for r: Array in [phys, proc]:
		var mode: String = "process %d fps" % RENDER_FPS if r == proc else "physics frames"
		var speeds: PackedFloat32Array = r[1]
		var gaps: PackedFloat32Array = r[2]
		if a == 0.0:
			var reach: int = -1
			for i: int in gaps.size():
				if gaps[i] <= TOUCH:
					reach = i
					break
			var go: int = 0  # times you stop near the face and then move on again
			var stopped: bool = false
			for i: int in speeds.size():
				if gaps[i] > 1.0:
					continue
				if speeds[i] < 0.5:
					stopped = true
				elif stopped:
					go += 1
					stopped = false
			var seq: PackedStringArray = []
			for i: int in range(maxi(0, reach - 4), mini(speeds.size(), reach + 8)):
				seq.append("%.1f" % speeds[i])
			print("INFO head-on %s, %s: speeds round contact %s, rest gap %.3f m" % [pname_of(label), mode, ", ".join(seq), gaps[gaps.size() - 1]])
			_check(reach >= 0 and go <= STOP_GO, "(b) %s, %s: reaches the face (tick %d, closest %.3f m), %d stop-go cycles (at most %d)" % [label, mode, reach, _min(gaps), go, STOP_GO])
		else:
			var expect: float = SPRINT * sin(deg_to_rad(a))
			var first: int = -1
			var along_min: float = 999.0
			var wob: int = 0
			var worst: float = 0.0
			for i: int in gaps.size():
				if gaps[i] <= TOUCH and first < 0:
					first = i
			for i: int in range(2, speeds.size()):
				if gaps[i] > 0.6 and gaps[i - 2] > 0.6:
					continue  # nowhere near the face yet (or past its end)
				var d1: float = speeds[i - 1] - speeds[i - 2]
				var d2: float = speeds[i] - speeds[i - 1]
				if d1 * d2 < 0.0 and minf(absf(d1), absf(d2)) > WOBBLE:
					wob += 1
					worst = maxf(worst, minf(absf(d1), absf(d2)))
			if first >= 0:
				for i: int in range(first, mini(first + 20, speeds.size())):
					if gaps[i] <= TOUCH:
						along_min = minf(along_min, speeds[i])
			_check(first >= 0 and along_min < 999.0 and along_min >= expect * SLIDE_KEEP and wob == 0, "(c) %s, %s: along the face %.2f m/s at least (geometry %.2f), %d speed reversals over %.1f m/s (worst %.2f)" % [label, mode, along_min if along_min < 999.0 else -1.0, expect, wob, WOBBLE, worst])


func pname_of(label: String) -> String:
	return label.get_slice(",", 0)


func _min(v: PackedFloat32Array) -> float:
	var m: float = 999.0
	for x: float in v:
		m = minf(m, x)
	return m


## Sprints at the prop's -X face, `a` degrees off head-on: [positions, speeds (m/s moved per tick),
## gaps to the face, physics_factor seen].
func _run(body: Array[StaticBody3D], a: float, process_ticks: bool) -> Array:
	var box: AABB = _bounds(body)
	var face: Vector3 = Vector3(-1, 0, 0)
	var tangent: Vector3 = Vector3(0, 0, 1)
	var c: Vector3 = box.get_center()
	var hit_pt: Vector3 = Vector3(box.position.x - (_p.motor.tuning.radius + 0.02), 0.0, c.z)  # the capsule aimed 2 cm into the face
	var ar: float = deg_to_rad(a)
	var dir: Vector3 = (-face * cos(ar) + tangent * sin(ar)).normalized()
	var yaw: float = atan2(-dir.x, -dir.z)
	var start: Vector3 = hit_pt - dir * 3.0 - tangent * minf(box.size.z * 0.3, 1.5) * signf(sin(ar))
	await _place(start + Vector3(0, 0.02, 0), Vector3.ZERO, yaw)
	for i: int in 6:  # settle on the floor
		_set_input(Vector2.ZERO, yaw)
		await _step()
	_process_ticks = process_ticks
	Engine.max_fps = RENDER_FPS if process_ticks else 0
	var pos: PackedVector3Array = []
	var speeds: PackedFloat32Array = []
	var gaps: PackedFloat32Array = []
	var factor: float = 1.0
	var prev: Vector3 = _p.global_position
	for t: int in RUN_TICKS:
		_set_input(Vector2(0, -1), yaw)
		await _step()
		if process_ticks:
			factor = NetworkTime.physics_factor
		var now: Vector3 = _p.global_position
		pos.append(now)
		speeds.append(Vector2(now.x - prev.x, now.z - prev.z).length() / DT)
		prev = now
		var hit: KinematicCollision3D = KinematicCollision3D.new()
		var gap: float = 9.0
		if _p.test_move(_p.global_transform, face * -1.0, hit, 0.001, true, 4) and body.has(hit.get_collider()):
			gap = hit.get_travel().length()
		gaps.append(gap)
	_process_ticks = false
	Engine.max_fps = 0
	return [pos, speeds, gaps, factor]
