class_name FfaRules
extends MatchRules
## Free-for-all: everyone on their own team (team = peer id), 6 s respawns, kills do nothing
## more. With teams = 2 (--teams=2) players alternate between teams 0 and 1 in the order they
## are first asked about (on the host: the order they join).

const RESPAWN_TIME: float = 6.0  ## TagRush game_state.gd

## 0: free-for-all. 2: two teams.
var teams: int = 0
## Kills that win the match. 0: no end (the flag path).
var kill_target: int = 0
## Kills so far, by peer id (self-kills don't count).
var kills: Dictionary[int, int] = {}

var _over: bool = false  ## match_over went out
var _order: Dictionary[int, int] = {}  ## peer id -> join index (teams = 2)


func respawn_time(_victim: int) -> float:
	return RESPAWN_TIME


## A kill by someone else counts for the killer; the one who reaches kill_target wins, once.
func on_kill(victim: int, killer: int) -> void:
	if kill_target <= 0 or _over or killer == victim:
		return
	kills[killer] = kills.get(killer, 0) + 1
	if kills[killer] >= kill_target:
		_over = true
		match_over.emit(killer)


## Clears the counts for a new match.
func reset() -> void:
	kills.clear()
	_over = false


func team_of(id: int) -> int:
	if teams != 2:
		return id
	if not _order.has(id):
		_order[id] = _order.size()
	return _order[id] % 2


## Joining is the first time a player is asked about, so join order decides (as before).
func assign_team(id: int) -> int:
	return team_of(id)
