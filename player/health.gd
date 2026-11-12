class_name Health
extends Node
## A player's hp as the host has it. Never rewound and never predicted: only Combat's event
## handlers (host events, on every game) call apply(). HUD and effects listen to `changed`.

signal changed(hp: float, max_hp: float)

@export var max_hp: float = Weapons.DEFAULT_MAX_HP

var hp: float = Weapons.DEFAULT_MAX_HP


func _ready() -> void:
	hp = max_hp


## Takes the host's values (only Combat's event handlers call this).
func apply(new_hp: float, new_max_hp: float) -> void:
	hp = new_hp
	max_hp = new_max_hp
	changed.emit(hp, max_hp)
