extends Node
## A text map of an arena's ground for placing props: one character per CELL m, north (-z) up.
##   godot --headless --path . res://tests/tools/ground_map.tscn -- [arena=res://maps/arena_small_01.tscn] [cell=1.0]
## '.' open ground under the sky, ':' open ground under a roof (inside a building, under a canopy),
## '#' something solid within standing height (walls, props, furniture), ' ' outside the fence.
## Markers are drawn over it: spawns as their letter (SpawnA -> A), team zones as 1.., tag spots as
## lower case. A legend with every marker's position follows.
## top=x,z (any number of them) prints instead the height of the highest solid thing at each point
## (for standing something on a roof). near=x,y,z,r lists the solid things within r m of a point.

const MASK: int = Motor.L_FLOOR | Motor.L_WALL | Motor.L_SOLID | Motor.L_DOOR


func _ready() -> void:
	var path: String = "res://maps/arena_small_01.tscn"
	var cell: float = 1.0
	var tops: Array[Vector2] = []
	var nears: Array[Array] = []
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("arena="):
			path = a.trim_prefix("arena=")
		elif a.begins_with("cell="):
			cell = a.trim_prefix("cell=").to_float()
		elif a.begins_with("near="):
			var v: PackedStringArray = a.trim_prefix("near=").split(",")
			nears.append([Vector3(v[0].to_float(), v[1].to_float(), v[2].to_float()), v[3].to_float()])
		elif a.begins_with("top="):
			var xz: PackedStringArray = a.trim_prefix("top=").split(",")
			tops.append(Vector2(xz[0].to_float(), xz[1].to_float()))
	var arena: Node3D = (load(path) as PackedScene).instantiate() as Node3D
	add_child(arena)
	for i: int in 3:
		await get_tree().physics_frame
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	var radius: float = (arena.get_node("Floor") as CSGCylinder3D).radius
	if not nears.is_empty():
		for nr: Array in nears:
			var ball: SphereShape3D = SphereShape3D.new()
			ball.radius = nr[1] as float
			var q: PhysicsShapeQueryParameters3D = PhysicsShapeQueryParameters3D.new()
			q.shape = ball
			q.transform = Transform3D(Basis.IDENTITY, nr[0] as Vector3)
			q.collision_mask = MASK
			for hit: Dictionary in space.intersect_shape(q, 32):
				var col: Node = hit["collider"] as Node
				var shape_node: Node = (col as CollisionObject3D).shape_owner_get_owner((col as CollisionObject3D).shape_find_owner(hit["shape"] as int)) as Node
				print("near %s: %s / %s" % [nr[0], arena.get_path_to(col), shape_node.name])
		get_tree().quit(0)
		return
	if not tops.is_empty():
		for t: Vector2 in tops:
			var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(t.x, 50.0, t.y), Vector3(t.x, -1.0, t.y), MASK))
			print("top (%.1f, %.1f) = %.2f  %s" % [t.x, t.y, (hit["position"] as Vector3).y if not hit.is_empty() else -1.0, (hit["collider"] as Node).get_path() if not hit.is_empty() else ^""])
		get_tree().quit(0)
		return
	var marks: Dictionary[Vector2i, String] = {}
	var legend: PackedStringArray = []
	for spec: Array in [["Spawns", "Spawn", false], ["TeamZones", "TeamZone", true], ["TagSpots", "TagSpot", false]]:
		var g: Node = arena.get_node_or_null(NodePath(spec[0] as String))
		for c: Node in g.get_children() if g != null else []:
			var p: Vector3 = (c as Node3D).global_position
			var tag: String = String(c.name).trim_prefix(spec[1] as String)
			var ch: String = tag.to_lower() if spec[0] == "TagSpots" else tag
			if spec[2]:
				ch = str(tag.unicode_at(0) - 64)
			marks[Vector2i(roundi(p.x / cell), roundi(p.z / cell))] = ch
			legend.append("%s=%s (%.1f, %.1f, %.1f)" % [ch, c.name, p.x, p.y, p.z])
	var n: int = ceili(radius / cell)
	var header: String = "      "
	for ix: int in range(-n, n + 1):
		header += str(absi(roundi(ix * cell)) % 10) if roundi(ix * cell) % 5 == 0 else " "
	print(header)
	for iz: int in range(-n, n + 1):
		var line: String = "%5.0f " % (iz * cell)
		for ix: int in range(-n, n + 1):
			var x: float = ix * cell
			var z: float = iz * cell
			if Vector2(x, z).length() > radius:
				line += " "
				continue
			if marks.has(Vector2i(ix, iz)):
				line += marks[Vector2i(ix, iz)]
				continue
			var low: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x, 2.0, z), Vector3(x, 0.3, z), MASK))
			if not low.is_empty():
				line += "#"
				continue
			var over: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x, 40.0, z), Vector3(x, 2.0, z), MASK))
			line += ":" if not over.is_empty() else "."
		print(line)
	print("\n".join(legend))
	get_tree().quit(0)
