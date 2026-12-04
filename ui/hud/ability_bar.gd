class_name AbilityBar
extends Control
## The in-match ability indicator, bottom centre (docs/decisions/2026-12-03-ui-modern.md): a slot
## for the active ability (icon, its key, name, a cooldown sweep with the seconds left, amber while
## it runs, a flash when it comes back), with the passive listed by name under it (plus its own
## cooldown, Reloader, or stack count, Killstreak). Drawn in code from AbilitySlots, which it only
## reads: nothing here is in rollback state. Pressing the key while the ability is ready sinks the
## slot in (each use does too, so a quick tap shows); pressing it while cooling shakes the slot;
## pressing it while the ability is already going (UAV pulses, a link) does neither. Each UAV pulse
## sends a wave out of the slot as it goes out, and Interlink shows a tether while you're linked.
## While an ability with a duration runs (UAV, Hider, Bubble, Phantom, a latched Grapple, a link) the
## slot fills amber counter-clockwise from 12 o'clock (Ability.duration_fraction); the cooldown
## sweep starts when the time is up.

const ACTIVE_SIZE: float = 50.0
const NAME_SIZE: int = 12
const LINE: float = 14.0  ## one line of text under the slot
const FLASH_TIME: float = 0.35
const PRESS_IN: float = 0.12  ## how far a pressed slot shrinks (fraction of its size)
const PRESS_SPEED: float = 30.0  ## how fast it sinks and springs back
const WAVE_LIFE: float = 1.0  ## UAV: how long one pulse's wave grows and fades
const SHAKE_TIME: float = 0.3  ## pressed while cooling: how long the slot shakes
const SHAKE_PX: float = 4.0  ## ...and how far

var slots: AbilitySlots
var _font: Font = GameTheme.FONT_SEMIBOLD
var _bold: Font = GameTheme.FONT_BOLD
var _was_cooling: bool = false
var _flash: float = 0.0
var _press: float = 0.0  ## 0 up .. 1 fully pushed in
var _uses: int = 0  ## the active_use_count last seen
var _t: float = 0.0  ## seconds, for the looping effects
var _held: bool = false  ## the key was down last frame
var _push_ok: bool = false  ## this press may push the slot in (it was ready and not already going)
var _shake: float = 0.0  ## seconds of shake left
var _pulses: int = 0  ## the uav_pulse_count last seen
var _waves: Array[float] = []  ## UAV: the age of each pulse's wave still showing


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	custom_minimum_size = Vector2(ACTIVE_SIZE * 3.0, ACTIVE_SIZE + LINE * 2.0 + 4.0)


func bind(s: AbilitySlots) -> void:
	slots = s
	_was_cooling = false
	_flash = 0.0
	_press = 0.0
	_shake = 0.0
	_waves.clear()
	_uses = s.active_use_count if s != null else 0
	_pulses = s.uav_pulse_count if s != null else 0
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


## How far through its duration the running active ability is (0..1), or -1 (Ability.duration_fraction).
func duration_fraction() -> float:
	if not _bound() or slots.active == null:
		return -1.0
	return slots.active.duration_fraction(slots)


## The duration fill's arc: from 12 o'clock (x) round counter-clockwise to y, for `frac` of a turn.
static func fill_angles(frac: float) -> Vector2:
	return Vector2(-PI * 0.5, -PI * 0.5 - TAU * clampf(frac, 0.0, 1.0))


func is_running() -> bool:
	return _bound() and slots.active != null and slots.active_time > 0.0


## UAV with pulses still to come.
func uav_active() -> bool:
	return _bound() and slots.active is UavAbility and slots.uav_left > 0


## Interlink with a link that hasn't broken.
func tethered() -> bool:
	return _bound() and slots.active is InterlinkAbility and slots.link_on


## How far the slot is pushed in (0..1).
func press_amount() -> float:
	return _press


## Seconds of the not-ready shake left.
func shake_left() -> float:
	return _shake


