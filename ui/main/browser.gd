class_name BrowserScreen
extends Control
## The lobby browser: this game's open Steam lobbies (host, mode, players, version, status), each
## with a Join button, plus Refresh and Back. Asks for the list when shown.

signal back_pressed
signal join_pressed(lobby_id: int)

const MODE_NAMES: Dictionary[String, String] = {"ffa": "Free for all", "tag": "Tag"}

## Where the list comes from (Main sets NetSession.steam before adding the screen).
var lobbies: SteamLobbies

@onready var _note: Label = %Note
@onready var _list: VBoxContainer = %Lobbies
@onready var _refresh: Button = %Refresh
@onready var _back: Button = %Back


func _ready() -> void:
	_back.pressed.connect(back_pressed.emit)
	_refresh.pressed.connect(refresh)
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


## One row per lobby: [{id, name, version, mode, status, players, max}] (SteamLobbies.listed).
func show_lobbies(found: Array[Dictionary]) -> void:
	if not is_inside_tree():
		return
	_refresh.disabled = false
	for c: Node in _list.get_children():
		_list.remove_child(c)
		c.queue_free()
	_note.text = "Open lobbies" if not found.is_empty() else "No open lobbies found"
	for e: Dictionary in found:
		var row := HBoxContainer.new()
		var info := Label.new()
		var mode: String = e["mode"] as String
		info.text = "%s  ·  %s  ·  %d/%d  ·  %s  ·  %s" % [
			e["name"] as String if e["name"] != "" else "?",
			MODE_NAMES.get(mode, mode),
			e["players"] as int, e["max"] as int,
			e["version"] as String,
			e["status"] as String,
		]
		info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(info)
		var join := Button.new()
		join.text = "Join"
		if (e["version"] as String) != GameVersion.CURRENT:
			join.disabled = true
			join.tooltip_text = "Different game version"
		elif (e["players"] as int) >= (e["max"] as int):
			join.disabled = true
			join.tooltip_text = "The lobby is full"
		join.pressed.connect(join_pressed.emit.bind(e["id"] as int))
		row.add_child(join)
		_list.add_child(row)
