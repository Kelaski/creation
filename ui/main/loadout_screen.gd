class_name LoadoutScreen
extends Control
## The in-match loadout screen (B while dead; docs/decisions/2026-12-03-loadout-screen.md): the
## lobby's LoadoutPicker over a dimmed match, and Done. Main opens and closes it, sends the picks to
## the host and holds the player's respawn while it is open. Built in code: a panel with the title and Done on top.

signal loadout_changed(weapon: String, active: String, passive: String)
signal done_pressed

const PICKER_SCENE: PackedScene = preload("res://ui/lobby/loadout_picker.tscn")
const NOTE: String = "Your picks start your next life. You respawn when you close this (B, Esc or Done)."

var _picker: LoadoutPicker
var _done: Button


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var dim := ColorRect.new()
	dim.color = Color(GameTheme.BG, 0.72)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(center)
	var panel := PanelContainer.new()
	center.add_child(panel)
	var box := VBoxContainer.new()
	box.custom_minimum_size = Vector2(680, 0)
	box.add_theme_constant_override(&"separation", 10)
	panel.add_child(box)
	var head := HBoxContainer.new()
	box.add_child(head)
	var title := Label.new()
	title.text = "LOADOUT"
	title.theme_type_variation = &"HeaderLabel"
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(title)
	_done = Button.new()
	_done.name = "Done"
	_done.text = "Done"
	_done.theme_type_variation = &"AccentButton"
	_done.custom_minimum_size.x = 140
	_done.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	head.add_child(_done)
	_done.pressed.connect(done_pressed.emit)
	var note := Label.new()
	note.text = NOTE
	note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	note.theme_type_variation = &"MutedLabel"
	box.add_child(note)
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.custom_minimum_size.y = 360
	box.add_child(scroll)
	_picker = PICKER_SCENE.instantiate() as LoadoutPicker
	_picker.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(_picker)
	_picker.loadout_changed.connect(loadout_changed.emit)
	_done.grab_focus.call_deferred()
	MenuFrame.attach(self, [dim as Control], &"size_loadout")  # Interface > Sizes


func picker() -> LoadoutPicker:
	return _picker


## Shows this loadout as chosen.
func select(weapon: String, active: String, passive: String) -> void:
	_picker.select(weapon, active, passive)
