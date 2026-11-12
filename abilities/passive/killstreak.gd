@tool
class_name KillstreakAbility
extends Ability
## Kills stack speed and reload speed, at the price of slower health regen. (TagRush's Killstreak
## addon; the stack count is AbilitySlots.streak, which netfox rewinds.)

## Added to your speed per kill (0.04 = 4%).
@export var speed: float = 0.04
## Taken off your reload time per kill (0.05 = 5%).
@export var reload: float = 0.05
## Added to the delay before health regen per kill.
@export var regen_delay_per_kill: float = 1.0
## Kills past this many add nothing.
@export var max_stacks: int = 5


func describe() -> String:
	return "Kills give speed and faster reloads, but slower health regen. Resets on death."


func speed_mult(motor: Motor) -> float:
	return 1.0 + motor.slots.streak * speed


func reload_mult(slots: AbilitySlots, _weapon_id: String) -> float:
	return maxf(0.1, 1.0 - slots.streak * reload)


func on_kill(slots: AbilitySlots, _input: PlayerInput) -> void:
	slots.streak = mini(slots.streak + 1, max_stacks)


## Kills this life (the host's count) delay health regen.
func regen_delay(kills: int) -> float:
	return kills * regen_delay_per_kill
