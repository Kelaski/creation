@tool
class_name BatStats
extends WeaponStats
## The bat (docs/decisions/2026-12-10-bat-rework.md): each swing is a short dash where you aim,
## with a box in front of you that hurts whoever it touches while the swing lasts.

@export_group("Swing")
## Seconds the swing lasts: its animation, and how long the hit box is live.
@export var swing_time: float = 0.25
## Seconds after a swing ends before the next one can start.
@export var swing_cooldown: float = 1.25
## Speed (m/s) a swing adds...
@export var boost: float = 5.0
## ...but never taking you past this speed (m/s). Faster than this, a swing only redirects you.
@export var boost_cap: float = 15.0

@export_group("Hit box")
## How far the box reaches in front of your eyes, in meters.
@export var reach: float = 0.0
## Width of the box, in meters.
@export var box_width: float = 0.5
## Height of the box, in meters.
@export var box_height: float = 0.5

@export_group("Damage")
## Damage of a hit, before the speed bonus.
@export var dmg: float = 0.0
## Speed (m/s) above which a hit does extra damage.
@export var dmg_speed_min: float = 12.0
## Extra damage for every m/s above dmg_speed_min.
@export var dmg_per_mps: float = 12.5
## Damage of the gun launched by a bat kill.
@export var thrown_damage: float = 0.0


## Seconds from one swing's start to the next.
func swing_interval() -> float:
	return swing_time + swing_cooldown


## Damage of a hit while moving at `speed` m/s (any direction), up to max_damage.
func damage_at(speed: float) -> float:
	return minf(dmg + maxf(0.0, speed - dmg_speed_min) * dmg_per_mps, max_damage)


func damage_text() -> String:
	return "%.0f, more above %.0f m/s" % [dmg, dmg_speed_min]


## The bat swings on swing_time + swing_cooldown, not on a fire rate: `rps` is not shown for it
## (the Inspector, the Dev Balancing panel).
func _validate_property(property: Dictionary) -> void:
	if property.name == "rps":
		property.usage &= ~PROPERTY_USAGE_EDITOR
