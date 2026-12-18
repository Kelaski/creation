class_name AbilityBar
extends Control
## The active ability in the middle of the HUD's bar (docs/decisions/2026-12-13-hud-ui-direction.md): its
## stencil icon (AbilityIcon) in a dark slot with the key on a corner tag, its name above the bar,
## and the passive's name under it (plus its own cooldown, Reloader, or stack count, Killstreak).
## Cooling: a dark band drains and the seconds left sit over the icon; back: a flash. Running (UAV,
## Hider, Bubble, Phantom, a latched Grapple, a link): the slot turns orange and its band empties
## with the time left. Drawn in code from AbilitySlots, which it only reads: nothing here is in
## rollback state. Pressing the key while the ability is ready sinks the slot in (each use does too,
## so a quick tap shows); pressing it while cooling shakes the slot; pressing it while the ability
## is already going does neither. Using UAV sends a wave out of the slot, and Interlink shows a
## tether while you're linked. A kill pops the passive's count.

const ACTIVE_SIZE: float = 43.5  ## 52 px at 1080p
const NAME_SIZE: int = 15
const PASSIVE_SIZE: int = 14
const PLATE_GAP: float = 2.0  ## from the slot to the bar's top and bottom edge
const POP_TIME: float = 0.35  ## how long the passive's line pops after a kill
const FLASH_TIME: float = 0.35
const PRESS_IN: float = 0.12  ## how far a pressed slot shrinks (fraction of its size)
const PRESS_SPEED: float = 30.0  ## how fast it sinks and springs back
const WAVE_LIFE: float = 1.0  ## UAV: how long the wave of a use grows and fades
const SHAKE_TIME: float = 0.3  ## pressed while cooling: how long the slot shakes
const SHAKE_PX: float = 4.0  ## ...and how far

var slots: AbilitySlots
var _bold: Font = GameTheme.FONT_BOLD
var _was_cooling: bool = false
var _flash: float = 0.0
var _pop: float = 0.0
var _press: float = 0.0  ## 0 up .. 1 fully pushed in
var _uses: int = 0  ## the active_use_count last seen
var _t: float = 0.0  ## seconds, for the looping effects
var _held: bool = false  ## the key was down last frame
var _push_ok: bool = false  ## this press may push the slot in (it was ready and not already going)
var _shake: float = 0.0  ## seconds of shake left
var _pulses: int = 0  ## the uav_pulse_count last seen
var _waves: Array[float] = []  ## UAV: the age of each use's wave still showing


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func bind(s: AbilitySlots) -> void:
	slots = s
	_was_cooling = false
	_flash = 0.0
	_press = 0.0
	_shake = 0.0
	_pop = 0.0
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


## The running ability's time left (1 just started .. 0 over), for its band. A link has no time
## limit: it stays full. 0 when nothing runs.
func time_left_fraction() -> float:
	if tethered():
		return 1.0
	var f: float = duration_fraction()
	return clampf(1.0 - f, 0.0, 1.0) if f >= 0.0 else 0.0


## The active's slot, in this Control: its middle, which is the bar's.
func slot_rect() -> Rect2:
	return Rect2((size - Vector2(ACTIVE_SIZE, ACTIVE_SIZE)) * 0.5, Vector2(ACTIVE_SIZE, ACTIVE_SIZE))


## You killed someone: the passive's line pops.
func on_kill() -> void:
	_pop = POP_TIME


func passive_pop() -> float:
	return _pop / POP_TIME


func is_running() -> bool:
	return _bound() and slots.active != null and slots.active_time > 0.0


## UAV with its highlight still running.
func uav_active() -> bool:
	return _bound() and slots.active is UavAbility and slots.uav_t > 0.0


## Interlink with a link that hasn't broken.
func tethered() -> bool:
	return _bound() and slots.active is InterlinkAbility and slots.link_on


## How far the slot is pushed in (0..1).
func press_amount() -> float:
	return _press


## Seconds of the not-ready shake left.
func shake_left() -> float:
	return _shake


## UAV waves showing (one per recent use).
func wave_count() -> int:
	return _waves.size()


## The active ability is already going: running, UAV's highlight, or a link.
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
	_pop = maxf(_pop - delta, 0.0)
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
		_waves.append(0.0)  # UAV just went up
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
		Sfx.play("denied")


