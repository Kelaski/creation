class_name BannedPlayers
extends Control
## This player's ban list, over the main menu: everyone they banned from the games they host
## (newest first), each with an Unban button. Built in code; reads and changes Lobby.bans.
## docs/decisions/2026-12-08-bans-quickplay-parties.md

const WIDTH: float = 460.0
const LIST_HEIGHT: float = 380.0
const NOBODY: String = "Nobody is banned. Ban a player from the lobby's player list."
const UNKNOWN_NAME: String = "Unknown player"

var _buttons: Dictionary[int, Button] = {}
var _note: Label
var _list: VBoxContainer


func _init() -> void:
	name = &"BannedPlayers"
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
	title.text = "BANNED PLAYERS"
	title.add_theme_font_override(&"font", GameTheme.FONT_BOLD)
	title.add_theme_font_size_override(&"font_size", 24)
	box.add_child(title)
	_note = Label.new()
	_note.theme_type_variation = &"MutedLabel"
	_note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.add_child(_note)
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size.y = LIST_HEIGHT
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	box.add_child(scroll)
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_list.add_theme_constant_override(&"separation", 6)
	scroll.add_child(_list)
	var buttons := HBoxContainer.new()
	buttons.alignment = BoxContainer.ALIGNMENT_END
	box.add_child(buttons)
	var close_button := Button.new()
	close_button.text = "Close"
	close_button.pressed.connect(close)
	buttons.add_child(close_button)


func _ready() -> void:
	Lobby.bans.changed.connect(refresh)
	refresh()


func _exit_tree() -> void:
	if Lobby.bans.changed.is_connected(refresh):
		Lobby.bans.changed.disconnect(refresh)


func _unhandled_input(event: InputEvent) -> void:
	if visible and event.is_action_pressed(&"ui_cancel"):
		close()
		get_viewport().set_input_as_handled()


func close() -> void:
	hide()


func row_count() -> int:
	return _buttons.size()


func note() -> String:
	return _note.text


## A banned player's Unban button (null when they are not listed).
func unban_button(steam_id: int) -> Button:
	return _buttons.get(steam_id) as Button


## One row per banned player, from Lobby.bans.
func refresh() -> void:
	for c: Node in _list.get_children():
		_list.remove_child(c)
		c.queue_free()
	_buttons.clear()
	var entries: Array[Dictionary] = Lobby.bans.entries()
	_note.text = NOBODY if entries.is_empty() else "%d banned from the games you host" % entries.size()
	for e: Dictionary in entries:
		var id: int = e["id"] as int
		var card := PanelContainer.new()
		card.add_theme_stylebox_override(&"panel", GameTheme.box(GameTheme.SURFACE, GameTheme.LINE, 0, 10, 12, 6))
		var row := HBoxContainer.new()
		row.add_theme_constant_override(&"separation", 12)
		card.add_child(row)
		var who := Label.new()
		who.text = e["name"] as String if e["name"] != "" else UNKNOWN_NAME
		who.clip_text = true
		who.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		who.add_theme_font_override(&"font", GameTheme.FONT_SEMIBOLD)
		row.add_child(who)
		var b := Button.new()
		b.text = "Unban"
		b.custom_minimum_size.x = 100
		b.pressed.connect(Lobby.unban.bind(id))
		row.add_child(b)
		_buttons[id] = b
		_list.add_child(card)
