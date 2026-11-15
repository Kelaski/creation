@tool
extends EditorScenePostImport
## Street props: the importer-generated StaticBody3D (from the -col / -convcol meshes) goes on
## Motor.L_WALL ("walls and furniture") and collides with nothing (mask 0).


func _post_import(scene: Node) -> Object:
	_fix(scene)
	return scene


func _fix(n: Node) -> void:
	if n is StaticBody3D:
		var body: StaticBody3D = n as StaticBody3D
		body.collision_layer = Motor.L_WALL
		body.collision_mask = 0
		body.name = "Collision"
	for c: Node in n.get_children():
		_fix(c)
