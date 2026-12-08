class_name VideoQuality
extends RefCounted
## The Video tab's picture settings (docs/decisions/2026-12-08-video-settings.md): anti-aliasing,
## upscaler, window mode and monitor, brightness, glow, ambient occlusion, and the quality preset
## that sets several of them at once. GameSettings holds and saves the values; this applies them to
## the root viewport and to every WorldEnvironment in the GROUP. Render-only: nothing here is
## rollback state.

## WorldEnvironments that take the player's brightness, glow and ambient occlusion.
const GROUP: StringName = &"graphics_env"

const WINDOW_MODES: PackedStringArray = ["Windowed", "Borderless fullscreen", "Exclusive fullscreen"]
const ANTIALIASING: PackedStringArray = ["Off", "FXAA", "SMAA", "MSAA 2x + FXAA", "MSAA 4x + FXAA", "TAA"]
const UPSCALERS: PackedStringArray = ["Bilinear", "AMD FSR 1", "AMD FSR 2"]
const SSAO_LEVELS: PackedStringArray = ["Off", "Low", "High"]
const PRESETS: PackedStringArray = ["Low", "Medium", "High", "Custom"]
const CUSTOM: int = 3

## What each preset sets. Medium is the default look (GameSettings.reset).
const PRESET_VALUES: Array[Dictionary] = [
	{&"shadows": 0, &"antialiasing": 1, &"ssao": 0, &"glow": false},
	{&"shadows": 1, &"antialiasing": 3, &"ssao": 1, &"glow": true},
	{&"shadows": 2, &"antialiasing": 4, &"ssao": 2, &"glow": true},
]

## Brightness is capped both ways so nobody turns a night map into daylight (fairness).
const BRIGHTNESS_MIN: float = 0.8
const BRIGHTNESS_MAX: float = 1.2


## The preset the current values match, or CUSTOM.
static func preset_of() -> int:
	for i: int in PRESET_VALUES.size():
		var matches: bool = true
		for key: StringName in PRESET_VALUES[i]:
			if GameSettings.value(key) != PRESET_VALUES[i][key]:
				matches = false
				break
		if matches:
			return i
	return CUSTOM


## Sets every value of preset i (CUSTOM changes nothing).
static func use_preset(i: int) -> void:
	if i < 0 or i >= PRESET_VALUES.size():
		return
	for key: StringName in PRESET_VALUES[i]:
		GameSettings.set_value(key, PRESET_VALUES[i][key])


## The settings the preset covers (the screen redraws them when one changes).
static func preset_keys() -> Array[StringName]:
	var keys: Array[StringName] = [&"quality_preset"]
	for key: StringName in PRESET_VALUES[0]:
		keys.append(key)
	return keys


## Anti-aliasing and the upscaler on a viewport (the root one in the game).
static func apply_viewport(vp: Viewport) -> void:
	var aa: int = GameSettings.antialiasing
	vp.msaa_3d = Viewport.MSAA_4X if aa == 4 else (Viewport.MSAA_2X if aa == 3 else Viewport.MSAA_DISABLED)
	var ssaa: Viewport.ScreenSpaceAA = Viewport.SCREEN_SPACE_AA_DISABLED
	if aa in [1, 3, 4]:
		ssaa = Viewport.SCREEN_SPACE_AA_FXAA
	elif aa == 2:
		ssaa = Viewport.SCREEN_SPACE_AA_SMAA
	vp.screen_space_aa = ssaa
	# FSR 2 is temporal already; TAA on top of it only blurs.
	vp.use_taa = aa == 5 and GameSettings.upscaler != 2
	var modes: Array[Viewport.Scaling3DMode] = [
		Viewport.SCALING_3D_MODE_BILINEAR, Viewport.SCALING_3D_MODE_FSR, Viewport.SCALING_3D_MODE_FSR2]
	vp.scaling_3d_mode = modes[GameSettings.upscaler]


## Brightness, glow and ambient occlusion on one environment.
static func apply_environment(env: Environment) -> void:
	if env == null:
		return
	env.adjustment_enabled = true
	env.adjustment_brightness = GameSettings.brightness
	env.glow_enabled = GameSettings.glow
	env.ssao_enabled = GameSettings.ssao > 0
	if GameSettings.ssao > 0:
		var high: bool = GameSettings.ssao == 2
		RenderingServer.environment_set_ssao_quality(
				RenderingServer.ENV_SSAO_QUALITY_HIGH if high else RenderingServer.ENV_SSAO_QUALITY_LOW,
				not high, 0.5, 2, 50.0, 300.0)


## Every WorldEnvironment in GROUP.
static func apply_environments(tree: SceneTree) -> void:
	for n: Node in tree.get_nodes_in_group(GROUP):
		var we := n as WorldEnvironment
		if we != null:
			apply_environment(we.environment)


## The window mode and monitor (not in headless runs).
static func apply_window() -> void:
	if DisplayServer.get_name() == "headless":
		return
	var screen: int = GameSettings.monitor
	if screen >= 0 and screen < DisplayServer.get_screen_count() and DisplayServer.window_get_current_screen() != screen:
		DisplayServer.window_set_current_screen(screen)
	var modes: Array[DisplayServer.WindowMode] = [DisplayServer.WINDOW_MODE_WINDOWED,
			DisplayServer.WINDOW_MODE_FULLSCREEN, DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN]
	var mode: DisplayServer.WindowMode = modes[GameSettings.window_mode]
	if DisplayServer.window_get_mode() != mode:
		DisplayServer.window_set_mode(mode)


## The Monitor list: "Automatic" (wherever the window is), then one entry per screen.
static func monitor_names() -> PackedStringArray:
	var names: PackedStringArray = ["Automatic"]
	for i: int in DisplayServer.get_screen_count():
		var size: Vector2i = DisplayServer.screen_get_size(i)
		names.append("Monitor %d (%dx%d)" % [i + 1, size.x, size.y])
	return names
