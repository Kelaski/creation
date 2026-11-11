@tool
class_name RocketJumpAbility
extends Ability
## Arm it with the ability key; your next jump launches you `height` metres up, and the cooldown starts.

@export var height: float = 8.0


func describe() -> String:
	return "Your next jump launches you %.0fm up. %.0fs cooldown." % [height, cd]


func use(slots: AbilitySlots, _motor: Motor) -> bool:
	if slots.rocket_armed:
		return false
	slots.rocket_armed = true
	return true


func jump_speed(v: float, slots: AbilitySlots, motor: Motor) -> float:
	if not slots.rocket_armed:
		return v
	slots.rocket_armed = false
	slots.active_cd = cd
	return maxf(v, sqrt(2.0 * motor.tuning.gravity * motor.gravity_mult() * height))
