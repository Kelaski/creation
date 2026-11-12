@tool
class_name JuggernautAbility
extends Ability
## More max health.

@export var hp: float = 25.0


func describe() -> String:
	return "+%.0f max health." % hp


func bonus_hp() -> float:
	return hp
