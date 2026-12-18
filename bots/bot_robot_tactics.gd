class_name BotRobotTactics
extends Resource
## How a bot fights Scrapyard's robots (docs/decisions/2026-12-12-scrapyard-training.md): robots
## only hit up close, so it is all about distance: who to shoot first, how far to keep, when to turn
## and run. Trained by tools/bots/train_scrapyard.py; like BotTactics, every number stays inside its
## bounds and none is a human limit (those are BotSkill).

## name -> [lowest, highest] the trainer may set.
const BOUNDS: Dictionary[String, Array] = {
	"range_ar": [5.0, 24.0], "range_shotgun": [3.0, 10.0], "range_sniper": [8.0, 35.0], "range_gl": [6.0, 22.0],
	"stick": [0.0, 8.0], "angle_weight": [0.02, 0.4], "weak_first": [0.0, 10.0], "heavy_later": [-6.0, 12.0],
	"look_ahead": [2.0, 7.0], "robot_lead": [0.0, 1.0], "danger_weight": [2.0, 40.0], "range_weight": [0.1, 3.0], "keep_weight": [0.0, 2.0],
	"wall_cost": [0.5, 8.0], "mate_weight": [0.0, 2.0], "mate_far": [6.0, 25.0],
	"crowd_range": [3.0, 10.0], "crowd_count": [1.5, 6.5], "run_hp": [0.0, 0.8], "safe_range": [7.0, 20.0],
	"run_min": [10.0, 35.0], "escape_range": [2.0, 7.0], "jump_range": [1.5, 5.0],
	"bat_back_off": [0.0, 1.0],
}

@export_group("Ranges (m)")
@export var range_ar: float = 12.0
@export var range_shotgun: float = 5.0
@export var range_sniper: float = 18.0
@export var range_gl: float = 12.0

@export_group("Who to shoot")
## The nearest robot first; the one being shot counts as this much nearer (m).
@export var stick: float = 3.0
## Meters that each degree off the crosshair counts as.
@export var angle_weight: float = 0.08
## A robot nearly down counts as up to this much nearer (m); a heavy as this much further.
@export var weak_first: float = 3.0
@export var heavy_later: float = 3.0

@export_group("Footwork")
## It weighs the ways to step this far ahead (m): away from robots, near its range, on its way
## still, with room, and by its teammates.
@export var look_ahead: float = 4.0
## Robots are taken as this far on along their way (s).
@export var robot_lead: float = 0.4
@export var danger_weight: float = 12.0
@export var range_weight: float = 0.8
@export var keep_weight: float = 0.5
@export var wall_cost: float = 3.0
@export var mate_weight: float = 0.3
@export var mate_far: float = 14.0

@export_group("Running")
## With this many robots this close (m), or any under run_hp of its health, it turns and runs
## until the nearest is safe_range off, to a place at least run_min away (m).
@export var crowd_range: float = 5.0
@export var crowd_count: float = 3.0
@export var run_hp: float = 0.35
@export var safe_range: float = 11.0
@export var run_min: float = 18.0
## A robot this near (m) is worth an escape ability, or a hop.
@export var escape_range: float = 4.0
@export var jump_range: float = 2.5
## How much a bat bot backs away between swings (0: stays on them).
@export var bat_back_off: float = 0.6


## The range `weapon_id` wants from robots (m).
func want_range(weapon_id: String) -> float:
	match weapon_id:
		"ar":
			return range_ar
		"shotgun":
			return range_shotgun
		"sniper":
			return range_sniper
		"gl":
			return range_gl
	return 1.5


## These with the values of `over` (name -> number) put in, each kept inside its bounds.
func with_values(over: Dictionary) -> BotRobotTactics:
	var out: BotRobotTactics = duplicate() as BotRobotTactics
	for key: String in over:
		if BOUNDS.has(key):
			out.set(key, clampf(float(over[key]), float(BOUNDS[key][0]), float(BOUNDS[key][1])))
	return out
