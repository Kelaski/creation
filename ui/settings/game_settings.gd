class_name GameSettings
extends RefCounted
## The player's settings: controls, video, audio and key bindings. Static, so any script reads them
## without a lookup. Main loads them from `path` at startup (load_and_apply) and the settings screen
## saves on Back. Nothing else loads the file, so headless checks always see the defaults, and
## `loaded` stays false there: PlayerInput and ViewModel then keep their own exported values.
## Keyboard and mouse only. Each action has SLOTS bindings (docs/decisions/2026-12-03-multi-bind.md);
## only actions whose bindings differ from the project's input map are stored.

const ACTIONS: Array[StringName] = [
	&"move_forward", &"move_back", &"move_left", &"move_right", &"jump", &"crouch", &"crouch_only",
	&"ability", &"fire", &"ads", &"reload", &"melee", &"interact", &"loadout", &"spray", &"inspect", &"self_kill",
]
## Actions only dev builds have (DevBalance.enabled): a live build never lists them.
const DEV_ACTIONS: Array[StringName] = [&"self_kill"]
const ACTION_LABELS: Dictionary = {
	&"move_forward": "Move forward", &"move_back": "Move back", &"move_left": "Move left",
	&"move_right": "Move right", &"jump": "Jump", &"crouch": "Crouch / Slide", &"crouch_only": "Crouch",
	&"ability": "Ability", &"fire": "Fire", &"ads": "Aim", &"reload": "Reload", &"melee": "Melee", &"interact": "Use door",
	&"loadout": "Loadout (while dead)", &"spray": "Spray", &"inspect": "Inspect weapon", &"self_kill": "Kill yourself (dev)",
}
const MOUSE_NAMES: Dictionary = {
	MOUSE_BUTTON_LEFT: "Left mouse", MOUSE_BUTTON_RIGHT: "Right mouse", MOUSE_BUTTON_MIDDLE: "Middle mouse",
	MOUSE_BUTTON_WHEEL_UP: "Wheel up", MOUSE_BUTTON_WHEEL_DOWN: "Wheel down",
	MOUSE_BUTTON_XBUTTON1: "Mouse 4", MOUSE_BUTTON_XBUTTON2: "Mouse 5",
}
const SENS_MIN: float = 0.01
const SENS_MAX: float = 1.0
const ADS_MIN: float = 0.1
const ADS_MAX: float = 2.0
## World FOV: horizontal degrees at 16:9 (docs/decisions/2026-12-14-fov-horizontal.md). Wider screens
## see more to the sides, so the camera itself takes vertical_fov(fov).
const FOV_MIN: float = 90.0
const FOV_MAX: float = 130.0
const FOV_ASPECT: float = 16.0 / 9.0
## Weapon FOV: your gun's own vertical FOV, whatever the world's (docs/decisions/2026-12-03-fov.md).
## `weapon_fov` is the vertical degrees the gun is drawn with; the setting the player sees and the file
## holds is horizontal at 16:9, `weapon_fov_h`: 60 to 90 (docs/decisions/2026-12-14-view-model-hold.md).
const WEAPON_FOV_H_MIN: float = 60.0
const WEAPON_FOV_H_MAX: float = 90.0
const WEAPON_FOV_H_DEFAULT: float = 70.0
const WEAPON_FOV_MIN: float = 35.9834  ## vertical_fov(WEAPON_FOV_H_MIN)
const WEAPON_FOV_MAX: float = 58.7155  ## vertical_fov(WEAPON_FOV_H_MAX)
const WEAPON_FOV_DEFAULT: float = 42.9957  ## vertical_fov(WEAPON_FOV_H_DEFAULT)
## Frame-rate cap (a slider): 0 is no cap, otherwise FPS_MIN..FPS_MAX frames per second.
## Crosshair (CS2's set: docs/decisions/2026-12-03-ui-modern.md), in Crosshair.Style order.
const CROSSHAIR_STYLES: PackedStringArray = [
	"Dynamic Cross", "Static Cross", "Dynamic Circle", "Static Circle", "Dot Only",
	"Dynamic Quadrant", "Static Quadrant", "Static Square",
]
const CROSSHAIR_OUTLINES: PackedStringArray = ["Off", "Full", "Half"]
## CS2's color presets.
const CROSSHAIR_PRESETS: Array[Color] = [
	Color(1, 0, 0), Color(0, 1, 0), Color(1, 1, 0), Color(0, 0, 1), Color(0, 1, 1), Color(1, 1, 1),
]
const UI_BASE: Vector2 = Vector2(1152, 648)  ## the canvas the UI is laid out for (project stretch size)
const UI_REF_HEIGHT: float = 1080.0  ## the window height the UI is tuned at
const UI_REF_SCALE: float = 1.2  ## canvas-to-window scale at UI_REF_HEIGHT (keter, 2026-12-11: about 12% smaller than the old 1.36)
const UI_SCALE_MIN: float = 0.5
const UI_SCALE_MAX: float = 1.25
## Interface > Sizes (docs/decisions/2026-12-11-ui-scaling-settings.md): a size per screen, times the
## overall size. A screen stops growing once it would no longer fit (MenuFrame.scale_for).
const SCREEN_SIZES: Dictionary = {
	&"size_main_menu": "Main menu and pause menu",
	&"size_lobby": "Lobby",
	&"size_settings": "Settings",
	&"size_loadout": "Loadout picker (in a match)",
	&"size_scoreboard": "Scoreboard",
	&"size_hud": "HUD",
}
const SCREEN_SIZE_MIN: float = 0.5
const SCREEN_SIZE_MAX: float = 1.5
## Damage numbers' and name tags' sizes, times their own base sizes (DamageNumbers.font_size,
## NameTags.font_size). Both start at 125%.
const DAMAGE_NUMBER_SIZE_MIN: float = 0.5
const DAMAGE_NUMBER_SIZE_MAX: float = 4.0
const DAMAGE_NUMBER_SIZE_DEFAULT: float = 1.25
const NAME_TAG_SIZE_MIN: float = 0.5
const NAME_TAG_SIZE_MAX: float = 4.0
const NAME_TAG_SIZE_DEFAULT: float = 1.25
## The minimap's options (HUD > Minimap), after Counter-Strike 2's radar: its size on screen
## (cl_hud_radar_scale), map zoom (cl_radar_scale), turning with you or north up (cl_radar_rotate),
## centered on you or the whole arena (cl_radar_always_centered), player marker size
## (cl_radar_icon_scale_min), plus its shape and opacity.
const MINIMAP_SIZE_MIN: float = 0.6
const MINIMAP_SIZE_MAX: float = 1.6
const MINIMAP_ZOOM_MIN: float = 0.5
const MINIMAP_ZOOM_MAX: float = 2.0
const MINIMAP_ICON_MIN: float = 0.5
const MINIMAP_ICON_MAX: float = 2.0
const MINIMAP_OPACITY_MIN: float = 0.2
const MINIMAP_SHAPES: PackedStringArray = ["Round", "Square"]
const CROSSHAIR_LENGTH_MAX: float = 40.0
const CROSSHAIR_THICKNESS_MIN: float = 0.5
const CROSSHAIR_THICKNESS_MAX: float = 12.0
const CROSSHAIR_GAP_MIN: float = -5.0
const CROSSHAIR_GAP_MAX: float = 40.0
const CROSSHAIR_OPACITY_MIN: float = 0.1
const RING_GAP_MAX: float = 40.0
const RING_WIDTH_MIN: float = 1.0
const RING_WIDTH_MAX: float = 12.0
const CROSSHAIR_CODE_PREFIX: String = "XH1-"
const FPS_MIN: int = 30
const FPS_MAX: int = 360
const SCALE_MIN: float = 0.5
## The lamps' shadow texture, and how its quarters are cut up. Godot's own cut (bigger places for near lamps)
## runs out of places at night, and 4.7 then draws such a lamp's shadow again every frame, moving or not.
## Equal places never do: Low takes those, in a texture big enough that none is smaller than before.
const LAMP_SHADOW_SIZES: Array[int] = [4096, 4096, 8192]
const LAMP_SHADOW_PLACES: Array[Array] = [
	[Viewport.SHADOW_ATLAS_QUADRANT_SUBDIV_16, Viewport.SHADOW_ATLAS_QUADRANT_SUBDIV_16, Viewport.SHADOW_ATLAS_QUADRANT_SUBDIV_16, Viewport.SHADOW_ATLAS_QUADRANT_SUBDIV_16],
	[Viewport.SHADOW_ATLAS_QUADRANT_SUBDIV_4, Viewport.SHADOW_ATLAS_QUADRANT_SUBDIV_4, Viewport.SHADOW_ATLAS_QUADRANT_SUBDIV_16, Viewport.SHADOW_ATLAS_QUADRANT_SUBDIV_64],
]
## Shadow quality presets (low, medium, high): shadow atlas size and soft-shadow filter. Medium is
## Godot's default, what the game looked like before this setting existed.
const SHADOW_SIZES: Array[int] = [2048, 4096, 8192]
const SHADOW_FILTERS: Array[int] = [
	RenderingServer.SHADOW_QUALITY_HARD, RenderingServer.SHADOW_QUALITY_SOFT_LOW, RenderingServer.SHADOW_QUALITY_SOFT_HIGH,
]

