@tool
extends EditorScenePostImport
## Buildings: the importer-generated StaticBody3Ds (from the -col / -convcol meshes) get a layer by
## name prefix -- Floor* / Roof* = Motor.L_FLOOR, Ground* = Motor.L_SOLID, anything else = Motor.L_WALL
## -- and collide with nothing (mask 0). Blender empties (Stair0..N, RoofAccess, Sign) come in as
## plain Node3Ds and become Marker3Ds with the same name and transform.

## Motor's layers, copied rather than preloaded: player/motor/motor.gd does not compile in --script /
## headless import mode (no NetworkTime autoload), and a failed preload once left an import cache
## without the no_wallrun meta. tests/headless/interior_props_check.gd asserts they still match.
const L_FLOOR: int = 1  ## Motor.L_FLOOR
const L_WALL: int = 2  ## Motor.L_WALL
const L_SOLID: int = 16  ## Motor.L_SOLID


func _post_import(scene: Node) -> Object:
	_fix(scene, scene)
	return scene


func _fix(n: Node, root: Node) -> void:
	if n is StaticBody3D:
		var body: StaticBody3D = n as StaticBody3D
		# The importer leaves the -col mesh as the visible mesh and hangs a body named "StaticBody3D"
		# under it: the mesh's name (Floor2, WallFront...) is the one that carries the prefix.
		if n.get_parent() is MeshInstance3D:
			body.name = n.get_parent().name
		body.collision_layer = _layer_for(String(body.name))
		body.collision_mask = 0
	# Children first: replacing a marker mutates the child list.
	for c: Node in n.get_children():
		_fix(c, root)
	for c: Node in n.get_children():
		if _is_empty(c):
			_to_marker(c, n, root)


## A plain Node3D with no children, no script: what the glTF importer makes of a Blender empty.
func _is_empty(n: Node) -> bool:
	return n.get_class() == "Node3D" and n.get_child_count() == 0


func _to_marker(old: Node, parent: Node, root: Node) -> void:
	var m: Marker3D = Marker3D.new()
	m.transform = (old as Node3D).transform
	var old_name: String = String(old.name)
	var idx: int = old.get_index()
	parent.remove_child(old)
	old.free()
	m.name = old_name
	parent.add_child(m)
	parent.move_child(m, idx)
	m.owner = root


static func _layer_for(body_name: String) -> int:
	if body_name.begins_with("Floor") or body_name.begins_with("Roof"):
		return L_FLOOR
	if body_name.begins_with("Ground"):
		return L_SOLID
	return L_WALL
