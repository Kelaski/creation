@tool
extends EditorScenePostImport
## Rebuilt guns (assets/source/weapons/weapons_py/gunkit.py) carry their paint as vertex colors on
## materials named vcol_gun*: the glTF import leaves them white, so this turns the colors on.

const PAINT_PREFIX: String = "vcol_gun"


func _post_import(scene: Node) -> Object:
	_fix(scene)
	return scene


func _fix(n: Node) -> void:
	var mi := n as MeshInstance3D
	if mi != null and mi.mesh != null:
		for i: int in mi.mesh.get_surface_count():
			var mat := mi.mesh.surface_get_material(i) as BaseMaterial3D
			if mat != null and mat.resource_name.begins_with(PAINT_PREFIX):
				mat.vertex_color_use_as_albedo = true
				mat.albedo_color = Color.WHITE
	for c: Node in n.get_children():
		_fix(c)
