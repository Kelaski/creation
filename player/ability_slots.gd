class_name AbilitySlots
extends Node
## The player's equipped abilities: one active (used with the Use Ability key) and one passive.
## Motor asks it for multipliers and jump hooks; passives answer those, as in TagRush. All the
## ability state that changes in a match is here, so netfox can save and rewind it.

## Ability state netfox saves and rewinds (paths relative to this node).
const STATE_PROPS: PackedStringArray = [
	"active_cd", "active_time", "active_use_count", "rocket_armed",
]

@export var active: Ability
@export var passive: Ability

# --- State (rewound by netfox)
var active_cd: float = 0.0  ## cooldown left on the active ability
var active_time: float = 0.0  ## time left on a running active ability
var active_use_count: int = 0  ## event counter: the active ability was used
var rocket_armed: bool = false  ## Rocket Jump: the next jump launches you


## Back to nothing running and nothing cooling down (spawning, tests).
func reset_state() -> void:
	active_cd = 0.0
	active_time = 0.0
	active_use_count = 0
	rocket_armed = false


## Runs every tick between Motor.begin_tick and Motor.finish_tick.
func tick(input: PlayerInput, motor: Motor, delta: float) -> void:
	active_cd = maxf(0.0, active_cd - delta)
	active_time = maxf(0.0, active_time - delta)
	if active != null:
		if input.ability_pressed and not active.switch_off(self, motor) and active_cd <= 0.0:
			if active.use(self, motor):
				active_use_count += 1
		active.tick(self, motor, input, delta)
	if passive != null:
		passive.tick(self, motor, input, delta)


func speed_mult(motor: Motor) -> float:
	return passive.speed_mult(motor) if passive else 1.0


func gravity_mult() -> float:
	return passive.gravity_mult() if passive else 1.0


func air_accel_mult() -> float:
	return passive.air_accel_mult() if passive else 1.0


func air_strafe_mult() -> float:
	return passive.air_strafe_mult() if passive else 1.0


func speed_cap_bonus() -> float:
	return passive.speed_cap_bonus() if passive else 0.0


func extra_wall_jumps() -> int:
	return passive.extra_wall_jumps() if passive else 0


## Upward speed for a jump: v normally; an armed Rocket Jump launches higher.
func jump_speed(v: float, motor: Motor) -> float:
	return active.jump_speed(v, self, motor) if active else v


## A jump pressed in the air with no wall or coyote time: true if an ability used it (Double Jump).
func try_air_jump(motor: Motor) -> bool:
	return passive.try_air_jump(self, motor) if passive else false


## The body's collision mask this tick (Phantom changes it).
func collision_mask_now() -> int:
	return Motor.MASK_FULL
