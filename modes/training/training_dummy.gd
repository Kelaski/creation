class_name TrainingDummy
extends RobotView
## One of Training's standing targets (docs/decisions/2026-12-11-training-lobby-news.md): the player's
## body standing still on a scrap stand (training_stand.glb), so its hit shapes are a player's
## (TrainingTargets tests PlayerHitboxes). Down, it lies flat on its hinge and can't be hit; it swings
## back up by itself. A RobotView only so UAV lights it up as it does robots.

const BODY: PackedScene = preload("res://assets/models/characters/player.glb")
const STAND: PackedScene = preload("res://assets/models/training/training_stand.glb")
const COLOR: Color = Color(0.88, 0.66, 0.24)  ## old crash-test yellow
const DOWN_ANGLE: float = 1.6  ## rad: on its back, the post flat on the floor
const FALL_S: float = 0.22
const RISE_S: float = 0.35

var id: int = 0
var max_hp: float = 100.0
var hp: float = 100.0

var _up: bool = true
var _hinge: Node3D
var _tween: Tween


static func make(dummy_id: int, health: float) -> TrainingDummy:
	var d := TrainingDummy.new()
	d.name = "Dummy%d" % dummy_id
	d.id = dummy_id
	d.max_hp = health
	d.hp = health
	d.add_to_group(GROUP)
	return d


func _ready() -> void:
	var stand: Node3D = STAND.instantiate() as Node3D
	add_child(stand)
	_hinge = Node3D.new()
	_hinge.name = "Hinge"
	add_child(_hinge)
	var moving: Node3D = stand.find_child("Moving", true, false) as Node3D
	if moving != null:
		_hinge.position = moving.position  # its origin is the hinge pin
		moving.reparent(_hinge)
	var visuals := PlayerVisuals.new()
	visuals.name = "Visuals"
	var body: Node3D = BODY.instantiate() as Node3D
	body.name = "Body"
	visuals.add_child(body)
	visuals.position = -_hinge.position
	_hinge.add_child(visuals)
	visuals.set_color(COLOR)


## Standing: shots and swings count.
func up() -> bool:
	return _up


## Takes damage. True when this knocked it down.
func take(amount: float) -> bool:
	if not _up or amount <= 0.0:
		return false
	hp = maxf(hp - amount, 0.0)
	if hp > 0.0:
		return false
	_up = false
	_swing(DOWN_ANGLE, FALL_S, Tween.TRANS_BOUNCE)
	return true


## Back on its feet at full health.
func stand_up() -> void:
	hp = max_hp
	_up = true
	_swing(0.0, RISE_S, Tween.TRANS_BACK)


func _swing(angle: float, seconds: float, trans: Tween.TransitionType) -> void:
	if _tween != null:
		_tween.kill()
	_tween = create_tween()
	_tween.tween_property(_hinge, ^"rotation:x", angle, seconds).set_trans(trans).set_ease(Tween.EASE_OUT)
