class_name PlayerCamera
extends Node3D
## The player's head: looks where the player looks, eases between standing and crouched eye
## height, tilts away from a wall you're running on, and dips when you land hard. Your own head
## turns from PlayerInput every frame (not per tick), so aiming stays smooth; other players'
## heads follow their rewound state.

## Camera roll away from the wall during a wall run (radians).
@export var wallrun_tilt: float = 0.21
## Camera roll in a slide, to the side you drift (radians).
@export var slide_lean: float = 0.10
## Camera roll into a strafe at strafe_lean_speed (radians); none up to walking speed sideways.
@export var strafe_lean: float = 0.045
@export var strafe_lean_speed: float = 16.0
@export var tilt_speed: float = 8.0
## Hardest landing dip (meters) and how fast it recovers.
@export var land_dip_max: float = 0.32
@export var land_dip_recover: float = 1.0
## Meters of dip per m/s of fall past land_dip_from. A plain jump lands at about 7.2 m/s, so hopping
## at speed doesn't press the view down on every landing; drops do.
@export var land_dip_per_speed: float = 0.035
@export var land_dip_from: float = 7.5
## Smallest dip for a landing faster than 2 m/s (meters; 0 = old, the dip only by fall speed).
@export var land_dip_min: float = 0.04
## How fast the view follows a dip (see SmoothDamp), so a landing presses it down, not snaps it.
@export var land_dip_ease: float = 30.0

## How fast a bump of the view (a hard hit while you work the gun) springs back: gone in about 5 / this s.
@export var bump_spring: float = 18.0

## Dead: the view pulls back this far (m) from your body, this fast (s), looking this much further down.
@export var watch_distance: float = 2.4
@export var watch_time: float = 0.45
@export var watch_pitch_deg: float = -18.0
@export var watch_drop_deg: float = 12.0  ## and this much lower still, so the body shows above the death panel

var _watched: Callable  ## () -> Vector3: the middle of your dead body (watch)
var _watch_at: Vector3 = Vector3.ZERO  ## its last place: kept once it has blown up
var _watch_t: float = -1.0  ## s since the view let go of your eyes; < 0: it is in them
var _player: Player
var _local: bool = false
var _tilt: float = 0.0
var _slide_side: float = 1.0  ## the side the last slide leaned to
var _dip: float = 0.0  ## the landing dip wanted now (meters)
var _dip_now: Vector2 = Vector2.ZERO  ## the dip shown (meters) and its speed, following _dip
var _bump: Vector2 = Vector2.ZERO  ## the view's bump now (radians: x up, y roll to the left)
var _bump_v: Vector2 = Vector2.ZERO
var _drop: Vector2 = Vector2.ZERO  ## meters the view is below standing height, and its speed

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
	_tilt = lerpf(_tilt, _lean(yaw) * GameSettings.camera_motion, clampf(tilt_speed * delta, 0.0, 1.0))
	# A critically damped spring, stepped exactly, so it looks the same at any frame rate.
	var push: Vector2 = (_bump_v + _bump * bump_spring) * delta
	var fade: float = exp(-bump_spring * delta)
	_bump_v = (_bump_v - push * bump_spring) * fade
	_bump = (_bump + push) * fade
	rotation = Vector3(pitch + _bump.x, yaw - _player.rotation.y, _tilt + _bump.y)
	# The same ease as Motor.eye_drop, run per frame: smooth between ticks, and in step with your shots.
	_drop = SmoothDamp.step(_drop, motor.eye_drop_target(), motor.eye_ease_rate(), delta)
	_dip = move_toward(_dip, 0.0, land_dip_recover * delta)
	_dip_now = SmoothDamp.step(_dip_now, _dip, land_dip_ease, delta)
	position.y = motor.tuning.eye_stand - _drop.x - _dip_now.x
	_watch_body(delta)


## Your body went down: the view pulls back and watches `middle` () until you are alive again. You
## can still look around it.
func watch(middle: Callable) -> void:
	if _local:
		_watched = middle
		_watch_at = middle.call()
		_watch_t = 0.0


func watching() -> bool:
	return _watch_t >= 0.0


func _watch_body(delta: float) -> void:
	if _watch_t < 0.0:
		return
	if _player.life.alive and _watch_t > 0.3:  # the death itself can arrive a moment after the body
		_watch_t = -1.0
		camera.transform = Transform3D.IDENTITY
		return
	_watch_t += delta
	if _watched.is_valid():
		_watch_at = _watched.call()
	var pitch: float = clampf(_player.input.pitch + deg_to_rad(watch_pitch_deg), deg_to_rad(-80.0), deg_to_rad(20.0))
	var look := Basis(Vector3.UP, _player.input.yaw) * Basis(Vector3.RIGHT, pitch)
	var middle: Vector3 = _watch_at + Vector3.UP * 0.35
	var back: Vector3 = look.z * watch_distance
	var hit: Dictionary = get_world_3d().direct_space_state.intersect_ray(
			PhysicsRayQueryParameters3D.create(middle, middle + look.z * (watch_distance + 0.25), Combat.MASK_WALLS))
	if not hit.is_empty():
		back = look.z * maxf(middle.distance_to(hit.position) - 0.25, 0.3)
	var k: float = smoothstep(0.0, 1.0, minf(_watch_t / watch_time, 1.0))
	look = look * Basis(Vector3.RIGHT, -deg_to_rad(watch_drop_deg))
	camera.global_transform = Transform3D(
			Basis(global_basis.get_rotation_quaternion().slerp(look.get_rotation_quaternion(), k)),
			global_position.lerp(middle + back, k))


## Knocks the view by `deg` at its most (x up, y roll to the left) and lets it spring back. Only what
## you see: your aim (PlayerInput) doesn't move, and a shot steadies the view first.
func bump(deg: Vector2) -> void:
	if _local:
		_bump_v += deg * (PI / 180.0) * bump_spring * exp(1.0) * GameSettings.camera_motion


func bump_now() -> Vector2:
	return _bump


func steady() -> void:
	_bump = Vector2.ZERO
	_bump_v = Vector2.ZERO


## Meters the last landing dips the view now.
func dip() -> float:
	return _dip_now.x


## The view's roll now (radians, positive to the left), Camera motion included.
func lean() -> float:
	return _tilt


## The roll the view eases to at full Camera motion (radians, positive to the left): away from the
## wall in a wall run, over to one side in a slide, into a fast strafe. It turns about the line of
## sight, so your aim stays where it is.
func _lean(yaw: float) -> float:
	var m: Motor = _player.motor
	if m.wallrunning:
		return float(m.wall_side) * wallrun_tilt
	var right: Vector3 = Vector3.RIGHT.rotated(Vector3.UP, yaw)
	var side: float = _player.velocity.dot(right)  # m/s to your right
	if m.sliding:
		if absf(side) > 1.5:
			_slide_side = signf(side)
		return -_slide_side * slide_lean
	var walk: float = m.tuning.walk
	return -signf(side) * strafe_lean * clampf((absf(side) - walk) / (strafe_lean_speed - walk), 0.0, 1.0)


## A hard landing dips your view a little (your own camera only).
func on_landed(fall_speed: float) -> void:
	if _local:
		var dip: float = maxf(fall_speed - land_dip_from, 0.0) * land_dip_per_speed
		if fall_speed > 2.0:
			dip = maxf(dip, land_dip_min)
		_dip = clampf(dip, 0.0, land_dip_max) * GameSettings.camera_motion
