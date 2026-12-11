class_name ReloadRing
extends Control
## A ring round the crosshair that fills clockwise from the top while your gun reloads (round by
## round on the shotgun and launcher) or re-chambers between shots (Weapons.RECHAMBER), and is gone
## once it is ready. Off unless the Crosshair tab's "Reload ring" is on. It takes the crosshair's
## color, and stays up while you aim (the crosshair doesn't). PlayerHud feeds it the weapon each frame.

const SEGMENTS: int = 64

## px between the crosshair's outer end and the ring.
@export var margin: float = 8.0
@export var min_radius: float = 18.0
@export var width: float = 3.0
## The unfilled part's opacity, as a share of the crosshair's.
@export_range(0.0, 1.0, 0.05) var track_share: float = 0.25

var crosshair: Crosshair
var progress: float = -1.0  ## 0..1, or -1 with nothing to show


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	visible = false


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


func radius() -> float:
	return maxf(min_radius, crosshair.extent() + margin)


func _draw() -> void:
	var c: Vector2 = (size * 0.5).floor()
	var r: float = radius()
	var col: Color = crosshair.color
	if crosshair.outline_mode != Crosshair.Outline.OFF:
		draw_arc(c, r, 0.0, TAU, SEGMENTS, Color(crosshair.outline, crosshair.outline.a * 0.5), width + 2.0, true)
	draw_arc(c, r, 0.0, TAU, SEGMENTS, Color(col, col.a * track_share), width, true)
	if progress > 0.0:
		draw_arc(c, r, -PI * 0.5, -PI * 0.5 + TAU * progress, SEGMENTS, col, width, true)
