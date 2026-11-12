@tool
class_name MagnetAbility
extends Ability
## Pull a teammate in sight (near your crosshair) to just in front of you. The pull moves another
## player, so only the host asks for it; the teammate's own tick starts it (see
## AbilitySlots.request_pull), which keeps it right when netfox replays either player.

@export var reach: float = 40.0
## How close to your crosshair (degrees) a teammate must be.
@export var aim_cone: float = 8.0
## How long the pull takes.
@export var pull_time: float = 0.5
## Where the teammate stops, this far in front of you.
@export var stop_distance: float = 1.5


func describe() -> String:
	return "Pull a teammate in sight to you. %.0fs cooldown." % cd


func is_support() -> bool:
	return true


func use(slots: AbilitySlots, motor: Motor) -> bool:
	var me := motor.body() as Player
	var mate: Player = Ability.aimed_teammate(me, motor, reach, aim_cone)
	if mate == null or mate.slots.bubble_t > 0.0:
		return false  # nothing pulls a player in a Bubble (TagRush request_magnet's _bubble_up)
	slots.active_cd = cd
	if me.multiplayer.is_server():
		var ahead: Vector3 = Basis(Vector3.UP, me.rotation.y) * Vector3.FORWARD * stop_distance
		var key: String = "%s@%d" % [me.name, slots.current_tick]
		mate.slots.request_pull(key, slots.current_tick, me.global_position + ahead, pull_time)
		NetworkRollback.mutate(mate)
	return true
