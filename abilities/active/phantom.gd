@tool
class_name PhantomAbility
extends Ability
## Phase through walls for a while; double-tap crouch while phasing to drop through a floor.
## Ending inside something keeps you phased until you're out. The cooldown starts when it ends.
## TODO(combat): TagRush hurts you while you're stuck inside something (stuck_dps).

@export var time: float = 3.0


func describe() -> String:
	return "Phase through walls for %.0fs. %.0fs cooldown." % [time, cd]


func use(slots: AbilitySlots, _motor: Motor) -> bool:
	slots.phasing = time
	return true


func switch_off(slots: AbilitySlots, _motor: Motor) -> bool:
	if slots.phasing <= 0.0:
		return false
	slots.phasing = minf(slots.phasing, 0.001)
	return true


func tick(slots: AbilitySlots, motor: Motor, _input: PlayerInput, delta: float) -> void:
	if slots.phasing <= 0.0:
		return
	slots.phasing -= delta
	if slots.phasing > 0.0:
		return
	if motor.probe().overlaps(Motor.L_WALL | Motor.L_DOOR):
		slots.phasing = 0.05  # still inside something: stay phased until clear
	else:
		slots.phasing = 0.0
		slots.active_cd = cd
