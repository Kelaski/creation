class_name AbilitySlots
extends Node
## The player's equipped abilities. Motor asks it for the multipliers and jump hooks below;
## until abilities are equipped, every hook returns the neutral value.

## Ability state netfox saves and rewinds (paths relative to this node).
const STATE_PROPS: PackedStringArray = []


## Runs every tick between Motor.begin_tick and Motor.finish_tick.
func tick(_input: PlayerInput, _motor: Motor, _delta: float) -> void:
	pass


func speed_mult(_motor: Motor) -> float:
	return 1.0


func gravity_mult() -> float:
	return 1.0


func air_accel_mult() -> float:
	return 1.0


func air_strafe_mult() -> float:
	return 1.0


func speed_cap_bonus() -> float:
	return 0.0


func extra_wall_jumps() -> int:
	return 0


## Upward speed for a jump: v normally; an armed rocket jump launches higher.
func jump_speed(v: float, _motor: Motor) -> float:
	return v


## A jump pressed in the air with no wall or coyote time: true if an ability used it (double jump).
func try_air_jump(_motor: Motor) -> bool:
	return false


## The body's collision mask this tick (Phantom changes it).
func collision_mask_now() -> int:
	return Motor.MASK_FULL
