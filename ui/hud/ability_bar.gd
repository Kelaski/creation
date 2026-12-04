class_name AbilityBar
extends Control
## The in-match ability indicator, bottom centre (docs/decisions/2026-12-03-ui-modern.md): a big
## slot for the active ability (icon, its key, name, a cooldown sweep with the seconds left, amber
## while it runs, a flash when it comes back) and a smaller one beside it for the passive (its own
## cooldown, Reloader, or the stack count, Killstreak). Drawn in code from AbilitySlots, which it
## only reads: nothing here is in rollback state.

const ACTIVE_SIZE: float = 64.0
const PASSIVE_SIZE: float = 44.0
const GAP: float = 12.0
const NAME_HEIGHT: float = 20.0
const FLASH_TIME: float = 0.35

var slots: AbilitySlots
var _font: Font = GameTheme.FONT_SEMIBOLD
var _bold: Font = GameTheme.FONT_BOLD
var _was_cooling: bool = false
var _flash: float = 0.0
var _passive_was_cooling: bool = false
var _passive_flash: float = 0.0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	custom_minimum_size = Vector2(ACTIVE_SIZE + GAP + PASSIVE_SIZE, ACTIVE_SIZE + NAME_HEIGHT)


func bind(s: AbilitySlots) -> void:
	slots = s
	_was_cooling = false
	_passive_was_cooling = false
	_flash = 0.0
	_passive_flash = 0.0
	queue_redraw()


func _bound() -> bool:
	return slots != null and is_instance_valid(slots)


## Cooldown left on the active ability as a fraction of its full cooldown (0 = ready).
func active_fraction() -> float:
	if not _bound() or slots.active == null or slots.active.cd <= 0.0:
		return 0.0
	return clampf(slots.active_cd / slots.active.cd, 0.0, 1.0)


## The number drawn over the active slot ("" when ready).
func active_text() -> String:
	if not _bound() or slots.active == null or slots.active_cd <= 0.0:
		return ""
	return "%.1f" % slots.active_cd if slots.active_cd < 1.0 else str(ceili(slots.active_cd))


func is_running() -> bool:
	return _bound() and slots.active != null and slots.active_time > 0.0


## The passive's badge: seconds of its cooldown, or "x3" for stacks, or "".
func passive_text() -> String:
	if not _bound() or slots.passive == null:
		return ""
	if slots.passive_cd > 0.0:
		return str(ceili(slots.passive_cd))
	if slots.streak > 0:
		return "x%d" % slots.streak
	return ""


## The key bound to Use Ability, short ("E", "MB4").
func key_text() -> String:
	for e: Variant in GameSettings.slots(&"ability"):
		if e != null:
			return GameSettings.event_text(e as InputEvent).replace("Mouse ", "M").replace("Button ", "B")
	return "—"


func _process(delta: float) -> void:
	if not _bound():
		visible = false
		return
	visible = slots.active != null or slots.passive != null
	var cooling: bool = slots.active_cd > 0.0
	if _was_cooling and not cooling:
		_flash = FLASH_TIME
	_was_cooling = cooling
	var pc: bool = slots.passive_cd > 0.0
	if _passive_was_cooling and not pc:
		_passive_flash = FLASH_TIME
	_passive_was_cooling = pc
	_flash = maxf(_flash - delta, 0.0)
	_passive_flash = maxf(_passive_flash - delta, 0.0)
	queue_redraw()


func _draw() -> void:
	if not _bound():
		return
	var total: float = ACTIVE_SIZE + (GAP + PASSIVE_SIZE if slots.passive != null else 0.0)
	var x: float = (size.x - total) * 0.5
	if slots.active != null:
		var r := Rect2(x, 0, ACTIVE_SIZE, ACTIVE_SIZE)
		var frac: float = active_fraction()
		var accent: bool = is_running()
		_slot(r, _id(slots.active), frac, accent, _flash / FLASH_TIME, active_text(), 22)
		_key_tag(r, key_text())
		_name(r, slots.active.display_name)
		x += ACTIVE_SIZE + GAP
	if slots.passive != null:
		var r := Rect2(x, ACTIVE_SIZE - PASSIVE_SIZE, PASSIVE_SIZE, PASSIVE_SIZE)
		var frac: float = clampf(slots.passive_cd / slots.passive.cd, 0.0, 1.0) if slots.passive.cd > 0.0 else 0.0
		_slot(r, _id(slots.passive), frac, false, _passive_flash / FLASH_TIME, passive_text(), 15)
		_name(r, slots.passive.display_name)


