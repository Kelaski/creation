@tool
class_name BatStats
extends WeaponStats

## Base damage of a hit.
@export var dmg: float = 0.0
## Swing reach, in metres.
@export var reach: float = 0.0
## Damage is multiplied by this for every m/s above your sprint speed.
@export var speed_factor: float = 1.0
## Host: extra m/s allowed over the attacker's last known speed.
@export var speed_slack: float = 0.0
## Damage of the gun launched by a bat kill.
@export var thrown_damage: float = 0.0


func damage_text() -> String:
	return "%.0f, more the faster you go" % dmg
