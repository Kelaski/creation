class_name MenuFrame
extends RefCounted
## Fits a full-screen menu to the window (docs/decisions/2026-12-11-ui-scaling-settings.md):
## - its own size (Interface > Sizes, GameSettings.SCREEN_SIZES) on top of the overall UI scale,
##   capped so its layout still gets at least 1152 x 648 of room;
## - on screens wider than 16:9 (ultrawide) the layout stays in a centered 16:9 area, while the
##   backdrop and dim children still fill the whole screen.
## The HUD is not framed: its panels grow around their screen corner (around_anchor).
## Use: MenuFrame.attach(self, [$Backdrop], &"size_lobby") in a menu screen's _ready.

const ASPECT: float = 16.0 / 9.0


## How far in from each side the 16:9 area starts, for a canvas size (0 when it is 16:9 or narrower).
static func pad_for(canvas: Vector2) -> float:
	return maxf(0.0, (canvas.x - canvas.y * ASPECT) * 0.5)


## A screen's scale for a canvas size and its size setting: the setting, but never so big that its
## 16:9 area has less than 1152 x 648 of room.
static func scale_for(canvas: Vector2, size: float) -> float:
	var area: Vector2 = Vector2(canvas.x - 2.0 * pad_for(canvas), canvas.y)
	var cap: float = minf(area.x / GameSettings.UI_BASE.x, area.y / GameSettings.UI_BASE.y)
	return clampf(size, 0.1, maxf(cap, 1.0))


## Keeps `screen` fitted every frame (cheap; catches window, UI scale and size changes). `full` are
## children that fill the screen (backdrop, dim); `setting` names the screen's size (or empty).
static func attach(screen: Control, full: Array[Control], setting: StringName = &"") -> void:
	var last: Array = [Vector2.ZERO, -1.0]
	var fit: Callable = func() -> void:
		if not is_instance_valid(screen) or not screen.is_inside_tree():
			return
		var canvas: Vector2 = screen.get_viewport_rect().size
		var want: float = float(GameSettings.value(setting)) if setting != &"" else 1.0
		if canvas == last[0] and is_equal_approx(want, float(last[1])):
			return
		last[0] = canvas
		last[1] = want
		var s: float = scale_for(canvas, want)
		var local: Vector2 = canvas / s
		var pad: float = pad_for(local)
		screen.set_anchors_preset(Control.PRESET_TOP_LEFT)
		screen.scale = Vector2(s, s)
		# Size first: a new size moves a screen that grows both ways (Godot 4.8 on).
		screen.size = Vector2(local.x - 2.0 * pad, local.y)
		screen.position = Vector2(pad * s, 0.0)
		for c: Control in full:
			c.set_anchors_preset(Control.PRESET_FULL_RECT)
			c.offset_left = -pad
			c.offset_right = pad
			c.offset_top = 0.0
			c.offset_bottom = 0.0
	fit.call()
	var tree: SceneTree = screen.get_tree()
	tree.process_frame.connect(fit)
	screen.tree_exiting.connect(func() -> void:
		if tree.process_frame.is_connected(fit):
			tree.process_frame.disconnect(fit))


## Scales a HUD panel by `s` around the point it is anchored to (a bottom-left panel grows up and
## right from its corner), so it stays where it is pinned.
static func around_anchor(c: Control, s: float) -> void:
	var at: Vector2 = Vector2((c.anchor_left + c.anchor_right) * 0.5, (c.anchor_top + c.anchor_bottom) * 0.5)
	c.pivot_offset = c.size * at
	c.scale = Vector2(s, s)
