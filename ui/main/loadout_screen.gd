class_name LoadoutScreen
extends Control
## The in-match loadout screen (B while dead; docs/decisions/2026-12-03-loadout-screen.md): the
## lobby's LoadoutPicker over a dimmed match, and Done. Main opens and closes it, sends the picks to
## the host and holds the player's respawn while it is open. Built in code, styled like the pause menu.

signal loadout_changed(weapon: String, active: String, passive: String)
signal done_pressed

const PICKER_SCENE: PackedScene = preload("res://ui/lobby/loadout_picker.tscn")
const NOTE: String = "Your picks start your next life. You respawn when you close this (B, Esc or Done)."

var _picker: LoadoutPicker
var _done: Button


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var dim := ColorRect.new()
	dim.color = Color(GameTheme.DARK, 0.6)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(center)
	var panel := PanelContainer.new()
	center.add_child(panel)
	var box := VBoxContainer.new()
	box.custom_minimum_size = Vector2(640, 0)
	box.add_theme_constant_override(&"separation", 10)
	panel.add_child(box)
	var title := Label.new()
	title.text = "Loadout"
	title.theme_type_variation = &"HeaderLabel"
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	box.add_child(title)
	var note := Label.new()
	note.text = NOTE
	note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	note.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	note.modulate = Color(1, 1, 1, 0.75)
	box.add_child(note)
	_picker = PICKER_SCENE.instantiate() as LoadoutPicker
	box.add_child(_picker)
	_picker.loadout_changed.connect(loadout_changed.emit)
	_done = Button.new()
	_done.name = "Done"
	_done.text = "Done"
	box.add_child(_done)
	_done.pressed.connect(done_pressed.emit)
	_done.grab_focus.call_deferred()


func picker() -> LoadoutPicker:
	return _picker


## Shows this loadout as chosen.
func select(weapon: String, active: String, passive: String) -> void:
	_picker.select(weapon, active, passive)
