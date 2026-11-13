class_name ConnectingScreen
extends Control
## Shown while a join is in progress.

signal cancel_pressed

@onready var _cancel: Button = %Cancel


func _ready() -> void:
	_cancel.pressed.connect(cancel_pressed.emit)
