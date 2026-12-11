@tool
class_name Billboard
extends Node3D
## Billboard (roadside: base, posts, framed board; rooftop: billboard_roof.tscn, a steel frame). Per-instance slogan, colors and width; the
## width scales the model (visuals and collision) along X. Text is Label3D on the -Z face.

@export var headline: String = "BUY MORE STUFF":
	set(v):
		headline = v
		_apply()
@export var subline: String = "Now with extra stuff":
	set(v):
		subline = v
		_apply()
@export var board_color: Color = Color(0.95, 0.78, 0.12):
	set(v):
		board_color = v
		_apply()
@export var text_color: Color = Color(0.13, 0.13, 0.16):
	set(v):
		text_color = v
		_apply()
## Total width in meters (see model_width).
@export_range(2.0, 30.0, 0.5, "or_greater") var width: float = 10.0:
	set(v):
		width = v
		_apply()

## The width the model was built at: the roadside board is 10 m, the rooftop one 6 m.
@export var model_width: float = BoardKit.MODEL_WIDTH:
	set(v):
		model_width = v
		_apply()
## How far the board's center sits from the roadside board's (5 m up); the rooftop frame is lower.
@export var board_lift: float = 0.0:
	set(v):
		board_lift = v
		_apply()

## The printable face of this model's board (m, at model_width). Set, the text is fitted to it
## (BoardKit.apply_fitted); zero keeps the roadside board's layout.
@export var board_face: Vector2 = Vector2.ZERO:
	set(v):
		board_face = v
		_apply()

## Frame and edge room on each side of the printable board.
const TEXT_MARGIN: float = 1.0


func _ready() -> void:
	_apply()


func _apply() -> void:
	if not is_node_ready():
		return
	if board_face != Vector2.ZERO:
		BoardKit.apply_fitted(self, width, model_width, board_face, BoardKit.BOARD_CENTER_Y + board_lift, board_color, text_color, headline, subline)
		return
	BoardKit.apply(self, width, board_color, text_color, headline, subline, TEXT_MARGIN, board_lift, model_width)
