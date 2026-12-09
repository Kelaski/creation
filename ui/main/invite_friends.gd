class_name InviteFriends
extends Control
## The game's own invite screen, over the lobby room: our online Steam friends (those already in
## the game first), each with their Steam avatar (a colored letter until it arrives, or off Steam)
## and an Invite button, plus Refresh and Close. Built in code; the lobby room fills it from
## SteamLobbies.friends() and sends the invites.
## docs/decisions/2026-12-08-lobby-invites.md

signal invite_pressed(steam_id: int)
signal refresh_pressed

## A friend can be invited again this long after an invite: the same time their invite card shows.
const COOLDOWN_S: float = InviteNotice.SHOW_S
const WIDTH: float = 460.0
const LIST_HEIGHT: float = 380.0
const NO_FRIENDS: String = "No friends online right now."
const AVATAR_SIZE: Vector2 = Vector2(32, 32)

## Steam's pictures (Avatars.for_steam); null: letters only.
var avatars: Avatars:
	set(value):
		if avatars != null and avatars.loaded.is_connected(_on_avatar_loaded):
			avatars.loaded.disconnect(_on_avatar_loaded)
		avatars = value
		if avatars != null:
			avatars.loaded.connect(_on_avatar_loaded)

var _cooldown: Dictionary[int, float] = {}  ## invited friend -> seconds until they can be invited again
var _buttons: Dictionary[int, Button] = {}
var _pictures: Dictionary[int, TextureRect] = {}
var _letters: Dictionary[int, Label] = {}

var _note: Label
var _list: VBoxContainer


func _init() -> void:
	name = &"InviteFriends"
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
	title.text = "INVITE FRIENDS"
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
	buttons.add_theme_constant_override(&"separation", 8)
	box.add_child(buttons)
	var refresh := Button.new()
	refresh.text = "Refresh"
	refresh.pressed.connect(refresh_pressed.emit)
	buttons.add_child(refresh)
	var close_button := Button.new()
	close_button.text = "Close"
	close_button.pressed.connect(close)
	buttons.add_child(close_button)


func _process(delta: float) -> void:
	advance(delta)


## Time passing (also what _process calls): counts the cooldowns down and refreshes the buttons.
func advance(delta: float) -> void:
	for id: int in _cooldown.keys():
		_cooldown[id] -= delta
		if _cooldown[id] <= 0.0:
			_cooldown.erase(id)
		if _buttons.has(id):
			_mark(_buttons[id], id)
	set_process(not _cooldown.is_empty())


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


## A friend's Invite button (null when they are not listed).
func invite_button(steam_id: int) -> Button:
	return _buttons.get(steam_id) as Button


## A friend's avatar picture (hidden while it shows the letter), or null when they are not listed.
func picture_of(steam_id: int) -> TextureRect:
	return _pictures.get(steam_id) as TextureRect


## The letter a friend's row shows without a picture ("" when they are not listed).
func letter_of(steam_id: int) -> String:
	var l: Label = _letters.get(steam_id) as Label
	return l.text if l != null else ""


## One row per friend: [{id, name, in_game}] (SteamLobbies.friends()).
func show_friends(friends: Array[Dictionary]) -> void:
	for c: Node in _list.get_children():
		_list.remove_child(c)
		c.queue_free()
	_buttons.clear()
	_pictures.clear()
	_letters.clear()
	_note.text = NO_FRIENDS if friends.is_empty() else "%d online" % friends.size()
	for f: Dictionary in friends:
		var id: int = f["id"] as int
		var card := PanelContainer.new()
		card.add_theme_stylebox_override(&"panel", GameTheme.box(GameTheme.SURFACE, GameTheme.LINE, 0, 10, 12, 6))
		var row := HBoxContainer.new()
		row.add_theme_constant_override(&"separation", 12)
		card.add_child(row)
		row.add_child(_avatar(id, f["name"] as String))
		var who := Label.new()
		who.text = f["name"] as String
		who.clip_text = true
		who.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		who.add_theme_font_override(&"font", GameTheme.FONT_SEMIBOLD)
		row.add_child(who)
		var status := Label.new()
		var in_game: bool = f["in_game"] as bool
		status.text = "In game" if in_game else "Online"
		if in_game:
			status.add_theme_color_override(&"font_color", GameTheme.GREEN)
		else:
			status.theme_type_variation = &"MutedLabel"
		row.add_child(status)
		var b := Button.new()
		b.custom_minimum_size.x = 100
		b.theme_type_variation = &"AccentButton"
		row.add_child(b)
		_buttons[id] = b
		_mark(b, id)
		b.pressed.connect(_on_invite.bind(id))
		_list.add_child(card)


## A friend's picture: Steam's avatar over a colored tile with their initial (Avatars, as the top
## bar's tiles).
func _avatar(id: int, friend_name: String) -> Control:
	var frame := Control.new()
	frame.custom_minimum_size = AVATAR_SIZE
	frame.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var tile := ColorRect.new()
	tile.color = Avatars.fallback_color(id)
	tile.set_anchors_preset(Control.PRESET_FULL_RECT)
	tile.mouse_filter = Control.MOUSE_FILTER_IGNORE
	frame.add_child(tile)
	var letter := Label.new()
	letter.text = Avatars.initial(friend_name)
	letter.set_anchors_preset(Control.PRESET_FULL_RECT)
	letter.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	letter.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	letter.add_theme_font_override(&"font", GameTheme.FONT_BOLD)
	letter.add_theme_font_size_override(&"font_size", 16)
	letter.mouse_filter = Control.MOUSE_FILTER_IGNORE
	frame.add_child(letter)
	var pic := TextureRect.new()
	pic.set_anchors_preset(Control.PRESET_FULL_RECT)
	pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	frame.add_child(pic)
	_pictures[id] = pic
	_letters[id] = letter
	_set_picture(id, avatars.texture_for(id) if avatars != null else null)
	return frame


func _set_picture(id: int, tex: Texture2D) -> void:
	var pic: TextureRect = _pictures.get(id) as TextureRect
	if pic == null:
		return
	pic.texture = tex
	pic.visible = tex != null


func _on_avatar_loaded(steam_id: int) -> void:
	_set_picture(steam_id, avatars.texture_for(steam_id))


func _on_invite(steam_id: int) -> void:
	_cooldown[steam_id] = COOLDOWN_S
	set_process(true)
	if _buttons.has(steam_id):
		_mark(_buttons[steam_id], steam_id)
	invite_pressed.emit(steam_id)


## An invited friend's button reads "Invited 12s" and stays locked until the cooldown ends.
func _mark(b: Button, steam_id: int) -> void:
	var left: float = _cooldown.get(steam_id, 0.0)
	b.disabled = left > 0.0
	b.text = "Invited %ds" % ceili(left) if left > 0.0 else "Invite"
