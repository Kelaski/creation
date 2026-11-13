class_name EndScreen
extends Control
## The end of a match: the winner's text and a countdown to the lobby.

@onready var _winner: Label = %Winner
@onready var _countdown: Label = %Countdown

var _left: float = 0.0


func _ready() -> void:
	_refresh_countdown()


func _process(delta: float) -> void:
	_left = maxf(0.0, _left - delta)
	_refresh_countdown()


## The result text and the seconds until everyone goes back to the lobby.
func show_result(text: String, seconds: float) -> void:
	_winner.text = text
	_left = seconds
	_refresh_countdown()


func text() -> String:
	return _winner.text


func _refresh_countdown() -> void:
	_countdown.text = "Back to lobby in %d" % ceili(_left)
