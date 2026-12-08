@tool
class_name LauncherStats
extends WeaponStats

## Damage of the blast.
@export var dmg: float = 0.0
## Speed (m/s) of a grenade fired while standing still.
@export var launch_speed: float = 0.0
## Added launch speed for each m/s the shooter is moving (1 = all of it).
@export var shooter_speed_scale: float = 0.0
## Grenade gravity (m/s^2). It doesn't change with launch speed.
@export var grenade_gravity: float = 0.0
## An enemy this close (m) to the grenade sets it off.
@export var proximity_radius: float = 0.0
## Players within this distance (m) of the blast are launched.
@export var blast_radius: float = 0.0
## Players within this distance (m) of the blast take damage; a bit wider than blast_radius.
@export var damage_radius: float = 0.0
## Damage of a direct hit: the grenade bursts within direct_radius (m) of the player's surface.
@export var direct_dmg: float = 0.0
@export var direct_radius: float = 0.0
## Damage at the very edge of damage_radius, as a fraction of dmg (it falls off in a line from dmg at direct_radius).
@export_range(0.0, 1.0) var edge_dmg_frac: float = 0.0
## Speed (m/s) a blast launches a player away from its center.
@export var knockback_speed: float = 0.0
## Extra upward speed (m/s) from a blast.
@export var knockback_lift: float = 0.0
## How much of that push your own blast gives you (1 = as much as anyone else).
@export_range(0.0, 1.0) var self_knockback: float = 1.0
## A grenade that hits nothing explodes after this many seconds.
@export var max_life: float = 0.0


## Damage to a player whose surface is `gap` m from the blast (0 outside damage_radius).
func damage_at(gap: float) -> float:
	if gap <= direct_radius:
		return direct_dmg
	if gap > damage_radius:
		return 0.0
	var t: float = clampf((gap - direct_radius) / maxf(damage_radius - direct_radius, 0.001), 0.0, 1.0)
	return dmg * lerpf(1.0, edge_dmg_frac, t)


func damage_text() -> String:
	return "%.0f blast, %.0f direct" % [dmg, direct_dmg]
