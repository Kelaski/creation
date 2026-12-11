class_name Crosshair
extends Control
## The crosshair, drawn from the player's settings with Counter-Strike 2's set of options
## (docs/decisions/2026-12-03-ui-modern.md): style (dynamic or static cross, circle and quad,
## static square, dot only), arm length, gap and thickness, center dot, T style, color and opacity,
## and an outline (off, full or half) with its own color. Dynamic styles open the gap with the
## weapon's spread (TagRush crosshair.gd: gap = base gap + spread degrees * 5). PlayerHud feeds it
## the spread each frame; the settings screen's preview is another Crosshair.
##
## It is drawn on whole screen pixels, whatever the UI's scale
## (docs/decisions/2026-12-11-crosshair-pixels.md): sizes are a share of the screen's height, so it
## looks the same on every screen, and every side and outline is equally thick.

enum Style { DYNAMIC_CROSS, STATIC_CROSS, DYNAMIC_CIRCLE, STATIC_CIRCLE, DOT, DYNAMIC_QUAD, STATIC_QUAD, STATIC_SQUARE }
enum Outline { OFF, FULL, HALF }

const DYNAMIC_STYLES: Array[Style] = [Style.DYNAMIC_CROSS, Style.DYNAMIC_CIRCLE, Style.DYNAMIC_QUAD]
## Screen pixels to one unit of the settings, at 1080p (the UI's own scale there, so crosshairs and
## share codes made before kept their size).
const UNIT_AT_1080: float = 1.36
const ARC_SEGMENTS: int = 96

@export var gap_per_degree: float = 5.0

## What it looks like (GameSettings' crosshair values unless `use_settings` is off).
@export var use_settings: bool = true
@export var style: Style = Style.DYNAMIC_CROSS
@export var base_gap: float = 4.0  ## with no spread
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
var _drawn_at: Transform2D
var _parts: Array[Rect2i] = []  ## the parts `_painted` was made from
var _painted: Dictionary = {}


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	refresh()


func _process(_delta: float) -> void:
	if use_settings and _revision != GameSettings.revision:
		refresh()
	elif _drawn_at != to_screen(self):  # the window or the preview moved or changed size
		queue_redraw()


# ---- Screen pixels (the reload ring, hit marker and scope dot share these)

## From a control's own coordinates to the screen's pixels.
static func to_screen(of: Control) -> Transform2D:
	return of.get_viewport().get_final_transform() * of.get_global_transform_with_canvas()


## Screen pixels to one unit of the settings on a screen this high.
static func unit_for(screen_height: float) -> float:
	return UNIT_AT_1080 * screen_height / 1080.0


static func unit_of(of: Control) -> float:
	var vp: Viewport = of.get_viewport()
	return unit_for(vp.get_final_transform().basis_xform(vp.get_visible_rect().size).y)


## The middle of a control, as the screen pixel it falls on.
static func center_of(of: Control) -> Vector2i:
	return Vector2i((to_screen(of) * (of.size * 0.5) + Vector2.ONE * 0.01).floor())


## In _draw(): from here on, coordinates are screen pixels.
static func draw_in_pixels(of: Control) -> void:
	of.draw_set_transform_matrix(to_screen(of).affine_inverse())


## A whole number of pixels, at least one.
static func px(value: float, unit: float) -> int:
	return maxi(roundi(value * unit), 1)


## The middle of a part `th` pixels thick around the center pixel: between two pixels when that is
## even, the middle of one when it is odd. Everything is laid out from here, so it is symmetric.
static func middle(center: Vector2i, th: int) -> Vector2:
	return Vector2(center) + Vector2.ONE * (0.5 if th % 2 == 1 else 0.0)


## A ring (or part of one) with a soft edge; `at` and sizes in pixels.
static func draw_ring(on: Control, at: Vector2, radius: float, width: float, col: Color, from: float = 0.0, to: float = TAU) -> void:
	on.draw_arc(at, radius, from, to, maxi(ceili(ARC_SEGMENTS * (to - from) / TAU), 2) + 1, col, width, true)


## The outline of a ring: its two edges, so a faint ring doesn't show the outline through itself.
static func draw_ring_outline(on: Control, at: Vector2, radius: float, width: float, o: float, col: Color) -> void:
	draw_ring(on, at, radius + (width + o) * 0.5, o, col)
	if radius > (width + o) * 0.5 + 0.5:
		draw_ring(on, at, radius - (width + o) * 0.5, o, col)


# ---- What it looks like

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


## How far from the middle the crosshair reaches now (in the settings' units).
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


## The outline's thickness in pixels.
func outline_size(unit: float) -> int:
	return px(1.0, unit)


