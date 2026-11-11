@tool
class_name DoubleJumpAbility
extends Ability
## Jump again in the air: all your horizontal speed turns the way the camera faces.

@export var speed: float = 7.0


func describe() -> String:
	return "Jump again in the air, turning your speed the way you look."


func try_air_jump(_slots: AbilitySlots, motor: Motor) -> bool:
	if not motor.dj_ready:
		return false
	motor.dj_ready = false
	var yaw: float = motor.body().rotation.y
	motor.hvel = Basis(Vector3.UP, yaw) * Vector3.FORWARD * motor.hvel.length()
	motor.body().velocity.y = motor.launch(speed, Motor.JumpKind.DOUBLE)
	return true
