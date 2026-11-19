@tool
class_name WarpAbility
extends Ability
## Blink the way you're looking, stopping just short of anything solid (even while phasing), with
## all your speed turned that way. It only moves you, so it's predicted like any other movement.

@export var dist: float = 10.0


func describe() -> String:
	return "Blink %.0fm the way you're looking. %.0fs cooldown." % [dist, cd]


func use_ends_protection() -> bool:
	return true  # TagRush addons/warp.gd


func use(slots: AbilitySlots, motor: Motor) -> bool:
	var body := motor.body()
	var dir: Vector3 = motor.aim_dir()
	if motor.on_floor_now() and dir.y < 0.0:
		dir = Vector3(dir.x, 0.0, dir.z).normalized()  # aiming down on the ground: along it
	var mask: int = body.collision_mask
	body.collision_mask = Motor.MASK_FULL | Motor.L_BORDER  # a blink stops at the border ring too (the motor only holds walking to its circle)
	var hit: KinematicCollision3D = body.move_and_collide(dir * dist, true, 0.05)
	body.collision_mask = mask
	var travel: Vector3 = dir * dist if hit == null else hit.get_travel()
	if travel.length() < 0.5:
		return false  # right up against a wall: nothing happens, no cooldown
	body.global_position += travel
	var speed: float = Vector3(motor.hvel.x, body.velocity.y, motor.hvel.z).length()
	var v: Vector3 = dir * speed
	motor.hvel = Vector3(v.x, 0.0, v.z)
	body.velocity.y = v.y
	if motor.wallrunning:
		motor.end_wallrun()
	motor.mantle_t = 0.0
	slots.end_grapple()
	slots.active_cd = cd
	return true
