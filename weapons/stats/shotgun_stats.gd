@tool
class_name ShotgunStats
extends WeaponStats

@export var pellets: int = 0
## Full width of the pellet cone, in degrees.
@export var cone: float = 0.0
## Pellet damage up to pellet_near_dist.
@export var pellet_near: float = 0.0
## Pellet damage up to pellet_mid_dist.
@export var pellet_mid: float = 0.0
## Pellet damage beyond pellet_mid_dist.
@export var pellet_far: float = 0.0
@export var pellet_near_dist: float = 0.0
@export var pellet_mid_dist: float = 0.0


func damage_text() -> String:
	return "%d pellets of %.0f up close" % [pellets, pellet_near]
