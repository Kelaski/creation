class_name HitMarker
extends Control
## An X around the crosshair when your shot lands (TagRush crosshair.gd hit(): 0.25 s, 0.45 s on
## a kill; white, yellow for a headshot, red for a kill).

const SHOW_TIME: float = 0.25
const KILL_TIME: float = 0.45

var head: bool = false
var kill: bool = false
var _t: float = 0.0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func show_hit(is_head: bool, is_kill: bool) -> void:
	_t = KILL_TIME if is_kill else SHOW_TIME
	head = is_head
	kill = is_kill
	queue_redraw()


func is_active() -> bool:
	return _t > 0.0


func _process(delta: float) -> void:
	if _t > 0.0:
		_t = maxf(0.0, _t - delta)
		queue_redraw()


func _draw() -> void:
	if _t <= 0.0:
		return
	Crosshair.draw_in_pixels(self)  # sized with the crosshair, the same on every screen
	var unit: float = Crosshair.unit_of(self)
	var c: Vector2 = Crosshair.center_of(self)
	var col := Color(1, 1, 1, _t * 4.0)
	if head:
		col = Color(1, 0.85, 0.2, _t * 4.0)
	if kill:
		col = Color(1, 0.25, 0.2, minf(1.0, _t * 3.0))
	var far: float = 14.0 if kill else 11.0
	for d: Vector2 in [Vector2(1, 1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1)]:
		var n: Vector2 = d.normalized()
		draw_line(c + n * 6.0 * unit, c + n * far * unit, col, 2.5 * unit)
