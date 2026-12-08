class_name WorldModel
extends Node3D
## The gun other players see you holding (WeaponModel), under Visuals so it is hidden
## with the body for your own player. Rebuilt when the player's weapon changes. The bat rests
## on the shoulder; guns are held at the hip and tilt up while the player aims. Two floating ball
## hands (ViewHands, as in first person) hold it at its rest grip (WeaponModel.HAND_REST);
## PlayerVisuals moves this node down with the torso when crouching.

@export var hold_position: Vector3 = Vector3(0.28, 1.15, -0.1)
@export var bat_rotation_deg: Vector3 = Vector3(-60.0, 0.0, 20.0)

var _weapon: PlayerWeapon
var _built: String = ""
var _model: Node3D
var _life: Life
var _aim: Callable
var _glint: ScopeGlint
var _hands: ViewHands
var _hand_mat: Material  ## the hands' material (the body's, in the player's color), or the glove default


## The hands take `mat` (PlayerVisuals.set_color: the player's color), now and on every rebuild.
func set_hand_material(mat: Material) -> void:
	_hand_mat = mat
	if _hands != null:
		for h: StringName in ViewHands.HANDS:
			(_hands.node(h) as MeshInstance3D).material_override = mat


## The ball hands on the held gun (null before the first build).
func hands() -> ViewHands:
	return _hands


## `life` and `aim` (() -> Vector3, where the player looks) drive a scoped gun's ScopeGlint.
func setup(weapon: PlayerWeapon, life: Life = null, aim: Callable = Callable()) -> void:
	_weapon = weapon
	_life = life
	_aim = aim
	_rebuild()


## The held gun's scope glint (null unless the gun has a scope).
func glint() -> ScopeGlint:
	return _glint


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
	_model = WeaponModel.build(_built)
	_model.position = hold_position
	if _built == "bat":
		_model.rotation_degrees = bat_rotation_deg
	add_child(_model)
	_hands = ViewHands.new()
	_hands.attach(_model, 1.0, _hand_mat if _hand_mat != null else ViewHands.base_material())
	for h: StringName in ViewHands.HANDS:
		var ball := _hands.node(h) as MeshInstance3D
		ball.layers = 1  # seen by everyone, not only your own view's layer
		ball.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	_hands.update(WeaponModel.HAND_REST.get(_built, {}) as Dictionary, ViewHands.REACH_TIME)
	_glint = null
	if WeaponModel.has_scope(_model):
		_glint = ScopeGlint.new()
		var front: Node3D = _model.get_node_or_null(^"SightFront") as Node3D
		_glint.position = (front.position if front != null else Vector3(0, 0.08, -0.3)) + Vector3(0, 0, -0.03)
		_glint.setup(_weapon, _life, _aim)
		_model.add_child(_glint)
