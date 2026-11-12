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


func setup(local: bool) -> void:
	_local = local
	visible = not _local and not _dead


## PlayerEvents died / respawned.
func set_dead(dead: bool) -> void:
	_dead = dead
	visible = not _local and not _dead


func set_crouched(crouching: bool) -> void:
	_crouched = crouching


func on_landed(fall_speed: float) -> void:
	_squash = clampf(fall_speed / 60.0, 0.0, land_squash)


func _process(delta: float) -> void:
	_squash = move_toward(_squash, 0.0, squash_recover * land_squash * delta)
	scale.y = (crouch_scale if _crouched else 1.0) - _squash
