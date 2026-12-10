class_name HealthAmmo
extends Control
## Health bar and ammo counter with a reload bar. Health comes from Health.changed; the weapon
## has no ammo signal (its state is rewound), so ammo and reload are polled every frame.

@export var low_ammo_color: Color = Color(1, 0.55, 0.45)

@export var full_health_color: Color = GameTheme.TEXT
@export var low_health_color: Color = GameTheme.RED
@export var low_health_text: Color = Color(1, 0.55, 0.45)

var _fill: StyleBoxFlat  ## the bar's own fill, colored by health
var _health: Health
var _weapon: PlayerWeapon

@onready var health_bar: ProgressBar = %HealthBar
@onready var hp_label: Label = %HpLabel
@onready var ammo_label: Label = %Ammo
@onready var mag_label: Label = %AmmoMax
@onready var reload_bar: ProgressBar = %ReloadBar


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func bind(health: Health, weapon: PlayerWeapon) -> void:
	if is_instance_valid(_health) and _health.changed.is_connected(_on_health_changed):
		_health.changed.disconnect(_on_health_changed)
	_health = health
	_weapon = weapon
	_health.changed.connect(_on_health_changed)
	_on_health_changed(_health.hp, _health.max_hp)
	_poll_weapon()


func _on_health_changed(hp: float, max_hp: float) -> void:
	health_bar.max_value = max_hp
	health_bar.value = hp
	hp_label.text = str(ceili(hp))
	var ratio: float = hp / maxf(max_hp, 1.0)
	if _fill == null:
		_fill = (health_bar.get_theme_stylebox(&"fill") as StyleBoxFlat).duplicate() as StyleBoxFlat
		health_bar.add_theme_stylebox_override(&"fill", _fill)
	if _fill != null:
		_fill.bg_color = low_health_color.lerp(full_health_color, clampf(ratio * 1.5 - 0.25, 0.0, 1.0))
	hp_label.modulate = low_health_text if ratio <= 0.35 else Color.WHITE


func _process(_delta: float) -> void:
	_poll_weapon()


func _poll_weapon() -> void:
	if _weapon == null or not is_instance_valid(_weapon):
		return
	var w: WeaponStats = _weapon.stats()
	if w == null:
		return
	if _weapon.weapon_id == "bat":
		ammo_label.text = "-"
		mag_label.text = "MELEE"
		ammo_label.modulate = Color.WHITE
		# The bar fills until the next swing is ready.
		reload_bar.visible = _weapon.fire_cd > 0.0
		reload_bar.value = clampf(1.0 - _weapon.fire_cd / _weapon.shot_interval(), 0.0, 1.0)
		return
	ammo_label.text = str(_weapon.ammo)
	ammo_label.modulate = low_ammo_color if _weapon.ammo <= maxi(1, w.mag / 4) else Color.WHITE
	if _weapon.reloading > 0.0:
		mag_label.text = "RELOADING  %.1fs" % _weapon.reloading
		reload_bar.visible = true
		reload_bar.value = clampf(1.0 - _weapon.reloading / _weapon.reload_duration(), 0.0, 1.0)
	else:
		mag_label.text = "/ %d" % w.mag
		reload_bar.visible = false
