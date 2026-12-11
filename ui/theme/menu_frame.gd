class_name MenuFrame
extends RefCounted
## Ultrawide screens (docs/decisions/2026-12-11-ui-scaling-settings.md): a full-screen menu keeps
## its layout inside a centered 16:9 area, and its backdrop still fills the whole screen. Screens
## 16:9 or narrower are untouched. The HUD is not framed: it anchors to the real screen edges.
## Use: MenuFrame.attach(self, [$Backdrop]) in a menu screen's _ready.

const ASPECT: float = 16.0 / 9.0


## How far in from each side the 16:9 area starts, for a canvas size (0 when it is 16:9 or narrower).
static func pad_for(canvas: Vector2) -> float:
	return maxf(0.0, (canvas.x - canvas.y * ASPECT) * 0.5)


## Frames `screen` (anchored full rect) now and whenever the window changes size; each of `full`
## (full-rect children, such as the backdrop) is pushed back out to the screen's edges.
static func attach(screen: Control, full: Array[Control]) -> void:
	var fit: Callable = func() -> void:
		if not is_instance_valid(screen) or not screen.is_inside_tree():
			return
		var pad: float = pad_for(screen.get_viewport_rect().size)
		screen.offset_left = pad
		screen.offset_right = -pad
		for c: Control in full:
			c.offset_left = -pad
			c.offset_right = pad
	fit.call()
	# Deferred: the UI scale (GameSettings.apply_ui_scale) changes the canvas on the same signal.
	var later: Callable = func() -> void: fit.call_deferred()
	var vp: Viewport = screen.get_viewport()
	vp.size_changed.connect(later)
	screen.tree_exiting.connect(func() -> void:
		if vp.size_changed.is_connected(later):
			vp.size_changed.disconnect(later))