## One slot: glass box, icon, the cooldown sweep from 12 o'clock, a number and the border.
func _slot(r: Rect2, id: String, frac: float, running: bool, flash: float, text: String, text_size: int) -> void:
	draw_rect(r, GameTheme.PANEL)
	draw_rect(r.grow(-1), Color(1, 1, 1, 0.04))
	var ready: bool = frac <= 0.0
	var icon_col: Color = GameTheme.ACCENT if running else (GameTheme.TEXT if ready else Color(GameTheme.TEXT, 0.35))
	_glyph(id, r.grow(-r.size.x * 0.24), icon_col)
	if frac > 0.0:
		var c: Vector2 = r.get_center()
		var rad: float = r.size.x  # big enough to cover the corners; clipped by the polygon to the box
		var pts := PackedVector2Array([c])
		var steps: int = maxi(2, ceili(160.0 * frac))
		for i: int in steps + 1:
			var a: float = -PI * 0.5 + TAU * (1.0 - frac) + TAU * frac * float(i) / float(steps)
			pts.append(_clip_to(r, c, c + Vector2(cos(a), sin(a)) * rad))
		draw_colored_polygon(pts, Color(0, 0, 0, 0.55))
	if text != "":
		var w: float = _bold.get_string_size(text, HORIZONTAL_ALIGNMENT_CENTER, -1, text_size).x
		var p := Vector2(r.get_center().x - w * 0.5, r.get_center().y + text_size * 0.36)
		draw_string(_bold, p + Vector2(1, 1), text, HORIZONTAL_ALIGNMENT_LEFT, -1, text_size, Color(0, 0, 0, 0.8))
		draw_string(_bold, p, text, HORIZONTAL_ALIGNMENT_LEFT, -1, text_size, GameTheme.TEXT)
	var border: Color = GameTheme.ACCENT if running or ready else GameTheme.LINE
	if ready and not running:
		border = Color(GameTheme.ACCENT, 0.55)
	draw_rect(r, border, false, 2.0 if running else 1.0)
	if flash > 0.0:
		draw_rect(r.grow(2.0 + 6.0 * (1.0 - flash)), Color(GameTheme.ACCENT, flash), false, 2.0)


## Where the ray from c to p leaves the box r (so the sweep stays square).
func _clip_to(r: Rect2, c: Vector2, p: Vector2) -> Vector2:
	var d: Vector2 = p - c
	var t: float = 1.0
	if d.x != 0.0:
		t = minf(t, ((r.end.x if d.x > 0.0 else r.position.x) - c.x) / d.x)
	if d.y != 0.0:
		t = minf(t, ((r.end.y if d.y > 0.0 else r.position.y) - c.y) / d.y)
	return c + d * t