## Bindings per action (primary, secondary).
const SLOTS: int = 2

const DEFAULT_PATH: String = "user://settings.cfg"

static var path: String = DEFAULT_PATH
## True once load_file ran (the real game). False in headless checks.
static var loaded: bool = false

static var sensitivity: float = 0.10  ## degrees of turn per pixel (as PlayerInput)
static var ads_sensitivity: float = 1.0  ## multiplier while aiming
static var invert_y: bool = false
static var toggle_crouch: bool = false
static var manual_wallrun: bool = false
static var fov: float = 120.0  ## horizontal at 16:9; the camera takes vertical_fov(fov)
static var weapon_fov: float = vertical_fov(WEAPON_FOV_H_DEFAULT)  ## vertical; only used at the hip
static var sprint_fov: bool = true  ## the view widens with speed
static var camera_motion: float = 1.0  ## 0..1: how much the view leans and dips
static var window_mode: int = 0  ## VideoQuality.WINDOW_MODES: windowed, borderless, exclusive
static var monitor: int = -1  ## the screen to show on; -1 wherever the window is
static var vsync: bool = true
static var max_fps: int = 0
static var render_scale: float = 1.0
## How big menus and the HUD are, on top of the size picked for the window (ui_scale_for).
static var ui_scale: float = 1.0
## Each screen's own size on top of ui_scale (Interface > Sizes), by setting name; see SCREEN_SIZES.
static var screen_sizes: Dictionary = {}
static var shadows: int = 1  ## 0 low, 1 medium, 2 high
static var antialiasing: int = 3  ## VideoQuality.ANTIALIASING (MSAA 2x + FXAA)
static var upscaler: int = 0  ## VideoQuality.UPSCALERS, used when the render scale is under 100%
static var brightness: float = 1.0  ## after tone mapping, VideoQuality.BRIGHTNESS_MIN..MAX
static var glow: bool = true
static var ssao: int = 1  ## ambient occlusion: 0 off, 1 low, 2 high
static var show_sprays: bool = true  ## other players' sprays (your own always shows)
static var show_speedometer: bool = true  ## the speed readout above the health panel
static var damage_number_size: float = DAMAGE_NUMBER_SIZE_DEFAULT
static var name_tag_size: float = NAME_TAG_SIZE_DEFAULT
static var censor_blood: bool = false  ## the blood of the dead is white (Gore)
static var show_debug_stats: bool = false  ## the debug statistics overlay (F3 flips it too)
static var minimap_show: bool = true
static var minimap_size: float = 1.0  ## times Minimap.BASE_SIZE
static var minimap_zoom: float = 1.0  ## 2 shows half as far
static var minimap_rotate: bool = true  ## turns with you (false: north up)
static var minimap_centered: bool = true  ## on you (false: the whole arena)
static var minimap_icon_scale: float = 1.0
static var minimap_shape: int = 0  ## MINIMAP_SHAPES
static var minimap_opacity: float = 0.9
static var volume_master: float = 1.0  ## linear 0..1
static var volume_sfx: float = 1.0
static var volume_music: float = 1.0
## Crosshair, CS2's defaults (green Dynamic Cross, length 8, gap 4, thickness 2, full outline).
static var crosshair_style: int = 0
static var crosshair_color: Color = Color(0, 1, 0)
static var crosshair_opacity: float = 1.0
## Sizes are in units of 1.36 pixels at 1080p, the same share of every screen (Crosshair.unit_for).
static var crosshair_length: float = 8.0
static var crosshair_thickness: float = 2.0
static var crosshair_gap: float = 4.0  ## with no spread
static var crosshair_dot: bool = false
static var crosshair_t: bool = false  ## no top arm
static var crosshair_ring: bool = false  ## a ring round the crosshair fills over reloads and re-chambering
static var crosshair_ring_gap: float = 8.0  ## from the crosshair's outer end to the ring
static var crosshair_ring_width: float = 3.0
static var crosshair_ring_opacity: float = 1.0
static var crosshair_ring_track: float = 0.25  ## how visible the part still to go is (share of the ring's opacity)
static var crosshair_ring_empties: bool = false  ## starts full and runs out, instead of filling
static var crosshair_ring_outline: bool = true  ## in the crosshair's outline color
static var crosshair_ring_own_color: bool = false  ## crosshair_ring_color, not the crosshair's
static var crosshair_ring_color: Color = Color(1, 1, 1)
static var crosshair_scope_dot: bool = true  ## a red dot in the middle of the sniper's scope
static var crosshair_outline: int = 1  ## Crosshair.Outline: 0 off, 1 full, 2 half
static var crosshair_outline_color: Color = Color(0, 0, 0)
## Bumped on every change, so a crosshair on screen knows to redraw.
static var revision: int = 0