## UAV waves showing (one per recent pulse).
func wave_count() -> int:
	return _waves.size()


## The active ability is already going: running, UAV pulses to come, or a link.
func in_use() -> bool:
	return is_running() or uav_active() or tethered()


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
	_flash = maxf(_flash - delta, 0.0)
	_t += delta
	var held: bool = InputMap.has_action(&"ability") and Input.is_action_pressed(&"ability") and not PlayerInput.menu_open
	if held and not _held:
		press_key()
	_held = held
	if slots.active_use_count > _uses:
		_press = 1.0  # used: show the push even for a tap shorter than a frame
	_uses = slots.active_use_count
	_press = move_toward(_press, 1.0 if held and _push_ok else 0.0, PRESS_SPEED * delta)
	_shake = maxf(_shake - delta, 0.0)
	if slots.uav_pulse_count > _pulses and slots.active is UavAbility:
		_waves.append(0.0)  # a pulse just went out
	_pulses = slots.uav_pulse_count
	for i: int in range(_waves.size() - 1, -1, -1):
		_waves[i] += delta
		if _waves[i] >= WAVE_LIFE:
			_waves.remove_at(i)
	queue_redraw()


## The Use Ability key went down: push in if the ability is ready and not already going, shake if
## it's cooling, nothing while it's going.
func press_key() -> void:
	if not _bound() or slots.active == null:
		_push_ok = false
		return
	_push_ok = slots.active_cd <= 0.0 and not in_use()
	if slots.active_cd > 0.0 and not in_use():
		_shake = SHAKE_TIME
		Sfx.play("denied", -6.0)


func _draw() -> void:
	if not _bound():
		return
	var y: float = 0.0
	if slots.active != null:
		var r := Rect2((size.x - ACTIVE_SIZE) * 0.5, 0, ACTIVE_SIZE, ACTIVE_SIZE)
		if _shake > 0.0:
			var k: float = _shake / SHAKE_TIME
			r.position.x += sin(_shake * 70.0) * SHAKE_PX * k
		_draw_waves(r)
		if tethered():
			_tether(r)
		var pushed: Rect2 = r.grow(-ACTIVE_SIZE * PRESS_IN * 0.5 * _press)
		pushed.position.y += 2.0 * _press
		_slot(pushed, _id(slots.active), active_fraction(), in_use(), _flash / FLASH_TIME, active_text(), 18, duration_fraction())
		if _press > 0.0:
			draw_rect(pushed, Color(0, 0, 0, 0.3 * _press))  # pushed in: a little darker
		for age: float in _waves:  # a UAV pulse leaving: a quick amber flash of the slot
			if age < WAVE_LIFE * 0.2:
				draw_rect(pushed, Color(GameTheme.ACCENT, 0.35 * (1.0 - age / (WAVE_LIFE * 0.2))))
		_key_tag(r, key_text())
		y = ACTIVE_SIZE + LINE
		_line(slots.active.display_name.to_upper(), y, GameTheme.TEXT)
	if slots.passive != null:
		y += LINE
		var badge: String = passive_text()
		var cooling: bool = slots.passive_cd > 0.0
		_line("+ " + slots.passive.display_name.to_upper() + ("  " + badge if badge != "" else ""), y,
				GameTheme.MUTED if cooling else Color(GameTheme.ACCENT, 0.9))


## A centred line of small caps under the slot, its baseline at y.
func _line(text: String, y: float, col: Color) -> void:
	var w: float = _font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, NAME_SIZE).x
	var p := Vector2((size.x - w) * 0.5, y)
	draw_string(_font, p + Vector2(1, 1), text, HORIZONTAL_ALIGNMENT_LEFT, -1, NAME_SIZE, Color(0, 0, 0, 0.7))
	draw_string(_font, p, text, HORIZONTAL_ALIGNMENT_LEFT, -1, NAME_SIZE, col)


