@tool
class_name CooldownKillAbility
extends Ability
## A kill makes your active ability ready again. A kill while it's still running (Bubble, Hider,
## UAV, Interlink) takes part of the cooldown that follows off instead. (TagRush's Cooldown Kill addon.)

## Fraction taken off that cooldown. More kills during the same use add nothing.
@export var running_cut: float = 1.0 / 3.0


func describe() -> String:
	return "Kills reset your active ability's cooldown. A kill while it's running cuts the next one by 1/3."


func on_kill(slots: AbilitySlots, _input: PlayerInput) -> void:
	var a: Ability = slots.active
	if a == null:
		return
	if a.cools_after(slots):
		slots.cooldown_cut = running_cut
	elif a is HiderAbility and slots.shot_reveal_t > 0.0:  # the shot that broke Hider got this kill
		slots.active_cd = minf(slots.active_cd, a.cd * (1.0 - running_cut))
	else:
		slots.active_cd = 0.0
