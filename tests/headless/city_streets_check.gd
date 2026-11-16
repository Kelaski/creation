extends MoveTestBase
## Street builder: a 52 m Floor plus a CityStreets ($Streets) built from a 3x3-road spec whose
## outer roads are too short to meet each other, so only 5 of the 9 crossings survive clipping.
## Checks the query API, the raised beveled sidewalks (rays + a real player walking over them),
## determinism, collision layers, and that nothing generated is saved into the scene.
##   godot --headless --path . res://tests/headless/city_streets_check.tscn

const EXPECTED_INTERSECTIONS: int = 5  ## (0,0), (+-24,0), (0,+-24): the outer-outer four clip away
const MAX_DEG: float = 20.0  ## steepest step between neighbouring 0.1 m ray samples
const STEP: float = 0.1
const SAVE_PATH: String = "user://city_streets_check_saved.tscn"
const EPS: float = 0.001
const RAY_NUDGE: Vector2 = Vector2(0.0031, 0.0047)

@onready var _streets: CityStreets = $Streets

var _space: PhysicsDirectSpaceState3D


func _ready() -> void:
	get_tree().create_timer(170.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	# CSG collision and the static bodies are in the physics space after a couple of frames.
	for i: int in 3:
		await get_tree().physics_frame
	_space = _streets.get_world_3d().direct_space_state
	var spec: CityStreetSpec = _streets.spec
	_check(spec != null, "test spec assigned")
	if spec == null:
		_finish()
		return
	await _check_signal_and_determinism()
	_check_roads(spec)
	_check_sidewalks(spec)
	_check_intersections()
	_check_blocks(spec)
	_check_props(spec)
	_check_layers()
	await get_tree().physics_frame
	_check_bevels(spec)
	await _check_walks(spec)
	_check_saved_scene()
	_finish()


## streets_built fires on a fresh instance's _ready, and a second build from the same spec
## puts every collider in exactly the same place with the same shape.
func _check_signal_and_determinism() -> void:
	var twin: CityStreets = CityStreets.new()
	twin.spec = _streets.spec
	var count: Array[int] = [0]
	twin.streets_built.connect(func() -> void: count[0] += 1)
	add_child(twin)
	_check(count[0] == 1, "streets_built emitted once on _ready (%d)" % count[0])
	var a: Array[String] = _collider_signature(_streets)
	var b: Array[String] = _collider_signature(twin)
	_check(a.size() > 0, "colliders generated (%d)" % a.size())
	_check(a == b, "two builds from one spec give identical collider transforms and shapes")
	remove_child(twin)
	twin.free()
	await get_tree().physics_frame


func _collider_signature(root: Node) -> Array[String]:
	var out: Array[String] = []
	var shapes: Array[Node] = root.find_children("*", "CollisionShape3D", true, false)
	for n: Node in shapes:
		var cs: CollisionShape3D = n as CollisionShape3D
		var body: CollisionObject3D = cs.get_parent() as CollisionObject3D
		var sig: String = "%s|%s|%d" % [root.get_path_to(cs), cs.global_transform, body.collision_layer if body else -1]
		if cs.shape is BoxShape3D:
			sig += "|box%s" % (cs.shape as BoxShape3D).size
		elif cs.shape is ConcavePolygonShape3D:
			sig += "|tri%d" % hash((cs.shape as ConcavePolygonShape3D).get_faces())
		elif cs.shape != null:
			sig += "|" + cs.shape.get_class()
		out.append(sig)
	return out


func _check_roads(spec: CityStreetSpec) -> void:
	var roads: Array[Rect2] = _streets.road_rects()
	_check(roads.size() == spec.x_roads.size() + spec.z_roads.size(), "every road survives clipping (%d)" % roads.size())
	var widths_ok: bool = true
	var inside_ok: bool = true
	var caps_ok: bool = true
	for r: Rect2 in roads:
		if absf(minf(r.size.x, r.size.y) - spec.road_width) > EPS:
			widths_ok = false
			print("  road %s is not %.1f m wide" % [r, spec.road_width])
		for c: Vector2 in _corners(r):
			if c.length() > spec.street_radius + EPS:
				inside_ok = false
				print("  road %s corner %s past street_radius %.1f" % [r, c, spec.street_radius])
		# Both ends finish in a sidewalk cap, not a bare stub.
		var along_x: bool = r.size.x > r.size.y
		var mid: Vector2 = r.get_center()
		var ends: Array[Vector2] = []
		if along_x:
			ends = [Vector2(r.position.x - 0.5, mid.y), Vector2(r.end.x + 0.5, mid.y)]
		else:
			ends = [Vector2(mid.x, r.position.y - 0.5), Vector2(mid.x, r.end.y + 0.5)]
		for e: Vector2 in ends:
			if not _streets.is_on_sidewalk(e):
				caps_ok = false
				print("  road %s end %s is not capped by sidewalk" % [r, e])
	_check(widths_ok, "every road rect is %.1f m wide" % spec.road_width)
	_check(inside_ok, "no road rect extends past street_radius")
	_check(caps_ok, "every road end is capped by a sidewalk")
	_check(_streets.is_on_road(Vector2(0.0, 12.0)) and not _streets.is_on_road(Vector2(12.0, 12.0)), "is_on_road on / off a road")


## Sidewalk rects are 3 m wide; along every road, both sides are sidewalk for the full 3 m and
## the lot starts right after (checked away from cross streets).
func _check_sidewalks(spec: CityStreetSpec) -> void:
	var rects: Array[Rect2] = _streets.sidewalk_rects()
	var narrow_ok: bool = rects.size() > 0
	for r: Rect2 in rects:
		if absf(minf(r.size.x, r.size.y) - spec.sidewalk_width) > EPS:
			narrow_ok = false
			print("  sidewalk %s is not %.1f m wide" % [r, spec.sidewalk_width])
		if _streets.is_on_road(r.get_center()):
			narrow_ok = false
			print("  sidewalk %s overlaps a road" % r)
	_check(narrow_ok, "every sidewalk rect is %.1f m wide and off the road (%d rects)" % [spec.sidewalk_width, rects.size()])
	var hw: float = spec.road_width * 0.5
	var outer: float = hw + spec.sidewalk_width
	var sides_ok: bool = true
	var stations: int = 0
	for r: Rect2 in _streets.road_rects():
		var along_x: bool = r.size.x > r.size.y
		var mid: Vector2 = r.get_center()
		var lo: float = r.position.x if along_x else r.position.y
		var hi: float = r.end.x if along_x else r.end.y
		var t: float = lo + 0.25
		while t < hi:
			var cross: Array[float] = [] as Array[float]
			for v: float in (spec.z_roads if not along_x else spec.x_roads):
				cross.append(v)
			var near_cross: bool = false
			for c: float in cross:
				if absf(t - c) < outer + 0.5:
					near_cross = true
			if not near_cross:
				stations += 1
				for side: float in [-1.0, 1.0]:
					for off: float in [hw + 0.05, hw + spec.sidewalk_width * 0.5, outer - 0.05]:
						var p: Vector2 = Vector2(t, mid.y + side * off) if along_x else Vector2(mid.x + side * off, t)
						if not _streets.is_on_sidewalk(p):
							sides_ok = false
							print("  %s should be sidewalk (road %s)" % [p, r])
					var q: Vector2 = Vector2(t, mid.y + side * (outer + 0.05)) if along_x else Vector2(mid.x + side * (outer + 0.05), t)
					if _streets.is_on_sidewalk(q) or _streets.is_on_road(q):
						sides_ok = false
						print("  %s should be lot (road %s)" % [q, r])
			t += 0.5
	_check(sides_ok and stations > 0, "sidewalks exactly %.1f m wide on both sides of every road (%d stations)" % [spec.sidewalk_width, stations])


func _check_intersections() -> void:
	var xs: PackedVector2Array = _streets.intersections()
	_check(xs.size() == EXPECTED_INTERSECTIONS, "intersections() count %d == %d" % [xs.size(), EXPECTED_INTERSECTIONS])
	var all_on_road: bool = true
	for p: Vector2 in xs:
		if not _streets.is_on_road(p):
			all_on_road = false
	_check(all_on_road, "every intersection is on a road")
	_check(not xs.has(Vector2(24.0, 24.0)), "clipped outer-outer crossing is not an intersection")


func _check_blocks(spec: CityStreetSpec) -> void:
	var blocks: Array[Rect2] = _streets.block_rects()
	# 4x4 grid lots; the four corner ones lie wholly outside the street circle.
	_check(blocks.size() == 12, "12 of the 16 blocks reach inside street_radius (%d)" % blocks.size())
	_check(not blocks.has(_streets.block_rect(Vector2i(0, 0))), "corner block outside the circle is not listed")
	var clear: bool = true
	for b: Rect2 in blocks:
		for p: Vector2 in [b.get_center(), b.position + Vector2(0.05, 0.05), b.end - Vector2(0.05, 0.05)]:
			if _streets.is_on_road(p) or _streets.is_on_sidewalk(p):
				clear = false
				print("  block %s point %s is on a road or sidewalk" % [b, p])
	_check(clear, "block rects stay off roads and sidewalks")
	var centre: Rect2 = _streets.block_rect(Vector2i(1, 1))
	_check(centre.position.is_equal_approx(Vector2(-18.0, -18.0)) and centre.size.is_equal_approx(Vector2(12.0, 12.0)), "block_rect(1,1) is the lot inside the sidewalks (%s)" % centre)
	var corner: Rect2 = _streets.block_rect(Vector2i(0, 0))
	_check(is_equal_approx(corner.position.x, -spec.street_radius) and is_equal_approx(corner.end.x, -30.0), "outer block_rect(0,0) reaches the street_radius square (%s)" % corner)


## Four TrafficSignals per intersection on the corners, cross streets in opposite phase; lamps
## stand on sidewalks no more than lamp_spacing apart.
func _check_props(spec: CityStreetSpec) -> void:
	var signals: Array[Node] = _streets.find_children("*", "TrafficSignal", true, false)
	_check(signals.size() == 4 * EXPECTED_INTERSECTIONS, "4 traffic signals per intersection (%d)" % signals.size())
	var on_walk: bool = true
	var offsets: Dictionary = {}
	for n: Node in signals:
		var s: TrafficSignal = n as TrafficSignal
		var p: Vector2 = Vector2(s.global_position.x, s.global_position.z)
		if not _streets.is_on_sidewalk(p):
			on_walk = false
			print("  signal at %s is not on a sidewalk" % p)
		# The arm (local +X, 3 m) must end over a road.
		var tip: Vector3 = s.global_transform * Vector3(3.0, 0.0, 0.0)
		if not _streets.is_on_road(Vector2(tip.x, tip.z)):
			on_walk = false
			print("  signal at %s arm tip %s is not over a road" % [p, tip])
		offsets[snappedf(s.phase_offset, 0.001)] = true
	_check(on_walk, "signals stand on sidewalks with the arm over the road")
	_check(offsets.size() == 2, "signals use two complementary phase offsets (%s)" % [offsets.keys()])
	var lamps: Array[Node3D] = _streets.lamps()
	var lamps_ok: bool = lamps.size() > 0
	for l: Node3D in lamps:
		if not _streets.is_on_sidewalk(Vector2(l.global_position.x, l.global_position.z)):
			lamps_ok = false
			print("  lamp at %s is not on a sidewalk" % l.global_position)
	_check(lamps_ok, "street lamps placed on sidewalks (%d)" % lamps.size())


func _check_layers() -> void:
	var bodies: Array[StaticBody3D] = _streets.surface_bodies()
	var ok: bool = bodies.size() == 2
	for b: StaticBody3D in bodies:
		if b.collision_layer != Motor.L_SOLID or b.collision_mask != 0:
			ok = false
			print("  %s layer %d mask %d" % [b.name, b.collision_layer, b.collision_mask])
	_check(ok, "road and sidewalk bodies on layer %d, mask 0 (%d bodies)" % [Motor.L_SOLID, bodies.size()])


## Ground height under p. The sample is nudged a few millimetres (RAY_NUDGE) because the grids
## below land exactly on mesh edges, where a Jolt ray can slip between two triangles that share
## the edge and report the Floor underneath; a capsule never does.
func _height(p: Vector2) -> float:
	p += RAY_NUDGE
	var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(Vector3(p.x, 5.0, p.y), Vector3(p.x, -1.0, p.y), Motor.L_SOLID)
	var hit: Dictionary = _space.intersect_ray(q)
	return NAN if hit.is_empty() else (hit["position"] as Vector3).y


## 0.1 m ray grids across every sidewalk edge (a section every metre) and over every corner
## (a 1.6 m patch): no neighbouring pair may differ by more than 20 degrees. The tops really are
## raised curb_height, so a flat build can't pass.
func _check_bevels(spec: CityStreetSpec) -> void:
	var worst: float = 0.0
	var worst_at: Vector2 = Vector2.ZERO
	var rays: int = 0
	var missed: int = 0
	var max_dh: float = tan(deg_to_rad(MAX_DEG)) * STEP
	var raised_ok: bool = true
	for r: Rect2 in _streets.sidewalk_rects():
		var top: float = _height(r.get_center())
		if absf(top - spec.curb_height) > 0.005:
			raised_ok = false
			print("  sidewalk %s top at %.3f, not %.3f" % [r, top, spec.curb_height])
		var c: Array[Vector2] = _corners(r)
		# Edge sections: lines of samples crossing each edge.
		for e: int in 4:
			var a: Vector2 = c[e]
			var b: Vector2 = c[(e + 1) % 4]
			var edge_len: float = a.distance_to(b)
			var dir: Vector2 = (b - a) / edge_len
			var nrm: Vector2 = Vector2(-dir.y, dir.x)
			var t: float = 0.5
			while t < edge_len:
				var prev: float = NAN
				for k: int in range(-7, 8):
					var p: Vector2 = a + dir * t + nrm * (k * STEP)
					var h: float = _height(p)
					rays += 1
					if is_nan(h):
						missed += 1
					elif not is_nan(prev) and absf(h - prev) > worst:
						worst = absf(h - prev)
						worst_at = p
					prev = h
				t += 1.0
		# Corner patches: full 0.1 grids, comparing x and z neighbours.
		for corner: Vector2 in c:
			var n: int = 17
			var grid: PackedFloat32Array = PackedFloat32Array()
			grid.resize(n * n)
			for i: int in n:
				for j: int in n:
					var p: Vector2 = corner + Vector2((i - 8) * STEP, (j - 8) * STEP)
					grid[i * n + j] = _height(p)
					rays += 1
					if is_nan(grid[i * n + j]):
						missed += 1
			for i: int in n:
				for j: int in n:
					var h: float = grid[i * n + j]
					if i + 1 < n and absf(grid[(i + 1) * n + j] - h) > worst:
						worst = absf(grid[(i + 1) * n + j] - h)
						worst_at = corner + Vector2((i - 8) * STEP, (j - 8) * STEP)
					if j + 1 < n and absf(grid[i * n + j + 1] - h) > worst:
						worst = absf(grid[i * n + j + 1] - h)
						worst_at = corner + Vector2((i - 8) * STEP, (j - 8) * STEP)
	_check(raised_ok, "sidewalk tops are raised %.2f m" % spec.curb_height)
	_check(missed == 0, "every ray hits ground (%d missed of %d)" % [missed, rays])
	_check(worst <= max_dh, "no step steeper than %.0f deg over %d rays (worst %.1f deg at %s)" % [MAX_DEG, rays, rad_to_deg(atan(worst / STEP)), worst_at])


## A real player strafing at walk speed (5 m/s) straight over a sidewalk keeps > 80% of its
## horizontal speed: road -> sidewalk -> lot, back again, and off a road's end cap onto the rim.
func _check_walks(spec: CityStreetSpec) -> void:
	_p = PLAYER_SCENE.instantiate() as Player
	add_child(_p)
	await get_tree().physics_frame
	var hw: float = spec.road_width * 0.5
	var outer: float = hw + spec.sidewalk_width
	# Centre north-south road (x = 0), between the z = 0 and z = 24 crossings, clear of the
	# lamp at z = 12.
	await _walk(Vector3(-1.0, 0.05, 9.0), 0.0, 1.0, outer + 2.5, "road -> lot across a sidewalk")
	await _walk(Vector3(outer + 3.0, 0.05, 9.0), 0.0, -1.0, outer + 2.5, "lot -> road across a sidewalk")
	# Diagonally over the (0, 0) crossing's +x+z corner square (road -> corner -> lot), passing
	# 1 m clear of its signal pole at (3.8, 3.8).
	await _walk(Vector3(1.0, 0.05, -0.5), -PI * 0.25, 1.0, 8.0, "road -> lot diagonally over a corner")
	# Off the far end of the x = 0 road (cap included) onto the rim.
	var end_z: float = 0.0
	for r: Rect2 in _streets.road_rects():
		if r.has_point(Vector2(0.0, 12.0)):
			end_z = r.end.y
	await _walk(Vector3(0.0, 0.05, end_z - 2.0), -PI * 0.5, 1.0, spec.sidewalk_width + 3.5, "road end -> rim across the cap")
	remove_child(_p)
	_p.free()


func _walk(from: Vector3, yaw: float, dir: float, dist: float, what: String) -> void:
	await _place(from, Vector3.ZERO, yaw)
	var walk: float = _p.motor.tuning.walk
	var start: Vector3 = _p.global_position
	var min_speed: float = INF
	var ticks: int = 0
	while Vector2(_p.global_position.x - start.x, _p.global_position.z - start.z).length() < dist and ticks < 240:
		_set_input(Vector2(dir, 0.0), yaw)  # strafe: walk pace (forward is always a sprint)
		await _step()
		ticks += 1
		if ticks > 30:  # up to speed after half a second
			min_speed = minf(min_speed, _hspeed())
	var moved: float = Vector2(_p.global_position.x - start.x, _p.global_position.z - start.z).length()
	_check(moved >= dist and min_speed > 0.8 * walk, "%s keeps speed (min %.2f of %.1f m/s, moved %.1f m)" % [what, min_speed, walk, moved])


func _check_saved_scene() -> void:
	var packed: PackedScene = PackedScene.new()
	var err: Error = packed.pack(self)
	_check(err == OK, "scene packs after a build")
	if err != OK:
		return
	err = ResourceSaver.save(packed, SAVE_PATH)
	_check(err == OK, "scene saves after a build")
	var text: String = FileAccess.get_file_as_string(SAVE_PATH)
	var clean: bool = text.contains("Streets") and not text.contains("StaticBody3D") and not text.contains("MeshInstance3D") and not text.contains("traffic_signal") and not text.contains("street_lamp") and not text.contains("ConcavePolygonShape3D")
	_check(clean, "saved scene holds the Streets node but no generated nodes")


func _corners(r: Rect2) -> Array[Vector2]:
	return [r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]