## Rebound actions: action -> Array of SLOTS entries, each an InputEvent or null (an empty slot).
static var _bindings: Dictionary = {}
## The project's own bindings, captured before the first change: action -> Array[InputEvent].
static var _defaults: Dictionary = {}


## A setting by name (the settings screen's rows).
static func value(setting: StringName) -> Variant:
	if SCREEN_SIZES.has(setting):
		return float(screen_sizes.get(setting, 1.0))
	match setting:
		&"sensitivity": return sensitivity
		&"ads_sensitivity": return ads_sensitivity
		&"invert_y": return invert_y
		&"toggle_crouch": return toggle_crouch
		&"manual_wallrun": return manual_wallrun
		&"fov": return fov
		&"weapon_fov_h": return horizontal_fov(weapon_fov)
		&"camera_motion": return camera_motion
		&"sprint_fov": return sprint_fov
		&"window_mode": return window_mode
		&"monitor": return monitor
		&"vsync": return vsync
		&"max_fps": return max_fps
		&"render_scale": return render_scale
		&"ui_scale": return ui_scale
		&"shadows": return shadows
		&"antialiasing": return antialiasing
		&"upscaler": return upscaler
		&"brightness": return brightness
		&"glow": return glow
		&"ssao": return ssao
		&"quality_preset": return VideoQuality.preset_of()
		&"show_sprays": return show_sprays
		&"show_speedometer": return show_speedometer
		&"damage_number_size": return damage_number_size
		&"name_tag_size": return name_tag_size
		&"censor_blood": return censor_blood
		&"show_debug_stats": return show_debug_stats
		&"minimap_show": return minimap_show
		&"minimap_size": return minimap_size
		&"minimap_zoom": return minimap_zoom
		&"minimap_rotate": return minimap_rotate
		&"minimap_centered": return minimap_centered
		&"minimap_icon_scale": return minimap_icon_scale
		&"minimap_shape": return minimap_shape
		&"minimap_opacity": return minimap_opacity
		&"volume_master": return volume_master
		&"volume_sfx": return volume_sfx
		&"volume_music": return volume_music
		&"crosshair_style": return crosshair_style
		&"crosshair_color": return crosshair_color
		&"crosshair_opacity": return crosshair_opacity
		&"crosshair_length": return crosshair_length
		&"crosshair_thickness": return crosshair_thickness
		&"crosshair_gap": return crosshair_gap
		&"crosshair_outline": return crosshair_outline
		&"crosshair_outline_color": return crosshair_outline_color
		&"crosshair_dot": return crosshair_dot
		&"crosshair_t": return crosshair_t
		&"crosshair_ring": return crosshair_ring
		&"crosshair_ring_gap": return crosshair_ring_gap
		&"crosshair_ring_width": return crosshair_ring_width
		&"crosshair_ring_opacity": return crosshair_ring_opacity
		&"crosshair_ring_track": return crosshair_ring_track
		&"crosshair_ring_empties": return crosshair_ring_empties
		&"crosshair_ring_outline": return crosshair_ring_outline
		&"crosshair_ring_own_color": return crosshair_ring_own_color
		&"crosshair_ring_color": return crosshair_ring_color
		&"crosshair_scope_dot": return crosshair_scope_dot
		&"crosshair_r": return crosshair_color.r8
		&"crosshair_g": return crosshair_color.g8
		&"crosshair_b": return crosshair_color.b8
	push_error("GameSettings: no setting %s" % setting)
	return null


