class_name TagRules
extends MatchRules
## Tag mode's answers to Combat's questions: two teams filled evenly, respawn times that depend
## on who carries the tag, damage only in a round's live phases, and respawn points near the
## runner or your team. The round itself is TagMatch's; this forwards to it.

var _match: TagMatch
var _teams: Dictionary[int, int] = {}  ## peer id -> team (0 or 1)


func _init(m: TagMatch) -> void:
	_match = m


func respawn_time(victim: int) -> float:
	return _match.state.respawn_time(team_of(victim))


func on_kill(victim: int, killer: int) -> void:
	_match.on_kill(victim, killer)


func team_of(id: int) -> int:
	return _teams.get(id, 0)


func combat_live() -> bool:
	return _match.state.is_live()


## A respawn point from TagSpawns while a match is on; otherwise null (Combat picks).
func spawn_point(id: int) -> Variant:
	if not _match.active:
		return null
	return _match.respawn_point(id)


## Host: a joiner goes to the smaller team, to team 0 if they are level.
func assign_team(id: int) -> int:
	if _teams.has(id):
		return _teams[id]
	var sizes: Array[int] = [0, 0]
	for team: int in _teams.values():
		if team == 0 or team == 1:
			sizes[team] += 1
	var pick: int = 1 if sizes[1] < sizes[0] else 0
	_teams[id] = pick
	return pick


func note_team(id: int, team: int) -> void:
	_teams[id] = team


func forget(id: int) -> void:
	_teams.erase(id)
