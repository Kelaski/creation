extends Node
## The Building contract on the test block: collision layers by name prefix, stair route, roof
## exit, footprint, roof height, sign label, and the open vs boarded window.
##   tests/tools/run_headless.sh building_contract_check

const BLOCK_SCENE: String = "res://props/buildings/test_block.tscn"
const TOL: float = 0.1

var _failed: int = 0


func _check(ok: bool, what: String) -> void:
	print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _ready() -> void:
	get_tree().create_timer(60.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	var scene: PackedScene = load(BLOCK_SCENE) as PackedScene
	_check(scene != null, "test_block.tscn loads")
	if scene == null:
		_finish()
		return
	var b: Building = scene.instantiate() as Building
	_check(b != null, "root is a Building")
	if b == null:
		_finish()
		return
	b.position = Vector3(20.0, 0.0, -30.0)  # off the origin: the answers are world-space
	add_child(b)
	await get_tree().physics_frame
	await get_tree().physics_frame
	_layers(b)
	_stairs(b)
	_footprint(b)
	_sign(b)
	_windows(b)
	_finish()


func _finish() -> void:
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func _layers(b: Building) -> void:
	var bodies: Array[Node] = b.find_children("*", "StaticBody3D", true, false)
	_check(bodies.size() >= 8, "collision bodies imported (%d)" % bodies.size())
	var seen: Dictionary = {}
	for n: Node in bodies:
		var body: StaticBody3D = n as StaticBody3D
		var bn: String = String(body.name)
		var want: int = Motor.L_WALL
		if bn.begins_with("Floor") or bn.begins_with("Roof"):
			want = Motor.L_FLOOR
		elif bn.begins_with("Ground"):
			want = Motor.L_SOLID
		seen[want] = true
		_check(body.collision_layer == want and body.collision_mask == 0,
			"%s on layer %d, mask 0 (got %d / %d)" % [bn, want, body.collision_layer, body.collision_mask])
	_check(seen.has(Motor.L_FLOOR) and seen.has(Motor.L_SOLID) and seen.has(Motor.L_WALL), "floor, ground and wall bodies all present")
	_check(absf(b.roof_height() - (b.global_position.y + 8.0)) <= TOL,
		"roof_height ~ 8.0 (got %.2f)" % b.roof_height())


func _stairs(b: Building) -> void:
	var route: PackedVector3Array = b.stair_route()
	_check(route.size() == 5, "stair_route has 5 points (%d)" % route.size())
	if route.size() != 5:
		return
	var ascending: bool = true
	for i: int in range(1, route.size()):
		if route[i].y < route[i - 1].y - 0.01:
			ascending = false
	_check(ascending, "stair_route climbs in order")
	_check(route[0].is_equal_approx(b.global_position + Vector3(0, 0, -7)), "Stair0 is in the street, world-space (%s)" % route[0])
	_check(absf(route[3].y - (b.global_position.y + 4.0)) <= TOL, "Stair3 is on the upper floor (y %.2f)" % route[3].y)
	_check(absf(route[4].y - (b.global_position.y + 4.0)) <= TOL, "Stair4 is at the foot of the roof flight (y %.2f)" % route[4].y)
	var exit: Vector3 = b.roof_exit()
	_check(exit != Vector3.INF and absf(exit.y - b.roof_height()) <= TOL, "roof_exit at the roof (%s)" % exit)
	_check(b.roof_access == (b.roof_exit() != Vector3.INF), "roof_access == (roof_exit() != INF) (%s)" % b.roof_access)
	var names: Array[String] = ["Stair0", "Stair1", "Stair2", "Stair3", "Stair4", "RoofAccess", "Sign"]
	for n: String in names:
		var m: Node = b.find_child(n, true, false)
		_check(m is Marker3D, "%s imports as a Marker3D (%s)" % [n, m.get_class() if m != null else "missing"])



func _footprint(b: Building) -> void:
	var fp: PackedVector2Array = b.footprint()
	_check(fp.size() >= 4, "footprint has a polygon (%d points)" % fp.size())
	var lo: Vector2 = Vector2(INF, INF)
	var hi: Vector2 = Vector2(-INF, -INF)
	for p: Vector2 in fp:
		lo = lo.min(p)
		hi = hi.max(p)
	_check(absf((hi.x - lo.x) - 10.0) <= TOL and absf((hi.y - lo.y) - 10.0) <= TOL,
		"footprint ~ 10 x 10 (got %.2f x %.2f)" % [hi.x - lo.x, hi.y - lo.y])
	var c: Vector2 = (lo + hi) * 0.5
	_check(absf(c.x - b.global_position.x) <= TOL and absf(c.y - b.global_position.z) <= TOL, "footprint centred on the building in world XZ")
	# A wider footing (a Ground body) must not widen the footprint.
	var footing: StaticBody3D = StaticBody3D.new()
	footing.name = "GroundWide"
	footing.collision_layer = Motor.L_SOLID
	var cs: CollisionShape3D = CollisionShape3D.new()
	var box: BoxShape3D = BoxShape3D.new()
	box.size = Vector3(30, 1, 30)
	cs.shape = box
	footing.add_child(cs)
	b.add_child(footing)
	var wider: PackedVector2Array = b.footprint()
	var lo2: Vector2 = Vector2(INF, INF)
	var hi2: Vector2 = Vector2(-INF, -INF)
	for p: Vector2 in wider:
		lo2 = lo2.min(p)
		hi2 = hi2.max(p)
	_check(absf((hi2.x - lo2.x) - 10.0) <= TOL and absf((hi2.y - lo2.y) - 10.0) <= TOL, "a wide Ground footing leaves the footprint 10 x 10 (%.2f x %.2f)" % [hi2.x - lo2.x, hi2.y - lo2.y])
	footing.queue_free()


func _sign(b: Building) -> void:
	b.sign_text = "TEST BLOCK"
	var l: Label3D = b.sign_label()
	_check(l != null, "sign_label exists")
	if l == null:
		return
	_check(l.text == b.sign_text, "sign_label text follows sign_text (%s)" % l.text)
	var marker: Node3D = b.find_child("Sign", true, false) as Node3D
	_check(marker != null, "Sign marker found")
	if marker == null:
		return
	# Label3D's readable side is its local +Z; it must face the marker's -Z.
	_check(l.global_basis.z.dot(-marker.global_basis.z) > 0.99, "sign faces the Sign marker's -Z")
	_check(l.global_position.distance_to(marker.global_position) < 0.5, "sign sits at the Sign marker")


func _windows(b: Building) -> void:
	var space: PhysicsDirectSpaceState3D = b.get_world_3d().direct_space_state
	var o: Vector3 = b.global_position
	# Rays from outside the west wall to just inside it, at window height.
	var open_hit: Dictionary = _ray(space, o + Vector3(-8, 1.75, 0), o + Vector3(-3, 1.75, 0))
	var board_hit: Dictionary = _ray(space, o + Vector3(-8, 1.75, 3), o + Vector3(-3, 1.75, 3))
	_check(open_hit.is_empty(), "the open window passes a ray")
	_check(not board_hit.is_empty(), "the boarded window blocks a ray")
	var door_hit: Dictionary = _ray(space, o + Vector3(0, 1.2, -8), o + Vector3(0, 1.2, -3))
	_check(door_hit.is_empty(), "the door opening passes a ray")


func _ray(space: PhysicsDirectSpaceState3D, from: Vector3, to: Vector3) -> Dictionary:
	var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(from, to, Motor.MASK_FULL)
	return space.intersect_ray(q)
