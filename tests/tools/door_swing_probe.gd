extends Node
func _ready() -> void:
	var arena: Node3D = (load("res://maps/arena_%s_01.tscn" % _arg("arena", "small")) as PackedScene).instantiate() as Node3D
	add_child(arena)
	for i: int in 6:
		await get_tree().physics_frame
	var ds: DoorSystem = DoorSystem.find(get_tree())
	ds.measure_swing()
	var space: PhysicsDirectSpaceState3D = get_viewport().world_3d.direct_space_state
	for d: Door in ds.doors:
		var p: Vector3 = d.global_position
		var owner_name: String = ""
		var n: Node = d.get_parent()
		print("DOOR %d at %s w %.2f h %.2f max_open %s" % [d.index, p.snapped(Vector3.ONE * 0.01), d.width, d.height, d.max_open])
		for k2: int in 2:
			for dist: float in [0.4, 0.8, 1.2]:
				var o: Vector3 = d.box_transform_at(0.0) * Vector3(0.0, 0.0, (-dist if k2 == 0 else dist))
				var rq := PhysicsRayQueryParameters3D.create(Vector3(o.x, p.y + 1.0, o.z), Vector3(o.x, p.y - 1.0, o.z), 0xFFFF)
				var rh: Dictionary = space.intersect_ray(rq)
				if not rh.is_empty():
					var co: Node = rh["collider"] as Node
					print("   side %d %.1f m out: ground %.3f over sill, layer %s, %s" % [k2, dist, (rh["position"] as Vector3).y - p.y, str(co.get("collision_layer")), co.get_path()])
		for k: int in 2:
			if d.max_open[k] >= 0.95:
				continue
			var side: float = -1.0 if k == 0 else 1.0
			var q := PhysicsShapeQueryParameters3D.new()
			var box := BoxShape3D.new()
			box.size = Vector3(maxf(0.1, d.width - 0.06), maxf(0.1, d.height - 0.06), 0.045)
			q.shape = box
			q.collision_mask = 1 | 2 | 16
			q.transform = d.box_transform_at(side * (d.max_open[k] + 1.0 / 90.0)) * Transform3D(Basis.IDENTITY, Vector3(0.03, 0.0, 0.0))
			for hit: Dictionary in space.intersect_shape(q, 4):
				var c: Node = hit["collider"] as Node
				print("   side %d blocked by %s" % [k, c.get_path()])
	get_tree().quit(0)


func _arg(key: String, fallback: String) -> String:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with(key + "="):
			return a.trim_prefix(key + "=")
	return fallback
