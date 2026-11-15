@tool
extends EditorScenePostImport
## Street props: the importer-generated StaticBody3D (from the -col / -convcol meshes) goes on
## Motor.L_WALL ("walls and furniture") and collides with nothing (mask 0).

## Preloaded rather than the global class name: a fresh clone can import before the class cache exists.
const MOTOR: Script = preload("res://player/motor/motor.gd")


func _post_import(scene: Node) -> Object:
	_fix(scene)
	return scene


func _fix(n: Node) -> void:
	if n is StaticBody3D:
		var body: StaticBody3D = n as StaticBody3D
		body.collision_layer = MOTOR.L_WALL
		body.collision_mask = 0
		body.name = "Collision"
	for c: Node in n.get_children():
		_fix(c)
