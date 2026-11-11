class_name PlayerInput
extends Node
## One tick of a player's input, sent to the host by netfox's RollbackSynchronizer. The only
## script that reads Input. Presses are latched between ticks, so a key pressed and released
## within one tick still counts exactly once. Look angles update at once (every frame) so the
## camera turns smoothly; the tick reads whatever they are when it runs.

const INPUT_PROPS: PackedStringArray = [
	"move", "yaw", "pitch",
	"jump_held", "jump_pressed",
	"crouch_held", "crouch_pressed", "crouch_only_pressed",
	"ability_pressed", "ability_held",
]

## Toggle crouch: a tap of Crouch / Slide or Crouch crouches until the next tap (or a jump).
@export var toggle_crouch: bool = false
## Degrees of turn per pixel of mouse movement (TagRush's "sensitivity" setting, default 0.10).
@export var mouse_sensitivity: float = 0.10
## Furthest you can look up or down, in degrees (as TagRush).
const PITCH_LIMIT_DEG: float = 89.0

# --- Sent each tick
var move: Vector2 = Vector2.ZERO
var yaw: float = 0.0
var pitch: float = 0.0
var jump_held: bool = false
var jump_pressed: bool = false
var crouch_held: bool = false
var crouch_pressed: bool = false  ## Crouch / Slide: also starts slides
var crouch_only_pressed: bool = false  ## Crouch: only ever crouches
var ability_pressed: bool = false
var ability_held: bool = false

# --- Between ticks
var _move_now: Vector2 = Vector2.ZERO
var _jump_now: bool = false
var _crouch_now: bool = false
var _crouch_only_now: bool = false
var _ability_now: bool = false
var _jump_latch: bool = false
var _crouch_latch: bool = false
var _crouch_only_latch: bool = false
var _ability_latch: bool = false
var _crouch_toggle: bool = false


func _ready() -> void:
	# Before every tick, not once per frame: below 60 fps netfox runs several ticks in a frame and
	# records input after each, so a press must be handed to the first of them only.
	NetworkTime.before_tick.connect(_on_before_tick)
	NetworkTime.after_tick_loop.connect(_on_after_tick_loop)


func _process(_delta: float) -> void:
	if not is_multiplayer_authority():
		return
	_latch(
		Input.is_action_pressed(&"jump"),
		Input.is_action_pressed(&"crouch"),
		Input.is_action_pressed(&"crouch_only"),
		Input.is_action_pressed(&"ability"),
		Input.get_vector(&"move_left", &"move_right", &"move_forward", &"move_back"))


func _unhandled_input(event: InputEvent) -> void:
	if not is_multiplayer_authority():
		return
	var motion := event as InputEventMouseMotion
	if motion != null and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		add_look(motion.screen_relative)  # real pixels, whatever the window's stretch (as TagRush)


## Turns the view now (not on the next tick), so the camera follows the mouse every frame.
func add_look(rel: Vector2) -> void:
	var limit: float = deg_to_rad(PITCH_LIMIT_DEG)
	yaw -= deg_to_rad(rel.x * mouse_sensitivity)
	pitch = clampf(pitch - deg_to_rad(rel.y * mouse_sensitivity), -limit, limit)


## Records the keys as they are now; a key that went down since the last tick stays pressed until then.
func _latch(jump: bool, crouch: bool, crouch_only: bool, ability: bool, move_now: Vector2) -> void:
	_jump_latch = _jump_latch or (jump and not _jump_now)
	_crouch_latch = _crouch_latch or (crouch and not _crouch_now)
	_crouch_only_latch = _crouch_only_latch or (crouch_only and not _crouch_only_now)
	_ability_latch = _ability_latch or (ability and not _ability_now)
	_jump_now = jump
	_crouch_now = crouch
	_crouch_only_now = crouch_only
	_ability_now = ability
	_move_now = move_now


## Copies what happened since the last tick into the fields the tick reads. The presses are
## used up: the next tick (even in the same frame) only sees new ones.
func gather() -> void:
	move = _move_now
	jump_held = _jump_now
	jump_pressed = _jump_latch
	crouch_pressed = _crouch_latch
	crouch_only_pressed = _crouch_only_latch
	ability_held = _ability_now
	ability_pressed = _ability_latch
	_jump_latch = false
	_crouch_latch = false
	_crouch_only_latch = false
	_ability_latch = false
	if toggle_crouch:
		if crouch_pressed or crouch_only_pressed:
			_crouch_toggle = not _crouch_toggle
		if jump_pressed:
			_crouch_toggle = false  # jumping out of a crouch stands you up, as in TagRush
		crouch_held = _crouch_toggle
	else:
		crouch_held = _crouch_now or _crouch_only_now


## After the tick loop: presses have been used.
func clear_presses() -> void:
	_jump_latch = false
	_crouch_latch = false
	_crouch_only_latch = false
	_ability_latch = false
	jump_pressed = false
	crouch_pressed = false
	crouch_only_pressed = false
	ability_pressed = false


func _on_before_tick(_delta: float, _tick: int) -> void:
	if is_multiplayer_authority():
		gather()


func _on_after_tick_loop() -> void:
	if is_multiplayer_authority():
		clear_presses()
