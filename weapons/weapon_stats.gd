@tool
class_name WeaponStats
extends Resource
## What every weapon has. Each weapon has a .tres in res://weapons/: open it in Godot and
## edit the values in the Inspector. Weapon types add their own fields (res://weapons/stats/).

@export var name: String = ""
## The most damage the host accepts from one shot. Raise it if you raise the damage.
@export var max_damage: float = 50.0

@export_group("Firing and aim")
## Shots per second. A rate of 0.5 means 2 seconds between shots.
@export var rps: float = 1.0
@export var zoom: float = 1.0
## Seconds from the hip to fully aimed, and back.
@export_range(0.01, 1.0, 0.01, "or_greater") var aim_time: float = 0.15
## Spread half-angle from the hip, in degrees.
@export var hip: float = 0.0
## Spread half-angle when aiming, in degrees.
@export var ads: float = 0.0
## How far shots reach, in meters.
@export var max_range: float = 100.0
## Recoil.
@export var kick: float = 0.0

@export_group("Ammo and reload")
@export var mag: int = 0
## Seconds to refill the whole magazine. Unused if reload_per_round is above 0.
@export var reload: float = 0.0
## Seconds to load one round. Above 0, the weapon reloads round by round, and firing cancels the reload.
@export var reload_per_round: float = 0.0
## Round-by-round weapons only: reloading from empty loads the whole magazine at once, taking this
## many rounds' time (fewer than `mag` makes it quicker), and firing cannot cancel it. 0 = off.
@export var empty_reload_rounds: float = 0.0

@export_group("Player")
@export var max_hp: float = 100.0
## Move speed multiplier while holding this weapon.
@export var speed_mult: float = 1.0

@export_group("Quick melee")
## Damage of a punch with this weapon (the Melee key), wherever it lands.
@export var melee_damage: float = 10.0
## Seconds from one punch to the next.
@export_range(0.05, 5.0, 0.01, "or_greater") var melee_interval: float = 0.7
## How far it reaches in front of the eyes, in meters.
@export var melee_reach: float = 2.0
## Its hit box's width and height, in meters.
@export var melee_width: float = 0.8
@export var melee_height: float = 0.8
## Seconds the hit box stays live, following your aim, until it hits someone.
@export var melee_time: float = 0.1
## Seconds from the start of a punch during which the weapon cannot shoot or swing.
@export var melee_fire_delay: float = 0.35

@export_group("Sound")
## Shot volume (dB) right next to the shooter. Only used if sound_fade_distance is above 0.
@export var sound_near_db: float = 0.0
## Shot volume (dB) at sound_fade_distance and any distance past it, so it's never silent.
@export var sound_far_db: float = 0.0
## Distance (m) over which the shot fades from near to far volume. 0 = normal sound falloff.
@export var sound_fade_distance: float = 0.0


## Damage per hit for the loadout screen, e.g. "20 body, 25 head".
func damage_text() -> String:
	return "%.0f" % max_damage
