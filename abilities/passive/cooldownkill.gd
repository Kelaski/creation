@tool
class_name CooldownKillAbility
extends Ability
## A kill makes your active ability ready again. If it's still running (Bubble, Hider, UAV,
## Interlink), it ends with no cooldown instead. (TagRush's Cooldown Kill addon.)


func describe() -> String:
	return "Kills reset your active ability's cooldown."


func on_kill(slots: AbilitySlots, _input: PlayerInput) -> void:
	if slots.active != null and slots.active.cools_after(slots):
		slots.skip_cooldown = true
	else:
		slots.active_cd = 0.0
