@tool
class_name UnstoppableAbility
extends Ability
## A higher global top speed.

@export var cap_bonus: float = 10.0


func describe() -> String:
	return "+%.0f m/s speed cap." % cap_bonus


func speed_cap_bonus() -> float:
	return cap_bonus
