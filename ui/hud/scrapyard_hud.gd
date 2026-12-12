class_name ScrapyardHud
extends CanvasLayer
## Scrapyard's top-of-screen bar (docs/decisions/2026-12-07-scrapyard-mode.md): the wave, robots
## left in it or the break's countdown to the next, and at the run's end the wave reached against
## this computer's best (ScrapyardBest, saved here). Children are built in code.

const BANNER_S: float = 2.5  ## s a wave's banner stays up

var wave_label: Label
var status: Label
## The big banner mid-screen as a wave starts or is cleared.
var banner: Label
## The last sound this bar played (tests).
var last_sound: String = ""
var _banner_left: float = 0.0

var _match: ScrapyardMatch
var _break_end: float = 0.0  ## local time (s) the break ends, as last told


func _init() -> void:
	layer = 5
	var box: VBoxContainer = VBoxContainer.new()
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	box.offset_top = 64.0
	box.grow_horizontal = Control.GROW_DIRECTION_BOTH
	box.add_theme_constant_override("separation", 0)
	add_child(box)
	wave_label = _label(28, box, GameTheme.ACCENT)
	status = _label(16, box, GameTheme.TEXT)
	var mid: CenterContainer = CenterContainer.new()
	mid.mouse_filter = Control.MOUSE_FILTER_IGNORE
	mid.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mid.offset_bottom = -220.0  # above the crosshair
	add_child(mid)
	banner = _label(64, mid, GameTheme.ACCENT)
	banner.add_theme_constant_override("outline_size", 12)
	banner.visible = false
	visible = false


## Follows `m` (null: hidden).
func bind(m: ScrapyardMatch) -> void:
	_match = m
	if m == null:
		visible = false
		return
	m.phase_changed.connect(_on_phase_changed)
	m.robots_left_changed.connect(func(_left: int) -> void: refresh())
	m.run_over.connect(_on_run_over)
	_on_phase_changed(m.phase, m.wave)


func refresh() -> void:
	if _match == null:
		return
	match _match.phase:
		ScrapyardMatch.Phase.IDLE:
			visible = false
		ScrapyardMatch.Phase.BREAK:
			visible = true
			wave_label.text = "GET READY: %s" % _match.level.id.to_upper() if _match.wave == 0 else "WAVE %d CLEARED" % _match.wave
			var key: String = GameSettings.binding_text(&"loadout")
			status.text = "Wave %d in %d" % [_match.wave + 1, ceili(maxf(_break_end - _now(), 0.0))] 				+ ("   ·   %s: change loadout" % key if key != "(none)" else "")
		ScrapyardMatch.Phase.WAVE:
			visible = true
			wave_label.text = "WAVE %d" % _match.wave
			var left: int = _match.robots_left()
			status.text = "%d robot%s left" % [left, "" if left == 1 else "s"]


func _process(delta: float) -> void:
	if visible and _match != null and _match.phase == ScrapyardMatch.Phase.BREAK:
		refresh()
	if banner.visible:
		_banner_left -= delta
		banner.modulate.a = clampf(_banner_left / 0.5, 0.0, 1.0)
		banner.visible = _banner_left > 0.0


func _on_phase_changed(phase: int, wave: int) -> void:
	_break_end = _now() + _match.break_left()
	refresh()
	if phase == ScrapyardMatch.Phase.WAVE:
		_show_banner("WAVE %d" % wave, "wave_start")
	elif phase == ScrapyardMatch.Phase.BREAK and wave > 0:
		_show_banner("WAVE %d CLEARED" % wave, "wave_clear")


func _show_banner(text: String, sound: String) -> void:
	banner.text = text
	banner.modulate.a = 1.0
	banner.visible = true
	_banner_left = BANNER_S
	last_sound = sound
	Sfx.play(sound)


## The run ended: the wave reached, and whether it beats this computer's best (saved now).
func _on_run_over(wave: int, _kills: Dictionary) -> void:
	var before: int = ScrapyardBest.best(_match.level.id)
	var record: bool = ScrapyardBest.record(wave, _match.level.id)
	visible = true
	wave_label.text = "REACHED WAVE %d (%s)" % [wave, _match.level.id.to_upper()]
	status.text = "New best!" if record else ("Best: wave %d" % before if before > 0 else "")


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0


func _label(font_size: int, parent: Control, color: Color) -> Label:
	var l: Label = Label.new()
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.add_theme_font_size_override("font_size", font_size)
	l.add_theme_constant_override("outline_size", 6)
	l.add_theme_color_override("font_outline_color", Color.BLACK)
	l.add_theme_color_override("font_color", color)
	parent.add_child(l)
	return l
