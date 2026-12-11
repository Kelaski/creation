extends Node
## Lists every collider within `r` m (default 1.0) of a point in an arena, 0 to 2 m up.
## godot --headless --path . res://tests/tools/what_is_at.tscn -- arena=small x=22.6 z=-4.6 [r=1.0]


func _ready() -> void:
	var a: Dictionary[String, String] = {}
	for s: String in OS.get_cmdline_user_args():
		if "=" in s:
			a[s.get_slice("=", 0)] = s.get_slice("=", 1)
	var arena: Node3D = (load("res://maps/arena_%s_01.tscn" % a.get("arena", "small")) as PackedScene).instantiate() as Node3D
	add_child(arena)
	for i: int in 6:
		await get_tree().physics_frame
	var box := BoxShape3D.new()
	var r: float = float(a.get("r", "1.0"))
	box.size = Vector3(r * 2.0, 2.0, r * 2.0)
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = box
	q.collision_mask = 0xFFFFFFFF
	q.transform = Transform3D(Basis.IDENTITY, Vector3(float(a.get("x", "0")), 1.05, float(a.get("z", "0"))))
	for h: Dictionary in get_viewport().world_3d.direct_space_state.intersect_shape(q, 32):
		var n: Node = h["collider"] as Node
		print("AT %s (layer %s)" % [n.get_path(), str(n.get("collision_layer"))])
	get_tree().quit()
