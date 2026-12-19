extends Node3D
## Every convex collision piece on the small map really stops something. Jolt drops a hull it can't
## build ("Hull building failed") with only an error line, which leaves a hole players walk through.
## A point query at each piece's middle has to find that very piece.
##   godot --headless --path . res://tests/headless/convex_hull_check.tscn

const ARENA: String = "res://maps/arena_small_01.tscn"
const MOST_AT_A_POINT: int = 64  ## shapes one query reports

var _failed: int = 0


func _ready() -> void:
	var arena: Node3D = (load(ARENA) as PackedScene).instantiate() as Node3D
	add_child(arena)
	for i: int in 4:
		await get_tree().physics_frame
	var space: PhysicsDirectSpaceState3D = get_world_3d().direct_space_state
	var pieces: int = 0
	for n: Node in arena.find_children("*", "CollisionShape3D", true, false):
		var cs: CollisionShape3D = n as CollisionShape3D
		var body: StaticBody3D = cs.get_parent() as StaticBody3D
		var hull: ConvexPolygonShape3D = cs.shape as ConvexPolygonShape3D
		if body == null or hull == null or cs.disabled or body.collision_layer == 0:
			continue
		pieces += 1
		_check(_found(space, body, cs, hull), "%s is solid (%d points)" % [arena.get_path_to(cs), hull.points.size()])
	_check(pieces > 100, "convex pieces on the map (%d)" % pieces)
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func _found(space: PhysicsDirectSpaceState3D, body: StaticBody3D, cs: CollisionShape3D, hull: ConvexPolygonShape3D) -> bool:
	var middle: Vector3 = Vector3.ZERO
	for p: Vector3 in hull.points:
		middle += p / hull.points.size()
	var q: PhysicsPointQueryParameters3D = PhysicsPointQueryParameters3D.new()
	q.position = cs.global_transform * middle
	q.collision_mask = body.collision_layer
	for hit: Dictionary in space.intersect_point(q, MOST_AT_A_POINT):
		if hit["collider"] == body and body.shape_owner_get_owner(body.shape_find_owner(int(hit["shape"]))) == cs:
			return true
	return false


func _check(ok: bool, what: String) -> void:
	if not ok:
		_failed += 1
	if not ok or OS.get_environment("CHECK_VERBOSE") == "1":
		print("%s convex_hull: %s" % ["PASS" if ok else "FAIL", what])
