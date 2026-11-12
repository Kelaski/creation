class_name WorldModel
extends Node3D
## The gun other players see you holding (placeholder boxes), under Visuals so it is hidden
## with the body for your own player. Rebuilt when the player's weapon changes. The bat rests
## on the shoulder; guns are held at the hip and tilt up while the player aims.

@export var hold_position: Vector3 = Vector3(0.28, 1.15, -0.1)
@export var bat_rotation_deg: Vector3 = Vector3(-60.0, 0.0, 20.0)

var _weapon: PlayerWeapon
var _built: String = ""
var _model: Node3D


func setup(weapon: PlayerWeapon) -> void:
	_weapon = weapon
	_rebuild()


## The barrel tip of the held gun (null if there is none).
func muzzle() -> Node3D:
	if _model == null:
		return null
	return _model.get_node_or_null(^"Muzzle") as Node3D


func _process(_delta: float) -> void:
	if _weapon != null and _weapon.weapon_id != _built:
		_rebuild()


func _rebuild() -> void:
	if _model != null:
		remove_child(_model)
		_model.free()
	_built = _weapon.weapon_id
	_model = WeaponPlaceholder.build(_built)
	_model.position = hold_position
	if _built == "bat":
		_model.rotation_degrees = bat_rotation_deg
	add_child(_model)
