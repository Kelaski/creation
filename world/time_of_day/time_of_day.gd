@tool
class_name TimeOfDay
extends Resource
## One time-of-day preset (day, golden hour, overcast, dusk, night): the painted sky, the sun or
## moon, ambient light, fog, glow, and the levels the arena's light groups are scaled by.
## ArenaTimeOfDay applies one. Render-only: nothing in rollback state reads it.
##
## NAMES lives here, on a script with no preloads, so the Lobby autoload can check a choice
## without loading the presets (ArenaTimeOfDay.PRESETS is keyed by it, in this order).

const NAMES: PackedStringArray = ["day", "golden_hour", "overcast", "dusk", "night"]
## The presets the day/night cycle passes and can start at (DayCycle); overcast is weather, so a
## round on it plays fixed.
const CYCLE_NAMES: PackedStringArray = ["day", "golden_hour", "dusk", "night"]
## Light groups a preset scales: building windows and rooms, outdoor lamps, signs and neon.
const GROUP_INTERIOR: StringName = &"tod_interior"
const GROUP_STREET: StringName = &"tod_street"
const GROUP_NEON: StringName = &"tod_neon"
const GROUPS: Array[StringName] = [GROUP_INTERIOR, GROUP_STREET, GROUP_NEON]
## V2: a shop's fluorescents, in tod_interior and this too: never under SHOP_LEVEL (on by day).
const GROUP_SHOP: StringName = &"tod_shop"
const SHOP_LEVEL: float = 1.0
## Readable night: the ambient light's luminance (color luminance x energy) is at least this
## in every preset, so a player standing in shadow still reads against a wall.
const MIN_AMBIENT_LUMINANCE: float = 0.22

@export var id: String = "day"

@export_group("Sky")
@export var sky_top: Color = Color(0.25, 0.5, 0.85)
@export var sky_horizon: Color = Color(0.75, 0.85, 0.95)
## Below the horizon (mostly hidden by the horizon ground).
@export var sky_ground: Color = Color(0.45, 0.5, 0.45)
## Gradient exponent: under 1 the top color reaches down toward the horizon sooner.
@export_range(0.1, 2.0) var sky_curve: float = 0.5
@export_range(0.0, 1.0) var cloud_cover: float = 0.35
@export var cloud_light: Color = Color(1.0, 1.0, 1.0)
@export var cloud_shade: Color = Color(0.72, 0.78, 0.88)
@export_range(0.0, 1.0) var stars: float = 0.0
## The disk drawn where the light comes from: the sun, or the moon when is_moon.
@export var disk_color: Color = Color(1.0, 0.97, 0.85)
@export_range(0.005, 0.2) var disk_size: float = 0.035
@export_range(0.0, 2.0) var disk_glow: float = 0.35
@export var is_moon: bool = false
## The distant city silhouette on the horizon, and how many of its windows are lit (0..1).
@export var skyline_color: Color = Color(0.55, 0.62, 0.72)
@export_range(0.0, 1.0) var skyline_windows: float = 0.0

@export_group("Sun or moon")
## Degrees above the horizon, and the compass bearing it shines from (0 = from -Z, 90 = from +X).
@export_range(1.0, 89.0) var light_elevation: float = 50.0
@export_range(0.0, 360.0) var light_azimuth: float = 35.0
@export var light_color: Color = Color(1.0, 0.96, 0.88)
@export_range(0.0, 4.0) var light_energy: float = 1.1
@export_range(0.0, 1.0) var shadow_opacity: float = 0.85

@export_group("Ambient, fog, glow")
@export var ambient_color: Color = Color(0.6, 0.68, 0.8)
@export_range(0.0, 4.0) var ambient_energy: float = 0.6
@export var fog_color: Color = Color(0.75, 0.85, 0.95)
## Depth fog (m): clear out to fog_begin (the playable arena), fully fog_color by fog_end.
@export var fog_begin: float = 90.0
@export var fog_end: float = 1600.0
@export_range(0.1, 4.0) var fog_curve: float = 0.6
@export_range(0.0, 2.0) var glow_intensity: float = 0.3
@export_range(0.0, 4.0) var exposure: float = 1.0
## Over the whole picture: 1 leaves the colors as drawn.
@export_range(0.5, 1.5) var saturation: float = 1.0
@export_range(0.5, 1.5) var contrast: float = 1.0

@export_group("Light groups")
## Multipliers on each light's own energy; 0 switches the group off (hidden lights cost nothing).
@export_range(0.0, 2.0) var interior_level: float = 0.0
@export_range(0.0, 2.0) var street_level: float = 0.0
@export_range(0.0, 2.0) var neon_level: float = 0.5


## The level for a tod_* group (1 for anything else).
func level(group: StringName) -> float:
	match group:
		GROUP_INTERIOR:
			return interior_level
		GROUP_STREET:
			return street_level
		GROUP_NEON:
			return neon_level
	return 1.0


## Ambient light luminance (Rec. 709 weights of the color, times its energy).
func ambient_luminance() -> float:
	return (0.2126 * ambient_color.r + 0.7152 * ambient_color.g + 0.0722 * ambient_color.b) * ambient_energy


## The direction the light travels (toward the ground), from elevation and azimuth.
func light_direction() -> Vector3:
	var el: float = deg_to_rad(light_elevation)
	var az: float = deg_to_rad(light_azimuth)
	var toward_light: Vector3 = Vector3(sin(az) * cos(el), sin(el), -cos(az) * cos(el))
	return -toward_light
