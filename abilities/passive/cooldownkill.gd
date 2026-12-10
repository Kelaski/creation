@tool
class_name CooldownKillAbility
extends Ability
## A kill makes your active ability ready again. (TagRush's Cooldown Kill addon.)


func describe() -> String:
	return "Kills reset your active ability's cooldown."


func on_kill(slots: AbilitySlots, _input: PlayerInput) -> void:
	slots.active_cd = 0.0
