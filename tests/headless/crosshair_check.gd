extends Node
## The crosshair on whole screen pixels (docs/decisions/2026-12-11-crosshair-pixels.md): for every
## style of straight parts, at four screen sizes and over the settings' range, it is symmetric, its
## outline is equally thick on every side, no pixel is painted twice (a faint crosshair stays even),
## and it takes the same share of every screen. The UI scale setting doesn't change it.
##   tests/tools/run_headless.sh crosshair_check

const HEIGHTS: Array[int] = [720, 1080, 1440, 2160]
const CENTER: Vector2i = Vector2i(500, 400)

var _failed: int = 0


func _ready() -> void:
	_pixels()
	_same_share()
	await _on_screen()
	print("TEST PASS" if _failed == 0 else "TEST FAIL")
	get_tree().quit(0 if _failed == 0 else 1)


func _pixels() -> void:
	var lopsided: Array[String] = []
	var twice: Array[String] = []
	var uneven: Array[String] = []
	var x := Crosshair.new()
	x.use_settings = false
	x.center_dot = true
	for style: Crosshair.Style in [Crosshair.Style.STATIC_CROSS, Crosshair.Style.STATIC_QUAD, Crosshair.Style.STATIC_SQUARE, Crosshair.Style.DOT]:
		x.style = style
		for h: int in HEIGHTS:
			for th: float in [0.5, 1.0, 1.5, 2.0, 2.5, 5.0]:
				for g: float in [0.0, 1.5, 4.0, 10.5]:
					x.thickness = th
					x.base_gap = g
					x.set_spread(0.0)
					var what: String = "style %d, %dp, thickness %.1f, gap %.1f" % [style, h, th, g]
					var unit: float = Crosshair.unit_for(h)
					var fill: Dictionary[Vector2i, bool] = {}
					var edge: Dictionary[Vector2i, bool] = {}
					var layout: Dictionary = Crosshair.paint(x.parts(CENTER, unit), x.outline_size(unit), Crosshair.Outline.FULL)
					var ok: bool = _cells(layout["fill"], fill, {}) and _cells(layout["outline"], edge, fill)
					if not ok:
						twice.append(what)
					if not _symmetric(fill) or not _symmetric(edge):
						lopsided.append(what)
					if not _even(fill, edge, x.outline_size(unit)):
						uneven.append(what)
	_check(lopsided.is_empty(), "every crosshair mirrors left to right and top to bottom (%d don't: %s)" % [lopsided.size(), lopsided.slice(0, 3)])
	_check(twice.is_empty(), "no pixel is painted twice (%d: %s)" % [twice.size(), twice.slice(0, 3)])
	_check(uneven.is_empty(), "the outline is equally thick all round (%d aren't: %s)" % [uneven.size(), uneven.slice(0, 3)])
	x.style = Crosshair.Style.STATIC_CROSS
	x.t_style = true
	x.center_dot = false
	_check(x.parts(CENTER, 1.0).size() == 3, "T style has no top arm")
	x.free()


func _same_share() -> void:
	var x := Crosshair.new()
	x.use_settings = false
	x.style = Crosshair.Style.STATIC_CROSS
	x.set_spread(0.0)
	var off: float = 0.0
	var base: float = 0.0
	for h: int in [1080, 720, 1440, 2160]:
		var box := Rect2i()
		for r: Rect2i in x.parts(CENTER, Crosshair.unit_for(h)):
			box = r if box.size == Vector2i.ZERO else box.merge(r)
		if h == 1080:
			base = box.size.x
		off = maxf(off, absf(box.size.x - base * h / 1080.0))
	_check(base > 20.0 and off <= 3.0, "the same share of every screen, to the pixels' rounding (%.0f px at 1080p, off by %.1f px)" % [base, off])
	x.free()


## In a window whose UI is scaled by an odd factor, the crosshair still sits on whole screen pixels.
func _on_screen() -> void:
	var vp := SubViewport.new()
	vp.size = Vector2i(1920, 1080)
	vp.size_2d_override = Vector2i(1413, 795)
	vp.size_2d_override_stretch = true
	add_child(vp)
	var x := Crosshair.new()
	x.position = Vector2(100.3, 50.7)
	x.size = Vector2(301, 201)
	vp.add_child(x)
	await get_tree().process_frame
	var to_screen: Transform2D = Crosshair.to_screen(x)
	_check(is_equal_approx(Crosshair.unit_of(x), Crosshair.unit_for(1080)), "its size comes from the screen's height, not the UI scale (%.3f)" % Crosshair.unit_of(x))
	var mid: Vector2 = to_screen * (x.size * 0.5)
	_check((Vector2(Crosshair.center_of(x)) - mid).length() < 1.0, "it sits in the middle of its control, on a whole pixel (%s, %s)" % [Crosshair.center_of(x), mid])
	vp.free()


## Adds the rects' pixels to `into`; false if one was already there, or is in `other`.
func _cells(rects: Array, into: Dictionary[Vector2i, bool], other: Dictionary) -> bool:
	var ok: bool = true
	for r: Rect2i in rects:
		for y: int in range(r.position.y, r.end.y):
			for px: int in range(r.position.x, r.end.x):
				var at := Vector2i(px, y)
				ok = ok and not into.has(at) and not other.has(at)
				into[at] = true
	return ok


func _symmetric(cells: Dictionary[Vector2i, bool]) -> bool:
	if cells.is_empty():
		return true
	var lo: Vector2i = cells.keys()[0]
	var hi: Vector2i = lo
	for c: Vector2i in cells:
		lo = lo.min(c)
		hi = hi.max(c)
	for c: Vector2i in cells:
		if not cells.has(Vector2i(lo.x + hi.x - c.x, c.y)) or not cells.has(Vector2i(c.x, lo.y + hi.y - c.y)):
			return false
	return true


## The outline is exactly the pixels within `o` of the fill (corners too) that aren't fill.
func _even(fill: Dictionary[Vector2i, bool], edge: Dictionary[Vector2i, bool], o: int) -> bool:
	var want: Dictionary[Vector2i, bool] = {}
	for c: Vector2i in fill:
		for dy: int in range(-o, o + 1):
			for dx: int in range(-o, o + 1):
				var at := c + Vector2i(dx, dy)
				if not fill.has(at):
					want[at] = true
	if want.size() != edge.size():
		return false
	for c: Vector2i in want:
		if not edge.has(c):
			return false
	return true


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print(("PASS " if ok else "FAIL ") + what)
	_failed += 0 if ok else 1
