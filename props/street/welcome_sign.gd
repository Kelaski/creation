@tool
class_name WelcomeSign
extends Node3D
## City welcome sign: pillars, brick base, green board reading "WELCOME TO <CITY>" on its -Z face.
## Width scales the model (visuals and collision) along X.

@export var city_name: String = "Poopville":
	set(v):
		city_name = v
		_apply()
@export var board_color: Color = Color(0.15, 0.55, 0.3):
	set(v):
		board_color = v
		_apply()
@export var text_color: Color = Color(1.0, 0.96, 0.8):
	set(v):
		text_color = v
		_apply()
## Total width in meters (the model is built 6.7 m wide, as the small map uses it).
@export_range(4.0, 30.0, 0.5, "or_greater") var width: float = 10.0:
	set(v):
		width = v
		_apply()

## Pillars and frame on each side of the printable board.
const TEXT_MARGIN: float = 2.2
const BUILT_WIDTH: float = 6.7


func _ready() -> void:
	_apply()


func _apply() -> void:
	if not is_node_ready():
		return
	BoardKit.apply(self, width, board_color, text_color, "WELCOME TO %s" % city_name.to_upper(), "", TEXT_MARGIN, 0.0, BUILT_WIDTH)
