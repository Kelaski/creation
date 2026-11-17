@tool
class_name Billboard
extends Node3D
## Rim billboard: brick base, posts, framed board. Per-instance slogan, colours and width; the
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
## Total width in metres (model is 10 m wide).
@export_range(2.0, 30.0, 0.5, "or_greater") var width: float = 10.0:
	set(v):
		width = v
		_apply()

## Frame and edge room on each side of the printable board.
const TEXT_MARGIN: float = 1.0


func _ready() -> void:
	_apply()


func _apply() -> void:
	if not is_node_ready():
		return
	BoardKit.apply(self, width, board_color, text_color, headline, subline, TEXT_MARGIN)
