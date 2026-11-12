@tool
class_name TrackstarAbility
extends Ability
## Faster movement, reloads and re-chambers. (TagRush's Trackstar addon.)

@export var speed: float = 1.25
## Reload and re-chamber time multiplier (0.65 = 35% faster).
@export var reload: float = 0.65
## The same, for the sniper.
@export var sniper_reload: float = 0.7


func describe() -> String:
	return "+%.0f%% move speed, faster reloads." % ((speed - 1.0) * 100.0)


func speed_mult(_motor: Motor) -> float:
	return speed


func reload_mult(_slots: AbilitySlots, weapon_id: String) -> float:
	return rechamber_mult(weapon_id)


func rechamber_mult(weapon_id: String) -> float:
	return sniper_reload if weapon_id == "sniper" else reload
