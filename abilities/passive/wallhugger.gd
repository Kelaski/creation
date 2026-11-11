@tool
class_name WallhuggerAbility
extends Ability
## More wall jumps before wall-jump fatigue sets in.

@export var extra_jumps: int = 3


func describe() -> String:
	return "%d more wall jumps before gravity pulls harder." % extra_jumps


func extra_wall_jumps() -> int:
	return extra_jumps