static func set_value(setting: StringName, v: Variant) -> void:
	revision += 1
	if SCREEN_SIZES.has(setting):
		screen_sizes[setting] = clampf(float(v), SCREEN_SIZE_MIN, SCREEN_SIZE_MAX)
		return
	match setting:
		&"sensitivity": sensitivity = float(v)
		&"ads_sensitivity": ads_sensitivity = float(v)
		&"invert_y": invert_y = bool(v)
		&"toggle_crouch": toggle_crouch = bool(v)
		&"manual_wallrun": manual_wallrun = bool(v)
		&"fov": fov = float(v)
		&"weapon_fov_h": weapon_fov = vertical_fov(float(v))
		&"camera_motion": camera_motion = float(v)
		&"sprint_fov": sprint_fov = bool(v)
		&"window_mode": window_mode = clampi(int(v), 0, VideoQuality.WINDOW_MODES.size() - 1)
		&"monitor": monitor = maxi(int(v), -1)
		&"vsync": vsync = bool(v)
		&"max_fps": max_fps = clamp_fps(int(v))
		&"render_scale": render_scale = float(v)
		&"ui_scale": ui_scale = clampf(float(v), UI_SCALE_MIN, UI_SCALE_MAX)
		&"shadows": shadows = clampi(int(v), 0, SHADOW_SIZES.size() - 1)
		&"antialiasing": antialiasing = clampi(int(v), 0, VideoQuality.ANTIALIASING.size() - 1)
		&"upscaler": upscaler = clampi(int(v), 0, VideoQuality.UPSCALERS.size() - 1)
		&"brightness": brightness = clampf(float(v), VideoQuality.BRIGHTNESS_MIN, VideoQuality.BRIGHTNESS_MAX)
		&"glow": glow = bool(v)
		&"ssao": ssao = clampi(int(v), 0, VideoQuality.SSAO_LEVELS.size() - 1)
		&"quality_preset": VideoQuality.use_preset(int(v))
		&"show_sprays": show_sprays = bool(v)
		&"show_speedometer": show_speedometer = bool(v)
		&"damage_number_size": damage_number_size = clampf(float(v), DAMAGE_NUMBER_SIZE_MIN, DAMAGE_NUMBER_SIZE_MAX)
		&"name_tag_size": name_tag_size = clampf(float(v), NAME_TAG_SIZE_MIN, NAME_TAG_SIZE_MAX)
		&"censor_blood": censor_blood = bool(v)
		&"show_debug_stats": show_debug_stats = bool(v)
		&"minimap_show": minimap_show = bool(v)
		&"minimap_size": minimap_size = clampf(float(v), MINIMAP_SIZE_MIN, MINIMAP_SIZE_MAX)
		&"minimap_zoom": minimap_zoom = clampf(float(v), MINIMAP_ZOOM_MIN, MINIMAP_ZOOM_MAX)
		&"minimap_rotate": minimap_rotate = bool(v)
		&"minimap_centered": minimap_centered = bool(v)
		&"minimap_icon_scale": minimap_icon_scale = clampf(float(v), MINIMAP_ICON_MIN, MINIMAP_ICON_MAX)
		&"minimap_shape": minimap_shape = clampi(int(v), 0, MINIMAP_SHAPES.size() - 1)
		&"minimap_opacity": minimap_opacity = clampf(float(v), MINIMAP_OPACITY_MIN, 1.0)
		&"volume_master": volume_master = float(v)
		&"volume_sfx": volume_sfx = float(v)
		&"volume_music": volume_music = float(v)
		&"crosshair_style": crosshair_style = clampi(int(v), 0, CROSSHAIR_STYLES.size() - 1)
		&"crosshair_color": crosshair_color = v as Color
		&"crosshair_opacity": crosshair_opacity = clampf(float(v), CROSSHAIR_OPACITY_MIN, 1.0)
		&"crosshair_length": crosshair_length = clampf(float(v), 0.0, CROSSHAIR_LENGTH_MAX)
		&"crosshair_thickness": crosshair_thickness = clampf(float(v), CROSSHAIR_THICKNESS_MIN, CROSSHAIR_THICKNESS_MAX)
		&"crosshair_gap": crosshair_gap = clampf(float(v), CROSSHAIR_GAP_MIN, CROSSHAIR_GAP_MAX)
		&"crosshair_outline": crosshair_outline = clampi(int(v), 0, CROSSHAIR_OUTLINES.size() - 1)
		&"crosshair_outline_color": crosshair_outline_color = v as Color
		&"crosshair_dot": crosshair_dot = bool(v)
		&"crosshair_t": crosshair_t = bool(v)
		&"crosshair_ring": crosshair_ring = bool(v)
		&"crosshair_ring_gap": crosshair_ring_gap = clampf(float(v), 0.0, RING_GAP_MAX)
		&"crosshair_ring_width": crosshair_ring_width = clampf(float(v), RING_WIDTH_MIN, RING_WIDTH_MAX)
		&"crosshair_ring_opacity": crosshair_ring_opacity = clampf(float(v), CROSSHAIR_OPACITY_MIN, 1.0)
		&"crosshair_ring_track": crosshair_ring_track = clampf(float(v), 0.0, 1.0)
		&"crosshair_ring_empties": crosshair_ring_empties = bool(v)
		&"crosshair_ring_outline": crosshair_ring_outline = bool(v)
		&"crosshair_ring_own_color": crosshair_ring_own_color = bool(v)
		&"crosshair_ring_color": crosshair_ring_color = v as Color
		&"crosshair_scope_dot": crosshair_scope_dot = bool(v)
		&"crosshair_r": crosshair_color.r8 = clampi(int(v), 0, 255)
		&"crosshair_g": crosshair_color.g8 = clampi(int(v), 0, 255)
		&"crosshair_b": crosshair_color.b8 = clampi(int(v), 0, 255)
		_: push_error("GameSettings: no setting %s" % setting)


## Every plain setting's default (the crosshair and the bindings have their own resets). The
## settings screen's "Reset tab to defaults" puts a tab's settings back from here.
const DEFAULTS: Dictionary = {
	&"sensitivity": 0.10, &"ads_sensitivity": 1.0, &"invert_y": false,
	&"toggle_crouch": false, &"manual_wallrun": false,
	&"fov": 120.0, &"weapon_fov_h": WEAPON_FOV_H_DEFAULT, &"sprint_fov": true, &"camera_motion": 1.0,
	&"window_mode": 0, &"monitor": -1, &"vsync": true, &"max_fps": 0, &"render_scale": 1.0,
	&"ui_scale": 1.0, &"shadows": 1, &"antialiasing": 3, &"upscaler": 0, &"brightness": 1.0,
	&"glow": true, &"ssao": 1,
	&"show_sprays": true, &"show_speedometer": true,
	&"damage_number_size": DAMAGE_NUMBER_SIZE_DEFAULT, &"name_tag_size": NAME_TAG_SIZE_DEFAULT,
	&"censor_blood": false, &"show_debug_stats": false,
	&"minimap_show": true, &"minimap_size": 1.0, &"minimap_zoom": 1.0, &"minimap_rotate": true,
	&"minimap_centered": true, &"minimap_icon_scale": 1.0, &"minimap_shape": 0, &"minimap_opacity": 0.9,
	&"volume_master": 1.0, &"volume_sfx": 1.0, &"volume_music": 1.0,
	&"size_main_menu": 1.0, &"size_lobby": 1.0, &"size_settings": 1.0, &"size_loadout": 1.0,
	&"size_scoreboard": 1.0, &"size_hud": 1.0,
}


## Every value back to its default and every action back to the project's bindings.
static func reset() -> void:
	for setting: StringName in DEFAULTS:
		set_value(setting, DEFAULTS[setting])
	reset_crosshair()
	reset_bindings()


static func reset_minimap() -> void:
	for setting: StringName in DEFAULTS:
		if String(setting).begins_with("minimap_"):
			set_value(setting, DEFAULTS[setting])


static func reset_crosshair() -> void:
	revision += 1
	crosshair_style = 0
	crosshair_color = Color(0, 1, 0)
	crosshair_opacity = 1.0
	crosshair_length = 8.0
	crosshair_thickness = 2.0
	crosshair_gap = 4.0
	crosshair_dot = false
	crosshair_t = false
	crosshair_ring = false
	crosshair_ring_gap = 8.0
	crosshair_ring_width = 3.0
	crosshair_ring_opacity = 1.0
	crosshair_ring_track = 0.25
	crosshair_ring_empties = false
	crosshair_ring_outline = true
	crosshair_ring_own_color = false
	crosshair_ring_color = Color(1, 1, 1)
	crosshair_scope_dot = true
	crosshair_outline = 1
	crosshair_outline_color = Color(0, 0, 0)


## The crosshair as a share code ("XH1-" and base64), to paste to a friend.
static func crosshair_code() -> String:
	var parts: Array = [crosshair_style, snappedf(crosshair_length, 0.1), snappedf(crosshair_gap, 0.1),
		snappedf(crosshair_thickness, 0.1), int(crosshair_dot), int(crosshair_t),
		crosshair_color.to_html(false), snappedf(crosshair_opacity, 0.01), crosshair_outline,
		crosshair_outline_color.to_html(true)]
	return CROSSHAIR_CODE_PREFIX + Marshalls.utf8_to_base64(";".join(parts.map(func(x: Variant) -> String: return str(x))))


