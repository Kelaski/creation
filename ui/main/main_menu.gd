class_name MainMenu
extends Control
## The first screen: Host, Browse, Settings and Quit, and the last error (or why Steam isn't available).
## Host and Browse need Steam; Main enables them when NetSession.steam.available().

signal host_pressed
## Host with the game served from a separate process on this PC (docs/decisions/2026-12-02-local-server.md).
signal host_server_pressed
signal browse_pressed
signal settings_pressed

@onready var _host: Button = %Host
@onready var _host_server: Button = %HostServer
@onready var _browse: Button = %Browse
@onready var _settings: Button = %Settings
@onready var _quit: Button = %Quit
@onready var _status: Label = %Status


func _ready() -> void:
	_host.pressed.connect(host_pressed.emit)
	_host_server.pressed.connect(host_server_pressed.emit)
	_browse.pressed.connect(browse_pressed.emit)
	_settings.pressed.connect(settings_pressed.emit)
	_quit.pressed.connect(_on_quit_pressed)
	set_steam_available(false)


## Host and Browse are only on offer when Steam is up.
func set_steam_available(available: bool) -> void:
	_host.disabled = not available
	_host_server.disabled = not available
	_browse.disabled = not available


func show_message(text: String) -> void:
	_status.text = text


func _on_quit_pressed() -> void:
	get_tree().quit()
