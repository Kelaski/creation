extends Node
## Prints a map of the small arena's outer ring (tests/tools: dressing the wall's inner edge):
## one row per meter of radius, one column per 4 degrees clockwise from north (-z). '.' is open
## ground (a 1.2 m box at 0.3 to 2.3 m touches nothing), '#' is taken, 'S' a spawn, 'Z' a zone.
## Run as a scene: godot --headless --path . res://tests/tools/free_space_probe.tscn


func _ready() -> void:
	var arena: Node3D = (load("res://maps/arena_small_01.tscn") as PackedScene).instantiate() as Node3D
	add_child(arena)
	for i: int in 6:
		await get_tree().physics_frame
	var space: PhysicsDirectSpaceState3D = get_viewport().world_3d.direct_space_state
	var marks: Dictionary[Vector2i, String] = {}
	for group: String in ["Spawns", "TeamZones", "TagSpots"]:
		var g: Node = arena.find_child(group, true, false)
		if g == null:
			continue
		for m: Node in g.get_children():
			var p: Vector3 = (m as Node3D).global_position
			var ang: float = fposmod(rad_to_deg(atan2(p.x, -p.z)), 360.0)
			marks[Vector2i(roundi(ang / 4.0) % 90, roundi(Vector2(p.x, p.z).length()))] = group.left(1) if group != "TeamZones" else "Z"
	var box := BoxShape3D.new()
	box.size = Vector3(1.2, 2.0, 1.2)
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = box
	q.collision_mask = 0xFFFFFFFF
	print("deg  " + "".join(range(0, 360, 40).map(func(a: int) -> String: return ("%d" % a).rpad(10))))
	for r: int in range(39, 23, -1):
		var row: String = ""
		for c: int in 90:
			var a: float = deg_to_rad(c * 4.0)
			q.transform = Transform3D(Basis(Vector3.UP, -a), Vector3(sin(a) * r, 1.3, -cos(a) * r))
			var hit: bool = not space.intersect_shape(q, 1).is_empty()
			row += marks.get(Vector2i(c, r), "#" if hit else ".")
		print("r%2d  %s" % [r, row])
	for deg: int in [20, 45, 110, 200, 290]:   # where the wall's inner face is, 1.5 m up
		var a: float = deg_to_rad(deg)
		var d: Vector3 = Vector3(sin(a), 0.0, -cos(a))
		var rh: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(d * 34.0 + Vector3.UP * 1.5, d * 45.0 + Vector3.UP * 1.5))
		if not rh.is_empty():
			print("wall at %d deg: r %.2f (%s)" % [deg, Vector2((rh["position"] as Vector3).x, (rh["position"] as Vector3).z).length(), (rh["collider"] as Node).name])
	get_tree().quit()
