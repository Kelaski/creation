class_name BrowserScreen
extends Control
## The lobby browser: this game's open Steam lobbies (host, mode, players, version, status), each
## with a Join button, plus Refresh and Back. Asks for the list when shown.

signal back_pressed
signal join_pressed(lobby_id: int)

const MODE_NAMES: Dictionary[String, String] = {"ffa": "Free for all", "tag": "Tag", "scrapyard": "Scrapyard"}
## Host, mode, players, version, status: the list's columns (the header row in the scene matches).
const COLUMN_WIDTHS: Array[float] = [200.0, 110.0, 80.0, 90.0, 100.0]
const COLUMN_NAMES: PackedStringArray = ["HOST", "MODE", "PLAYERS", "VERSION", "STATUS", ""]  ## the last over Join

## Where the list comes from (Main sets NetSession.steam before adding the screen).
var lobbies: SteamLobbies

@onready var _note: Label = %Note
@onready var _list: VBoxContainer = %Lobbies
@onready var _refresh: Button = %Refresh
@onready var _back: Button = %Back
@onready var _columns: HBoxContainer = %Columns


func _ready() -> void:
	MenuFrame.attach(self, [$Backdrop as Control], &"size_main_menu")  # its size; ultrawide: the middle 16:9
	_back.pressed.connect(back_pressed.emit)
	_refresh.pressed.connect(refresh)
	for i: int in COLUMN_NAMES.size():
		var l := Label.new()
		l.text = COLUMN_NAMES[i]
		l.theme_type_variation = &"MutedLabel"
		l.add_theme_font_size_override(&"font_size", 13)
		l.custom_minimum_size.x = COLUMN_WIDTHS[i] if i < COLUMN_WIDTHS.size() else 100.0
		if i == 0:
			l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_columns.add_child(l)
	if lobbies != null:
		lobbies.listed.connect(show_lobbies)
	refresh()


func _exit_tree() -> void:
	if lobbies != null and lobbies.listed.is_connected(show_lobbies):
		lobbies.listed.disconnect(show_lobbies)


## Asks Steam for the list again.
func refresh() -> void:
	_note.text = "Looking for lobbies..."
	_refresh.disabled = true
	if lobbies != null:
		lobbies.list()
	else:
		var none: Array[Dictionary] = []
		show_lobbies(none)


func row_count() -> int:
	return _list.get_child_count()


## One row per lobby: [{id, name, version, mode, status, players, max, friend}]
## (SteamLobbies.listed); `friend` (optional) marks a lobby one of our Steam friends is in.
func show_lobbies(found: Array[Dictionary]) -> void:
	if not is_inside_tree():
		return
	found = SteamLobbies.without_hosts(found, Lobby.bans.ids())  # a banned player's own lobbies stay hidden
	_refresh.disabled = false
	for c: Node in _list.get_children():
		_list.remove_child(c)
		c.queue_free()
	_note.text = "%d open" % found.size() if not found.is_empty() else "No open lobbies found"
	for e: Dictionary in found:
		var card := PanelContainer.new()
		card.add_theme_stylebox_override(&"panel", GameTheme.box(GameTheme.SURFACE, GameTheme.LINE, 0, 10, 12, 6))
		var row := HBoxContainer.new()
		row.add_theme_constant_override(&"separation", 12)
		card.add_child(row)
		var mode: String = e["mode"] as String
		var cells: Array = [
			[e["name"] as String if e["name"] != "" else "?", COLUMN_WIDTHS[0]],
			[MODE_NAMES.get(mode, mode), COLUMN_WIDTHS[1]],
			["%d / %d" % [e["players"] as int, e["max"] as int], COLUMN_WIDTHS[2]],
			[e["version"] as String, COLUMN_WIDTHS[3]],
			[(e["status"] as String).capitalize(), COLUMN_WIDTHS[4]],
		]
		for i: int in cells.size():
			var l := Label.new()
			l.text = str(cells[i][0])
			l.clip_text = true
			l.custom_minimum_size.x = float(cells[i][1])
			if i == 0:
				l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
				l.add_theme_font_override(&"font", GameTheme.FONT_SEMIBOLD)
			else:
				l.theme_type_variation = &"MutedLabel"
			row.add_child(l)
			if i == 0 and e.get("friend", false) as bool:
				row.add_child(_friend_tag())
		var join := Button.new()
		join.text = "Join"
		join.custom_minimum_size.x = 100
		join.theme_type_variation = &"AccentButton"
		if (e["version"] as String) != GameVersion.current():
			join.disabled = true
			join.tooltip_text = "Different game version"
		elif (e["players"] as int) >= (e["max"] as int):
			join.disabled = true
			join.tooltip_text = "The lobby is full"
		join.pressed.connect(join_pressed.emit.bind(e["id"] as int))
		row.add_child(join)
		_list.add_child(card)


## The mark on a lobby one of our Steam friends is in.
func _friend_tag() -> Label:
	var l := Label.new()
	l.name = &"FriendTag"
	l.text = "FRIEND"
	l.add_theme_font_size_override(&"font_size", 12)
	l.add_theme_font_override(&"font", GameTheme.FONT_SEMIBOLD)
	l.add_theme_color_override(&"font_color", GameTheme.ACCENT)
	return l
