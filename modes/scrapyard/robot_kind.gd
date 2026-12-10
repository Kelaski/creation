class_name RobotKind
extends Resource
## One robot variant's numbers (docs/decisions/2026-12-07-scrapyard-mode.md, "Enemy behavior"):
## standard, heavy (slow and tough) and runner (fast and weak). Tuned from playtests.

@export var id: StringName = &"standard"
@export var max_hp: float = 100.0
## Ground speed (m/s) and wall-climb speed (m/s, a bit slower than the run).
@export var speed: float = 5.0
@export var climb_speed: float = 3.5
## Melee: damage per hit, reach from the robot's center (m) and time between hits (s).
@export var damage: float = 20.0
@export var reach: float = 1.6
@export var attack_interval: float = 1.0
## Body size (m): a capsule standing on its feet.
@export var radius: float = 0.4
@export var height: float = 1.6
## Arm hit shapes (ScrapyardTargets): an upright capsule each side, `arm_offset` m to either side of
## the center (0: none, the body capsule covers the arms), radius `arm_radius`, from `arm_bottom`
## to `arm_top` m above the feet, so shots at fists that stick out past the body still count.
@export var arm_offset: float = 0.0
@export var arm_radius: float = 0.1
@export var arm_bottom: float = 0.5
@export var arm_top: float = 1.2
## The robot's model (assets/models/robots/<id>.glb, from assets/source/robots/robots_py/robots.py):
## parts named Body, Head, ArmL/ArmR and LegL/LegR, each with its origin at its pivot. Without one
## the view builds a stand-in.
@export var model: PackedScene
## The stand-in's paint.
@export var color: Color = Color(0.85, 0.55, 0.15)
## Kills give this many points.
@export var score: int = 1
