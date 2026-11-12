@tool
class_name CooldownKillAbility
extends Ability
## Kills cool down your active ability. (TagRush's Cooldown Kill addon.)

## Taken off your active ability's cooldown per kill.
@export var per_kill: float = 5.0


func describe() -> String:
	return "Kills take %.0fs off your active cooldown." % per_kill


func on_kill(slots: AbilitySlots, _input: PlayerInput) -> void:
	slots.active_cd = maxf(0.0, slots.active_cd - per_kill)
