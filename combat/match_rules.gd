class_name MatchRules
extends RefCounted
## What a game mode decides about combat: respawn times, what a kill does, and who is on which
## team. Combat asks these on the host. Free-for-all is FfaRules; tag modes come later.


## Seconds a player waits after dying.
func respawn_time(_victim: int) -> float:
	return 6.0


## A kill happened (killer == victim for a self-kill).
func on_kill(_victim: int, _killer: int) -> void:
	pass


## The team a player is on. Players on the same team never damage each other.
func team_of(id: int) -> int:
	return id
