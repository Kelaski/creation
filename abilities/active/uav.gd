@tool
class_name UavAbility
extends Ability
## Shows every enemy through walls for `duration` seconds (keter's rework, 2026-12-10:
## docs/decisions/2026-12-10-playtest-tweaks.md). The time left is the user's rewound state
## (AbilitySlots.uav_t); each game draws the highlight itself (UavScan) while a UAV of its own
## player's team runs, so nothing about the highlight is in rollback. The cooldown starts when it
## ends.

## Seconds the enemies stay highlighted.
@export var duration: float = 5.0


func describe() -> String:
	return "Shows every enemy through walls for %.0fs. %.0fs cooldown." % [duration, cd]


func is_support() -> bool:
	return true


func use(slots: AbilitySlots, _motor: Motor) -> bool:
	if slots.uav_t > 0.0:
		return false
	slots.uav_t = duration
	slots.uav_pulse_count += 1  # the HUD's one wave out of the slot
	return true


func cools_after(slots: AbilitySlots) -> bool:
	return slots.uav_t > 0.0


## Fills over the reveal; the cooldown starts when it is full.
func duration_fraction(slots: AbilitySlots) -> float:
	if slots.uav_t <= 0.0:
		return -1.0
	if duration <= 0.0:
		return 0.0
	return clampf(1.0 - slots.uav_t / duration, 0.0, 1.0)


func tick(slots: AbilitySlots, _motor: Motor, _input: PlayerInput, delta: float) -> void:
	if slots.uav_t <= 0.0:
		return
	slots.uav_t -= delta
	if slots.uav_t <= 0.0:
		slots.uav_t = 0.0
		slots.start_cooldown()
