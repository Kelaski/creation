extends Node
## Prints, for an arena, the fence angles where an edge blocker of each width fits: a box from the
## fence face inward that touches no collision (y 0.3 to 3 m), no road gate and no marker.
##   godot --headless --path . res://tests/tools/edge_scan.tscn -- medium
## Angles in degrees, counter-clockwise from +x toward +z (atan2(z, x)).

const ARENAS: Dictionary = {"medium": ["res://maps/arena_medium_01.tscn", 52.0], "large": ["res://maps/arena_large_01.tscn", 73.0]}
## Footprints to try: [width along the fence, depth inward], with 0.5 m of air each side.
const SIZES: Array[Vector2] = [Vector2(1.5, 4.6), Vector2(3.4, 6.1), Vector2(8.0, 5.1)]
const MARKER_CLEAR: float = 5.0
const GATE_CLEAR: float = 9.0


func _ready() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var which: String = args[0] if args.size() > 0 else "medium"
	var radius: float = float(ARENAS[which][1])
	var arena: Node3D = (load(String(ARENAS[which][0])) as PackedScene).instantiate() as Node3D
	add_child(arena)
	for i: int in 6:
		await get_tree().physics_frame
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	var markers: Array[Vector3] = []
	for group: String in ["TagSpots", "TeamZones", "Spawns"]:
		for m: Node in arena.get_node(group).get_children():
			markers.append((m as Node3D).global_position)
	var gates: Array[Vector2] = []
	var streets: Node = arena.get_node_or_null(^"Streets")
	if streets != null and streets.has_method(&"gates"):
		for g: Variant in streets.call(&"gates"):
			print("gate ", g)
	for size: Vector2 in SIZES:
		var width: float = size.x
		var depth: float = size.y
		var line: String = "%.1f x %.1f free at:" % [width, depth]
		for deg: int in range(0, 360, 2):
			var a: float = deg_to_rad(float(deg))
			var out: Vector3 = Vector3(cos(a), 0.0, sin(a))
			var center: Vector3 = out * (radius - depth * 0.5 - 0.1) + Vector3(0.0, 1.65, 0.0)
			var box: BoxShape3D = BoxShape3D.new()
			box.size = Vector3(width, 2.7, depth)
			var q: PhysicsShapeQueryParameters3D = PhysicsShapeQueryParameters3D.new()
			q.shape = box
			q.transform = Transform3D(Basis.looking_at(-out, Vector3.UP), center)
			q.collision_mask = 0xFFFFFFFF & ~(1 << 6) & ~(1 << 5)
			var hits: Array[Dictionary] = space.intersect_shape(q, 4)
			var names: Array[String] = []
			for h: Dictionary in hits:
				names.append(String((h["collider"] as Node).name))
			var near: bool = false
			for m: Vector3 in markers:
				if Vector2(m.x - out.x * radius, m.z - out.z * radius).length() < MARKER_CLEAR + width * 0.5:
					near = true
			if hits.is_empty() and not near:
				line += " %d" % deg
			elif OS.has_environment("SCAN_VERBOSE") and not hits.is_empty():
				print(deg, " hits ", names)
		print(line)
	get_tree().quit()
