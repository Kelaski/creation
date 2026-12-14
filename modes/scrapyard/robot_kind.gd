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
## From wave ScrapyardWaves.tricks_from on, this kind sneaks up on players and sidesteps shots.
@export var tricky: bool = false
## Body size (m): a capsule standing on its feet, for grenades' reach and melee. Shots test the
## model's own shapes (RobotHitboxes).
@export var radius: float = 0.4
@export var height: float = 1.6
## The robot's model (assets/models/robots/<id>.glb, from assets/source/robots/robots_py/robots.py):
## parts named Body, Head, ArmL/ArmR and LegL/LegR, each with its origin at its pivot. Without one
## the view builds a stand-in.
@export var model: PackedScene
## The stand-in's paint.
@export var color: Color = Color(0.85, 0.55, 0.15)
## Kills give this many points.
@export var score: int = 1
