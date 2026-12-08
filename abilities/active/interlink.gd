@tool
class_name InterlinkAbility
extends Ability
## Link to a teammate near your crosshair: while you're within `reach` of each other, damage and
## healing are halved and shared; a death takes you both at any distance (both then wait respawn_time). Press
## again to unlink. The cooldown starts whenever the link breaks. Ported from TagRush
## (scripts/addons/interlink.gd, game_addons.gd request_link / _unlink). The link itself is the
## host's (CombatTeam); the user's rewound state only knows it asked (AbilitySlots.link_on), and
## the host's refusals and breaks reach it as tick-stamped requests (request_link_break).
## Free-for-all has no teammates, so it can't be used there.

## Damage and healing are shared while you're this close.
@export var reach: float = 25.0
## How far away you can aim at a teammate to link.
@export var pick_reach: float = 40.0
## How close to your crosshair (degrees) a teammate must be.
@export var aim_cone: float = 8.0
## Respawn time for both of you after a shared death.
@export var respawn_time: float = 10.0


func describe() -> String:
	return "Link to a teammate: within %.0fm you share damage and healing. If one of you dies, you both do. %.0fs cooldown." % [reach, cd]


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
	if me.multiplayer.is_server():
		slots.host_request.emit(&"link", mate, slots.current_tick)
	return true


## A link has no time limit: full while it holds.
func duration_fraction(slots: AbilitySlots) -> float:
	return 1.0 if slots.link_on else -1.0


func switch_off(slots: AbilitySlots, motor: Motor) -> bool:
	if not slots.link_on:
		return false
	slots.link_on = false
	slots.active_cd = cd
	var me := motor.body() as Player
	if me.multiplayer.is_server():
		slots.host_request.emit(&"unlink", null, slots.current_tick)
	return true
