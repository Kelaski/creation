@tool
class_name InterlinkAbility
extends Ability
## Link to a teammate near your crosshair: while linked, however far apart, damage and healing are
## halved and shared and a death takes you both (both then wait respawn_time). The link lasts
## `time` seconds (AbilitySlots.active_time, rewound); press again to unlink sooner. The cooldown
## starts whenever the link breaks. Ported from TagRush
## (scripts/addons/interlink.gd, game_addons.gd request_link / _unlink). The link itself is the
## host's (CombatTeam); the user's rewound state only knows it asked (AbilitySlots.link_on), and
## the host's refusals and breaks reach it as tick-stamped requests (request_link_break).
## Free-for-all has no teammates, so it can't be used there.

## How long a link lasts.
@export var time: float = 24.0
## How far away you can aim at a teammate to link.
@export var pick_reach: float = 40.0
## How close to your crosshair (degrees) a teammate must be.
@export var aim_cone: float = 8.0
## Respawn time for both of you after a shared death.
@export var respawn_time: float = 10.0


func describe() -> String:
	return "Link to a teammate for %.0fs: you share damage and healing, and if one of you dies, you both do. %.0fs cooldown." % [time, cd]


func is_support() -> bool:
	return true


func use(slots: AbilitySlots, motor: Motor) -> bool:
	if slots.link_on:
		return false
	var me := motor.body() as Player
	var mate: Player = Ability.aimed_teammate(me, motor, pick_reach, aim_cone)
	if mate == null:
		return false
	slots.link_on = true
	slots.active_time = time
	if me.multiplayer.is_server():
		slots.host_request.emit(&"link", mate, slots.current_tick)
	return true


func cools_after(slots: AbilitySlots) -> bool:
	return slots.link_on


func duration_fraction(slots: AbilitySlots) -> float:
	return 1.0 - slots.active_time / time if slots.link_on and time > 0.0 else -1.0


## The time limit (the slots have already counted active_time down this tick).
func tick(slots: AbilitySlots, motor: Motor, _input: PlayerInput, _delta: float) -> void:
	if slots.link_on and slots.active_time <= 0.0:
		switch_off(slots, motor)


func switch_off(slots: AbilitySlots, motor: Motor) -> bool:
	if not slots.link_on:
		return false
	slots.link_on = false
	slots.active_time = 0.0
	slots.start_cooldown()
	var me := motor.body() as Player
	if me.multiplayer.is_server():
		slots.host_request.emit(&"unlink", null, slots.current_tick)
	return true
