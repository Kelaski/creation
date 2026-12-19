@tool
extends RefCounted
## One collision body cut into convex parts (assets/source/style/shot_shapes.py fit_bodies: a car's
## hood and cabin) comes out of Blender as one object per part, named Hull, Hull_part2, Hull_part3...
## The three building, street and furniture import scripts make one StaticBody3D of them again.

const PART: String = "_part"


static func merge(scene: Node) -> void:
	for n: Node in scene.find_children("*" + PART + "*", "StaticBody3D", true, false):
		var key: String = String(n.name)
		var at: int = key.rfind(PART)
		var number: String = key.substr(at + PART.length()).get_slice("_", 0)
		if not number.is_valid_int():
			continue
		var whole: StaticBody3D = n.get_parent().get_node_or_null(NodePath(key.left(at) + key.substr(at + PART.length() + number.length()))) as StaticBody3D
		if whole == null:
			push_error("import_parts: %s has no first part" % key)
			continue
		var to_whole: Transform3D = whole.transform.affine_inverse() * (n as StaticBody3D).transform
		for c: Node in n.get_children():
			c.owner = null
			n.remove_child(c)
			whole.add_child(c)
			c.name = "Part" + number
			c.owner = scene
			if c is Node3D:
				(c as Node3D).transform = to_whole * (c as Node3D).transform
		n.get_parent().remove_child(n)
		n.free()