## Applies a share code; false (nothing changes) when it isn't one.
static func apply_crosshair_code(code: String) -> bool:
	code = code.strip_edges()
	if not code.begins_with(CROSSHAIR_CODE_PREFIX):
		return false
	var p: PackedStringArray = Marshalls.base64_to_utf8(code.substr(CROSSHAIR_CODE_PREFIX.length())).split(";")
	if p.size() != 10 or not p[0].is_valid_int() or not Color.html_is_valid(p[6]) or not Color.html_is_valid(p[9]):
		return false
	for i: int in [1, 2, 3, 7]:
		if not p[i].is_valid_float():
			return false
	set_value(&"crosshair_style", p[0].to_int())
	set_value(&"crosshair_length", p[1].to_float())
	set_value(&"crosshair_gap", p[2].to_float())
	set_value(&"crosshair_thickness", p[3].to_float())
	set_value(&"crosshair_dot", p[4] == "1")
	set_value(&"crosshair_t", p[5] == "1")
	set_value(&"crosshair_color", Color.html(p[6]))
	set_value(&"crosshair_opacity", clampf(p[7].to_float(), CROSSHAIR_OPACITY_MIN, 1.0))
	set_value(&"crosshair_outline", p[8].to_int())
	set_value(&"crosshair_outline_color", Color.html(p[9]))
	return true


## The vertical degrees (what Camera3D takes) of `horizontal` degrees at 16:9.
static func vertical_fov(horizontal: float) -> float:
	return rad_to_deg(2.0 * atan(tan(deg_to_rad(horizontal) * 0.5) / FOV_ASPECT))


static func horizontal_fov(vertical: float) -> float:
	return rad_to_deg(2.0 * atan(tan(deg_to_rad(vertical) * 0.5) * FOV_ASPECT))


## The game's start: read the file (a missing one leaves the defaults) and apply everything.
static func load_and_apply() -> void:
	load_file()
	apply()


static func load_file() -> void:
	reset()
	loaded = true
	var cfg := ConfigFile.new()
	if cfg.load(path) != OK:
		return
	sensitivity = float(cfg.get_value("controls", "sensitivity", sensitivity))
	ads_sensitivity = float(cfg.get_value("controls", "ads_sensitivity", ads_sensitivity))
	invert_y = bool(cfg.get_value("controls", "invert_y", invert_y))
	toggle_crouch = bool(cfg.get_value("controls", "toggle_crouch", toggle_crouch))
	manual_wallrun = bool(cfg.get_value("controls", "manual_wallrun", manual_wallrun))
	if cfg.has_section_key("video", "fov_horizontal"):
		fov = float(cfg.get_value("video", "fov_horizontal"))
	elif cfg.has_section_key("video", "fov"):  # files from before 2026-12-14 hold vertical degrees
		fov = roundf(horizontal_fov(float(cfg.get_value("video", "fov"))))
	# "weapon_fov" and "weapon_fov_horizontal", in older files, were for a gun held much closer: ignored.
	if cfg.has_section_key("video", "gun_fov_horizontal"):
		weapon_fov = vertical_fov(float(cfg.get_value("video", "gun_fov_horizontal")))
	camera_motion = float(cfg.get_value("video", "camera_motion", camera_motion))
	sprint_fov = bool(cfg.get_value("video", "sprint_fov", sprint_fov))
	# Files from before window modes hold only "fullscreen" (borderless).
	var old_full: bool = bool(cfg.get_value("video", "fullscreen", false))
	window_mode = int(cfg.get_value("video", "window_mode", 1 if old_full else window_mode))
	monitor = int(cfg.get_value("video", "monitor", monitor))
	vsync = bool(cfg.get_value("video", "vsync", vsync))
	max_fps = int(cfg.get_value("video", "max_fps", max_fps))
	render_scale = float(cfg.get_value("video", "render_scale", render_scale))
	ui_scale = float(cfg.get_value("video", "ui_scale", ui_scale))
	for k: StringName in SCREEN_SIZES:
		screen_sizes[k] = float(cfg.get_value("interface", String(k), value(k)))
	shadows = int(cfg.get_value("video", "shadows", shadows))
	antialiasing = int(cfg.get_value("video", "antialiasing", antialiasing))
	upscaler = int(cfg.get_value("video", "upscaler", upscaler))
	brightness = float(cfg.get_value("video", "brightness", brightness))
	glow = bool(cfg.get_value("video", "glow", glow))
	ssao = int(cfg.get_value("video", "ssao", ssao))
	show_sprays = bool(cfg.get_value("video", "show_sprays", show_sprays))
	show_speedometer = bool(cfg.get_value("video", "show_speedometer", show_speedometer))
	damage_number_size = float(cfg.get_value("video", "damage_number_size", damage_number_size))
	name_tag_size = float(cfg.get_value("video", "name_tag_size", name_tag_size))
	censor_blood = bool(cfg.get_value("video", "censor_blood", censor_blood))
	show_debug_stats = bool(cfg.get_value("video", "show_debug_stats", show_debug_stats))
	minimap_show = bool(cfg.get_value("minimap", "show", minimap_show))
	minimap_size = float(cfg.get_value("minimap", "size", minimap_size))
	minimap_zoom = float(cfg.get_value("minimap", "zoom", minimap_zoom))
	minimap_rotate = bool(cfg.get_value("minimap", "rotate", minimap_rotate))
	minimap_centered = bool(cfg.get_value("minimap", "centered", minimap_centered))
	minimap_icon_scale = float(cfg.get_value("minimap", "icon_scale", minimap_icon_scale))
	minimap_shape = int(cfg.get_value("minimap", "shape", minimap_shape))
	minimap_opacity = float(cfg.get_value("minimap", "opacity", minimap_opacity))
	volume_master = float(cfg.get_value("audio", "master", volume_master))
	volume_sfx = float(cfg.get_value("audio", "sfx", volume_sfx))
	volume_music = float(cfg.get_value("audio", "music", volume_music))
	crosshair_style = int(cfg.get_value("crosshair", "style", crosshair_style))
	var col: Variant = cfg.get_value("crosshair", "color", crosshair_color)
	crosshair_color = col if col is Color else crosshair_color
	crosshair_opacity = float(cfg.get_value("crosshair", "opacity", crosshair_opacity))
	crosshair_length = float(cfg.get_value("crosshair", "length", crosshair_length))
	crosshair_thickness = float(cfg.get_value("crosshair", "thickness", crosshair_thickness))
	crosshair_gap = float(cfg.get_value("crosshair", "gap", crosshair_gap))
	crosshair_outline = int(cfg.get_value("crosshair", "outline", crosshair_outline))
	var oc: Variant = cfg.get_value("crosshair", "outline_color", crosshair_outline_color)
	crosshair_outline_color = oc if oc is Color else crosshair_outline_color
	crosshair_dot = bool(cfg.get_value("crosshair", "dot", crosshair_dot))
	crosshair_t = bool(cfg.get_value("crosshair", "t_style", crosshair_t))
	crosshair_ring = bool(cfg.get_value("crosshair", "reload_ring", crosshair_ring))
	crosshair_ring_gap = float(cfg.get_value("crosshair", "ring_gap", crosshair_ring_gap))
	crosshair_ring_width = float(cfg.get_value("crosshair", "ring_width", crosshair_ring_width))
	crosshair_ring_opacity = float(cfg.get_value("crosshair", "ring_opacity", crosshair_ring_opacity))
	crosshair_ring_track = float(cfg.get_value("crosshair", "ring_track", crosshair_ring_track))
	crosshair_ring_empties = bool(cfg.get_value("crosshair", "ring_empties", crosshair_ring_empties))
	crosshair_ring_outline = bool(cfg.get_value("crosshair", "ring_outline", crosshair_ring_outline))
	crosshair_ring_own_color = bool(cfg.get_value("crosshair", "ring_own_color", crosshair_ring_own_color))
	var rc: Variant = cfg.get_value("crosshair", "ring_color", crosshair_ring_color)
	crosshair_ring_color = rc if rc is Color else crosshair_ring_color
	crosshair_scope_dot = bool(cfg.get_value("crosshair", "scope_dot", crosshair_scope_dot))
	clamp_values()
	if cfg.has_section("bindings"):
		for key: String in cfg.get_section_keys("bindings"):
			var action := StringName(key)
			if not ACTIONS.has(action):
				continue
			var parts: PackedStringArray = str(cfg.get_value("bindings", key, "")).split("|")
			var slots: Array = []
			for i: int in SLOTS:
				slots.append(_parse_event(parts[i]) if i < parts.size() else null)
			_bindings[action] = slots


