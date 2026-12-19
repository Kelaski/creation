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

## One line on each weapon for the loadout screen.
const BLURBS: Dictionary = {
	"ar": "Full-auto all-rounder.",
	"shotgun": "Deadly up close, re-chambers between shots.",
	"sniper": "Long-range scope, one heavy shot at a time.",
	"gl": "Grenades that burst near players and knock them back.",
	"bat": "Melee: each swing dashes you where you aim; hits harder the faster you move.",
}

const DEFAULT_MAX_HP: float = 100.0  # before a player has a weapon
const DEFAULT_MAX_DAMAGE: float = 50.0


## The stats resource for a weapon id, or null.
static func of(id: String) -> WeaponStats:
	return DATA.get(id) as WeaponStats


## The most damage the host accepts from one shot.
static func max_damage(id: String) -> float:
	if id == "thrown":
		# Through of(): property access on the const DATA entry is folded at compile time, so a
		# changed thrown_damage (Dev Balancing, a check) would never be seen.
		var bat: BatStats = of("bat") as BatStats
		return bat.thrown_damage if bat != null else DEFAULT_MAX_DAMAGE
	var w: WeaponStats = of(id)
	return w.max_damage if w != null else DEFAULT_MAX_DAMAGE


static func max_hp(id: String) -> float:
	var w: WeaponStats = of(id)
	return w.max_hp if w != null else DEFAULT_MAX_HP


## Bat momentum: base damage, plus more for every m/s (in any direction) above its threshold, up
## to its cap.
static func bat_damage(speed: float) -> float:
	return (DATA["bat"] as BatStats).damage_at(speed)


static func display_name(id: String) -> String:
	match id:
		"thrown":
			return "Thrown Gun"
		"stuck":
			return "Stuck in a Wall"
		"melee":
			return "Melee"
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


## The loadout screen's text for a weapon: its line, then health, damage and fire rate.
static func describe(id: String) -> String:
	var w: WeaponStats = of(id)
	if w == null:
		return ""
	var rate: float = 1.0 / (w as BatStats).swing_interval() if w is BatStats else w.rps
	return "%s
%.0f health · %s damage · %s shots/s" % [
		str(BLURBS.get(id, "")), w.max_hp, w.damage_text(), String.num(rate, 2).trim_suffix("0").trim_suffix(".")]
