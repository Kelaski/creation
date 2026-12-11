extends Node
## The town square as a real roundabout (CityStreetSpec.roundabout_radius / roundabout_island_radius):
## where the two streets cross, a ring road runs round a raised center island that holds the square.
## - the layout reports the roundabout; the ring is at least MIN_LANE wide all round the island;
## - inside the ring radius the old sidewalk corners are road (is_on_road, road height, solid under
##   a ray), outside it the sidewalk stands with a flat top, and its curb follows the circle;
## - a roundabout has no traffic signals, and no center dashes or crosswalk stripes inside the ring;
## - a yield sign stands on the sidewalk to the right of each entry, facing the driver coming in;
## - the Square (island and statue) sits on the roundabout's center and the island fits inside
##   the island radius; a plain crossing (radius 0) keeps its signals and square corners.
##   tests/tools/run_headless.sh roundabout_check

const SMALL_ARENA: String = "res://maps/arena_small_01.tscn"
const MIN_LANE: float = 3.5

var _failed: int = 0


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print(("PASS " if ok else "FAIL ") + what)
	if not ok:
		_failed += 1


func _ground_y(space: PhysicsDirectSpaceState3D, p: Vector2) -> float:
	var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(Vector3(p.x, 3.0, p.y), Vector3(p.x, -1.0, p.y), Motor.L_SOLID)
	var hit: Dictionary = space.intersect_ray(q)
	return (hit["position"] as Vector3).y if not hit.is_empty() else -99.0


