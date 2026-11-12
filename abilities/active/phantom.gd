@tool
class_name PhantomAbility
extends Ability
## Phase through walls for a while; double-tap crouch while phasing to drop through a floor.
## Ending inside something keeps you phased until you're out. The cooldown starts when it ends.
## While stuck (phase_stuck) the host's Combat hurts you, stuck_dps doubling every second
## (TagRush _tick_phantom_stuck).

@export var time: float = 3.0
## Damage a second while stuck inside something after the phase (doubles every second stuck).
@export var stuck_dps: float = 10.0


func describe() -> String:
	return "Phase through walls for %.0fs. %.0fs cooldown." % [time, cd]


func use(slots: AbilitySlots, _motor: Motor) -> bool:
	slots.phasing = time
	slots.phase_stuck = false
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
		slots.phase_stuck = true
	else:
		slots.phasing = 0.0
		slots.phase_stuck = false
		slots.active_cd = cd
