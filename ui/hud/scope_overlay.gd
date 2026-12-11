class_name ScopeOverlay
extends Control
## The full-screen sniper scope (as Counter-Strike's AWP): black outside a centered circle, a dark
## edge just inside it (the tube's shadow) and thin crosshair lines across the lens. Shown while
## ViewModel.scope_active(); PlayerHud sets `visible`. Purely visual.

## The lens circle's radius, as a share of half the screen's height.
@export_range(0.5, 1.0, 0.01) var lens_share: float = 0.96
## Width of the dark edge inside the circle (share of the radius).
@export_range(0.0, 0.3, 0.01) var edge_share: float = 0.08
@export var line_width: float = 1.5
@export var line_color: Color = Color(0.0, 0.0, 0.0, 0.95)
@export var edge_color: Color = Color(0.0, 0.0, 0.0, 0.55)
## The red dot where the lines cross (the Crosshair tab's "Sniper scope red dot").
@export var dot_color: Color = Color(1.0, 0.08, 0.08)
@export var dot_radius: float = 2.5

var _revision: int = -1


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	resized.connect(queue_redraw)


func _process(_delta: float) -> void:
	if _revision != GameSettings.revision:
		_revision = GameSettings.revision
		queue_redraw()


func dot_shown() -> bool:
	return GameSettings.crosshair_scope_dot


## The lens circle's radius in pixels for the current size.
func lens_radius() -> float:
	return size.y * 0.5 * lens_share


func _draw() -> void:
	var c: Vector2 = size * 0.5
	var r: float = lens_radius()
	var black := Color.BLACK
	# Black outside the circle: the side bars, then a ring of wedges filling the corners.
	draw_rect(Rect2(0.0, 0.0, c.x - r + 1.0, size.y), black)
	draw_rect(Rect2(c.x + r - 1.0, 0.0, size.x - (c.x + r - 1.0), size.y), black)
	var outer: float = c.length() + 2.0
	var segs: int = 96
	for i: int in segs:
		var a0: float = TAU * float(i) / float(segs)
		var a1: float = TAU * float(i + 1) / float(segs)
		var d0 := Vector2(cos(a0), sin(a0))
		var d1 := Vector2(cos(a1), sin(a1))
		draw_colored_polygon(PackedVector2Array([c + d0 * r, c + d0 * outer, c + d1 * outer, c + d1 * r]), black)
	# The dark edge: a soft band just inside the circle.
	var bands: int = 6
	for k: int in bands:
		var f: float = float(k) / float(bands)
		var col: Color = edge_color
		col.a *= 1.0 - f
		draw_arc(c, r - r * edge_share * f, 0.0, TAU, 96, col, r * edge_share / float(bands) + 1.0, true)
	# Thin crosshair lines across the lens.
	# On whole screen pixels, as the crosshair: equally thick both ways, the same on every screen.
	var reach: int = roundi(r * Crosshair.to_screen(self).get_scale().y)
	Crosshair.draw_in_pixels(self)
	var unit: float = Crosshair.unit_of(self)
	var w: int = Crosshair.px(line_width, unit)
	var m: Vector2i = Crosshair.center_of(self)
	var a: Vector2i = m - Vector2i.ONE * floori(w * 0.5)
	draw_rect(Rect2(m.x - reach, a.y, reach * 2, w), line_color)
	draw_rect(Rect2(a.x, m.y - reach, w, reach), line_color)
	draw_rect(Rect2(a.x, a.y + w, w, reach - w), line_color)
	if dot_shown():
		draw_circle(Crosshair.middle(m, w), dot_radius * unit, dot_color, true, -1.0, true)
