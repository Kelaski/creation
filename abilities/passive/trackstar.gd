@tool
class_name TrackstarAbility
extends Ability
## Faster movement. (TagRush's faster reloads come back with weapons.)

@export var speed: float = 1.25


func describe() -> String:
	return "+%.0f%% move speed." % ((speed - 1.0) * 100.0)


func speed_mult(_motor: Motor) -> float:
	return speed
