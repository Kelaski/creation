class_name DayCycle
extends Resource
## The day/night cycle (docs/decisions/2026-12-08-day-night-cycle.md): a loop of loop_seconds
## through keyed presets (day, golden hour, dusk, a short night, dawn), blending every value
## between neighboring keys. Pure math on a time in seconds; ArenaTimeOfDay drives it from the
## match's network tick. Render-only: never in rollback state.

## One full day, in seconds.
@export var loop_seconds: float = 900.0
## Where each key sits in the loop (seconds, rising, the first at 0). The loop wraps from the last
## key back to the first.
@export var key_times: PackedFloat32Array = [0.0, 270.0, 390.0, 480.0, 570.0, 720.0, 780.0, 840.0]
## Each key's preset (a TimeOfDay.CYCLE_NAMES name).
@export var key_presets: PackedStringArray = ["day", "day", "golden_hour", "dusk", "night", "night", "dusk", "golden_hour"]
## Each key's sun or moon azimuth (degrees), or a negative value for the preset's own. Dawn reuses
## dusk and golden hour with the sun in the east.
@export var key_azimuths: PackedFloat32Array = [-1.0, -1.0, -1.0, -1.0, -1.0, -1.0, 90.0, 110.0]
## A light handing over between sun and moon sinks this far under the horizon (degrees) before the
## other rises, so no disk slides across the sky.
@export var below_horizon: float = 6.0

## Every TimeOfDay value that blends: floats lerp, colors lerp (bools switch halfway).
const BLEND_FLOATS: PackedStringArray = ["sky_curve", "cloud_cover", "stars", "disk_size", "disk_glow",
		"skyline_windows", "light_energy", "shadow_opacity", "ambient_energy", "fog_begin", "fog_end",
		"fog_curve", "glow_intensity", "exposure", "saturation", "contrast", "interior_level", "street_level", "neon_level"]
const BLEND_COLORS: PackedStringArray = ["sky_top", "sky_horizon", "sky_ground", "cloud_light",
		"cloud_shade", "disk_color", "skyline_color", "light_color", "ambient_color", "fog_color"]


## The loop time (seconds) a round starting at this preset begins at: its first key.
func start_seconds(preset_id: String) -> float:
	var i: int = key_presets.find(preset_id)
	return key_times[i] if i >= 0 else 0.0


## The key segment at time t: [from key, to key, 0..1 along it].
func segment(t: float) -> Array:
	var lt: float = fposmod(t, loop_seconds)
	var n: int = key_times.size()
	var i: int = n - 1
	for k: int in n:
		if key_times[k] > lt:
			i = k - 1
			break
	var j: int = (i + 1) % n
	var t0: float = key_times[i]
	var t1: float = key_times[j] if j > 0 else loop_seconds
	var f: float = clampf((lt - t0) / maxf(t1 - t0, 0.001), 0.0, 1.0)
	return [i, j, f]


## True while nothing changes: between two keys of the same preset and azimuth.
func is_hold(t: float) -> bool:
	var seg: Array = segment(t)
	var i: int = seg[0]
	var j: int = seg[1]
	return key_presets[i] == key_presets[j] and is_equal_approx(key_azimuths[i], key_azimuths[j])


## Writes the cycle's light at time t into out (every blended value, the light's direction, id).
func sample(t: float, out: TimeOfDay) -> void:
	var seg: Array = segment(t)
	var i: int = seg[0]
	var j: int = seg[1]
	var f: float = seg[2]
	f = f * f * (3.0 - 2.0 * f)  # smoothstep: eases in and out of each key
	var a: TimeOfDay = ArenaTimeOfDay.PRESETS[key_presets[i]]
	var b: TimeOfDay = ArenaTimeOfDay.PRESETS[key_presets[j]]
	for key: String in BLEND_FLOATS:
		out.set(key, lerpf(float(a.get(key)), float(b.get(key)), f))
	for key: String in BLEND_COLORS:
		out.set(key, (a.get(key) as Color).lerp(b.get(key) as Color, f))
	var near: TimeOfDay = a if f < 0.5 else b
	out.id = near.id
	out.is_moon = near.is_moon
	var az_a: float = _azimuth(i, a)
	var az_b: float = _azimuth(j, b)
	if a.is_moon == b.is_moon:
		out.light_elevation = lerpf(a.light_elevation, b.light_elevation, f)
		out.light_azimuth = rad_to_deg(lerp_angle(deg_to_rad(az_a), deg_to_rad(az_b), f))
	elif f < 0.5:  # a sets: down under the horizon and out
		var s: float = f * 2.0
		out.light_elevation = lerpf(a.light_elevation, -below_horizon, s)
		out.light_azimuth = az_a
		out.light_energy = a.light_energy * (1.0 - s)
		out.disk_size = a.disk_size
	else:  # b rises from under the horizon
		var s: float = (f - 0.5) * 2.0
		out.light_elevation = lerpf(-below_horizon, b.light_elevation, s)
		out.light_azimuth = az_b
		out.light_energy = b.light_energy * s
		out.disk_size = b.disk_size
	# Across sun and moon the direct light fades out and back in: the ambient makes up what it
	# loses, so the handover is never darker than the darker of its two presets.
	if a.is_moon != b.is_moon:
		var want: float = minf(brightness(a), brightness(b))
		var short: float = want - brightness(out)
		var amb_lum: float = out.ambient_luminance() / maxf(out.ambient_energy, 0.001)
		if short > 0.0 and amb_lum > 0.0:
			out.ambient_energy += short / amb_lum
	# Readable night at every moment, not only at the keys (lerping color and energy can dip).
	var lum: float = out.ambient_luminance()
	if lum < TimeOfDay.MIN_AMBIENT_LUMINANCE and lum > 0.0:
		out.ambient_energy *= TimeOfDay.MIN_AMBIENT_LUMINANCE / lum


## A rough measure of how lit the ground is: ambient luminance plus the direct light's luminance
## on flat ground (none while the light is under the horizon).
static func brightness(p: TimeOfDay) -> float:
	var c: Color = p.light_color
	var direct: float = (0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b) * p.light_energy * maxf(sin(deg_to_rad(p.light_elevation)), 0.0)
	return p.ambient_luminance() + direct


func _azimuth(k: int, p: TimeOfDay) -> float:
	return key_azimuths[k] if key_azimuths[k] >= 0.0 else p.light_azimuth
