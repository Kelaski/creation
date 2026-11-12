class_name Crosshair
extends Control
## Four-arm crosshair whose gap widens with the weapon's spread (TagRush crosshair.gd: gap =
## base gap + spread degrees * 5). PlayerHud feeds it the spread each frame.

@export var base_gap: float = 4.0  ## px with no spread
@export var gap_per_degree: float = 5.0
@export var arm_length: float = 9.0
@export var thickness: float = 2.0
@export var color: Color = Color(1, 1, 1, 0.9)
@export var outline: Color = Color(0, 0, 0, 0.8)

var spread_deg: float = 0.0
var gap: float = 4.0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	gap = base_gap


## Sets the spread (degrees); the gap follows.
func set_spread(deg: float) -> void:
	spread_deg = deg
	gap = base_gap + deg * gap_per_degree
	queue_redraw()


func _draw() -> void:
	var c: Vector2 = (size * 0.5).floor()
	for d: Vector2 in [Vector2.RIGHT, Vector2.LEFT, Vector2.DOWN, Vector2.UP]:
		var a: Vector2 = c + d * gap
		var b: Vector2 = c + d * (gap + arm_length)
		draw_line(a, b, outline, thickness + 2.0)
		draw_line(a, b, color, thickness)
	draw_rect(Rect2(c - Vector2.ONE, Vector2(2, 2)), color)
