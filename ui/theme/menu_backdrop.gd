class_name MenuBackdrop
extends Control
## The out-of-match screens' background (docs/decisions/2026-12-13-hud-ui-direction.md): MenuMap's view of
## the small map at dusk, darkened a little so the panels and text over it stay readable, with a soft
## vignette. Until there is a picture (and in the checks): a plain dark steel gradient. Fills its parent.

const GROUP: StringName = &"menu_backdrop"

## For the picture comparison: always the plain gradient, which never moves.
static var plain: bool = false

@export var top: Color = Color("1f211f")
@export var bottom: Color = Color("0d0e0d")
## How much the map is darkened (0..1): a little on the main menu, more behind screens full of panels.
@export_range(0.0, 1.0) var shade: float = 0.45

var _vignette: GradientTexture2D


func _ready() -> void:
	add_to_group(GROUP)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var g := Gradient.new()
	g.set_color(0, Color(0, 0, 0, 0))
	g.set_color(1, Color(0, 0, 0, 0.6))
	g.add_point(0.55, Color(0, 0, 0, 0))
	_vignette = GradientTexture2D.new()
	_vignette.gradient = g
	_vignette.fill = GradientTexture2D.FILL_RADIAL
	_vignette.fill_from = Vector2(0.5, 0.5)
	_vignette.fill_to = Vector2(1.15, 0.5)
	_vignette.width = 256
	_vignette.height = 256


func _process(_delta: float) -> void:
	queue_redraw()


func _draw() -> void:
	var all := Rect2(Vector2.ZERO, size)
	draw_polygon(PackedVector2Array([Vector2.ZERO, Vector2(size.x, 0), size, Vector2(0, size.y)]),
			PackedColorArray([top, top, bottom, bottom]))
	var map: MenuMap = MenuMap.current
	var tex: Texture2D = map.picture() if map != null and not plain else null
	if tex != null and tex.get_width() > 0 and size.x > 0.0:
		var light: float = map.light() * (1.0 - shade)
		draw_texture_rect_region(tex, all, cover(tex.get_size(), size), Color(light, light, light))
	draw_texture_rect(_vignette, all, false)


## The middle part of a picture that fills `area` without stretching.
static func cover(picture: Vector2, area: Vector2) -> Rect2:
	var part: Vector2 = area * minf(picture.x / area.x, picture.y / area.y)
	return Rect2((picture - part) * 0.5, part)
