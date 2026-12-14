extends Node
## Robot hit shapes against what players see (docs/decisions/2026-12-07-scrapyard-mode.md, "Robot
## hit shapes"): every kind in every pose (standing, mid-stride, climbing with its arms up, and on
## the way between them) is shown by its RobotView, its real meshes become triangle colliders, and
## a grid of rays from all round is fired at both the triangles and RobotHitboxes. A shot that meets
## the model must meet the shape of the same part, and a shot that passes the model by more than a
## few centimeters must miss. Plus: the zones, the bat's box, the server's record of the pose
## (RobotSwarm.state_ago) against what a view shows for the same moment, and the debug drawing.
##   tests/tools/run_headless.sh robot_hitbox_check
## Exits 0 on a pass.

const KINDS: Array[StringName] = [&"standard", &"runner", &"heavy"]
const PARTS: Array[String] = ["Body", "Head", "ArmL", "ArmR", "LegL", "LegR"]
## pose name -> RobotPose value (stride phase, swing, climb).
const POSES: Dictionary[String, Vector4] = {
	"stand": Vector4.ZERO,
	"stride left": Vector4(PI * 0.5, 0.7, 0.0, 0.0),
	"stride right": Vector4(PI * 1.5, 0.7, 0.0, 0.0),
	"climb": Vector4(0.0, 0.5, 1.0, 0.0),
	"climb reaching": Vector4(PI * 0.5, 0.5, 1.0, 0.0),
	"starting a climb": Vector4(1.0, 0.6, 0.5, 0.0),
	"sneaking": Vector4(PI * 0.5, 0.7, -1.0, 0.0),
	"revving up": Vector4(PI * 1.5, 0.6, -1.0, 0.0),
	"dodging left": Vector4(PI * 0.5, 0.7, 0.0, -1.0),
	"dodging right": Vector4(PI * 1.5, 0.7, 0.0, 1.0),
}
const STEP: float = 0.06  ## m between rays
const GHOST_M: float = 0.04  ## a shot this far from the model must miss
const SLIP_M: float = 0.02  ## a shot this far inside the model's outline must hit
const FEET: Vector3 = Vector3(3.0, 1.0, -2.0)
const YAW: float = 0.7
const LAYER: int = 1 << 19

var _failed: int = 0
var _bodies: Dictionary[String, StaticBody3D] = {}


