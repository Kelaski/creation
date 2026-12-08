class_name MainMenu
extends Control
## The first screen: Host, Browse, Settings, Banned players and Quit, and the last error (or why
## Steam isn't available).
## Host and Browse need Steam; Main enables them when NetSession.steam.available().

signal host_pressed
signal browse_pressed
signal settings_pressed

@onready var _host: Button = %Host
@onready var _browse: Button = %Browse
@onready var _settings: Button = %Settings
@onready var _quit: Button = %Quit
@onready var _status: Label = %Status

var _bans: Button  ## "Banned players", under Settings (made here, in Settings' style)
var _bans_ui: BannedPlayers  ## the ban list, made on first use


func _ready() -> void:
	_host.pressed.connect(host_pressed.emit)
	_browse.pressed.connect(browse_pressed.emit)
	_settings.pressed.connect(settings_pressed.emit)
	_quit.pressed.connect(_on_quit_pressed)
	_bans = _settings.duplicate() as Button
	_bans.name = &"Bans"
	_bans.unique_name_in_owner = false
	_bans.text = "Banned players"
	_settings.add_sibling(_bans)
	_bans.pressed.connect(show_bans)
	set_steam_available(false)


## Host and Browse are only on offer when Steam is up.
func set_steam_available(available: bool) -> void:
	_host.disabled = not available
	_browse.disabled = not available


func show_message(text: String) -> void:
	_status.text = text


## Opens this player's ban list over the menu.
func show_bans() -> BannedPlayers:
	if _bans_ui == null:
		_bans_ui = BannedPlayers.new()
		add_child(_bans_ui)
	_bans_ui.show()
	return _bans_ui


func _on_quit_pressed() -> void:
	get_tree().quit()