## The straight parts, in screen pixels round the pixel `center` (a circle isn't one of them).
func parts(center: Vector2i, unit: float) -> Array[Rect2i]:
	var th: int = px(thickness, unit)
	var out: Array[Rect2i] = []
	# The middle block: th x th pixels. Arms start and end a whole number of pixels from its sides.
	var a: Vector2i = center - Vector2i.ONE * floori(th * 0.5)
	var b: Vector2i = a + Vector2i.ONE * th
	var length: int = roundi(arm_length * unit)
	var half: float = th * 0.5
	match style:
		Style.DYNAMIC_CROSS, Style.STATIC_CROSS:
			var g: int = roundi(gap * unit - half)
			if length > 0:
				out.append(Rect2i(b.x + g, a.y, length, th))  # right
				out.append(Rect2i(a.x - g - length, a.y, length, th))  # left
				out.append(Rect2i(a.x, b.y + g, th, length))  # bottom
				if not t_style:
					out.append(Rect2i(a.x, a.y - g - length, th, length))  # top
		Style.DYNAMIC_QUAD, Style.STATIC_QUAD:
			var r: int = maxi(roundi((maxf(gap, 0.0) + arm_length) * unit - half), 0)
			var lo: Vector2i = a - Vector2i.ONE * r
			var hi: Vector2i = b + Vector2i.ONE * r
			var arm: int = maxi(roundi(arm_length * 0.6 * unit), th)
			for bottom: bool in [true, false]:
				if t_style and not bottom:
					continue
				for right: bool in [true, false]:
					out.append(Rect2i(hi.x - arm if right else lo.x, hi.y - th if bottom else lo.y, arm, th))
					out.append(Rect2i(hi.x - th if right else lo.x, hi.y - arm if bottom else lo.y, th, arm))
		Style.STATIC_SQUARE:
			var r: int = maxi(roundi((maxf(gap, 0.0) + arm_length * 0.5) * unit - half), 0)
			var lo: Vector2i = a - Vector2i.ONE * r
			var side: int = th + r * 2
			out.append(Rect2i(lo.x, lo.y, side, th))
			out.append(Rect2i(lo.x, lo.y + side - th, side, th))
			out.append(Rect2i(lo.x, lo.y, th, side))
			out.append(Rect2i(lo.x + side - th, lo.y, th, side))
	if style == Style.DOT:
		var s: int = px(thickness * 1.5, unit)
		out.append(Rect2i(center - Vector2i.ONE * floori(s * 0.5), Vector2i.ONE * s))
	elif center_dot:
		out.append(Rect2i(a, Vector2i.ONE * th))
	return out


## The rects to paint for these parts, "fill" and "outline": none of them overlap, so a faint
## crosshair has no darker corners and its outline never shows through it. The outline is `o`
## pixels all round (full), or only up and left (half).
static func paint(of: Array[Rect2i], o: int, mode: Outline) -> Dictionary:
	var grown: Array[Rect2i] = []
	if mode != Outline.OFF:
		for r: Rect2i in of:
			grown.append(r.grow(o) if mode == Outline.FULL else r.grow_individual(o, o, 0, 0))
	# A grid through every edge: each cell is wholly fill, outline or empty. Runs of one kind merge.
	var xs: Array[int] = []
	var ys: Array[int] = []
	for r: Rect2i in of + grown:
		for v: int in [r.position.x, r.end.x]:
			if not v in xs:
				xs.append(v)
		for v: int in [r.position.y, r.end.y]:
			if not v in ys:
				ys.append(v)
	xs.sort()
	ys.sort()
	var kinds: Array[String] = ["fill", "outline"]
	var rects: Array[Array] = [[], []]
	for j: int in ys.size() - 1:
		var run: int = -1
		var start: int = 0
		for i: int in xs.size():
			var kind: int = -1
			if i < xs.size() - 1:
				var at := Vector2i(xs[i], ys[j])
				if of.any(func(r: Rect2i) -> bool: return r.has_point(at)):
					kind = 0
				elif grown.any(func(r: Rect2i) -> bool: return r.has_point(at)):
					kind = 1
			if kind != run:
				if run >= 0:
					rects[run].append(Rect2i(start, ys[j], xs[i] - start, ys[j + 1] - ys[j]))
				run = kind
				start = xs[i]
	return {kinds[0]: rects[0], kinds[1]: rects[1]}


func _draw() -> void:
	_drawn_at = to_screen(self)
	draw_in_pixels(self)
	var unit: float = unit_of(self)
	var center: Vector2i = center_of(self)
	var o: int = outline_size(unit)
	var now: Array[Rect2i] = parts(center, unit)
	if now != _parts or _painted.get("mode") != outline_mode or _painted.get("o") != o:
		_parts = now
		_painted = paint(now, o, outline_mode)
		_painted.merge({"mode": outline_mode, "o": o})
	for r: Rect2i in _painted["outline"]:
		draw_rect(Rect2(r), outline)
	for r: Rect2i in _painted["fill"]:
		draw_rect(Rect2(r), color)
	if style == Style.DYNAMIC_CIRCLE or style == Style.STATIC_CIRCLE:
		var th: int = px(thickness, unit)
		var at: Vector2 = middle(center, th)
		var radius: float = roundf((maxf(gap, 0.0) + arm_length * 0.5) * unit)
		if outline_mode != Outline.OFF:
			draw_ring_outline(self, at, radius, th, o, outline)
		draw_ring(self, at, radius, th, color)
