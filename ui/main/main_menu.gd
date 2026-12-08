class_name MainMenu
extends Control
## The first screen: Quick play, Host, Browse, Settings, Banned players and Quit, and the last error (or why
## Steam isn't available).
## Host and Browse need Steam; Main enables them when NetSession.steam.available().

signal host_pressed
signal quick_play_pressed(mode: String)
signal browse_pressed
signal settings_pressed

@onready var _host: Button = %Host
@onready var _browse: Button = %Browse
@onready var _settings: Button = %Settings
@onready var _quit: Button = %Quit
@onready var _status: Label = %Status

var _quick: Button  ## "Quick play", above Host (made here, in Host's style)
var _quick_ui: QuickPlayPanel  ## its mode picker, made on first use
var _bans: Button  ## "Banned players", under Settings (made here, in Settings' style)
var _bans_ui: BannedPlayers  ## the ban list, made on first use


func _ready() -> void:
	_host.pressed.connect(host_pressed.emit)
	_browse.pressed.connect(browse_pressed.emit)
	_settings.pressed.connect(settings_pressed.emit)
	_quit.pressed.connect(_on_quit_pressed)
	_quick = _host.duplicate() as Button
	_quick.name = &"QuickPlay"
	_quick.unique_name_in_owner = false
	_quick.text = "Quick play"
	_host.add_sibling(_quick)
	_host.get_parent().move_child(_quick, _host.get_index())
	_quick.pressed.connect(show_quick_play)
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
	_quick.disabled = not available
	_browse.disabled = not available


func show_message(text: String) -> void:
	_status.text = text


## Opens quick play's mode picker over the menu; its Find a game emits quick_play_pressed.
func show_quick_play() -> QuickPlayPanel:
	if _quick_ui == null:
		_quick_ui = QuickPlayPanel.new()
		add_child(_quick_ui)
		_quick_ui.find_pressed.connect(quick_play_pressed.emit)
	_quick_ui.show()
	return _quick_ui


## Opens this player's ban list over the menu.
func show_bans() -> BannedPlayers:
	if _bans_ui == null:
		_bans_ui = BannedPlayers.new()
		add_child(_bans_ui)
	_bans_ui.show()
	return _bans_ui


func _on_quit_pressed() -> void:
	get_tree().quit()
