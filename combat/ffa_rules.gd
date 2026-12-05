class_name FfaRules
extends MatchRules
## Free-for-all: everyone on their own team (team = peer id), 3 s respawns, kills do nothing
## more. With teams = 2 (--teams=2) players alternate between teams 0 and 1 in the order they
## are first asked about (on the host: the order they join).
## A lobby match has an FfaMatch (`ffa_match`): it runs the countdown, the clock and the kill target
## from MatchScores' counts, and says when damage counts. The flag path has none, and counts here.

const RESPAWN_TIME: float = 3.0  ## docs/decisions/2026-12-03-ffa-match-flow.md (tag keeps TagRush's 6 s)

## 0: free-for-all. 2: two teams.
var teams: int = 0
## Kills that win the match. 0: no end (the flag path).
var kill_target: int = 0
## Kills so far, by peer id (self-kills don't count).
var kills: Dictionary[int, int] = {}
## The match that decides the end and when damage counts; null on the flag path.
var ffa_match: FfaMatch

var _over: bool = false  ## match_over went out
var _order: Dictionary[int, int] = {}  ## peer id -> join index (teams = 2)


func respawn_time(_victim: int) -> float:
	return RESPAWN_TIME


## A kill by someone else counts for the killer; the one who reaches kill_target wins, once.
func on_kill(victim: int, killer: int) -> void:
	if ffa_match != null and ffa_match.active:
		return  # the match counts (MatchScores -> FfaMatch)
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


## False during the start countdown (and once the match is over).
func combat_live() -> bool:
	return ffa_match == null or ffa_match.is_live()


func team_of(id: int) -> int:
	if teams != 2:
		return id
	if not _order.has(id):
		_order[id] = _order.size()
	return _order[id] % 2


## Joining is the first time a player is asked about, so join order decides (as before).
func assign_team(id: int) -> int:
	return team_of(id)
