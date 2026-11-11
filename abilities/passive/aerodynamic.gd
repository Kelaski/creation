@tool
class_name AerodynamicAbility
extends Ability
## Much more air control.

@export var air: float = 1.5
@export var strafe: float = 1.6


func describe() -> String:
	return "Much more air control."


func air_accel_mult() -> float:
	return air


func air_strafe_mult() -> float:
	return strafe
