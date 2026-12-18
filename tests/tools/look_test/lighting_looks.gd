extends RefCounted
## Sketches for the lighting pass (docs/decisions/2026-12-13-art-direction.md): what each look changes
## on today's day and dusk presets. Only the sketch tools read this; the game does not.

const NAMES: Dictionary[String, String] = {
	"today": "Today", "a": "A  The agreed recipe", "b": "B  Warm sun, cool shade", "c": "C  Neon town",
}
## TimeOfDay properties, plus "saturation" and "contrast" on the environment.
const LOOKS: Dictionary[String, Dictionary] = {
	"today_day": {}, "today_dusk": {},
	"a_day": {
		"sky_top": Color(0.1, 0.43, 0.88), "sky_horizon": Color(0.99, 0.92, 0.76), "sky_curve": 0.36, "fog_color": Color(0.96, 0.89, 0.76),
		"cloud_light": Color(1.0, 0.97, 0.9), "cloud_shade": Color(0.74, 0.74, 0.86), "skyline_color": Color(0.6, 0.63, 0.74),
		"light_color": Color(1.0, 0.86, 0.66), "light_energy": 1.45, "ambient_energy": 0.6,
		"glow_intensity": 0.55, "neon_level": 0.9, "interior_level": 0.9, "saturation": 1.2, "contrast": 1.06,
	},
	"a_dusk": {
		"sky_top": Color(0.17, 0.13, 0.42), "sky_horizon": Color(1.0, 0.45, 0.33), "fog_color": Color(0.76, 0.4, 0.4),
		"light_energy": 0.7, "glow_intensity": 0.75, "neon_level": 1.2, "interior_level": 1.15, "street_level": 1.05,
		"saturation": 1.1, "contrast": 1.03,
	},
	"b_day": {
		"sky_top": Color(0.08, 0.4, 0.8), "sky_horizon": Color(0.72, 0.9, 0.93), "fog_color": Color(0.74, 0.87, 0.92),
		"cloud_light": Color(1.0, 0.95, 0.82), "cloud_shade": Color(0.62, 0.66, 0.9), "skyline_color": Color(0.48, 0.62, 0.78),
		"light_color": Color(1.0, 0.8, 0.5), "light_energy": 1.75, "light_elevation": 48.0, "shadow_opacity": 0.92,
		"ambient_color": Color(0.6, 0.68, 0.94), "ambient_energy": 0.68,
		"glow_intensity": 0.45, "neon_level": 0.7, "interior_level": 0.9, "saturation": 1.15, "contrast": 1.05,
	},
	"b_dusk": {
		"sky_top": Color(0.08, 0.16, 0.42), "sky_horizon": Color(1.0, 0.56, 0.26), "fog_color": Color(0.72, 0.45, 0.4),
		"cloud_light": Color(1.0, 0.7, 0.42), "cloud_shade": Color(0.42, 0.34, 0.58),
		"light_color": Color(1.0, 0.52, 0.22), "light_energy": 1.15, "light_elevation": 8.0,
		"ambient_color": Color(0.42, 0.48, 0.82), "ambient_energy": 0.6,
		"glow_intensity": 0.7, "neon_level": 1.1, "interior_level": 1.2, "street_level": 1.05, "saturation": 1.1, "contrast": 1.04,
	},
	"c_day": {
		"sky_top": Color(0.05, 0.5, 0.72), "sky_horizon": Color(1.0, 0.8, 0.64), "sky_curve": 0.36, "fog_color": Color(0.95, 0.76, 0.66),
		"cloud_light": Color(1.0, 0.88, 0.8), "cloud_shade": Color(0.78, 0.6, 0.78), "cloud_cover": 0.45, "skyline_color": Color(0.64, 0.54, 0.68),
		"light_color": Color(1.0, 0.85, 0.7), "light_energy": 1.2,
		"ambient_color": Color(0.74, 0.66, 0.84), "ambient_energy": 0.58,
		"glow_intensity": 0.9, "neon_level": 1.5, "interior_level": 1.3, "street_level": 0.6, "saturation": 1.25, "contrast": 1.05,
	},
	"c_dusk": {
		"sky_top": Color(0.12, 0.08, 0.42), "sky_horizon": Color(0.96, 0.36, 0.5), "fog_color": Color(0.6, 0.28, 0.48),
		"cloud_light": Color(1.0, 0.5, 0.62), "cloud_shade": Color(0.4, 0.22, 0.55),
		"light_color": Color(1.0, 0.42, 0.45), "light_energy": 0.5,
		"ambient_color": Color(0.52, 0.42, 0.72), "ambient_energy": 0.58,
		"glow_intensity": 1.0, "neon_level": 1.5, "interior_level": 1.3, "street_level": 1.1, "saturation": 1.2, "contrast": 1.04,
	},
}


## Applies a look ("a", "dusk") to the arena's sky and lights.
static func use(clock: ArenaTimeOfDay, look: String, tod: String) -> void:
	var p: TimeOfDay = ArenaTimeOfDay.PRESETS[tod].duplicate() as TimeOfDay
	var changes: Dictionary = LOOKS["%s_%s" % [look, tod]]
	for key: String in changes:
		if key != "saturation" and key != "contrast":
			p.set(key, changes[key])
	if p.ambient_luminance() < TimeOfDay.MIN_AMBIENT_LUMINANCE:
		push_error("look %s %s is under the readable ambient: %.3f" % [look, tod, p.ambient_luminance()])
	clock.apply(p)
	var env: Environment = (clock.get_node(^"WorldEnvironment") as WorldEnvironment).environment
	env.adjustment_saturation = float(changes.get("saturation", 1.0))
	env.adjustment_contrast = float(changes.get("contrast", 1.0))