## One slot: glass box, icon, the cooldown sweep from 12 o'clock, a number and the border.
func _slot(r: Rect2, id: String, frac: float, running: bool, flash: float, text: String, text_size: int, filled: float = -1.0) -> void:
	draw_rect(r, GameTheme.PANEL)
	draw_rect(r.grow(-1), Color(1, 1, 1, 0.04))
	if filled > 0.0:  # a running ability's duration, filling counter-clockwise from 12 o'clock
		var c0: Vector2 = r.get_center()
		var arc: Vector2 = fill_angles(filled)
		var fill := PackedVector2Array([c0])
		var n: int = maxi(2, ceili(160.0 * filled))
		for i: int in n + 1:
			var a0: float = lerpf(arc.x, arc.y, float(i) / float(n))
			fill.append(_clip_to(r, c0, c0 + Vector2(cos(a0), sin(a0)) * r.size.x))
		draw_colored_polygon(fill, Color(GameTheme.ACCENT, 0.5))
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


## UAV: one rounded-square wave per pulse, growing out of the slot and fading, with a quick
## flash of the slot as the pulse leaves.
func _draw_waves(r: Rect2) -> void:
	for age: float in _waves:
		var f: float = age / WAVE_LIFE
		var grow: float = 2.0 + ACTIVE_SIZE * 0.7 * f
		var a: float = (1.0 - f) * 0.8
		_round_rect(r.grow(grow), 4.0 + grow * 0.6, Color(GameTheme.ACCENT, a), 2.0 * (1.0 - f) + 1.0)


## Interlink: a rope out of each side of the slot, swaying, with a bead running along it, and a
## slow amber pulse around the slot.
func _tether(r: Rect2) -> void:
	var pulse: float = 0.5 + 0.5 * sin(_t * 4.0)
	draw_rect(r.grow(3.0 + pulse * 2.0), Color(GameTheme.ACCENT, 0.25 + 0.35 * pulse), false, 2.0)
	var y: float = r.get_center().y
	for side: float in [-1.0, 1.0]:
		var start := Vector2(r.get_center().x + side * (r.size.x * 0.5 + 3.0), y)
		var length: float = ACTIVE_SIZE * 0.75
		var pts := PackedVector2Array()
		for i: int in 13:
			var u: float = float(i) / 12.0
			pts.append(start + Vector2(side * length * u, sin(u * TAU + _t * 6.0) * 3.0 * u))
		draw_polyline(pts, Color(GameTheme.ACCENT, 0.85), 2.0, true)
		var end: Vector2 = pts[pts.size() - 1]
		draw_circle(end, 3.5, GameTheme.ACCENT)
		var u2: float = fmod(_t * 0.9, 1.0)
		var bead := start + Vector2(side * length * u2, sin(u2 * TAU + _t * 6.0) * 3.0 * u2)
		draw_circle(bead, 2.0, GameTheme.TEXT)


## An outlined rectangle with rounded corners.
func _round_rect(r: Rect2, radius: float, col: Color, width: float) -> void:
	var rad: float = minf(radius, minf(r.size.x, r.size.y) * 0.5)
	var pts := PackedVector2Array()
	var corners: Array[Vector2] = [r.end - Vector2(rad, rad), Vector2(r.position.x + rad, r.end.y - rad),
			r.position + Vector2(rad, rad), Vector2(r.end.x - rad, r.position.y + rad)]
	for k: int in 4:
		for i: int in 7:
			var a: float = PI * 0.5 * k + PI * 0.5 * float(i) / 6.0
			pts.append(corners[k] + Vector2(cos(a), sin(a)) * rad)
	pts.append(pts[0])
	draw_polyline(pts, col, width, true)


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
	var fs: int = 11
	var w: float = maxf(_font.get_string_size(key, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x + 6.0, 15.0)
	var tag := Rect2(r.position + Vector2(-4, -5), Vector2(w, 14))
	draw_rect(tag, GameTheme.ACCENT)
	draw_string(_font, tag.position + Vector2((w - _font.get_string_size(key, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x) * 0.5, 11),
			key, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, GameTheme.ON_ACCENT)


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
