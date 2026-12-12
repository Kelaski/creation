class_name ScrapyardLevel
extends Resource
## One of Scrapyard's difficulty levels (docs/decisions/2026-12-12-scrapyard-training.md): mostly how
## smart the robots are (their tactics), plus a modest change to their damage and health. Their
## speeds and the rev-up warning are the same on every level. The host picks it in the lobby; it
## stays for the whole run.

## Easiest first, as the lobby shows them.
const IDS: Array[String] = ["easy", "normal", "hard", "nightmare"]
const DEFAULT: String = "normal"
const DIR: String = "res://modes/scrapyard/levels/"

@export var id: String = DEFAULT
## Robots' damage and health, times this.
@export var damage: float = 1.0
@export var health: float = 1.0
## Runners sneak up and sidestep from this wave on.
@export var tricks_from: int = 3
## Robots alive at once, at most.
@export var alive_cap: int = 24
@export var tactics: RobotTactics = RobotTactics.new()


static func valid(level: String) -> bool:
	return level in IDS


## The level called `level` (DEFAULT for one that doesn't exist).
static func of(level: String) -> ScrapyardLevel:
	return load(DIR + (level if valid(level) else DEFAULT) + ".tres") as ScrapyardLevel
