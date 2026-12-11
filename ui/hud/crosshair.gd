class_name Crosshair
extends Control
## The crosshair, drawn from the player's settings with Counter-Strike 2's set of options
## (docs/decisions/2026-12-03-ui-modern.md): style (dynamic or static cross, circle and quad,
## static square, dot only), arm length, gap and thickness in pixels, center dot, T style, color
## and opacity, and an outline (off, full or half) with its own color. Dynamic styles open the gap
## with the weapon's spread (TagRush crosshair.gd: gap = base gap + spread degrees * 5). PlayerHud
## feeds it the spread each frame; the settings screen's preview is another Crosshair.

enum Style { DYNAMIC_CROSS, STATIC_CROSS, DYNAMIC_CIRCLE, STATIC_CIRCLE, DOT, DYNAMIC_QUAD, STATIC_QUAD, STATIC_SQUARE }
enum Outline { OFF, FULL, HALF }

const DYNAMIC_STYLES: Array[Style] = [Style.DYNAMIC_CROSS, Style.DYNAMIC_CIRCLE, Style.DYNAMIC_QUAD]

@export var gap_per_degree: float = 5.0

## What it looks like (GameSettings' crosshair values unless `use_settings` is off).
@export var use_settings: bool = true
@export var style: Style = Style.DYNAMIC_CROSS
@export var base_gap: float = 4.0  ## px with no spread
@export var arm_length: float = 8.0
@export var thickness: float = 2.0
@export var color: Color = Color(0, 1, 0)
@export var center_dot: bool = false
@export var t_style: bool = false  ## no top arm
@export var outline_mode: Outline = Outline.FULL
@export var outline: Color = Color(0, 0, 0)

var spread_deg: float = 0.0
var gap: float = 4.0
var _revision: int = -1


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	refresh()


func _process(_delta: float) -> void:
	if use_settings and _revision != GameSettings.revision:
		refresh()


## Reads the settings again.
func refresh() -> void:
	if use_settings:
		_revision = GameSettings.revision
		style = GameSettings.crosshair_style as Style
		base_gap = GameSettings.crosshair_gap
		arm_length = GameSettings.crosshair_length
		thickness = GameSettings.crosshair_thickness
		color = Color(GameSettings.crosshair_color, GameSettings.crosshair_opacity)
		center_dot = GameSettings.crosshair_dot
		t_style = GameSettings.crosshair_t
		outline_mode = GameSettings.crosshair_outline as Outline
		outline = Color(GameSettings.crosshair_outline_color, GameSettings.crosshair_outline_color.a * GameSettings.crosshair_opacity)
	set_spread(spread_deg)


func is_dynamic() -> bool:
	return style in DYNAMIC_STYLES


## How far from the middle the crosshair reaches now (px).
func extent() -> float:
	match style:
		Style.DOT:
			return thickness * 1.5
		Style.DYNAMIC_CIRCLE, Style.STATIC_CIRCLE, Style.STATIC_SQUARE:
			return maxf(gap, 0.0) + arm_length * 0.5 + thickness
	return maxf(gap, 0.0) + arm_length


## Sets the spread (degrees); the gap follows on dynamic styles.
func set_spread(deg: float) -> void:
	spread_deg = deg
	gap = base_gap + (deg * gap_per_degree if is_dynamic() else 0.0)
	queue_redraw()


func _draw() -> void:
	var c: Vector2 = (size * 0.5).floor()
	var th: float = maxf(thickness, 0.5)
	var rects: Array[Rect2] = []
	match style:
		Style.DYNAMIC_CROSS, Style.STATIC_CROSS:
			var g: float = gap
			rects.append(Rect2(c.x + g, c.y - th * 0.5, arm_length, th))  # right
			rects.append(Rect2(c.x - g - arm_length, c.y - th * 0.5, arm_length, th))  # left
			rects.append(Rect2(c.x - th * 0.5, c.y + g, th, arm_length))  # bottom
			if not t_style:
				rects.append(Rect2(c.x - th * 0.5, c.y - g - arm_length, th, arm_length))  # top
		Style.DYNAMIC_QUAD, Style.STATIC_QUAD:
			var r: float = maxf(gap, 0.0) + arm_length
			var arm: float = maxf(arm_length * 0.6, th)
			for s: Vector2 in [Vector2(1, 1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1)]:
				if t_style and s.y < 0:
					continue
				var corner := c + s * r
				rects.append(Rect2(Vector2(minf(corner.x, corner.x - s.x * arm), corner.y - (th if s.y > 0 else 0.0)), Vector2(arm, th)))
				rects.append(Rect2(Vector2(corner.x - (th if s.x > 0 else 0.0), minf(corner.y, corner.y - s.y * arm)), Vector2(th, arm)))
		Style.STATIC_SQUARE:
			var h: float = maxf(gap, 0.0) + arm_length * 0.5
			rects.append(Rect2(c.x - h, c.y - h, h * 2.0, th))
			rects.append(Rect2(c.x - h, c.y + h - th, h * 2.0, th))
			rects.append(Rect2(c.x - h, c.y - h, th, h * 2.0))
			rects.append(Rect2(c.x + h - th, c.y - h, th, h * 2.0))
	var dot: bool = style == Style.DOT or center_dot
	if dot:
		var s: float = th * (1.5 if style == Style.DOT else 1.0)
		rects.append(Rect2(c - Vector2.ONE * s * 0.5, Vector2.ONE * s))
	var circle: bool = style == Style.DYNAMIC_CIRCLE or style == Style.STATIC_CIRCLE
	var radius: float = maxf(gap, 0.0) + arm_length * 0.5
	if outline_mode != Outline.OFF:
		for r: Rect2 in rects:
			draw_rect(_outline_rect(r), outline)
		if circle:
			draw_arc(c, radius, 0.0, TAU, 64, outline, th + 2.0, true)
	for r: Rect2 in rects:
		draw_rect(r, color)
	if circle:
		draw_arc(c, radius, 0.0, TAU, 64, color, th, true)


## The outline behind a part: one pixel all round (full), or only up and left (half).
func _outline_rect(r: Rect2) -> Rect2:
	if outline_mode == Outline.HALF:
		return Rect2(r.position - Vector2.ONE, r.size + Vector2.ONE)
	return r.grow(1.0)
