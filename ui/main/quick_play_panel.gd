class_name QuickPlayPanel
extends Control
## Quick play's mode picker, over the main menu: Any mode or one of the lobby's modes, listed out,
## then Find a game. Built in code. docs/decisions/2026-12-08-bans-quickplay-parties.md

signal find_pressed(mode: String)

const WIDTH: float = 420.0
const NOTE: String = "Joins the nearest open game. If there is none, a public lobby opens for you and others can find it."

## The last pick, kept while the game runs.
static var _last: String = QuickPlay.MODE_ANY

var _choices: Dictionary[String, Button] = {}
var _find: Button


func _init() -> void:
	name = &"QuickPlayPanel"
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP  # nothing under it is clickable while it is up
	var dim := ColorRect.new()
	dim.color = Color(0, 0, 0, 0.6)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(dim)
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(center)
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override(&"panel", GameTheme.box(GameTheme.BG, GameTheme.LINE, 1, 18))
	panel.custom_minimum_size.x = WIDTH
	center.add_child(panel)
	var box := VBoxContainer.new()
	box.add_theme_constant_override(&"separation", 10)
	panel.add_child(box)
	var title := Label.new()
	title.text = "QUICK PLAY"
	title.add_theme_font_override(&"font", GameTheme.FONT_BOLD)
	title.add_theme_font_size_override(&"font_size", 24)
	box.add_child(title)
	var note := Label.new()
	note.text = NOTE
	note.theme_type_variation = &"MutedLabel"
	note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.add_child(note)
	var group := ButtonGroup.new()
	for m: String in QuickPlay.choices():
		var b := Button.new()
		b.text = QuickPlay.label(m)
		b.toggle_mode = true
		b.button_group = group
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.pressed.connect(_pick.bind(m))
		box.add_child(b)
		_choices[m] = b
	var buttons := HBoxContainer.new()
	buttons.alignment = BoxContainer.ALIGNMENT_END
	buttons.add_theme_constant_override(&"separation", 8)
	box.add_child(buttons)
	var close_button := Button.new()
	close_button.text = "Close"
	close_button.pressed.connect(close)
	buttons.add_child(close_button)
	_find = Button.new()
	_find.text = "Find a game"
	_find.theme_type_variation = &"AccentButton"
	_find.pressed.connect(_on_find)
	buttons.add_child(_find)
	_pick(_last if _choices.has(_last) else QuickPlay.MODE_ANY)


func _unhandled_input(event: InputEvent) -> void:
	if visible and event.is_action_pressed(&"ui_cancel"):
		close()
		get_viewport().set_input_as_handled()


func close() -> void:
	hide()


func choice_count() -> int:
	return _choices.size()


func choice_button(mode: String) -> Button:
	return _choices.get(mode) as Button


func find_button() -> Button:
	return _find


func picked() -> String:
	return _last


func _pick(mode: String) -> void:
	_last = mode
	for m: String in _choices:
		_choices[m].set_pressed_no_signal(m == mode)


func _on_find() -> void:
	hide()
	find_pressed.emit(_last)
