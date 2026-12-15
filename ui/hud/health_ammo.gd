class_name HealthAmmo
extends Control
## The HUD's bar at the bottom middle (docs/decisions/2026-12-13-hud-ui-direction.md): one scuffed steel
## plate with your health on the left (number, "HP", ten segments), the ability's slot in the middle
## (AbilityBar draws it over this) and the weapon's name and ammo on the right. Low health turns the
## number, the segments and the edge line red; a reload fills the ammo side with orange, left to
## right (the bat: until the next swing); a kill flashes the edge line orange. Health comes from
## Health.changed; the weapon has no ammo signal (its state is rewound), so it is polled every
## frame, and the bar is redrawn only when something it shows has changed. Sizes are canvas units:
## 1.2 px at 1080p.

const PLATE: Vector2 = Vector2(417.0, 47.0)  ## 500 x 56 px at 1080p
const LOW: float = 0.35  ## at or under this share of your health, the bar goes red
const SEGMENTS: int = 10
const KILL_FLASH: float = 0.45  ## s the edge line stays orange after a kill
const SLOT_HALF: float = 22.0  ## half the ability slot in the middle
const PAD: float = 18.0  ## from the plate's right end to the magazine's size

var _health: Health
var _weapon: PlayerWeapon
var _hp: float = 100.0
var _max_hp: float = 100.0
var _weapon_text: String = ""
var _ammo: String = ""
var _mag: String = ""
var _low_ammo: bool = false
var _reload: float = -1.0
var _kill: float = 0.0
var _shown: Array = []  ## what was last drawn
var _bold: Font = GameTheme.FONT_BOLD
var _semi: Font = GameTheme.FONT_SEMIBOLD


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var plate := Panel.new()  # its own Control: the wear is drawn once, not with every number
	plate.name = &"Plate"
	plate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	plate.show_behind_parent = true
	plate.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var steel: SteelBox = GameTheme.plate(GameTheme.PANEL)
	steel.hazard = true
	plate.add_theme_stylebox_override(&"panel", steel)
	add_child(plate)


func bind(health: Health, weapon: PlayerWeapon) -> void:
	if is_instance_valid(_health) and _health.changed.is_connected(_on_health_changed):
		_health.changed.disconnect(_on_health_changed)
	_health = health
	_weapon = weapon
	_kill = 0.0
	_health.changed.connect(_on_health_changed)
	_on_health_changed(_health.hp, _health.max_hp)
	_poll_weapon()


## You killed someone: the edge line flashes.
func on_kill() -> void:
	_kill = KILL_FLASH


func hp_text() -> String:
	return str(ceili(_hp))


func health_fraction() -> float:
	return clampf(_hp / maxf(_max_hp, 1.0), 0.0, 1.0)


func is_low() -> bool:
	return health_fraction() <= LOW


## The rounds in the gun ("" on the bat).
func ammo_text() -> String:
	return _ammo


## The magazine's size ("/ 30"; "MELEE" on the bat).
func mag_text() -> String:
	return _mag


func weapon_text() -> String:
	return _weapon_text


## How far the reload has got (0..1), or -1 when there is none.
func reload_fraction() -> float:
	return _reload


## How strong the kill flash is now (0..1).
func kill_flash() -> float:
	return _kill / KILL_FLASH


## The weapon's name, a line per word, doesn't reach the count.
func weapon_name_fits() -> bool:
	var w: float = 0.0
	for line: String in _weapon_text.split(" "):
		w = maxf(w, _width(_semi, line, _name_px()))
	return size.x * 0.5 + SLOT_HALF + 14.0 + w < _count_left()


func _on_health_changed(hp: float, max_hp: float) -> void:
	_hp = hp
	_max_hp = max_hp


func _process(delta: float) -> void:
	_kill = maxf(_kill - delta, 0.0)
	_poll_weapon()
	var now: Array = [ceili(_hp), _max_hp, _weapon_text, _ammo, _mag, _low_ammo, _reload, _kill, size]
	if now != _shown:
		_shown = now
		queue_redraw()


