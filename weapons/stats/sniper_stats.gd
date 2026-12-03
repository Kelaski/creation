@tool
class_name SniperStats
extends WeaponStats

## Body damage.
@export var dmg: float = 0.0
## Lower-body damage.
@export var dmg_low: float = 0.0
## Head damage.
@export var dmg_head: float = 0.0


func damage_text() -> String:
	return "%.0f body, %.0f head" % [dmg, dmg_head]
