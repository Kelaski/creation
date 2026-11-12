class_name PlayerVisuals
extends Node3D
## Placeholder body until the real model and animations exist: hidden for your own player
## (first person) and while dead, squashed while crouching, a quick squash on landing.

@export var crouch_scale: float = 0.66
@export var land_squash: float = 0.15
@export var squash_recover: float = 4.0

var _crouched: bool = false
var _squash: float = 0.0
var _local: bool = false
var _dead: bool = false
var _bubble: MeshInstance3D


func setup(local: bool) -> void:
	_local = local
	visible = not _local and not _dead


## PlayerEvents died / respawned.
func set_dead(dead: bool) -> void:
	_dead = dead
	visible = not _local and not _dead


## PlayerEvents bubble_changed: a translucent sphere round the body (placeholder).
func set_bubble(up: bool) -> void:
	if _bubble == null:
		_bubble = MeshInstance3D.new()
		var mesh := SphereMesh.new()
		mesh.radius = 1.1
		mesh.height = 2.2
		_bubble.mesh = mesh
		var mat := StandardMaterial3D.new()
		mat.albedo_color = Color(0.4, 0.75, 1.0, 0.3)
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_bubble.material_override = mat
		_bubble.position = Vector3(0, 0.9, 0)
		add_child(_bubble)
	_bubble.visible = up


func set_crouched(crouching: bool) -> void:
	_crouched = crouching


func on_landed(fall_speed: float) -> void:
	_squash = clampf(fall_speed / 60.0, 0.0, land_squash)


func _process(delta: float) -> void:
	_squash = move_toward(_squash, 0.0, squash_recover * land_squash * delta)
	scale.y = (crouch_scale if _crouched else 1.0) - _squash
