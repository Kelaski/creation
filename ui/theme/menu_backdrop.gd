class_name MenuBackdrop
extends Control
## The out-of-match screens' background (docs/decisions/2026-12-03-ui-modern.md): a near-black
## gradient with a faint grid, film grain, a slow drifting amber glow low on the left and a dark
## vignette, drawn in code (no texture). Fills its parent.

@export var top: Color = Color("15181d")
@export var bottom: Color = Color("08090b")
@export var grid: Color = Color(1, 1, 1, 0.025)
@export var grid_step: float = 64.0
@export var glow: Color = Color(0.94, 0.66, 0.19, 0.10)
@export var grain_dots: int = 900

var _t: float = 0.0
var _grain: PackedVector2Array = PackedVector2Array()
var _grain_alpha: PackedFloat32Array = PackedFloat32Array()
var _glow_tex: GradientTexture2D


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	for i: int in grain_dots:
		_grain.append(Vector2(rng.randf(), rng.randf()))
		_grain_alpha.append(rng.randf_range(0.02, 0.07))
	var g := Gradient.new()
	g.set_color(0, glow)
	g.set_color(1, Color(glow, 0.0))
	g.add_point(0.45, Color(glow, glow.a * 0.4))
	_glow_tex = GradientTexture2D.new()
	_glow_tex.gradient = g
	_glow_tex.fill = GradientTexture2D.FILL_RADIAL
	_glow_tex.fill_from = Vector2(0.5, 0.5)
	_glow_tex.fill_to = Vector2(1.0, 0.5)
	_glow_tex.width = 256
	_glow_tex.height = 256


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()


func _draw() -> void:
	var w: float = size.x
	var h: float = size.y
	draw_polygon(PackedVector2Array([Vector2.ZERO, Vector2(w, 0), Vector2(w, h), Vector2(0, h)]),
		PackedColorArray([top, top, bottom, bottom]))
	# A soft amber glow drifting slowly near the bottom left.
	var c := Vector2(w * (0.18 + 0.04 * sin(_t * 0.15)), h * (0.92 + 0.03 * cos(_t * 0.11)))
	var r: float = maxf(w, h) * 0.55
	draw_texture_rect(_glow_tex, Rect2(c - Vector2(r, r), Vector2(r, r) * 2.0), false)
	var x: float = fmod(_t * 4.0, grid_step)
	while x < w:
		draw_line(Vector2(x, 0), Vector2(x, h), grid, 1.0)
		x += grid_step
	var y: float = 0.0
	while y < h:
		draw_line(Vector2(0, y), Vector2(w, y), grid, 1.0)
		y += grid_step
	for i: int in _grain.size():
		var p := Vector2(_grain[i].x * w, fmod(_grain[i].y * h + _t * 3.0, h))
		draw_rect(Rect2(p, Vector2(2, 2)), Color(1, 1, 1, _grain_alpha[i]))
	# Vignette: dark bands on every edge.
	var edge := Color(0, 0, 0, 0.6)
	var clear := Color(0, 0, 0, 0)
	var band: float = minf(w, h) * 0.22
	draw_polygon(PackedVector2Array([Vector2.ZERO, Vector2(w, 0), Vector2(w, band), Vector2(0, band)]), PackedColorArray([edge, edge, clear, clear]))
	draw_polygon(PackedVector2Array([Vector2(0, h - band), Vector2(w, h - band), Vector2(w, h), Vector2(0, h)]), PackedColorArray([clear, clear, edge, edge]))
	draw_polygon(PackedVector2Array([Vector2.ZERO, Vector2(band, 0), Vector2(band, h), Vector2(0, h)]), PackedColorArray([edge, clear, clear, edge]))
	draw_polygon(PackedVector2Array([Vector2(w - band, 0), Vector2(w, 0), Vector2(w, h), Vector2(w - band, h)]), PackedColorArray([clear, edge, edge, clear]))
