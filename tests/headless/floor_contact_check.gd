extends MoveTestBase
## Running on the ground never loses floor contact: sprinting from every spawn of each arena,
## steering in a gentle curve, no tick may end "in the air" while the player is standing on the
## ground (ground within 2 cm below the feet, not rising). A lost contact switches you to air
## control for a tick and then counts as a landing (which slows your turning), so on the street
## floors (CSG floor, skirt boxes, road boxes) it made running and turning feel sticky.
##   godot --headless --path . res://tests/headless/floor_contact_check.tscn

const ARENAS: PackedStringArray = ["res://maps/arena_small_01.tscn", "res://maps/arena_medium_01.tscn", "res://maps/arena_large_01.tscn"]
const RUN_TICKS: int = 240
const TURN_DEG_PER_S: float = 30.0
const STANDING_GAP: float = 0.02


func _ready() -> void:
	get_tree().create_timer(170.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	_p = PLAYER_SCENE.instantiate() as Player
	add_child(_p)
	for path: String in ARENAS:
		var arena: Node = (load(path) as PackedScene).instantiate()
		add_child(arena)
		await get_tree().physics_frame
		await get_tree().physics_frame
		await _run_from_spawns(arena, path.get_file().get_basename())
		arena.queue_free()
		await get_tree().physics_frame
	_finish()


func _run_from_spawns(arena: Node, tag: String) -> void:
	var lost: int = 0
	var where: String = ""
	var spawns: Array[Node] = arena.find_children("Spawn*", "Marker3D", true, false)
	for m: Node in spawns:
		var mk: Node3D = m as Node3D
		await _place(mk.global_position + Vector3(0, 0.1, 0), Vector3.ZERO, mk.global_rotation.y)
		var yaw: float = mk.global_rotation.y
		var grounded: bool = false
		for i: int in RUN_TICKS:
			yaw += deg_to_rad(TURN_DEG_PER_S) * DT
			_set_input(Vector2(0, -1), yaw)
			await _step()
			if _p.motor.contact_floor:
				grounded = true
			elif grounded and _p.velocity.y <= 0.01 and _ground_gap() < STANDING_GAP:
				lost += 1
				if where.is_empty():
					where = " (first: %s at %s)" % [mk.name, str(_p.global_position.snapped(Vector3.ONE * 0.01))]
	_check(spawns.size() > 0 and lost == 0, "%s: %d spawns, ticks standing on the ground without floor contact: %d%s" % [tag, spawns.size(), lost, where])


## Distance from the feet down to the ground below (INF if none within 2 m).
func _ground_gap() -> float:
	var from: Vector3 = _p.global_position + Vector3(0, 0.5, 0)
	var q := PhysicsRayQueryParameters3D.create(from, from + Vector3(0, -2.5, 0), Motor.MASK_FULL, [_p.get_rid()])
	var r: Dictionary = _p.get_world_3d().direct_space_state.intersect_ray(q)
	return INF if r.is_empty() else _p.global_position.y - (r.position as Vector3).y
