class_name PlayerCamera
extends Node3D
## The player's head: looks where the player looks, eases between standing and crouched eye
## height, tilts away from a wall you're running on, and dips when you land hard. Your own head
## turns from PlayerInput every frame (not per tick), so aiming stays smooth; other players'
## heads follow their rewound state.

## Camera roll away from the wall during a wall run (radians).
@export var wallrun_tilt: float = 0.08
@export var tilt_speed: float = 8.0
## Eye height change per second when crouching / standing.
@export var eye_speed: float = 6.0
## Hardest landing dip (meters) and how fast it recovers.
@export var land_dip_max: float = 0.25
@export var land_dip_recover: float = 1.5
## Smallest dip for a landing faster than 2 m/s (meters; 0 = old, the dip only by fall speed).
@export var land_dip_min: float = 0.04

var _player: Player
var _local: bool = false
var _tilt: float = 0.0
var _dip: float = 0.0
var _eye: float = 1.426  ## eased eye height (standing to start)

@onready var camera: Camera3D = $Camera3D


func _ready() -> void:
	# Update after everything else this frame, netfox's TickInterpolator included: it moves the
	# body between ticks, and the camera is placed relative to the body, so running first left
	# the view up to a frame behind the mouse.
	process_priority = 100


## Called by Player when it spawns or its owner changes.
func setup(player: Player, local: bool) -> void:
	_player = player
	_local = local
	camera.current = local
	if local:
		BackgroundRun.capture_mouse()


func _unhandled_input(event: InputEvent) -> void:
	if not _local:
		return
	# Under Main, Esc opens its pause menu; a map run on its own (the editor, the test arena) just
	# frees the mouse. A click back into the window captures it again, unless a menu is open.
	if event.is_action_pressed(&"ui_cancel") and not Main.running:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	elif event is InputEventMouseButton and (event as InputEventMouseButton).pressed and not PlayerInput.menu_open:
		BackgroundRun.capture_mouse()


func _process(delta: float) -> void:
	if _player == null:
		return
	var motor: Motor = _player.motor
	var yaw: float = _player.input.yaw if _local else _player.rotation.y
	var pitch: float = _player.input.pitch if _local else motor.pitch
	var want_tilt: float = float(motor.wall_side) * wallrun_tilt if motor.wallrunning else 0.0
	_tilt = lerpf(_tilt, want_tilt, clampf(tilt_speed * delta, 0.0, 1.0))
	rotation = Vector3(pitch, yaw - _player.rotation.y, _tilt)
	var eye: float = motor.tuning.eye_crouch if motor.crouching or motor.sliding else motor.tuning.eye_stand
	_eye = move_toward(_eye, eye, eye_speed * delta)
	_dip = move_toward(_dip, 0.0, land_dip_recover * delta)
	position.y = _eye - _dip


## A hard landing dips your view a little (your own camera only).
func on_landed(fall_speed: float) -> void:
	if _local:
		var dip: float = maxf(fall_speed / 40.0, land_dip_min) if fall_speed > 2.0 else fall_speed / 40.0
		_dip = clampf(dip, 0.0, land_dip_max)
