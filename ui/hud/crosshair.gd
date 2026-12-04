class_name Crosshair
extends Control
## The crosshair, drawn from the player's settings (docs/decisions/2026-12-03-crosshair.md): style
## (cross, dot, circle, cross and dot), colour and opacity, arm length, thickness, gap, outline,
## centre dot, and whether the gap follows the weapon's spread (TagRush crosshair.gd: gap = base gap +
## spread degrees * 5). PlayerHud feeds it the spread each frame; the settings screen's preview is
## another Crosshair.

enum Style { CROSS, DOT, CIRCLE, CROSS_DOT }

@export var gap_per_degree: float = 5.0

## What it looks like (GameSettings' crosshair values unless `use_settings` is off).
@export var use_settings: bool = true
@export var style: Style = Style.CROSS
@export var base_gap: float = 4.0  ## px with no spread
@export var arm_length: float = 9.0
@export var thickness: float = 2.0
@export var color: Color = Color(1, 1, 1, 0.9)
@export var outline_on: bool = true
@export var outline: Color = Color(0, 0, 0, 0.8)
@export var center_dot: bool = true
@export var dynamic: bool = true

var spread_deg: float = 0.0
var gap: float = 4.0
var _revision: int = -1  ## GameSettings.revision last read


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	refresh()


func _process(_delta: float) -> void:
	if use_settings and GameSettings.revision != _revision:
		refresh()


## Reads the settings again (on its own whenever GameSettings changes).
func refresh() -> void:
	if use_settings:
		_revision = GameSettings.revision
		style = GameSettings.crosshair_style as Style
		base_gap = GameSettings.crosshair_gap
		arm_length = GameSettings.crosshair_length
		thickness = GameSettings.crosshair_thickness
		color = Color(GameSettings.crosshair_color, GameSettings.crosshair_opacity)
		outline_on = GameSettings.crosshair_outline
		outline = Color(0, 0, 0, 0.8 * GameSettings.crosshair_opacity)
		center_dot = GameSettings.crosshair_dot
		dynamic = GameSettings.crosshair_dynamic
	set_spread(spread_deg)


## Sets the spread (degrees); the gap follows when dynamic.
func set_spread(deg: float) -> void:
	spread_deg = deg
	gap = base_gap + (deg * gap_per_degree if dynamic else 0.0)
	queue_redraw()


func _draw() -> void:
	var c: Vector2 = (size * 0.5).floor()
	if style == Style.CROSS or style == Style.CROSS_DOT:
		for d: Vector2 in [Vector2.RIGHT, Vector2.LEFT, Vector2.DOWN, Vector2.UP]:
			var a: Vector2 = c + d * gap
			var b: Vector2 = c + d * (gap + arm_length)
			if outline_on:
				draw_line(a - d, b + d, outline, thickness + 2.0)
			draw_line(a, b, color, thickness)
	if style == Style.CIRCLE:
		var r: float = gap + arm_length * 0.5
		if outline_on:
			draw_arc(c, r, 0.0, TAU, 48, outline, thickness + 2.0, true)
		draw_arc(c, r, 0.0, TAU, 48, color, thickness, true)
	var dot: bool = style == Style.DOT or style == Style.CROSS_DOT or (center_dot and style != Style.DOT)
	if dot:
		var s: float = maxf(thickness, 2.0) * (2.0 if style == Style.DOT else 1.0)
		var rect := Rect2(c - Vector2.ONE * s * 0.5, Vector2.ONE * s)
		if outline_on:
			draw_rect(rect.grow(1.0), outline)
		draw_rect(rect, color)
