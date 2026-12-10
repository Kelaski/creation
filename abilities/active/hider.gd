@tool
class_name HiderAbility
extends Ability
## Nearly invisible for a while; firing ends it. The cooldown starts when it ends. Ported from
## TagRush (scripts/addons/hider.gd). Only the time left (AbilitySlots.invis_t) is state, rewound,
## so every game agrees who is hidden; PlayerVisuals draws them at opacity().

@export var time: float = 15.0
## How visible you are while moving (0.1 = 10% opaque).
@export var moving_opacity: float = 0.1
## How visible you are standing still, crouching or sliding.
@export var still_opacity: float = 0.05

const MOVING_SPEED: float = 0.4  ## m/s across the ground that counts as moving (TagRush F_MOVING)
const MOVING_VSPEED: float = 1.0  ## ...or up and down


func describe() -> String:
	return "%.0fs nearly invisible. Firing ends it. %.0fs cooldown." % [time, cd]


func use(slots: AbilitySlots, _motor: Motor) -> bool:
	if slots.invis_t > 0.0:
		return false
	slots.invis_t = time
	return true


func tick(slots: AbilitySlots, _motor: Motor, _input: PlayerInput, delta: float) -> void:
	if slots.invis_t <= 0.0:
		return
	if slots.invis_t - delta <= 0.0:
		slots.end_invis()  # time's up: the cooldown starts
	else:
		slots.invis_t -= delta


func cools_after(slots: AbilitySlots) -> bool:
	return slots.invis_t > 0.0


func duration_fraction(slots: AbilitySlots) -> float:
	return 1.0 - slots.invis_t / time if slots.invis_t > 0.0 and time > 0.0 else -1.0


## How opaque a hidden player is drawn: moving_opacity while moving (TagRush F_MOVING), still_opacity
## standing still, crouching or sliding.
func opacity(motor: Motor) -> float:
	var v: Vector3 = motor.body().velocity
	var moving: bool = Vector2(v.x, v.z).length() > MOVING_SPEED or absf(v.y) > MOVING_VSPEED
	return moving_opacity if moving and not (motor.crouching or motor.sliding) else still_opacity
