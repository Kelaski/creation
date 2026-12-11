@tool
class_name GrappleAbility
extends Ability
## Hold to throw a hook; once it latches you're reeled in and can swing (the rope only shortens).
## Let go of the key (or jump) to let go. Ported from TagRush (player_addons.gd). Its state lives in AbilitySlots.
## The hook also latches onto players (it follows them, and lets go if they die), and the host
## yanks a hooked enemy towards you (Combat, through AbilitySlots.host_request), as in TagRush.

const MASK_AIM: int = Motor.L_FLOOR | Motor.L_WALL | Motor.L_DOOR | Motor.L_SOLID | Motor.L_BORDER | Motor.L_BOUNCE  ## hooks pass the sky barrier
const MASK_HOOK: int = MASK_AIM | Motor.L_PLAYER  ## the flying hook catches players too

@export var reach: float = 27.0
## Cooldown after a throw that hits nothing.
@export var miss_cd: float = 1.0
@export var hook_speed: float = 110.0
## Reel-in acceleration.
@export var pull: float = 42.0
## Air steering on the rope.
@export var steer: float = 14.0
## The most speed the grapple can give you.
@export var max_speed: float = 22.0
## The rope lets go after this long.
@export var max_time: float = 2.5
## Within this distance you pop off the end.
@export var arrive: float = 2.0
## Upward speed at the end, to clear ledges.
@export var end_pop: float = 6.5
## Speed a hooked enemy is pulled towards you.
@export var yank: float = 11.0


func describe() -> String:
	return "Grapple (%.0fm) and swing. %.1fs cooldown." % [reach, cd]


func use_ends_protection() -> bool:
	return true  # TagRush _fire_grapple


func use(slots: AbilitySlots, motor: Motor) -> bool:
	if slots.grapple_state != AbilitySlots.GrappleState.NONE:
		return false
	slots.hook_pos = motor.eye_position()
	slots.hook_dir = motor.aim_dir()
	slots.hook_dist = 0.0
	slots.grapple_state = AbilitySlots.GrappleState.FLYING
	return true


## The hook in the air: its cooldown starts when it latches or misses.
func cools_after(slots: AbilitySlots) -> bool:
	return slots.grapple_state == AbilitySlots.GrappleState.FLYING


## Latched: through the rope's max_time (a flying hook hasn't started it).
func duration_fraction(slots: AbilitySlots) -> float:
	if slots.grapple_state == AbilitySlots.GrappleState.NONE or max_time <= 0.0:
		return -1.0
	if slots.grapple_state != AbilitySlots.GrappleState.ATTACHED:
		return 0.0
	return clampf(1.0 - slots.grapple_t / max_time, 0.0, 1.0)


func tick(slots: AbilitySlots, motor: Motor, input: PlayerInput, delta: float) -> void:
	if slots.grapple_state != AbilitySlots.GrappleState.NONE and not input.ability_held:
		slots.end_grapple()  # held, unlike TagRush: letting go ends it (a flying hook: the miss cooldown)
		return
	if slots.grapple_state == AbilitySlots.GrappleState.FLYING:
		_fly_hook(slots, motor, delta)
	if slots.grapple_state == AbilitySlots.GrappleState.ATTACHED:
		_reel(slots, motor, input, delta)


func _fly_hook(slots: AbilitySlots, motor: Motor, delta: float) -> void:
	var body := motor.body()
	var step: float = minf(hook_speed * delta, reach - slots.hook_dist)
	var from: Vector3 = slots.hook_pos + slots.hook_dir * slots.hook_dist
	var skip: Array[RID] = [body.get_rid()]
	for node: Node in body.get_tree().get_nodes_in_group(Player.GROUP):
		var other := node as Player
		if other != null and not other.life.alive:
			skip.append(other.get_rid())  # the dead don't catch hooks
	var q := PhysicsRayQueryParameters3D.create(from, from + slots.hook_dir * step, MASK_HOOK, skip)
	var r: Dictionary = body.get_world_3d().direct_space_state.intersect_ray(q)
	if not r.is_empty():
		slots.grapple_state = AbilitySlots.GrappleState.ATTACHED
		slots.grapple_point = r.position
		slots.grapple_t = max_time
		slots.start_cooldown()
		slots.rope_len = slots.grapple_point.distance_to(body.global_position + Vector3(0, 1.0, 0))
		var target := r.collider as Player
		slots.grapple_target = 0
		if target != null:
			slots.grapple_target = target.input.get_multiplayer_authority()
			slots.grapple_offset = slots.grapple_point - target.global_position
			if body.multiplayer.is_server():
				slots.host_request.emit(&"yank", target, slots.current_tick)
		return
	slots.hook_dist += step
	if slots.hook_dist >= reach - 0.01:
		# Missed: the hook reels back in and only a short cooldown applies.
		slots.grapple_state = AbilitySlots.GrappleState.NONE
		slots.start_cooldown(miss_cd)


## Reels you towards the hook: writes motor.hvel and the body's vertical speed.
func _reel(slots: AbilitySlots, motor: Motor, input: PlayerInput, delta: float) -> void:
	var body := motor.body()
	slots.grapple_t -= delta
	if slots.grapple_target != 0:
		var target: Player = _player_with_id(body, slots.grapple_target)
		if target == null or not target.life.alive:
			slots.end_grapple()
			return
		slots.grapple_point = target.global_position + slots.grapple_offset
	var chest: Vector3 = body.global_position + Vector3(0, 1.0, 0)
	var to: Vector3 = slots.grapple_point - chest
	var d: float = to.length()
	if input.jump_pressed or slots.grapple_t <= 0.0 or d < 0.1:
		slots.end_grapple()
		return
	var n: Vector3 = to / d
	var v := Vector3(motor.hvel.x, body.velocity.y, motor.hvel.z)
	if d < arrive:
		# Arrived: pop up and over the edge you hooked, keeping your momentum.
		v.y = maxf(v.y, end_pop)
		v += Vector3(n.x, 0.0, n.z) * 2.0
		if v.length() > max_speed:
			v = v.normalized() * max_speed
		body.velocity.y = v.y
		motor.hvel = Vector3(v.x, 0.0, v.z)
		slots.end_grapple()
		return
	# The rope snaps if something solid gets between you and the hook.
	var q := PhysicsRayQueryParameters3D.create(chest, slots.grapple_point - n * 0.35, MASK_AIM, [body.get_rid()])
	if not body.get_world_3d().direct_space_state.intersect_ray(q).is_empty():
		slots.end_grapple()
		return
	if motor.on_floor_now() and v.y < 2.5:
		v.y = 2.5  # unstick from the ground
	v += n * pull * delta
	v += motor.wish_dir() * steer * delta
	# Rope constraint: it only gets shorter, so outward speed is canceled (swing).
	slots.rope_len = minf(slots.rope_len, d)
	if d > slots.rope_len + 0.05:
		var outward: float = -v.dot(n)
		if outward > 0.0:
			v += n * outward
	if v.length() > max_speed:
		v = v.normalized() * max_speed
	body.velocity.y = v.y
	motor.hvel = Vector3(v.x, 0.0, v.z)
	motor.sliding = false
	if motor.wallrunning:
		motor.end_wallrun()


## The player whose input belongs to peer `id`, or null.
static func _player_with_id(from: Node, id: int) -> Player:
	for node: Node in from.get_tree().get_nodes_in_group(Player.GROUP):
		var p := node as Player
		if p != null and p.input.get_multiplayer_authority() == id:
			return p
	return null
