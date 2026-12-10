class_name DeathScreen
extends Control
## Your death on your screen (docs/decisions/2026-12-04-death-screen.md): a red vignette round the
## edges, who killed you and with what (and whether it was a headshot), the health they had as
## they killed you (sent by the host with the death), the respawn countdown and the key that
## opens the loadout screen, as bound. Shown on Combat.died for you; gone once you're alive again
## after the wait. Render-only: it reads the death's facts and your rewound Life, nothing else.

const FADE_TIME: float = 0.25
const EDGE_ALPHA: float = 0.5  ## at the screen's corners
const RED := Color(0.85, 0.06, 0.05)
const SHADER_CODE: String = """
shader_type canvas_item;
uniform vec4 tint : source_color;
uniform float edge = 0.5;
void fragment() {
	vec2 d = (UV - 0.5) * vec2(1.6, 1.0);
	float v = smoothstep(0.3, 1.0, length(d));
	COLOR = vec4(tint.rgb, (0.04 + v * edge) * tint.a);
}
"""

var _player: Player
var _me: int = 0  ## your Combat id
var _left: float = 0.0  ## s until the respawn is due
## A respawn this far off (s) has no countdown: the mode brings you back (Scrapyard: when the wave
## is cleared), and the screen goes once you are alive again.
const NO_COUNTDOWN_S: float = 1000.0
var _seen_dead: bool = false  ## the player was dead since this death was shown
var _shown: bool = false
var _strength: float = 0.0  ## 0 gone .. 1 fully shown
var _vignette: ColorRect
var _killer: Label
var _health: Label
var _health_bar: ProgressBar
var _timer: Label
var _hint: Label


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_vignette = ColorRect.new()
	_vignette.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_vignette.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var sh := Shader.new()
	sh.code = SHADER_CODE
	var m := ShaderMaterial.new()
	m.shader = sh
	_vignette.material = m
	add_child(_vignette)
	var panel := PanelContainer.new()  # a glass panel behind the text, the menus' style
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var bg := StyleBoxFlat.new()
	bg.bg_color = GameTheme.PANEL
	bg.border_color = GameTheme.LINE
	bg.set_border_width_all(1)
	bg.set_corner_radius_all(GameTheme.RADIUS)
	bg.content_margin_left = 22
	bg.content_margin_right = 22
	bg.content_margin_top = 12
	bg.content_margin_bottom = 14
	panel.add_theme_stylebox_override(&"panel", bg)
	panel.set_anchors_preset(Control.PRESET_CENTER)
	panel.anchor_top = 0.66  # under the crosshair, clear of the ability bar
	panel.anchor_bottom = 0.66
	panel.grow_horizontal = Control.GROW_DIRECTION_BOTH
	panel.grow_vertical = Control.GROW_DIRECTION_BOTH
	add_child(panel)
	var box := VBoxContainer.new()
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.alignment = BoxContainer.ALIGNMENT_CENTER
	box.add_theme_constant_override(&"separation", 4)
	panel.add_child(box)
	_timer = _label(box, 20, GameTheme.ACCENT)  # on top
	var gap := Control.new()
	gap.custom_minimum_size.y = 4
	gap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.add_child(gap)
	_killer = _label(box, 22, GameTheme.TEXT)
	_killer.theme_type_variation = &"HeaderLabel"
	_health = _label(box, 16, GameTheme.TEXT)
	_health_bar = ProgressBar.new()
	_health_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_health_bar.show_percentage = false
	_health_bar.custom_minimum_size = Vector2(200, 6)
	_health_bar.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	var fill := StyleBoxFlat.new()
	fill.bg_color = GameTheme.RED
	fill.set_corner_radius_all(3)
	var back := StyleBoxFlat.new()
	back.bg_color = Color(0, 0, 0, 0.55)
	back.set_corner_radius_all(3)
	_health_bar.add_theme_stylebox_override(&"fill", fill)
	_health_bar.add_theme_stylebox_override(&"background", back)
	box.add_child(_health_bar)
	_hint = _label(box, 14, GameTheme.MUTED)
	visible = false


func _label(box: VBoxContainer, font_size: int, color: Color) -> Label:
	var l := Label.new()
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_font_size_override(&"font_size", font_size)
	l.add_theme_color_override(&"font_color", color)
	l.add_theme_constant_override(&"outline_size", 4)
	l.add_theme_color_override(&"font_outline_color", Color(0, 0, 0, 0.85))
	box.add_child(l)
	return l


func bind(p: Player, me: int, combat: Combat) -> void:
	_player = p
	_me = me
	_shown = false
	_strength = 0.0
	visible = false
	if combat != null and not combat.died.is_connected(_on_died):
		combat.died.connect(_on_died)


func killer_text() -> String:
	return _killer.text


func health_text() -> String:
	return _health.text


func timer_text() -> String:
	return _timer.text


func hint_text() -> String:
	return _hint.text


func vignette_color() -> Color:
	return RED


func _on_died(info: Dictionary) -> void:
	if int(info.get("victim", 0)) != _me:
		return
	var killer: int = int(info.get("killer", 0))
	var weapon: String = str(info.get("weapon", ""))
	var head: bool = bool(info.get("head", false))
	if killer == _me:
		_killer.text = "You killed yourself"
	elif ScrapyardMatch.robot_name(weapon) != "":
		_killer.text = "Killed by a %s" % ScrapyardMatch.robot_name(weapon)
	elif killer <= 0:
		_killer.text = "You died"
	else:
		_killer.text = "Killed by %s" % PlayerNames.display_name(killer)
		if weapon != "":
			_killer.text += " with the %s" % Weapons.display_name(weapon)
		if head:
			_killer.text += " (headshot)"
	var hp: float = float(info.get("killer_hp", -1.0))
	var max_hp: float = float(info.get("killer_max", -1.0))
	var has_hp: bool = killer > 0 and killer != _me and hp >= 0.0 and max_hp > 0.0
	_health.text = "They had %d / %d health" % [ceili(hp), ceili(max_hp)] if has_hp else ""
	_health.visible = has_hp
	_health_bar.visible = has_hp
	if has_hp:
		_health_bar.max_value = max_hp
		_health_bar.value = hp
	_left = maxf(float(info.get("respawn", 0.0)), 0.0)
	_seen_dead = false
	_shown = true
	_refresh()
	visible = true


func _refresh() -> void:
	if _left >= NO_COUNTDOWN_S:
		_timer.text = "Back when the wave is cleared"
	else:
		_timer.text = "Respawn in %.1f" % _left if _left > 0.0 else "Respawning..."
	var key: String = GameSettings.binding_text(&"loadout")
	_hint.text = "Press %s to change your loadout" % key if key != "(none)" else "Bind Loadout in Settings to change your loadout"


func _process(delta: float) -> void:
	if _shown:
		_left = maxf(_left - delta, 0.0)
		var alive: bool = _player != null and is_instance_valid(_player) and _player.life.alive
		_seen_dead = _seen_dead or not alive
		if alive and (_left <= 0.0 or (_left >= NO_COUNTDOWN_S and _seen_dead)):
			_shown = false
		else:
			_refresh()
	_strength = move_toward(_strength, 1.0 if _shown else 0.0, delta / FADE_TIME)
	visible = _strength > 0.0
	modulate.a = _strength
	if visible:
		(_vignette.material as ShaderMaterial).set_shader_parameter(&"tint", RED)
		(_vignette.material as ShaderMaterial).set_shader_parameter(&"edge", EDGE_ALPHA)
