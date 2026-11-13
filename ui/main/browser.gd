class_name BrowserScreen
extends Control
## The lobby browser (a placeholder until the Steam lobby list exists).

signal back_pressed

@onready var _back: Button = %Back


func _ready() -> void:
	_back.pressed.connect(back_pressed.emit)
