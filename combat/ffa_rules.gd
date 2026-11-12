class_name FfaRules
extends MatchRules
## Free-for-all: everyone on their own team (team = peer id), 6 s respawns, kills do nothing
## more. With teams = 2 (--teams=2) players alternate between teams 0 and 1 in the order they
## are first asked about (on the host: the order they join).

const RESPAWN_TIME: float = 6.0  ## TagRush game_state.gd

## 0: free-for-all. 2: two teams.
var teams: int = 0

var _order: Dictionary[int, int] = {}  ## peer id -> join index (teams = 2)


func respawn_time(_victim: int) -> float:
	return RESPAWN_TIME


func on_kill(_victim: int, _killer: int) -> void:
	pass


func team_of(id: int) -> int:
	if teams != 2:
		return id
	if not _order.has(id):
		_order[id] = _order.size()
	return _order[id] % 2


## Joining is the first time a player is asked about, so join order decides (as before).
func assign_team(id: int) -> int:
	return team_of(id)