func _poll_weapon() -> void:
	if _weapon == null or not is_instance_valid(_weapon):
		return
	var w: WeaponStats = _weapon.stats()
	if w == null:
		return
	_weapon_text = Weapons.display_name(_weapon.weapon_id).to_upper()
	_reload = -1.0
	if _weapon.weapon_id == "bat":
		_ammo = ""
		_mag = "MELEE"
		_low_ammo = false
		if _weapon.fire_cd > 0.0:
			_reload = clampf(1.0 - _weapon.fire_cd / _weapon.shot_interval(), 0.0, 1.0)
		return
	_ammo = str(_weapon.ammo)
	_mag = "/ %d" % w.mag
	_low_ammo = _weapon.ammo <= maxi(1, w.mag / 4)
	if _weapon.reloading > 0.0:
		_reload = clampf(1.0 - _weapon.reloading / _weapon.reload_duration(), 0.0, 1.0)


func _width(font: Font, text: String, px: int) -> float:
	return font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x


func _name_px() -> int:
	return 14 if " " in _weapon_text else 18


## Where the round count starts.
func _count_left() -> float:
	return size.x - PAD - _width(_bold, _mag, 17) - 6.0 - _width(_bold, _ammo, 38)


func _put(font: Font, at: Vector2, text: String, px: int, col: Color) -> void:
	draw_string(font, at, text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, col)


func _draw() -> void:
	var mid: Vector2 = size * 0.5
	var low: bool = is_low()
	if _reload >= 0.0:  # under the count, inside the plate's cut corner
		var from: float = mid.x + SLOT_HALF + 1.0
		var to: float = lerpf(from, size.x - 2.0, _reload)
		var fill: PackedVector2Array = PackedVector2Array([Vector2(from, 2.0), Vector2(to, 2.0), Vector2(to, size.y - 2.0), Vector2(from, size.y - 2.0)])
		for part: PackedVector2Array in Geometry2D.intersect_polygons(fill, SteelBox.outline(Rect2(Vector2.ZERO, size).grow(-2.0), 10.0)):
			draw_colored_polygon(part, Color(GameTheme.ACCENT, 0.3))
		draw_line(Vector2(to, 2.0), Vector2(to, size.y - (2.0 if to < size.x - 12.0 else 12.0)), GameTheme.ACCENT, 1.5)
	# Health
	var ink: Color = GameTheme.RED if low else GameTheme.TEXT
	_put(_bold, Vector2(36.0, mid.y + 13.5), hp_text(), 38, ink)
	_put(_semi, Vector2(102.0, mid.y - 5.0), "HP", 13, GameTheme.MUTED)
	var lit: int = ceili(health_fraction() * SEGMENTS - 0.001)
	for i: int in SEGMENTS:
		draw_rect(Rect2(102.0 + i * 7.5, mid.y + 3.0, 6.0, 8.5), (GameTheme.RED if low else GameTheme.GREEN) if i < lit else Color(0, 0, 0, 0.5))
	# Weapon and ammo
	var lines: PackedStringArray = _weapon_text.split(" ")
	var px: int = _name_px()
	var y: float = mid.y + px * 0.36 - (lines.size() - 1) * px * 0.5
	for line: String in lines:
		_put(_semi, Vector2(mid.x + SLOT_HALF + 14.0, y), line, px, GameTheme.MUTED)
		y += px
	var count: Color = GameTheme.RED.lightened(0.15) if _low_ammo else GameTheme.TEXT
	_put(_bold, Vector2(_count_left(), mid.y + 13.5), _ammo, 38, count)
	_put(_bold, Vector2(size.x - PAD - _width(_bold, _mag, 17), mid.y + 13.5), _mag, 17, GameTheme.MUTED)
	# The edge line: red while low, orange for a moment after a kill
	var line_col: Color = Color(GameTheme.RED, 0.9 if low else 0.0)
	if _kill > 0.0:
		line_col = line_col.lerp(GameTheme.ACCENT, kill_flash()) if low else Color(GameTheme.ACCENT, kill_flash())
	if line_col.a > 0.0:
		var pts: PackedVector2Array = SteelBox.outline(Rect2(Vector2.ZERO, size).grow(-0.5), 10.0)
		pts.append(pts[0])
		draw_polyline(pts, line_col, 2.0, true)