func _ready() -> void:
	get_tree().create_timer(600.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	for id: StringName in KINDS:
		await _against_the_model(id)
	_zones()
	_bat_box()
	_rewind()
	_view_agrees()
	_debug_drawing()
	_cost()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _kind(id: StringName) -> RobotKind:
	return RobotSwarm.KINDS[id]


# ---- the shapes against the real meshes

func _against_the_model(id: StringName) -> void:
	var v: RobotView = RobotView.create(_kind(id))
	add_child(v)
	_colliders(v)
	for pose_name: String in POSES:
		var pose: Vector4 = POSES[pose_name]
		_show(v, pose)
		for part: String in PARTS:
			_bodies[part].global_transform = v.part(part).global_transform
		await get_tree().physics_frame
		await get_tree().physics_frame
		_compare("%s, %s" % [id, pose_name], _kind(id), pose)
	v.queue_free()
	for b: StaticBody3D in _bodies.values():
		b.queue_free()
	_bodies.clear()
	await get_tree().physics_frame


func _show(v: RobotView, pose: Vector4) -> void:
	v.global_position = FEET
	v.rotation.y = YAW
	v.show_pose(pose)


## One triangle collider per part of `v`'s model, from the meshes players see.
func _colliders(v: RobotView) -> void:
	for part: String in PARTS:
		var mi: MeshInstance3D = v.part(part) as MeshInstance3D
		var shape: ConcavePolygonShape3D = ConcavePolygonShape3D.new()
		shape.set_faces(mi.mesh.get_faces())
		shape.backface_collision = true
		var cs: CollisionShape3D = CollisionShape3D.new()
		cs.shape = shape
		var b: StaticBody3D = StaticBody3D.new()
		b.collision_layer = LAYER
		b.collision_mask = 0
		b.set_meta(&"part", part)
		b.add_child(cs)
		add_child(b)
		_bodies[part] = b


func _mesh_hit(space: PhysicsDirectSpaceState3D, q: PhysicsRayQueryParameters3D, from: Vector3, dir: Vector3) -> Dictionary:
	q.from = from
	q.to = from + dir * 12.0
	return space.intersect_ray(q)


func _shape_hit(from: Vector3, dir: Vector3, k: RobotKind, pose: Vector4) -> Dictionary:
	return RobotHitboxes.ray(from, dir, FEET, YAW, k, pose, 12.0)


func _compare(what: String, k: RobotKind, pose: Vector4) -> void:
	var space: PhysicsDirectSpaceState3D = get_viewport().find_world_3d().direct_space_state
	var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(Vector3.ZERO, Vector3.ZERO, LAYER)
	q.hit_back_faces = true
	var both: int = 0
	var same_part: int = 0
	var slips: int = 0  # well inside the model's outline, yet the shapes are missed
	var ghosts: int = 0  # clear of the model, yet a shape is hit
	var edge: int = 0  # any disagreement at all (the outline's last centimeters)
	var depth_off: int = 0
	var worst: String = ""
	var seen: Dictionary[String, int] = {}
	for view: int in 8:
		var down: float = -0.6 if view >= 5 else 0.0  # five level views, three from above
		var a: float = TAU * float(view) / (5.0 if view < 5 else 3.0) + 0.3
		var dir: Vector3 = Vector3(cos(a), down, sin(a)).normalized()
		var right: Vector3 = dir.cross(Vector3.UP).normalized()
		var up: Vector3 = right.cross(dir)
		var mid: Vector3 = FEET + Vector3.UP * 1.1
		var n: int = ceili(1.5 / STEP)
		for ix: int in range(-n, n + 1):
			for iy: int in range(-n, n + 1):
				var from: Vector3 = mid - dir * 5.0 + right * (ix * STEP + 0.013) + up * (iy * STEP + 0.007)
				var m: Dictionary = _mesh_hit(space, q, from, dir)
				var s: Dictionary = _shape_hit(from, dir, k, pose)
				if m.is_empty() and s.is_empty():
					continue
				if not m.is_empty() and not s.is_empty():
					both += 1
					var part: String = (m["collider"] as Node).get_meta(&"part")
					seen[part] = seen.get(part, 0) + 1
					if part == String(s["part"]):
						same_part += 1
					if absf(from.distance_to(m["position"] as Vector3) - float(s["t"])) > 0.08:
						depth_off += 1
					continue
				edge += 1
				var near: bool = false
				for i: int in 32:  # the whole disc round the shot, in rings: an antenna is thinner than it
					var o: Vector3 = (right * cos(i * TAU / 8.0) + up * sin(i * TAU / 8.0)) * (floorf(i / 8.0) + 1.0) * 0.25
					if m.is_empty():
						near = near or not _mesh_hit(space, q, from + o * GHOST_M, dir).is_empty()
					else:
						near = near or not _shape_hit(from + o * SLIP_M, dir, k, pose).is_empty()
				if not near:
					if m.is_empty():
						ghosts += 1
						worst = "ghost on %s" % s["part"]
					else:
						slips += 1
						worst = "slip on %s" % (m["collider"] as Node).get_meta(&"part")
	var total: float = maxf(both + edge, 1.0)
	if OS.has_environment("CHECK_VERBOSE"):
		print("INFO %s: %d rays agree, %.1f%% differ at the outline, %d ghosts, %d slips, %.1f%% other part, %.1f%% depth" % [
				what, both, 100.0 * edge / total, ghosts, slips, 100.0 * (both - same_part) / maxf(both, 1.0), 100.0 * depth_off / maxf(both, 1.0)])
	_check(both > 500, "%s: the rays meet the robot (%d)" % [what, both])
	_check(slips == 0, "%s: every shot at the model hits (%d went through, %s)" % [what, slips, worst])
	_check(ghosts == 0, "%s: every shot %.0f cm clear of the model misses (%d hit, %s)" % [what, GHOST_M * 100.0, ghosts, worst])
	_check(edge / total < 0.08, "%s: the outlines match (%.1f%% of shots differ)" % [what, 100.0 * edge / total])
	_check(same_part >= both * 0.95, "%s: the part hit is the part seen (%d of %d)" % [what, same_part, both])
	_check(depth_off <= both * 0.05, "%s: hit where the surface is (%d of %d off by over 8 cm)" % [what, depth_off, both])
	for part: String in PARTS:
		_check(seen.get(part, 0) > 0, "%s: shots at its %s hit (%d)" % [what, part, seen.get(part, 0)])


# ---- zones, the bat, rewind, the view

## The head is the head, the legs are low hits, the body and arms neither, as the numbers above the
## old height cutoffs meant them.
func _zones() -> void:
	_check(RobotHitboxes.zone_of("Head") == RobotHitboxes.Zone.HEAD, "zones: the head")
	for part: String in ["LegL", "LegR"]:
		_check(RobotHitboxes.zone_of(part) == RobotHitboxes.Zone.LEGS, "zones: %s" % part)
	for part: String in ["Body", "ArmL", "ArmR"]:
		_check(RobotHitboxes.zone_of(part) == RobotHitboxes.Zone.BODY, "zones: %s" % part)


## The bat's box: touches a robot in it, not one past it, and reaches raised arms.
func _bat_box() -> void:
	var k: RobotKind = _kind(&"heavy")
	var half: Vector3 = Vector3(0.25, 0.25, 0.5)
	var hit: Dictionary = RobotHitboxes.box(FEET + Vector3(0, 1.1, 0.6), Basis.IDENTITY, half, FEET, 0.0, k, Vector4.ZERO)
	_check(not hit.is_empty() and String(hit["part"]) == "Body", "bat: a box into the heavy's back touches its body (%s)" % [hit])
	_check(RobotHitboxes.box(FEET + Vector3(0, 1.1, 2.0), Basis.IDENTITY, half, FEET, 0.0, k, Vector4.ZERO).is_empty(), "bat: a box 1 m past it touches nothing")
	var high: Vector3 = FEET + Vector3(0, 2.3, -0.3)
	var wide: Vector3 = Vector3(1.0, 0.15, 0.4)
	_check(RobotHitboxes.box(high, Basis.IDENTITY, wide, FEET, 0.0, k, Vector4.ZERO).is_empty(), "bat: over a standing heavy, nothing")
	var up: Dictionary = RobotHitboxes.box(high, Basis.IDENTITY, wide, FEET, 0.0, k, Vector4(0, 0, 1, 0))
	_check(not up.is_empty() and String(up["part"]).begins_with("Arm"), "bat: ...its raised arms while it climbs (%s)" % [up])


## The server's record: the robot's place, facing and pose as they were at a past moment.
func _rewind() -> void:
	var swarm: RobotSwarm = RobotSwarm.new()
	add_child(swarm)
	swarm.running = false
	var now: Array[float] = [100.0]
	swarm.server_time = func() -> float: return now[0]
	var r: Robot = swarm.spawn(&"standard", FEET)
	for i: int in 31:
		now[0] = 100.0 + i * 0.01
		r.global_position = FEET + Vector3(0, i * 0.02, 0)
		r.rotation.y = i * 0.01
		r.pose = Vector4(i * 0.1, 0.5, float(i) / 30.0, -float(i) / 30.0)
		swarm._record()
	var s: Array = swarm.state_ago(r.id, 0.1)
	_check((s[0] as Vector3).is_equal_approx(FEET + Vector3(0, 0.4, 0)), "rewind: where it was 0.1 s ago (%s)" % [s])
	_check(is_equal_approx(float(s[1]), 0.2), "rewind: the way it faced then (%.2f)" % float(s[1]))
	_check((s[2] as Vector4).is_equal_approx(Vector4(2.0, 0.5, 20.0 / 30.0, -20.0 / 30.0)), "rewind: its pose then (%s)" % s[2])
	_check((swarm.state_ago(r.id, 0.0)[2] as Vector4).is_equal_approx(r.pose), "rewind: 0 s ago is now")
	swarm.free()


## A robot really moving (walks on flat ground, sneaks, revs up, then climbs a wall): at every moment, the parts as
## a player's view shows them from snapshots and the server's shapes for that moment coincide.
func _view_agrees() -> void:
	var swarm: RobotSwarm = RobotSwarm.new()
	add_child(swarm)
	swarm.set_physics_process(false)
	swarm.set_process(false)
	var now: Array[float] = [50.0]
	swarm.server_time = func() -> float: return now[0]
	for id: StringName in KINDS:
		var r: Robot = swarm.spawn(id, Vector3.ZERO)
		var v: RobotView = RobotView.create(r.kind)
		add_child(v)
		var off: float = 0.0
		var worst: String = ""
		var arm_turn: float = 0.0
		var climb_seen: bool = false
		var stooped: float = 0.0
		var spun: float = 0.0
		for i: int in 360:
			now[0] += 1.0 / 60.0
			var climbing: bool = i >= 240
			r.move_state = Robot.Move.CLIMB if climbing else Robot.Move.WALK
			r.flank.act = Robot.Act.SNEAK if i >= 120 and i < 180 else (Robot.Act.REV if i >= 180 and i < 240 else Robot.Act.NONE)
			if r.flank.act != Robot.Act.REV:
				r.global_position += (Vector3.UP * r.kind.climb_speed if climbing else Vector3.FORWARD * r.kind.speed) / 60.0
			r.advance_pose(1.0 / 60.0)
			if i % 3 == 0:  # 20 snapshots a second, through the wire's packing
				swarm._record()
				var snap: Array = swarm.snapshot()
				var at: int = (snap[1] as PackedInt32Array).find(r.id)
				var xyzw: PackedFloat32Array = snap[2]
				v.push(float(snap[0]), Vector3(xyzw[at * 4], xyzw[at * 4 + 1], xyzw[at * 4 + 2]), xyzw[at * 4 + 3],
						(snap[3] as PackedByteArray)[at], RobotPose.unpack(snap[4] as PackedByteArray, at))
			if i < 20:
				continue
			v.show_at(now[0] - RobotSwarm.INTERP_DELAY)
			climb_seen = climb_seen or v.state == Robot.Move.CLIMB
			if v.act == Robot.Act.SNEAK:
				stooped = maxf(stooped, -v.part("Head").global_transform.origin.y + r.kind.height)
			if v.act == Robot.Act.REV:
				spun = maxf(spun, absf(v.part("LegL").rotation.x - v.part("LegR").rotation.x))
			var s: Array = swarm.state_ago(r.id, RobotSwarm.INTERP_DELAY)
			for part: String in PARTS:
				var shown: Transform3D = v.part(part).global_transform
				var shape: Transform3D = RobotHitboxes.part_transform(r.kind, part, s[0] as Vector3, float(s[1]), s[2] as Vector4)
				# A point out at the limb's end shows turns as well as moves.
				var tip: Vector3 = Vector3(0, -0.5, 0)
				var d: float = (shown * tip).distance_to(shape * tip)
				if d > off:
					off = d
					worst = "%s at step %d" % [part, i]
			arm_turn = maxf(arm_turn, absf(v.part("ArmL").rotation.x))
		_check(off < 0.05, "%s: the view and the server's shapes agree within 5 cm, whatever it does (%.1f cm, %s)" % [id, off * 100.0, worst])
		_check(climb_seen and arm_turn > 2.0, "%s: ...with the arms raised to climb (%.1f rad)" % [id, arm_turn])
		_check(stooped > 0.35, "%s: ...stooped to sneak (its neck %.2f m under its height)" % [id, stooped])
		_check(spun > 0.8, "%s: ...its legs spinning to rev up (%.2f rad apart)" % [id, spun])
		v.free()
	swarm.free()


## A shotgun blast into the thick of 24 robots stays cheap for the server.
func _cost() -> void:
	var k: RobotKind = _kind(&"heavy")
	var began: int = Time.get_ticks_usec()
	var hits: int = 0
	for pellet: int in 12:
		var dir: Vector3 = Vector3((pellet - 6) * 0.02, 0.0, -1.0).normalized()
		for i: int in 24:
			var feet: Vector3 = Vector3((i % 6) - 2.5, 0.0, -4.0 - floorf(i / 6.0) * 1.5)
			if not RobotHitboxes.ray(Vector3(0, 1.1, 0), dir, feet, 0.3 * i, k, Vector4(0.2 * i, 0.7, 0.0, 0.0), 60.0).is_empty():
				hits += 1
	var ms: float = (Time.get_ticks_usec() - began) / 1000.0
	if OS.has_environment("CHECK_VERBOSE"):
		print("INFO 12 pellets at 24 packed heavies: %.2f ms (%d meetings)" % [ms, hits])
	_check(hits > 12, "cost: the pellets meet robots (%d)" % hits)
	_check(ms < 40.0, "cost: 12 pellets at 24 packed heavies in %.1f ms" % ms)  # generous: checks share the CPU


## The debug drawing: off at first, one wire shape per hull when on, gone when off again.
func _debug_drawing() -> void:
	var v: RobotView = RobotView.create(_kind(&"heavy"))
	add_child(v)
	_check(v.hit_shape_count() == 0, "debug: no shapes drawn at first")
	v.show_hit_shapes(true)
	var hulls: int = 0
	for p: RobotHitboxes.Part in RobotHitboxes.parts(&"heavy"):
		hulls += p.hulls.size()
	_check(v.hit_shape_count() == hulls and hulls >= 6, "debug: every shape is drawn (%d of %d)" % [v.hit_shape_count(), hulls])
	v.show_hit_shapes(false)
	_check(v.hit_shape_count() == 0, "debug: and gone again")
	v.free()
	# The key, in a game run from the editor: every robot's, those that come in later too.
	var swarm: RobotSwarm = RobotSwarm.new()
	add_child(swarm)
	swarm._add_view(1, &"runner", Vector3.ZERO)
	_press(swarm)
	swarm._add_view(2, &"runner", Vector3.ZERO)
	_check(swarm.view(1).hit_shape_count() > 0 and swarm.view(2).hit_shape_count() > 0, "debug: F4 draws every robot's shapes")
	_press(swarm)
	_check(swarm.view(1).hit_shape_count() == 0 and swarm.view(2).hit_shape_count() == 0, "debug: F4 again hides them")
	swarm.free()


func _press(swarm: RobotSwarm) -> void:
	var e: InputEventKey = InputEventKey.new()
	e.keycode = KEY_F4
	e.pressed = true
	swarm._unhandled_key_input(e)
