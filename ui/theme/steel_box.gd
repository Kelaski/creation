@tool
class_name SteelBox
extends StyleBox
## The scuffed dark steel plate of the HUD and menus (docs/decisions/2026-12-13-hud-ui-direction.md):
## two cut corners (top left, bottom right), a thin pale edge line, faint scratches, a rust-worn rim
## and, on the big plates, a small hazard-stripe tick. Drawn in code, so it is sharp at any size and
## the grit never stretches. The wear comes from `wear_seed` and the plate's size, so it stays put
## between redraws. Controls only redraw it when they change; put it on its own Control under
## anything that redraws every frame.

const PALE: Color = Color(0.72, 0.68, 0.6)
const RUST: Color = Color("8a4a22")
const HAZARD: Color = Color("e3b21c")
const MAX_SCRATCHES: int = 170

@export var fill: Color = Color(0.13, 0.135, 0.13, 0.88)
@export var edge: Color = Color(0.72, 0.68, 0.6, 0.35)
@export var edge_width: float = 1.2
@export var cut: float = 10.0  ## px off the two cut corners
@export var wear: float = 1.0  ## 0: clean, 1: scratches and a rusty rim
@export var hazard: bool = false  ## the hazard-stripe tick, bottom left
@export var accent: Color = Color(0, 0, 0, 0)  ## a bar down the left side (a hovered button)
@export var wear_seed: int = 9


## The plate's outline.
static func outline(r: Rect2, k: float) -> PackedVector2Array:
	var c: float = minf(k, minf(r.size.x, r.size.y) * 0.5)
	return PackedVector2Array([r.position + Vector2(c, 0), Vector2(r.end.x, r.position.y), r.end - Vector2(0, c),
			r.end - Vector2(c, 0), Vector2(r.position.x, r.end.y), r.position + Vector2(0, c)])


func _draw(to: RID, rect: Rect2) -> void:
	if rect.size.x < 2.0 or rect.size.y < 2.0:
		return
	var pts: PackedVector2Array = outline(rect, cut)
	if fill.a > 0.0:
		RenderingServer.canvas_item_add_polygon(to, pts, PackedColorArray([fill]))
	if wear > 0.0:
		_draw_wear(to, rect)
	if accent.a > 0.0:
		RenderingServer.canvas_item_add_rect(to, Rect2(rect.position + Vector2(0, cut), Vector2(3, maxf(rect.size.y - cut, 0.0))), accent)
	if edge.a > 0.0 and edge_width > 0.0:
		var line: PackedVector2Array = outline(rect.grow(-edge_width * 0.5), cut)
		line.append(line[0])
		RenderingServer.canvas_item_add_polyline(to, line, PackedColorArray([edge]), edge_width, true)
	if hazard:
		for i: int in 3:
			var x: float = rect.position.x + 5.0 + i * 7.5
			var y: float = rect.end.y - 5.0
			RenderingServer.canvas_item_add_polygon(to, PackedVector2Array([Vector2(x, y), Vector2(x + 5, y), Vector2(x + 10, y - 10), Vector2(x + 5, y - 10)]),
					PackedColorArray([Color(HAZARD, 0.75)]))


func _draw_wear(to: RID, r: Rect2) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = wear_seed + int(r.size.x) * 31 + int(r.size.y)
	var item: CanvasItem = get_current_item_drawn()
	if item != null:  # buttons of one size in a list don't wear the same
		rng.seed += item.get_index() * 977
	var pad: float = cut + 2.0
	if r.size.x < pad * 2.0 + 24.0 or r.size.y < 12.0:
		return
	var scratches: int = clampi(int(r.size.x * r.size.y / 900.0 * wear), 3, MAX_SCRATCHES)
	for i: int in scratches:
		var length: float = minf(rng.randf_range(7.0, 38.0), r.size.x - pad * 2.0)
		var a := Vector2(rng.randf_range(r.position.x + pad, r.end.x - pad - length), rng.randf_range(r.position.y + 4.0, r.end.y - 4.0))
		RenderingServer.canvas_item_add_line(to, a, a + Vector2(length, rng.randf_range(-2.0, 2.0)), Color(1, 1, 1, rng.randf_range(0.02, 0.07)), 1.0)
	for i: int in int(r.size.x / 13.0 * wear):
		var y: float = r.position.y + 0.5 if rng.randf() < 0.5 else r.end.y - 2.0
		RenderingServer.canvas_item_add_rect(to, Rect2(rng.randf_range(r.position.x + pad, r.end.x - pad - 10.0), y, rng.randf_range(2.5, 10.0), 1.5),
				Color(RUST, rng.randf_range(0.3, 0.7)))
