class_name StillOverlay
extends TextureRect
## Dev builds only (DevBalance.enabled): a picture at the top center of your own screen once you
## have stood still for over `delay` seconds, gone the moment you move. "Still" is no movement key
## held and almost no horizontal speed, while alive and with no menu (pause, settings, loadout)
## open. Local and render-only: nothing here is sent or rewound. PlayerHud makes and binds it.

const PICTURE: Texture2D = preload("res://assets/textures/ui/stand_still.jpg")

## Seconds of standing still before the picture shows.
@export var delay: float = 2.0
## Horizontal speed (m/s) under which you count as standing still.
@export var still_speed: float = 0.2
## The picture's height on screen, in pixels (its width follows the picture's shape).
@export var picture_height: float = 220.0
## Gap between the top of the screen and the picture, in pixels.
@export var top_gap: float = 16.0

var _player: Player
var _still_for: float = 0.0


func _ready() -> void:
	texture = PICTURE
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	var width: float = picture_height * float(PICTURE.get_width()) / float(PICTURE.get_height())
	set_anchors_preset(Control.PRESET_CENTER_TOP)
	offset_left = -width * 0.5
	offset_right = width * 0.5
	offset_top = top_gap
	offset_bottom = top_gap + picture_height
	visible = false


func bind(player: Player) -> void:
	_player = player
	reset()


## Starts the stand-still count over and hides the picture.
func reset() -> void:
	_still_for = 0.0
	visible = false


func _process(delta: float) -> void:
	step(delta)


## Counts `delta` seconds of standing still (or starts over) and shows or hides the picture.
func step(delta: float) -> void:
	if not _counts():
		reset()
		return
	_still_for += delta
	visible = _still_for > delay


## Whether this frame counts toward standing still.
func _counts() -> bool:
	if not DevBalance.enabled() or PlayerInput.menu_open:
		return false
	if _player == null or not is_instance_valid(_player) or not _player.life.alive:
		return false
	var v: Vector3 = _player.velocity
	return _player.input.move.is_zero_approx() and Vector2(v.x, v.z).length() < still_speed
