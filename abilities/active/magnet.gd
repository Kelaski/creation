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


func use(slots: AbilitySlots, motor: Motor) -> bool:
	var me := motor.body() as Player
	var mate: Player = _aimed_teammate(me, motor)
	if mate == null:
		return false
	slots.active_cd = cd
	if me.multiplayer.is_server():
		var ahead: Vector3 = Basis(Vector3.UP, me.rotation.y) * Vector3.FORWARD * stop_distance
		var key: String = "%s@%d" % [me.name, slots.current_tick]
		mate.slots.request_pull(key, slots.current_tick, me.global_position + ahead, pull_time)
		NetworkRollback.mutate(mate)
	return true


## The teammate nearest your crosshair, in sight and within reach, or null.
func _aimed_teammate(me: Player, motor: Motor) -> Player:
	var best: Player = null
	var best_angle: float = deg_to_rad(aim_cone)
	var eye: Vector3 = motor.eye_position()
	var aim: Vector3 = motor.aim_dir()
	for node: Node in me.get_tree().get_nodes_in_group(Player.GROUP):
		var p := node as Player
		if p == null or p == me or p.team != me.team:
			continue
		var to: Vector3 = p.global_position + Vector3(0, 1.1, 0) - eye
		var angle: float = aim.angle_to(to)
		if to.length() <= reach and angle < best_angle and not motor.probe().ray_hits(eye, to):
			best = p
			best_angle = angle
	return best
