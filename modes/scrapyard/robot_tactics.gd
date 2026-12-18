class_name RobotTactics
extends Resource
## The numbers behind Scrapyard's robot behavior (docs/decisions/2026-12-07-scrapyard-mode.md,
## "Smarter robots"). Starting estimates, to be tuned from playtests.

## name -> [lowest, highest] the trainer (tools/bots/train_scrapyard.py) may set. Left out on purpose:
## the robots' speeds (sneaking, sprinting, sidestepping) and rev_s, the warning players get.
const BOUNDS: Dictionary[String, Array] = {
	"hold_s": [1.0, 6.0], "hurt_memory_s": [0.5, 6.0], "closer_ratio": [0.3, 0.8], "closer_by": [3.0, 12.0],
	"give_up_s": [6.0, 20.0], "avoid_s": [4.0, 20.0], "sneak_max_s": [10.0, 35.0], "rev_range": [6.0, 10.0],
	"caught_range": [2.0, 6.0], "sprint_s": [2.5, 5.0], "view_half_deg": [45.0, 80.0], "seen_cost": [2.0, 20.0],
	"round_ring": [10.0, 24.0], "plan_s": [0.75, 3.0], "ring_range": [3.0, 10.0], "dodge_range": [7.0, 16.0],
	"dodge_s": [0.2, 0.4], "dodge_wait_s": [2.0, 4.0], "wall_detour": [0.0, 30.0], "pounce_drop": [1.0, 5.0],
}

@export_group("Choosing a player")
## After taking a new player, a robot keeps them at least this long (s), whoever hurts it or comes near.
@export var hold_s: float = 3.0
## A hit from another player is remembered this long (s) while the robot can't switch yet.
@export var hurt_memory_s: float = 3.0
## Another player is "much closer" at this share of the distance to the robot's own player, and at
## least this much nearer (m).
@export var closer_ratio: float = 0.5
@export var closer_by: float = 6.0
## A player it gets no nearer to (by nearer_by m) for this long (s), while out of fight_range (m), is
## out of reach: it takes another and leaves that one alone for avoid_s.
@export var give_up_s: float = 12.0
@export var nearer_by: float = 1.0
@export var fight_range: float = 3.0
@export var avoid_s: float = 10.0

@export_group("Sneaking up")
## A sneaking runner goes this fast (m/s), for this long at most (s): then it revs up anyway.
@export var sneak_speed: float = 4.5
@export var sneak_max_s: float = 25.0
## It revs up out of view and this near (m), or in view once this near: there it is caught anyway.
@export var rev_range: float = 8.0
@export var caught_range: float = 4.0
## Standing still to rev up takes this long (s); then it sprints at this many times its speed for
## this long (s).
@export var rev_s: float = 0.8
@export var sprint_times: float = 1.25
@export var sprint_s: float = 4.0
## "In view" is within this many degrees of where the player looks, with nothing between.
@export var view_half_deg: float = 60.0
## A meter walked in view counts as this many more when it picks its way (fewer from far off), which
## may lead round the player this far out (m); it thinks again this often (s).
@export var seen_cost: float = 10.0
@export var round_ring: float = 16.0
@export var plan_s: float = 1.5

@export_group("Surrounding and sidestepping")
## Robots within this distance (m) of their player spread out round them.
@export var ring_range: float = 6.0
## A runner shot from at least this far (m) jumps aside for this long (s) at this speed (m/s), then
## not again for dodge_wait_s.
@export var dodge_range: float = 10.0
@export var dodge_s: float = 0.3
@export var dodge_speed: float = 9.0
@export var dodge_wait_s: float = 2.5

@export_group("Climbing and dropping")
## A robot takes a wall facing its own way when that costs at most this much more (m walked), so a
## group comes over several edges.
@export var wall_detour: float = 12.0
## Falling at least this far (m) towards a player below, a robot steers at them all the way down.
@export var pounce_drop: float = 2.0


## These with the values of `over` (name -> number) put in, each kept inside its bounds.
func with_values(over: Dictionary) -> RobotTactics:
	var out: RobotTactics = duplicate() as RobotTactics
	for key: String in over:
		if BOUNDS.has(key):
			out.set(key, clampf(float(over[key]), float(BOUNDS[key][0]), float(BOUNDS[key][1])))
	return out
