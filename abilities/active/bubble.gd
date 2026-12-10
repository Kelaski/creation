@tool
class_name BubbleAbility
extends Ability
## A shield that soaks hits before your health and stops pushes, for a while. The cooldown starts
## when it ends or breaks. Only the time left (AbilitySlots.bubble_t) is rewound state; the
## shield's health is the host's (Combat), and a break reaches bubble_t as a tick-stamped request
## (AbilitySlots.request_bubble_break).

@export var time: float = 4.0
@export var health: float = 50.0


func describe() -> String:
	return "%.0fs, %.0f HP shield that stops pushes. %.0fs cooldown." % [time, health, cd]


func use(slots: AbilitySlots, _motor: Motor) -> bool:
	if slots.bubble_t > 0.0:
		return false
	slots.bubble_t = time
	return true


func cools_after(slots: AbilitySlots) -> bool:
	return slots.bubble_t > 0.0


func duration_fraction(slots: AbilitySlots) -> float:
	return 1.0 - slots.bubble_t / time if slots.bubble_t > 0.0 and time > 0.0 else -1.0


func tick(slots: AbilitySlots, _motor: Motor, _input: PlayerInput, delta: float) -> void:
	if slots.bubble_t <= 0.0:
		return
	slots.bubble_t -= delta
	if slots.bubble_t <= 0.0:
		slots.bubble_t = 0.0
		slots.start_cooldown()
