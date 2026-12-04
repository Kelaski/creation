class_name MenuBackdrop
extends Control
## The out-of-match screens' background: a warm dusk gradient with slow diagonal stripes and a
## dark rim, drawn in code (no texture). Fills its parent.

@export var top: Color = Color("e8a04a")
@export var bottom: Color = Color("7a3b24")
@export var stripe: Color = Color(1.0, 0.95, 0.8, 0.06)
@export var stripe_width: float = 60.0
@export var scroll_speed: float = 12.0  ## px per second

var _t: float = 0.0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()


func _draw() -> void:
	var w: float = size.x
	var h: float = size.y
	draw_polygon(
		PackedVector2Array([Vector2.ZERO, Vector2(w, 0), Vector2(w, h), Vector2(0, h)]),
		PackedColorArray([top, top, bottom, bottom]))
	var step: float = stripe_width * 2.0
	var off: float = fmod(_t * scroll_speed, step)
	var x: float = -h - step + off
	while x < w:
		draw_polygon(
			PackedVector2Array([Vector2(x, h), Vector2(x + stripe_width, h),
				Vector2(x + stripe_width + h, 0), Vector2(x + h, 0)]),
			PackedColorArray([stripe, stripe, stripe, stripe]))
		x += step
	var rim := Color(0.17, 0.11, 0.08, 0.55)
	var clear := Color(rim, 0.0)
	var band: float = minf(w, h) * 0.18
	draw_polygon(PackedVector2Array([Vector2.ZERO, Vector2(w, 0), Vector2(w, band), Vector2(0, band)]),
		PackedColorArray([rim, rim, clear, clear]))
	draw_polygon(PackedVector2Array([Vector2(0, h - band), Vector2(w, h - band), Vector2(w, h), Vector2(0, h)]),
		PackedColorArray([clear, clear, rim, rim]))