func _draw() -> void:
	if not _bound():
		return
	var r: Rect2 = slot_rect()
	if slots.active != null:
		if _shake > 0.0:
			r.position.x += sin(_shake * 70.0) * SHAKE_PX * _shake / SHAKE_TIME
		_draw_waves(r)
		if tethered():
			_tether(r)
		var pushed: Rect2 = r.grow(-ACTIVE_SIZE * PRESS_IN * 0.5 * _press)
		pushed.position.y += 2.0 * _press
		_slot(pushed)
		if _press > 0.0:
			draw_rect(pushed, Color(0, 0, 0, 0.3 * _press))  # pushed in: a little darker
		for age: float in _waves:  # UAV going up: a quick orange flash of the slot
			if age < WAVE_LIFE * 0.2:
				draw_rect(pushed, Color(GameTheme.ACCENT, 0.35 * (1.0 - age / (WAVE_LIFE * 0.2))))
		_key_tag(pushed, key_text())
		var name_col: Color = GameTheme.TEXT if slots.active_cd <= 0.0 or in_use() else GameTheme.MUTED
		_line(slots.active.display_name.to_upper(), slot_rect().position.y - PLATE_GAP - 8.0, NAME_SIZE, name_col)
	if slots.passive != null:
		var badge: String = passive_text()
		var px: int = PASSIVE_SIZE + roundi(5.0 * passive_pop())
		_line(slots.passive.display_name.to_upper() + ("  " + badge if badge != "" else ""),
				slot_rect().end.y + PLATE_GAP + 3.0 + px, px, GameTheme.MUTED if slots.passive_cd > 0.0 else GameTheme.ACCENT)


## A centered line of small caps over or under the bar, its baseline at y, with a soft shadow.
func _line(text: String, y: float, px: int, col: Color) -> void:
	var w: float = _bold.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	var p := Vector2((size.x - w) * 0.5, y)
	draw_string_outline(_bold, p + Vector2(0, 1), text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, 5, Color(0, 0, 0, 0.55))
	draw_string(_bold, p, text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, col)


## The slot: dark box, the time-left or cooldown band, the icon, the seconds and the frame.
func _slot(r: Rect2) -> void:
	var cooling: float = active_fraction()
	var running: bool = in_use()
	draw_rect(r, Color(0.05, 0.05, 0.05, 0.6))
	var left: float = time_left_fraction()
	if running and left > 0.0:  # empties from the top
		draw_rect(Rect2(r.position + Vector2(0, r.size.y * (1.0 - left)), Vector2(r.size.x, r.size.y * left)), Color(GameTheme.ACCENT, 0.35))
	var icon_col: Color = GameTheme.ACCENT.lightened(0.15) if running else (GameTheme.TEXT if cooling <= 0.0 else Color(GameTheme.TEXT, 0.45))
	var id: String = _id(slots.active)
	var icon: Texture2D = AbilityIcon.of(id)
	if icon != null:
		draw_texture_rect(icon, r.grow(-r.size.x * 0.14), false, icon_col)
	else:  # a new ability without an icon yet: its initials
		_centered(id.substr(0, 2).to_upper(), r, 20, icon_col)
	if cooling > 0.0 and not running:
		draw_rect(Rect2(r.position, Vector2(r.size.x, r.size.y * cooling)), Color(0, 0, 0, 0.6))
		_centered(active_text(), r, 24, GameTheme.TEXT)
	draw_rect(r, GameTheme.ACCENT if running else Color(GameTheme.TEXT, 0.5 if cooling <= 0.0 else 0.25), false, 2.0 if running else 1.2)
	var flash: float = _flash / FLASH_TIME
	if flash > 0.0:
		draw_rect(r.grow(2.0 + 6.0 * (1.0 - flash)), Color(GameTheme.ACCENT, flash), false, 2.0)


func _centered(text: String, r: Rect2, px: int, col: Color) -> void:
	var w: float = _bold.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	var p := Vector2(r.get_center().x - w * 0.5, r.get_center().y + px * 0.36)
	draw_string_outline(_bold, p, text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, 5, Color(0, 0, 0, 0.8))
	draw_string(_bold, p, text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, col)


## UAV: one rounded-square wave per use, growing out of the slot and fading, with a quick
## flash of the slot as it goes up.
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


## The key on the slot's bottom right corner.
func _key_tag(r: Rect2, key: String) -> void:
	var fs: int = 12
	var text_w: float = _bold.get_string_size(key, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	var tag_size := Vector2(clampf(text_w + 6.0, 14.0, r.size.x), 14.0)
	var tag := Rect2(r.end - tag_size, tag_size)
	draw_rect(tag, GameTheme.ACCENT)
	draw_string(_bold, tag.position + Vector2((tag.size.x - text_w) * 0.5, 11.5), key, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, GameTheme.ON_ACCENT)


## The ability's id: its .tres file name ("warp", "double_jump").
static func _id(a: Ability) -> String:
	return a.resource_path.get_file().get_basename() if a != null else ""
