class_name MatchRules
extends RefCounted
## What a game mode decides about combat: respawn times, what a kill does, and who is on which
## team. Combat asks these on the host. Free-for-all is FfaRules; tag modes come later.


## The match has been won (host only). Free-for-all: `winner` is a peer id. Tag: a team.
signal match_over(winner: int)


## Seconds a player waits after dying.
func respawn_time(_victim: int) -> float:
	return 6.0


## A kill happened (killer == victim for a self-kill).
func on_kill(_victim: int, _killer: int) -> void:
	pass


## The team a player is on. Players on the same team never damage each other.
func team_of(id: int) -> int:
	return id


## False while nobody can be hurt (between rounds, say): Combat deals no damage and holds its
## respawn countdowns. Blast pushes still happen.
func combat_live() -> bool:
	return true


## Where this player respawns: a Vector3, or null to let Combat pick (the spawn farthest from
## enemies).
func spawn_point(_id: int) -> Variant:
	return null


## Host: a player joined; the team they start on.
func assign_team(id: int) -> int:
	return team_of(id)


## Every game: a player's team, as their spawn data gave it.
func note_team(_id: int, _team: int) -> void:
	pass


## A player left.
func forget(_id: int) -> void:
	pass
