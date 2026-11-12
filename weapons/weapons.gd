@tool
class_name Weapons
extends RefCounted
## Weapon definitions. All guns but the grenade launcher are hitscan. The numbers
## live in res://weapons/*.tres (edit them in the Inspector).

const ORDER: Array[String] = ["ar", "shotgun", "sniper", "gl", "bat"]
## Weapons that must re-chamber between shots.
const RECHAMBER: Array[String] = ["shotgun", "sniper", "gl"]

const DATA: Dictionary = {
	"ar": preload("res://weapons/ar.tres"),
	"shotgun": preload("res://weapons/shotgun.tres"),
	"sniper": preload("res://weapons/sniper.tres"),
	"gl": preload("res://weapons/grenade_launcher.tres"),
	"bat": preload("res://weapons/bat.tres"),
}

const DEFAULT_MAX_HP: float = 100.0  # before a player has a weapon
const DEFAULT_MAX_DAMAGE: float = 50.0


## The stats resource for a weapon id, or null.
static func of(id: String) -> WeaponStats:
	return DATA.get(id) as WeaponStats


## The most damage the host accepts from one shot.
static func max_damage(id: String) -> float:
	if id == "thrown":
		return (DATA["bat"] as BatStats).thrown_damage
	var w: WeaponStats = of(id)
	return w.max_damage if w != null else DEFAULT_MAX_DAMAGE


static func max_hp(id: String) -> float:
	var w: WeaponStats = of(id)
	return w.max_hp if w != null else DEFAULT_MAX_HP


## Bat momentum: base damage, compounding for every m/s above your sprint speed, up to its cap.
static func bat_damage(speed: float, sprint_speed: float) -> float:
	var bat: BatStats = DATA["bat"]
	var over: float = maxf(0.0, speed - sprint_speed)
	return minf(bat.dmg * pow(bat.speed_factor, over), bat.max_damage)


static func display_name(id: String) -> String:
	match id:
		"thrown":
			return "Thrown Gun"
		"suicide":
			return "Suicide"
		"stuck":
			return "Stuck in a Wall"
	var w: WeaponStats = of(id)
	return w.name if w != null else id


static func shotgun_pellet_damage(dist: float) -> float:
	var w: ShotgunStats = DATA["shotgun"]
	if dist <= w.pellet_near_dist:
		return w.pellet_near
	return w.pellet_mid if dist <= w.pellet_mid_dist else w.pellet_far


## How fast a grenade leaves the launcher when the shooter moves at shooter_speed.
static func grenade_speed(shooter_speed: float) -> float:
	var gl: LauncherStats = DATA["gl"]
	return gl.launch_speed + shooter_speed * gl.shooter_speed_scale
