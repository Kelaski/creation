class_name ReloadRing
extends Control
## A ring round the crosshair that fills clockwise from the top while your gun reloads (round by
## round on the shotgun and launcher) or re-chambers between shots (Weapons.RECHAMBER), and is gone
## once it is ready. Off unless the Crosshair tab's "Reload ring" is on; the tab also sets its size,
## color, opacity, outline and whether it fills or empties. It stays up while you aim (the crosshair
## doesn't). Drawn on screen pixels, as the crosshair is. PlayerHud feeds it the weapon each frame;
## the settings screen's preview runs a pretend reload (`demo`).

const MIN_RADIUS: float = 6.0
const DEMO_TIME: float = 1.6  ## one pretend reload
const DEMO_REST: float = 0.5  ## ...and the wait before the next

var demo: bool = false
var crosshair: Crosshair
var progress: float = -1.0  ## 0..1, or -1 with nothing to show
var _demo_t: float = 0.0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	visible = false


func _process(delta: float) -> void:
	if demo:
		_demo_t = fmod(_demo_t + delta, DEMO_TIME + DEMO_REST)
		progress = _demo_t / DEMO_TIME if GameSettings.crosshair_ring and _demo_t <= DEMO_TIME else -1.0
		visible = progress >= 0.0
		queue_redraw()


## How far the gun's reload (first) or re-chamber has got, 0..1; -1 when it is ready to fire.
static func progress_of(w: PlayerWeapon) -> float:
	if w.weapon_id == "bat":
		return -1.0
	if w.reloading > 0.0:
		return clampf(1.0 - w.reloading / maxf(w.reload_duration(), 0.001), 0.0, 1.0)
	if w.fire_cd > 0.0 and w.weapon_id in Weapons.RECHAMBER:
		return clampf(1.0 - w.fire_cd / maxf(w.shot_interval(), 0.001), 0.0, 1.0)
	return -1.0


func follow(w: PlayerWeapon) -> void:
	progress = progress_of(w) if GameSettings.crosshair_ring else -1.0
	visible = progress >= 0.0
	if visible:
		queue_redraw()


## From the middle to the middle of the ring's band (in the settings' units).
func radius() -> float:
	return maxf(MIN_RADIUS, crosshair.extent() + GameSettings.crosshair_ring_gap + GameSettings.crosshair_ring_width * 0.5)


func color() -> Color:
	var c: Color = GameSettings.crosshair_ring_color if GameSettings.crosshair_ring_own_color else crosshair.color
	return Color(c, GameSettings.crosshair_ring_opacity)


## The lit part's start and end, as angles.
func lit() -> Vector2:
	var top: float = -PI * 0.5
	var at: float = top + TAU * clampf(progress, 0.0, 1.0)
	return Vector2(at, top + TAU) if GameSettings.crosshair_ring_empties else Vector2(top, at)


func _draw() -> void:
	Crosshair.draw_in_pixels(self)
	var unit: float = Crosshair.unit_of(self)
	var at: Vector2 = Crosshair.middle(Crosshair.center_of(self), Crosshair.px(crosshair.thickness, unit))
	var w: int = Crosshair.px(GameSettings.crosshair_ring_width, unit)
	var r: float = roundf(radius() * unit)
	var col: Color = color()
	if GameSettings.crosshair_ring_outline:
		Crosshair.draw_ring_outline(self, at, r, w, crosshair.outline_size(unit), Color(GameSettings.crosshair_outline_color, col.a * 0.5))
	var on: Vector2 = lit()
	var rest: Vector2 = Vector2(-PI * 0.5, on.x) if GameSettings.crosshair_ring_empties else Vector2(on.y, PI * 1.5)
	if rest.y - rest.x > 0.001 and GameSettings.crosshair_ring_track > 0.0:
		Crosshair.draw_ring(self, at, r, w, Color(col, col.a * GameSettings.crosshair_ring_track), rest.x, rest.y)
	if on.y - on.x > 0.001:
		Crosshair.draw_ring(self, at, r, w, col, on.x, on.y)
