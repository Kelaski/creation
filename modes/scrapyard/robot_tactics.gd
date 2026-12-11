class_name RobotTactics
extends Resource
## The numbers behind Scrapyard's robot behavior (docs/decisions/2026-12-07-scrapyard-mode.md,
## "Smarter robots"). Starting estimates, to be tuned from playtests.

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

@export_group("Climbing and dropping")
## A robot takes a wall facing its own way when that costs at most this much more (m walked), so a
## group comes over several edges.
@export var wall_detour: float = 12.0
## Falling at least this far (m) towards a player below, a robot steers at them all the way down.
@export var pounce_drop: float = 2.0
