class_name WeaponPlaceholder
extends RefCounted
## Boxes and cylinders standing in for the weapon models, each weapon in its own colour. The same
## build is the first-person view model and the gun other players hold. A Marker3D called
## "Muzzle" marks the barrel tip (shots and the muzzle flash come from there). Guns point along -z.
## Real models (Blender) replace this later.

const COLORS: Dictionary = {
	"ar": Color(0.25, 0.45, 0.85),
	"shotgun": Color(0.95, 0.55, 0.15),
	"sniper": Color(0.3, 0.7, 0.35),
	"gl": Color(0.8, 0.2, 0.2),
	"bat": Color(0.85, 0.7, 0.45),
}
const DARK: Color = Color(0.15, 0.15, 0.17)


## A new model for weapon `id` (an unknown id gets a plain grey box).
static func build(id: String) -> Node3D:
	var root := Node3D.new()
	root.name = "Model_" + id
	var col: Color = COLORS.get(id, Color(0.6, 0.6, 0.6))
	var muzzle_z: float = -0.5
	match id:
		"bat":
			_cyl(root, 0.035, 0.7, col, Vector3(0.0, 0.0, -0.3), Vector3(90.0, 0.0, 0.0))
			_cyl(root, 0.06, 0.3, col.darkened(0.2), Vector3(0.0, 0.0, -0.6), Vector3(90.0, 0.0, 0.0))
			muzzle_z = -0.8
		"shotgun":
			_box(root, Vector3(0.06, 0.09, 0.4), col, Vector3(0.0, 0.0, 0.0))
			_cyl(root, 0.025, 0.55, DARK, Vector3(0.0, 0.03, -0.4), Vector3(90.0, 0.0, 0.0))
			muzzle_z = -0.68
		"sniper":
			_box(root, Vector3(0.05, 0.08, 0.5), col, Vector3(0.0, 0.0, 0.0))
			_cyl(root, 0.015, 0.7, DARK, Vector3(0.0, 0.02, -0.55), Vector3(90.0, 0.0, 0.0))
			_cyl(root, 0.03, 0.22, DARK, Vector3(0.0, 0.08, -0.1), Vector3(90.0, 0.0, 0.0))
			muzzle_z = -0.9
		"gl":
			_box(root, Vector3(0.08, 0.1, 0.35), col, Vector3(0.0, 0.0, 0.0))
			_cyl(root, 0.05, 0.4, DARK, Vector3(0.0, 0.02, -0.3), Vector3(90.0, 0.0, 0.0))
			muzzle_z = -0.52
		_:
			_box(root, Vector3(0.05, 0.09, 0.45), col, Vector3(0.0, 0.0, 0.0))
			_cyl(root, 0.015, 0.3, DARK, Vector3(0.0, 0.02, -0.35), Vector3(90.0, 0.0, 0.0))
			_box(root, Vector3(0.04, 0.1, 0.06), DARK, Vector3(0.0, -0.09, 0.08))
			muzzle_z = -0.5
	var muzzle := Marker3D.new()
	muzzle.name = "Muzzle"
	muzzle.position = Vector3(0.0, 0.02, muzzle_z)
	root.add_child(muzzle)
	return root


static func _box(parent: Node3D, size: Vector3, col: Color, pos: Vector3) -> void:
	var mesh := BoxMesh.new()
	mesh.size = size
	_add(parent, mesh, col, pos, Vector3.ZERO)


static func _cyl(parent: Node3D, radius: float, length: float, col: Color, pos: Vector3, rot_deg: Vector3) -> void:
	var mesh := CylinderMesh.new()
	mesh.top_radius = radius
	mesh.bottom_radius = radius
	mesh.height = length
	_add(parent, mesh, col, pos, rot_deg)


static func _add(parent: Node3D, mesh: Mesh, col: Color, pos: Vector3, rot_deg: Vector3) -> void:
	var mat := StandardMaterial3D.new()
	mat.albedo_color = col
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = mat
	mi.position = pos
	mi.rotation_degrees = rot_deg
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mi)