func _key_tag(r: Rect2, key: String) -> void:
	var fs: int = 13
	var w: float = maxf(_font.get_string_size(key, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x + 8.0, 18.0)
	var tag := Rect2(r.position + Vector2(-4, -6), Vector2(w, 17))
	draw_rect(tag, GameTheme.ACCENT)
	draw_string(_font, tag.position + Vector2((w - _font.get_string_size(key, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x) * 0.5, 13),
			key, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, GameTheme.ON_ACCENT)


func _name(r: Rect2, text: String) -> void:
	var t: String = text.to_upper()
	var fs: int = 13
	var w: float = _font.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	var p := Vector2(r.get_center().x - w * 0.5, ACTIVE_SIZE + 15)
	draw_string(_font, p + Vector2(1, 1), t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(0, 0, 0, 0.7))
	draw_string(_font, p, t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, GameTheme.MUTED)


## The ability's id: its .tres file name ("warp", "double_jump").
static func _id(a: Ability) -> String:
	return a.resource_path.get_file().get_basename() if a != null else ""


## A simple flat icon per ability, drawn into r. Unknown ids get their initials.
func _glyph(id: String, r: Rect2, col: Color) -> void:
	var c: Vector2 = r.get_center()
	var s: float = r.size.x * 0.5
	var w: float = maxf(2.0, s * 0.18)
	match id:
		"warp":  # two chevrons forward
			for o: float in [-0.45, 0.25]:
				draw_polyline(PackedVector2Array([c + Vector2(o - 0.3, -0.6) * s, c + Vector2(o + 0.2, 0) * s, c + Vector2(o - 0.3, 0.6) * s]), col, w)
		"grapple":  # hook on a rope
			draw_line(c + Vector2(0.55, -0.9) * s, c + Vector2(0.0, 0.1) * s, col, w * 0.7)
			draw_arc(c + Vector2(-0.25, 0.35) * s, s * 0.4, 0.0, PI, 16, col, w)
			draw_line(c + Vector2(-0.65, 0.35) * s, c + Vector2(-0.8, 0.05) * s, col, w)
		"bubble":  # a shield dome
			draw_arc(c, s * 0.8, 0.0, TAU, 32, col, w)
			draw_arc(c, s * 0.5, PI * 1.1, PI * 1.6, 8, col, w * 0.6)
		"hider":  # an eye, struck through
			draw_arc(c + Vector2(0, s * 0.55), s * 0.95, PI * 1.2, PI * 1.8, 16, col, w)
			draw_arc(c - Vector2(0, s * 0.55), s * 0.95, PI * 0.2, PI * 0.8, 16, col, w)
			draw_circle(c, s * 0.2, col)
			draw_line(c + Vector2(-0.8, 0.8) * s, c + Vector2(0.8, -0.8) * s, col, w)
		"interlink":  # two linked rings
			draw_arc(c - Vector2(s * 0.3, 0), s * 0.45, 0.0, TAU, 24, col, w)
			draw_arc(c + Vector2(s * 0.3, 0), s * 0.45, 0.0, TAU, 24, col, w)
		"magnet":  # a horseshoe magnet
			draw_arc(c + Vector2(0, s * 0.05), s * 0.6, 0.0, PI, 16, col, w * 1.6)
			for sx: float in [-0.6, 0.6]:
				draw_line(c + Vector2(sx, 0.05) * s, c + Vector2(sx, -0.75) * s, col, w * 1.6)
		"phantom":  # a ghost
			draw_arc(c - Vector2(0, s * 0.1), s * 0.6, PI, TAU, 16, col, w)
			var pts := PackedVector2Array([c + Vector2(-0.6, -0.1) * s, c + Vector2(-0.6, 0.75) * s, c + Vector2(-0.3, 0.5) * s,
					c + Vector2(0, 0.75) * s, c + Vector2(0.3, 0.5) * s, c + Vector2(0.6, 0.75) * s, c + Vector2(0.6, -0.1) * s])
			draw_polyline(pts, col, w)
			draw_circle(c + Vector2(-0.22, -0.2) * s, s * 0.1, col)
			draw_circle(c + Vector2(0.22, -0.2) * s, s * 0.1, col)
		"rocket_jump":  # an arrow up out of a blast
			draw_line(c + Vector2(0, 0.4) * s, c + Vector2(0, -0.8) * s, col, w)
			draw_polyline(PackedVector2Array([c + Vector2(-0.4, -0.4) * s, c + Vector2(0, -0.85) * s, c + Vector2(0.4, -0.4) * s]), col, w)
			draw_arc(c + Vector2(0, s * 0.85), s * 0.55, PI * 1.15, PI * 1.85, 12, col, w * 0.8)
		"uav":  # radar sweep
			draw_circle(c + Vector2(0, s * 0.5), s * 0.14, col)
			for k: float in [0.45, 0.8]:
				draw_arc(c + Vector2(0, s * 0.5), s * k * 1.4, PI * 1.25, PI * 1.75, 12, col, w)
		"double_jump":  # two chevrons up
			for o: float in [0.35, -0.25]:
				draw_polyline(PackedVector2Array([c + Vector2(-0.55, o + 0.3) * s, c + Vector2(0, o - 0.2) * s, c + Vector2(0.55, o + 0.3) * s]), col, w)
		"reloader":  # a circular arrow
			draw_arc(c, s * 0.6, PI * 0.2, PI * 1.8, 20, col, w)
			var tip: Vector2 = c + Vector2(cos(PI * 0.2), sin(PI * 0.2)) * s * 0.6
			draw_colored_polygon(PackedVector2Array([tip + Vector2(-0.35, 0.05) * s, tip + Vector2(0.25, -0.2) * s, tip + Vector2(0.15, 0.35) * s]), col)
		"killstreak":  # stacked chevrons
			for o: float in [-0.45, 0.0, 0.45]:
				draw_polyline(PackedVector2Array([c + Vector2(-0.5, o + 0.2) * s, c + Vector2(0, o - 0.15) * s, c + Vector2(0.5, o + 0.2) * s]), col, w * 0.8)
		"juggernaut", "blastshield", "unstoppable":  # a shield
			var sh := PackedVector2Array([c + Vector2(-0.65, -0.7) * s, c + Vector2(0.65, -0.7) * s, c + Vector2(0.6, 0.1) * s,
					c + Vector2(0, 0.85) * s, c + Vector2(-0.6, 0.1) * s, c + Vector2(-0.65, -0.7) * s])
			draw_polyline(sh, col, w)
			if id == "blastshield":
				draw_circle(c, s * 0.18, col)
		"aerodynamic", "trackstar", "moonwalker", "wallhugger":  # speed lines
			for k: int in 3:
				var y: float = (-0.5 + 0.5 * k) * s
				draw_line(c + Vector2(-0.8 + 0.2 * k, 0) * s + Vector2(0, y), c + Vector2(0.7, 0) * s + Vector2(0, y), col, w)
		"sharpshooter":  # a scope reticle
			draw_arc(c, s * 0.65, 0.0, TAU, 24, col, w * 0.8)
			for d: Vector2 in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]:
				draw_line(c + d * s * 0.25, c + d * s * 0.9, col, w * 0.8)
		"cooldownkill":  # an hourglass
			draw_polyline(PackedVector2Array([c + Vector2(-0.5, -0.75) * s, c + Vector2(0.5, -0.75) * s, c + Vector2(-0.5, 0.75) * s,
					c + Vector2(0.5, 0.75) * s, c + Vector2(-0.5, -0.75) * s]), col, w * 0.8)
		_:
			var t: String = id.substr(0, 2).to_upper()
			var fs: int = int(s)
			var tw: float = _bold.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
			draw_string(_bold, c + Vector2(-tw * 0.5, fs * 0.36), t, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, col)
