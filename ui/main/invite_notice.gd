class_name InviteNotice
extends CanvasLayer
## A friend's lobby invite, shown inside the game: a small card in the top right corner, over
## every menu and over a match, with Join and Dismiss. It goes away by itself after SHOW_S.
## Over a match the mouse is captured, so the card says to press Esc (the pause menu frees the
## mouse; the card stays on top of it). Main owns one and joins the lobby on accepted.
## docs/decisions/2026-12-08-lobby-invites.md

signal accepted(lobby_id: int)
## Join pressed on a party invite (`lobby_id`: the party's lobby).
signal party_accepted(lobby_id: int)

const SHOW_S: float = 30.0
const MARGIN: float = 18.0
const WIDTH: float = 320.0
const UNKNOWN: String = "A friend"
const HINT_CAPTURED: String = "Press Esc to answer"

var _lobby_id: int = 0
var _to_party: bool = false
var _title: Label
var _left: float = 0.0

var _card: PanelContainer
var _text: Label
var _hint: Label


func _init() -> void:
	name = &"InviteNotice"
	layer = 50  # above the menus and the pause menu
	_card = PanelContainer.new()
	_card.add_theme_stylebox_override(&"panel", GameTheme.box(GameTheme.BG, GameTheme.ACCENT, 1, 14))
	_card.custom_minimum_size.x = WIDTH
	_card.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	_card.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_card.offset_right = -MARGIN
	_card.offset_left = -MARGIN - WIDTH
	_card.offset_top = MARGIN
	add_child(_card)
	var box := VBoxContainer.new()
	box.add_theme_constant_override(&"separation", 8)
	_card.add_child(box)
	_title = Label.new()
	_title.text = "LOBBY INVITE"
	_title.add_theme_font_override(&"font", GameTheme.FONT_BOLD)
	_title.add_theme_font_size_override(&"font_size", 13)
	_title.add_theme_color_override(&"font_color", GameTheme.ACCENT)
	box.add_child(_title)
	_text = Label.new()
	_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_text.add_theme_font_override(&"font", GameTheme.FONT_SEMIBOLD)
	box.add_child(_text)
	_hint = Label.new()
	_hint.text = HINT_CAPTURED
	_hint.theme_type_variation = &"MutedLabel"
	_hint.add_theme_font_size_override(&"font_size", 13)
	box.add_child(_hint)
	var buttons := HBoxContainer.new()
	buttons.add_theme_constant_override(&"separation", 8)
	box.add_child(buttons)
	var join := Button.new()
	join.text = "Join"
	join.theme_type_variation = &"AccentButton"
	join.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	join.pressed.connect(accept)
	buttons.add_child(join)
	var no := Button.new()
	no.text = "Dismiss"
	no.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	no.pressed.connect(dismiss)
	buttons.add_child(no)
	_card.hide()
	set_process(false)


func _process(delta: float) -> void:
	_hint.visible = Input.mouse_mode == Input.MOUSE_MODE_CAPTURED
	advance(delta)


## Shows an invite to this lobby (a newer invite replaces the one showing).
## `to_party`: an invite to a party, not a game lobby.
func show_invite(lobby_id: int, from_name: String, to_party: bool = false) -> void:
	_lobby_id = lobby_id
	_to_party = to_party
	_left = SHOW_S
	_title.text = "PARTY INVITE" if to_party else "LOBBY INVITE"
	_text.text = "%s invited you to their %s." % [from_name if from_name != "" else UNKNOWN, "party" if to_party else "lobby"]
	_hint.visible = Input.mouse_mode == Input.MOUSE_MODE_CAPTURED
	_card.show()
	set_process(true)


func showing() -> bool:
	return _card.visible


func text() -> String:
	return _text.text


## Time passing while an invite shows (also what _process calls).
func advance(delta: float) -> void:
	if not _card.visible:
		return
	_left -= delta
	if _left <= 0.0:
		dismiss()


func accept() -> void:
	var id: int = _lobby_id
	dismiss()
	if id != 0 and _to_party:
		party_accepted.emit(id)
	elif id != 0:
		accepted.emit(id)


func dismiss() -> void:
	_lobby_id = 0
	_card.hide()
	set_process(false)
