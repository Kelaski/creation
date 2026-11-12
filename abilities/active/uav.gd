@tool
class_name UavAbility
extends Ability
## Pulses that reveal enemies to your team. Ported from TagRush (scripts/addons/uav.gd). The
## pulses are timed in the user's rewound state (AbilitySlots.uav_left / uav_next), each one counted
## in uav_pulse_count; the host's simulation of the user is what sends them (CombatTeam), to the
## user's team. The cooldown starts after the last pulse.

@export var pulses: int = 5
## How fast each pulse's ring grows.
@export var pulse_speed: float = 9.0
## Time between pulses.
@export var pulse_interval: float = 1.5
## A pulse stops growing at this radius.
@export var max_radius: float = 60.0
## How long the last pulse's outlines stay.
@export var last_linger: float = 1.5


func describe() -> String:
	return "%d pulses reveal enemies to your team. %.0fs cooldown." % [pulses, cd]


func is_support() -> bool:
	return true


func use(slots: AbilitySlots, _motor: Motor) -> bool:
	if slots.uav_left > 0:
		return false
	slots.uav_left = pulses
	slots.uav_next = 0.0
	return true


## A pulse every pulse_interval (the first on use), then the cooldown starts.
func tick(slots: AbilitySlots, _motor: Motor, _input: PlayerInput, delta: float) -> void:
	if slots.uav_left <= 0:
		return
	slots.uav_next -= delta
	if slots.uav_next > 0.0:
		return
	slots.uav_left -= 1
	slots.uav_next = pulse_interval
	slots.uav_pulse_count += 1
	if slots.uav_left == 0:
		slots.active_cd = cd