## Writes the settings. The player's own file is written only once it was loaded (the real game),
## so a headless run with the defaults never overwrites it.
static func save() -> void:
	if path == DEFAULT_PATH and not loaded:
		return
	var cfg := ConfigFile.new()
	cfg.set_value("controls", "sensitivity", sensitivity)
	cfg.set_value("controls", "ads_sensitivity", ads_sensitivity)
	cfg.set_value("controls", "invert_y", invert_y)
	cfg.set_value("controls", "toggle_crouch", toggle_crouch)
	cfg.set_value("controls", "manual_wallrun", manual_wallrun)
	cfg.set_value("video", "fov_horizontal", fov)
	cfg.set_value("video", "gun_fov_horizontal", horizontal_fov(weapon_fov))
	cfg.set_value("video", "camera_motion", camera_motion)
	cfg.set_value("video", "sprint_fov", sprint_fov)
	cfg.set_value("video", "window_mode", window_mode)
	cfg.set_value("video", "monitor", monitor)
	cfg.set_value("video", "vsync", vsync)
	cfg.set_value("video", "max_fps", max_fps)
	cfg.set_value("video", "render_scale", render_scale)
	cfg.set_value("video", "ui_scale", ui_scale)
	for k: StringName in SCREEN_SIZES:
		cfg.set_value("interface", String(k), value(k))
	cfg.set_value("video", "shadows", shadows)
	cfg.set_value("video", "antialiasing", antialiasing)
	cfg.set_value("video", "upscaler", upscaler)
	cfg.set_value("video", "brightness", brightness)
	cfg.set_value("video", "glow", glow)
	cfg.set_value("video", "ssao", ssao)
	cfg.set_value("video", "show_sprays", show_sprays)
	cfg.set_value("video", "show_speedometer", show_speedometer)
	cfg.set_value("video", "damage_number_size", damage_number_size)
	cfg.set_value("video", "name_tag_size", name_tag_size)
	cfg.set_value("video", "censor_blood", censor_blood)
	cfg.set_value("video", "show_debug_stats", show_debug_stats)
	cfg.set_value("minimap", "show", minimap_show)
	cfg.set_value("minimap", "size", minimap_size)
	cfg.set_value("minimap", "zoom", minimap_zoom)
	cfg.set_value("minimap", "rotate", minimap_rotate)
	cfg.set_value("minimap", "centered", minimap_centered)
	cfg.set_value("minimap", "icon_scale", minimap_icon_scale)
	cfg.set_value("minimap", "shape", minimap_shape)
	cfg.set_value("minimap", "opacity", minimap_opacity)
	cfg.set_value("audio", "master", volume_master)
	cfg.set_value("audio", "sfx", volume_sfx)
	cfg.set_value("audio", "music", volume_music)
	cfg.set_value("crosshair", "style", crosshair_style)
	cfg.set_value("crosshair", "color", crosshair_color)
	cfg.set_value("crosshair", "opacity", crosshair_opacity)
	cfg.set_value("crosshair", "length", crosshair_length)
	cfg.set_value("crosshair", "thickness", crosshair_thickness)
	cfg.set_value("crosshair", "gap", crosshair_gap)
	cfg.set_value("crosshair", "outline", crosshair_outline)
	cfg.set_value("crosshair", "outline_color", crosshair_outline_color)
	cfg.set_value("crosshair", "dot", crosshair_dot)
	cfg.set_value("crosshair", "t_style", crosshair_t)
	cfg.set_value("crosshair", "reload_ring", crosshair_ring)
	cfg.set_value("crosshair", "ring_gap", crosshair_ring_gap)
	cfg.set_value("crosshair", "ring_width", crosshair_ring_width)
	cfg.set_value("crosshair", "ring_opacity", crosshair_ring_opacity)
	cfg.set_value("crosshair", "ring_track", crosshair_ring_track)
	cfg.set_value("crosshair", "ring_empties", crosshair_ring_empties)
	cfg.set_value("crosshair", "ring_outline", crosshair_ring_outline)
	cfg.set_value("crosshair", "ring_own_color", crosshair_ring_own_color)
	cfg.set_value("crosshair", "ring_color", crosshair_ring_color)
	cfg.set_value("crosshair", "scope_dot", crosshair_scope_dot)
	for action: StringName in _bindings:
		var parts: PackedStringArray = PackedStringArray()
		for e: Variant in _bindings[action] as Array:
			parts.append(_event_string(e as InputEvent) if e != null else "")
		cfg.set_value("bindings", String(action), "|".join(parts))
	cfg.save(path)