func _ready() -> void:
	get_tree().create_timer(100.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	var arena: Node3D = (load(SMALL_ARENA) as PackedScene).instantiate() as Node3D
	add_child(arena)
	for i: int in 3:
		await get_tree().physics_frame
	var streets: CityStreets = arena.get_node(^"Streets") as CityStreets
	var spec: CityStreetSpec = streets.spec
	var l: StreetLayout = streets.layout()
	var r_out: float = spec.roundabout_radius
	var r_in: float = spec.roundabout_island_radius
	_check(r_out > 0.0 and l.roundabouts.size() == 1, "the small arena's crossing is a roundabout (%d, radius %.1f)" % [l.roundabouts.size(), r_out])
	if l.roundabouts.is_empty():
		print("TEST FAIL (%d)" % _failed)
		get_tree().quit(1)
		return
	var c: Vector2 = l.roundabouts[0]
	_check(c.distance_to(Vector2(-2.5, 0.0)) < 0.01, "it sits where Main Street and Mill Road cross")
	_check(r_out - r_in >= MIN_LANE, "the ring road is at least %.1f m wide (%.2f)" % [MIN_LANE, r_out - r_in])
	var corner_reach: float = (l.half_w() + l.sidewalk_width) * sqrt(2.0)
	_check(r_out + 2.0 * spec.bevel_run + 0.5 <= corner_reach, "the ring leaves a walkable sidewalk at the corners (%.2f of %.2f m)" % [r_out, corner_reach])
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	var flat: float = spec.curb_height
	var bad_road: int = 0
	var bad_walk: int = 0
	var bad_curb: int = 0
	for k: int in 32:
		var a: float = TAU * (k + 0.5) / 32.0
		var dir: Vector2 = Vector2(cos(a), sin(a))
		var on_ring: Vector2 = c + dir * (r_out - 0.3)
		if not streets.is_on_road(on_ring) or streets.is_on_sidewalk(on_ring) or absf(streets.surface_height(on_ring) - StreetMeshes.ROAD_TOP) > 0.001 or absf(_ground_y(space, on_ring) - StreetMeshes.ROAD_TOP) > 0.006:
			bad_road += 1
		# just outside the ring, off the four streets: curb, then the flat of the sidewalk
		if absf(dir.x) * r_out > l.half_w() + 0.6 and absf(dir.y) * r_out > l.half_w() + 0.6:
			var mid: Vector2 = c + dir * (r_out + spec.bevel_run * 0.5)
			var top: Vector2 = c + dir * (r_out + spec.bevel_run + 0.25)
			if not streets.is_on_sidewalk(mid) or absf(_ground_y(space, mid) - flat * 0.5) > 0.03:
				bad_curb += 1
			if not streets.is_on_sidewalk(top) or absf(streets.surface_height(top) - flat) > 0.005 or absf(_ground_y(space, top) - flat) > 0.012:
				bad_walk += 1
	_check(bad_road == 0, "the ring is road all the way round: no sidewalk corner left in it (%d of 32 spokes wrong)" % bad_road)
	_check(bad_curb == 0, "the curb follows the circle (%d spokes wrong)" % bad_curb)
	_check(bad_walk == 0, "the sidewalk outside the ring has its flat top (%d spokes wrong)" % bad_walk)
	var signals: Node = streets.get_node_or_null(^"Generated/Signals")
	_check(signals == null or signals.get_child_count() == 0, "a roundabout has no traffic signals")
	# paint: nothing of the crossing's old markings inside the ring, the island's edge line is there
	var paint: MeshInstance3D = streets.get_node(^"Generated/Markings") as MeshInstance3D
	var inside: int = 0
	for v: Vector3 in paint.mesh.get_faces():
		var d: float = Vector2(v.x, v.z).distance_to(c)
		if d < r_out - 0.5 and d > r_in + 0.6:
			inside += 1
	_check(inside == 0, "no crosswalk stripe or center dash lies in the ring (%d points)" % inside)
	_check(streets.get_node_or_null(^"Generated/RoundaboutPaint") != null, "the ring has its own paint (island edge line, yield lines)")
	# a yield sign stands on the right of each entry, on the sidewalk, facing the driver coming in
	var yields: int = 0
	for n: Node in arena.get_node(^"Props").get_children():
		var prop: Node3D = n as Node3D
		if prop == null or not prop.scene_file_path.ends_with("yield_sign.tscn"):
			continue
		var at: Vector2 = Vector2(prop.global_position.x, prop.global_position.z)
		var out: Vector2 = at - c
		var arm: Vector2 = Vector2(signf(out.x), 0.0) if absf(out.x) > absf(out.y) else Vector2(0.0, signf(out.y))
		var drive: Vector2 = -arm  # heading in to the ring
		var right: Vector2 = Vector2(-drive.y, drive.x)
		var face3: Vector3 = -prop.global_basis.z
		var ok: bool = streets.is_on_sidewalk(at) and out.dot(right) > l.half_w() and Vector2(face3.x, face3.z).dot(arm) > 0.95 and out.dot(arm) > r_out * 0.9 and out.dot(arm) < r_out + 1.0
		_check(ok, "%s stands on the sidewalk to the right of its entry, facing the driver" % prop.name)
		yields += 1
	_check(yields == 4, "each of the four entries has a yield sign (%d)" % yields)
	# the square stands on the island
	var square: Node3D = arena.get_node(^"Square") as Node3D
	_check(Vector2(square.global_position.x, square.global_position.z).distance_to(c) < 0.01, "the Square sits on the roundabout's center")
	var far: float = 0.0
	for mi: Node in square.get_node(^"Island").find_children("*", "MeshInstance3D", true, false):
		var m: MeshInstance3D = mi as MeshInstance3D
		var box: AABB = m.global_transform * m.get_aabb()
		for corner: Vector3 in [box.position, box.end]:
			far = maxf(far, maxf(absf(corner.x - c.x), absf(corner.z - c.y)))
	_check(far <= r_in + 0.05 and far >= r_in - 0.6, "the island fills the center island (reach %.2f of %.2f m)" % [far, r_in])
	# the negative: the same streets without a roundabout keep the plain crossing
	var plain: CityStreetSpec = spec.duplicate() as CityStreetSpec
	plain.roundabout_radius = 0.0
	var pl: StreetLayout = StreetLayout.new(plain)
	_check(pl.roundabouts.is_empty() and pl.is_on_sidewalk(c + Vector2(4.2, 4.2)) and not pl.is_on_road(c + Vector2(4.2, 4.2)), "negative: with radius 0 the corner is sidewalk again")
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(0 if _failed == 0 else 1)
