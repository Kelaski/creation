class_name PauseMenu
extends Control
## Esc over a running match: Resume, Settings, Leave match, Quit game, and in dev builds Kill
## yourself. The match never pauses (it is online); Main stops the local player's input while this
## is open. The host confirms Leave and Quit first, since either ends the match for everyone.

signal resume_pressed
signal settings_pressed
signal self_kill_pressed
signal leave_confirmed
signal quit_confirmed

const HOST_WARNING: String = "You are the host: leaving ends the match for everyone."

## Set by Main: whether Leave and Quit need confirming.
var is_host: bool = false

var _pending: Signal

@onready var _resume: Button = %Resume
@onready var _settings: Button = %Settings
@onready var _leave: Button = %Leave
@onready var _quit: Button = %Quit
@onready var _confirm: ConfirmationDialog = %Confirm


func _ready() -> void:
	MenuFrame.attach(self, [$Dim as Control], &"size_main_menu")
	_resume.pressed.connect(resume_pressed.emit)
	_settings.pressed.connect(settings_pressed.emit)
	_leave.pressed.connect(_ask.bind(leave_confirmed, "Leave match"))
	_quit.pressed.connect(_ask.bind(quit_confirmed, "Quit game"))
	_confirm.confirmed.connect(_on_confirmed)
	if DevBalance.enabled():
		_add_self_kill()
	_resume.grab_focus.call_deferred()


## Dev builds only, so it is built here: a live build's menu has no such node.
func _add_self_kill() -> void:
	var b := Button.new()
	b.name = &"SelfKill"
	b.text = "Kill yourself (dev)"
	b.pressed.connect(self_kill_pressed.emit)
	_settings.add_sibling(b)


func _ask(sig: Signal, what: String) -> void:
	if not is_host:
		sig.emit()
		return
	_pending = sig
	_confirm.title = what
	_confirm.dialog_text = HOST_WARNING
	_confirm.ok_button_text = what
	_confirm.popup_centered()


func _on_confirmed() -> void:
	if not _pending.is_null():
		var sig: Signal = _pending
		_pending = Signal()
		sig.emit()