## Keeps values a hand-edited file may hold inside what the screen offers.
static func clamp_values() -> void:
	sensitivity = clampf(sensitivity, SENS_MIN, SENS_MAX)
	ads_sensitivity = clampf(ads_sensitivity, ADS_MIN, ADS_MAX)
	fov = clampf(fov, FOV_MIN, FOV_MAX)
	weapon_fov = clampf(weapon_fov, WEAPON_FOV_MIN, WEAPON_FOV_MAX)
	camera_motion = clampf(camera_motion, 0.0, 1.0)
	render_scale = clampf(render_scale, SCALE_MIN, 1.0)
	ui_scale = clampf(ui_scale, UI_SCALE_MIN, UI_SCALE_MAX)
	for k: StringName in SCREEN_SIZES:
		screen_sizes[k] = clampf(float(value(k)), SCREEN_SIZE_MIN, SCREEN_SIZE_MAX)
	minimap_size = clampf(minimap_size, MINIMAP_SIZE_MIN, MINIMAP_SIZE_MAX)
	minimap_zoom = clampf(minimap_zoom, MINIMAP_ZOOM_MIN, MINIMAP_ZOOM_MAX)
	minimap_icon_scale = clampf(minimap_icon_scale, MINIMAP_ICON_MIN, MINIMAP_ICON_MAX)
	minimap_shape = clampi(minimap_shape, 0, MINIMAP_SHAPES.size() - 1)
	minimap_opacity = clampf(minimap_opacity, MINIMAP_OPACITY_MIN, 1.0)
	damage_number_size = clampf(damage_number_size, DAMAGE_NUMBER_SIZE_MIN, DAMAGE_NUMBER_SIZE_MAX)
	name_tag_size = clampf(name_tag_size, NAME_TAG_SIZE_MIN, NAME_TAG_SIZE_MAX)
	shadows = clampi(shadows, 0, SHADOW_SIZES.size() - 1)
	window_mode = clampi(window_mode, 0, VideoQuality.WINDOW_MODES.size() - 1)
	monitor = maxi(monitor, -1)
	antialiasing = clampi(antialiasing, 0, VideoQuality.ANTIALIASING.size() - 1)
	upscaler = clampi(upscaler, 0, VideoQuality.UPSCALERS.size() - 1)
	brightness = clampf(brightness, VideoQuality.BRIGHTNESS_MIN, VideoQuality.BRIGHTNESS_MAX)
	ssao = clampi(ssao, 0, VideoQuality.SSAO_LEVELS.size() - 1)
	max_fps = clamp_fps(max_fps)
	volume_master = clampf(volume_master, 0.0, 1.0)
	volume_sfx = clampf(volume_sfx, 0.0, 1.0)
	volume_music = clampf(volume_music, 0.0, 1.0)
	crosshair_style = clampi(crosshair_style, 0, CROSSHAIR_STYLES.size() - 1)
	crosshair_opacity = clampf(crosshair_opacity, CROSSHAIR_OPACITY_MIN, 1.0)
	crosshair_length = clampf(crosshair_length, 0.0, CROSSHAIR_LENGTH_MAX)
	crosshair_thickness = clampf(crosshair_thickness, CROSSHAIR_THICKNESS_MIN, CROSSHAIR_THICKNESS_MAX)
	crosshair_gap = clampf(crosshair_gap, CROSSHAIR_GAP_MIN, CROSSHAIR_GAP_MAX)
	crosshair_ring_gap = clampf(crosshair_ring_gap, 0.0, RING_GAP_MAX)
	crosshair_ring_width = clampf(crosshair_ring_width, RING_WIDTH_MIN, RING_WIDTH_MAX)
	crosshair_ring_opacity = clampf(crosshair_ring_opacity, CROSSHAIR_OPACITY_MIN, 1.0)
	crosshair_ring_track = clampf(crosshair_ring_track, 0.0, 1.0)
	crosshair_outline = clampi(crosshair_outline, 0, CROSSHAIR_OUTLINES.size() - 1)


## A frame-rate cap inside what the screen offers: 0 (or less) is no cap; anything else is held to
## FPS_MIN..FPS_MAX.
static func clamp_fps(v: int) -> int:
	return 0 if v <= 0 else clampi(v, FPS_MIN, FPS_MAX)


static func apply() -> void:
	apply_video()
	apply_audio()
	apply_bindings()


static func apply_video() -> void:
	VideoQuality.apply_window()
	if DisplayServer.get_name() != "headless":
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED if vsync else DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = max_fps
	var root: Window = (Engine.get_main_loop() as SceneTree).root
	root.scaling_3d_scale = render_scale
	VideoQuality.apply_viewport(root)
	VideoQuality.apply_environments(root.get_tree())
	apply_ui_scale()
	if not root.size_changed.is_connected(apply_ui_scale):
		root.size_changed.connect(apply_ui_scale)
	root.positional_shadow_atlas_size = LAMP_SHADOW_SIZES[shadows]
	for quarter: int in 4:
		root.set_positional_shadow_atlas_quadrant_subdiv(quarter, LAMP_SHADOW_PLACES[0 if shadows == 0 else 1][quarter])
	MoverShadows.refresh(root.get_tree())
	RenderingServer.directional_shadow_atlas_set_size(SHADOW_SIZES[shadows], true)
	RenderingServer.directional_soft_shadow_filter_set_quality(SHADOW_FILTERS[shadows] as RenderingServer.ShadowQuality)
	RenderingServer.positional_soft_shadow_filter_set_quality(SHADOW_FILTERS[shadows] as RenderingServer.ShadowQuality)


## The UI is laid out for a 1152 x 648 canvas and the project stretches it (canvas_items, expand).
## Resolution independent, like Unreal's "shortest side" DPI rule and Unity's Canvas Scaler matched to
## height: the UI is a fixed share of the window's height (1080p x1.2, 1440p x1.6, 4K x2.4), so it
## looks the same at every resolution and an ultrawide sizes it like the 16:9 screen of the same
## height. Times the player's UI scale, and never so big that less than 1152 x 648 of canvas fits
## (docs/decisions/2026-12-11-ui-scaling-settings.md). Returns the canvas-to-window scale.
static func ui_scale_for(window: Vector2, user: float) -> float:
	var stretch: float = minf(window.x / UI_BASE.x, window.y / UI_BASE.y)
	if stretch <= 0.0:
		return 1.0
	var wanted: float = window.y / UI_REF_HEIGHT * UI_REF_SCALE * user
	return minf(wanted, stretch)


