class_name BotMode
extends RefCounted
## What a game mode asks of a bot beyond fighting (docs/decisions/2026-12-10-lobby-bots.md).
## This base is free-for-all: nothing but hunting and roaming. Tag adds the tag (BotModeTag).
## Host only.


## Where the mode wants this bot when it isn't fighting (Vector3.INF: nowhere, hunt or roam).
func objective(_brain: BotBrain, _now: float) -> Vector3:
	return Vector3.INF


## True when the objective matters more than chasing a lead on an enemy.
func objective_first(_brain: BotBrain) -> bool:
	return false


## True when the bot should keep going for its objective even with an enemy in view (shooting
## as it runs), rather than stop to fight.
func keep_moving(_brain: BotBrain) -> bool:
	return false


## Enemies the mode shows everyone (Tag marks the runner through walls).
func reveal(_brain: BotBrain, _now: float) -> void:
	pass


## An enemy the mode says to shoot first (its id; 0: none).
func priority_enemy(_brain: BotBrain) -> int:
	return 0


## The robots to fight (Scrapyard; none elsewhere).
func robots() -> Array[Robot]:
	return []


## A teammate worth pulling out of trouble with Magnet (or null).
func mate_in_trouble(_brain: BotBrain) -> Player:
	return null
