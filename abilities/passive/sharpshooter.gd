@tool
class_name SharpshooterAbility
extends Ability
## Headshots do more damage.

## Headshot damage multiplier.
@export var mult: float = 1.2


func describe() -> String:
	return "Headshots do %.1fx damage." % mult


func head_mult() -> float:
	return mult