## Sets the root window's content scale factor so the UI ends up ui_scale_for() big.
static func apply_ui_scale() -> void:
	var root: Window = (Engine.get_main_loop() as SceneTree).root
	var window: Vector2 = Vector2(root.size)
	var stretch: float = minf(window.x / UI_BASE.x, window.y / UI_BASE.y)
	if stretch <= 0.0:
		return
	var f: float = ui_scale_for(window, ui_scale) / stretch
	if not is_equal_approx(root.content_scale_factor, f):
		root.content_scale_factor = f


## The SFX and Music buses, both into Master, made at runtime when missing.
static func ensure_buses() -> void:
	for bus: StringName in [&"SFX", &"Music"]:
		if AudioServer.get_bus_index(bus) >= 0:
			continue
		AudioServer.add_bus()
		var i: int = AudioServer.bus_count - 1
		AudioServer.set_bus_name(i, bus)
		AudioServer.set_bus_send(i, &"Master")


static func apply_audio() -> void:
	ensure_buses()
	_set_volume(0, volume_master)
	_set_volume(AudioServer.get_bus_index(&"SFX"), volume_sfx)
	_set_volume(AudioServer.get_bus_index(&"Music"), volume_music)


static func _set_volume(bus: int, linear: float) -> void:
	# A background test copy (BackgroundRun) stays silent whatever the saved volume.
	AudioServer.set_bus_mute(bus, linear <= 0.0 or (bus == 0 and BackgroundRun.active()))
	AudioServer.set_bus_volume_db(bus, linear_to_db(maxf(linear, 0.0001)))


## Puts the stored bindings into the InputMap (the rest keep the project's).
static func apply_bindings() -> void:
	_capture_defaults()
	for action: StringName in _bindings:
		_set_events(action, _filled(_bindings[action] as Array))


## The action's SLOTS bindings as the screen shows them, null where a slot is empty: the stored
## ones for a rebound action, else its first key or mouse events in the project's input map.
static func slots(action: StringName) -> Array:
	if _bindings.has(action):
		return (_bindings[action] as Array).duplicate()
	var out: Array = []
	for e: InputEvent in InputMap.action_get_events(action):
		if _event_string(e) != "" and out.size() < SLOTS:
			out.append(e)
	while out.size() < SLOTS:
		out.append(null)
	return out


## The actions this build has: ACTIONS, without DEV_ACTIONS in a live build.
static func shown_actions() -> Array[StringName]:
	if DevBalance.enabled():
		return ACTIONS.duplicate()
	return ACTIONS.filter(func(a: StringName) -> bool: return not a in DEV_ACTIONS)


## Binds `event` to `action`'s slot. The event leaves every other action (and the action's other
## slot) that had it; returns the other actions that lost it, so the screen can name the clash.
static func bind_slot(action: StringName, slot: int, event: InputEvent) -> Array[StringName]:
	_capture_defaults()
	var lost: Array[StringName] = []
	if slot < 0 or slot >= SLOTS or _event_string(event) == "":
		return lost
	for other: StringName in shown_actions():
		var cur: Array = slots(other)
		var changed: bool = false
		for i: int in SLOTS:
			if cur[i] != null and _same(cur[i] as InputEvent, event) and not (other == action and i == slot):
				cur[i] = null
				changed = true
		if other == action:
			cur[slot] = event
			changed = true
		elif changed:
			lost.append(other)
		if changed:
			_store(other, cur)
	return lost


## Empties `action`'s slot.
static func clear_slot(action: StringName, slot: int) -> void:
	_capture_defaults()
	if slot < 0 or slot >= SLOTS:
		return
	var cur: Array = slots(action)
	cur[slot] = null
	_store(action, cur)


static func _store(action: StringName, cur: Array) -> void:
	_bindings[action] = cur
	_set_events(action, _filled(cur))


static func _filled(cur: Array) -> Array:
	var out: Array = []
	for e: Variant in cur:
		if e != null:
			out.append(e)
	return out


static func reset_bindings() -> void:
	_capture_defaults()
	_bindings.clear()
	for action: StringName in _defaults:
		_set_events(action, _defaults[action] as Array)


## What the action is bound to now, as the screen shows it ("Space", "Mouse 4", "K / C").
static func binding_text(action: StringName) -> String:
	var parts: PackedStringArray = PackedStringArray()
	for e: InputEvent in InputMap.action_get_events(action):
		var t: String = event_text(e)
		if t != "":
			parts.append(t)
	return " / ".join(parts) if not parts.is_empty() else "(none)"


static func event_text(e: InputEvent) -> String:
	var k := e as InputEventKey
	if k != null:
		var code: Key = k.keycode
		if k.physical_keycode != KEY_NONE:
			code = DisplayServer.keyboard_get_keycode_from_physical(k.physical_keycode)
			if code == KEY_NONE:
				code = k.physical_keycode
		return OS.get_keycode_string(code)
	var m := e as InputEventMouseButton
	if m != null:
		return str(MOUSE_NAMES.get(m.button_index, "Mouse %d" % m.button_index))
	return ""


static func _capture_defaults() -> void:
	if not _defaults.is_empty():
		return
	PlayerInput.ensure_interact_action()
	for action: StringName in ACTIONS:
		var evs: Array[InputEvent] = []
		for e: InputEvent in InputMap.action_get_events(action):
			evs.append(e.duplicate() as InputEvent)
		_defaults[action] = evs


static func _set_events(action: StringName, events: Array) -> void:
	if not InputMap.has_action(action):
		InputMap.add_action(action)
	InputMap.action_erase_events(action)
	for e: InputEvent in events:
		InputMap.action_add_event(action, e)


static func _same(a: InputEvent, b: InputEvent) -> bool:
	return _event_string(a) != "" and _event_string(a) == _event_string(b)


## "key:<physical or plain keycode>" or "mouse:<button>"; "" for anything else.
static func _event_string(e: InputEvent) -> String:
	var k := e as InputEventKey
	if k != null:
		return "key:%d" % (k.physical_keycode if k.physical_keycode != KEY_NONE else k.keycode)
	var m := e as InputEventMouseButton
	if m != null:
		return "mouse:%d" % m.button_index
	return ""


static func _parse_event(s: String) -> InputEvent:
	var parts: PackedStringArray = s.split(":")
	if parts.size() != 2 or not parts[1].is_valid_int():
		return null
	if parts[0] == "key":
		var k := InputEventKey.new()
		k.physical_keycode = parts[1].to_int() as Key
		return k
	if parts[0] == "mouse":
		var m := InputEventMouseButton.new()
		m.button_index = parts[1].to_int() as MouseButton
		return m
	return null
