class_name ScrapyardRules
extends MatchRules
## Combat's rules in Scrapyard (docs/decisions/2026-12-07-scrapyard-mode.md): everyone is on one
## team (no damage to teammates), and a dead player stays out until the wave ends:
## ScrapyardMatch brings them back with Combat.round_reset in the break.

## Longer than any wave: the break's round_reset revives the dead first.
const OUT_UNTIL_BREAK_S: float = 100000.0


func respawn_time(_victim: int) -> float:
	return OUT_UNTIL_BREAK_S


func team_of(_id: int) -> int:
	return 0
