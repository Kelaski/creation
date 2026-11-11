@tool
class_name MoonwalkerAbility
extends Ability
## Less gravity and more air control.

@export var gravity: float = 0.7
@export var air: float = 1.2


func describe() -> String:
	return "%.0f%% less gravity, %.0f%% more air control." % [(1.0 - gravity) * 100.0, (air - 1.0) * 100.0]


func gravity_mult() -> float:
	return gravity


func air_accel_mult() -> float:
	return air


func air_strafe_mult() -> float:
	return air
