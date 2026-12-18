class_name ArenaTimeOfDay
extends Node3D
## The arena's sky and light (one per arena, instanced as "TimeOfDay"): owns the WorldEnvironment,
## the sun-or-moon DirectionalLight3D and the horizon ground, and applies a TimeOfDay preset to
## them and to the arena's tod_* light groups (each light's own energy x the preset's level; a
## zero level hides the light, so it costs nothing).
##
## NetTestMap picks the preset by name (use_preset) from the lobby's settings before the arena
## enters the tree; _ready applies it. Render-only and local to each peer: never in rollback state.
## With the day/night cycle on, use_cycle starts a DayCycle instead: the time comes from netfox's
## synced tick against the match's start tick, so every game (late joiners too) shows the same light.

## The presets by name, in TimeOfDay.NAMES order (time_of_day_check keeps the two equal).
const PRESETS: Dictionary[String, TimeOfDay] = {
	"day": preload("res://world/time_of_day/presets/day.tres"),
	"golden_hour": preload("res://world/time_of_day/presets/golden_hour.tres"),
	"overcast": preload("res://world/time_of_day/presets/overcast.tres"),
	"dusk": preload("res://world/time_of_day/presets/dusk.tres"),
	"night": preload("res://world/time_of_day/presets/night.tres"),
}
const DEFAULT_PRESET: String = "day"
const SKY_SHADER: Shader = preload("res://world/time_of_day/painted_sky.gdshader")
const CLOUD_NOISE: Texture2D = preload("res://world/time_of_day/cloud_noise.tres")
## Where a light's own (scene) energy is kept, so levels never compound.
const BASE_ENERGY_META: StringName = &"tod_base_energy"
## Levels under this switch the light off (hidden).
const OFF_LEVEL: float = 0.01
## V2: the lit windows' warm glass (detail.py window_boarded, lit): its glow follows the
## tod_interior level, LIT_GLASS_GLOW x the level (dark by day).
## (Loaded, not a preloaded constant: a constant's resource read back as a copy, and the windows
## share the cached one.)
const LIT_GLASS_PATH: String = "res://assets/materials/city/glass_lit.tres"
const LIT_GLASS_GLOW: float = 0.5
## Fixture glow: the glowing part of a fixture (bulb, tube, lens, lantern glass) follows its
## light's level, its own (model) strength x glow_gain(level): dull glass when off, well over the
## glow threshold when on, so it blooms. Where a material's own strength is kept:
const BASE_GLOW_META: StringName = &"tod_base_glow"
const GLOW_OFF: float = 0.12
const GLOW_ON: float = 3.2
## Glowing materials by name (the generators' emissive keys, "bk_<key>"). Street: lamp posts and
## floodlights. Neon: signs, screens and their bulbs. Everything else that glows is a room's
## fitting (tod_interior), except the ones in GLOW_FREE, which are not lights.
const GLOW_STREET: PackedStringArray = ["lamp_glow", "flood", "uplight"]
const GLOW_NEON: PackedStringArray = ["marquee", "score", "coin", "screen", "slit_glow", "ad_glow"]
const GLOW_FREE: PackedStringArray = ["hazard", "water_sheen"]
## Displays with a picture on them (screens, marquees, a till, a fridge's shelf light): they glow
## softly (GLOW_OFF_SOFT to GLOW_ON_SOFT: never dark, they have their own power), so the picture
## never burns out to white.
const GLOW_SOFT: PackedStringArray = ["screen", "marquee", "score", "coin", "register", "fridge_light", "ad_glow", "exit"]
const GLOW_OFF_SOFT: float = 0.8
const GLOW_ON_SOFT: float = 1.3
## Sign carriers (res://assets/models/buildings/signs/): their bulbs light a sign.
const SIGN_MODELS: String = "/buildings/signs/"

## The preset applied at _ready (and by use_preset once in the tree).
@export var preset: TimeOfDay = PRESETS[DEFAULT_PRESET]
## Shadows reach this far from the camera (m): the playable arena, no further.
@export var shadow_distance: float = 80.0
@export var sky_radiance_size: Sky.RadianceSize = Sky.RADIANCE_SIZE_128
## Arena pieces smaller than this (world bounding-box diagonal, m) cast no sun shadow: bolts,
## lenses, brick lumps and other clutter whose few-centimeter shadows nobody sees, but which cost
## a shadow draw call per split (small street at dusk: 2062 -> about 1500 draw calls). 0 = off.
@export var small_caster_size: float = 0.6

## The day/night loop use_cycle runs.
@export var cycle: DayCycle = DayCycle.new()
## While the light changes, the cycle re-applies this often (seconds); during a hold, never.
@export var cycle_update_interval: float = 1.0

## True while the day/night cycle runs (use_cycle; use_preset stops it).
var cycling: bool = false
## The network tick the cycle's clock counts from (the host's tick at match start).
var cycle_origin_tick: int = 0
## Seconds into the loop at the origin tick (the start preset's key).
var cycle_start: float = 0.0
## Seconds since the origin tick. Replaceable for tests.
var cycle_clock: Callable = _network_seconds

var _cycle_preset: TimeOfDay = TimeOfDay.new()
var _cycle_wait: float = 0.0
## The hold segment (its first key) last applied, or -1: a hold is applied once.
var _cycle_held: int = -1
## The arena's tod_* lights, found once (the cycle re-applies levels every update).
var _lights: Array[Light3D] = []
var _lights_found: bool = false
## The arena's fixture materials by light group (found with the lights).
var _glows: Dictionary[BaseMaterial3D, StringName] = {}

@onready var _world_env: WorldEnvironment = $WorldEnvironment
@onready var _sun: DirectionalLight3D = $Sun

var _sky_mat: ShaderMaterial


## The name of the preset applied (or about to be), "" for an unnamed one.
var preset_name: String:
	get:
		return preset.id if preset != null else ""


## Picks a preset by name (an unknown one: DEFAULT_PRESET, with a warning). Applied now when in
## the tree, else at _ready.
func use_preset(preset_id: String) -> void:
	if not PRESETS.has(preset_id):
		push_warning("ArenaTimeOfDay: no preset called '%s' (one of %s); using %s" % [preset_id, TimeOfDay.NAMES, DEFAULT_PRESET])
		preset_id = DEFAULT_PRESET
	preset = PRESETS[preset_id]
	cycling = false
	set_process(false)
	if is_node_ready():
		apply(preset)


## Starts the day/night cycle at the start preset's place in the loop, counting from origin_tick.
## A preset outside TimeOfDay.CYCLE_NAMES (overcast, weather) plays fixed instead.
func use_cycle(start_id: String, origin_tick: int) -> void:
	if not start_id in TimeOfDay.CYCLE_NAMES:
		use_preset(start_id)
		return
	cycling = true
	cycle_origin_tick = origin_tick
	cycle_start = cycle.start_seconds(start_id)
	cycle.sample(cycle_start, _cycle_preset)
	preset = _cycle_preset
	_cycle_held = -1
	_cycle_wait = 0.0
	set_process(true)
	if is_node_ready():
		apply(preset)


## The cycle's light now, applied (skipped during a hold already applied).
func update_cycle() -> void:
	if not cycling:
		return
	var t: float = cycle_start + float(cycle_clock.call())
	var hold: int = int(cycle.segment(t)[0]) if cycle.is_hold(t) else -1
	if hold >= 0 and hold == _cycle_held:
		return
	cycle.sample(t, _cycle_preset)
	apply(_cycle_preset)
	_cycle_held = hold


func _process(delta: float) -> void:
	_cycle_wait -= delta
	if _cycle_wait > 0.0:
		return
	_cycle_wait = cycle_update_interval
	update_cycle()


func _network_seconds() -> float:
	return float(NetworkTime.tick - cycle_origin_tick) / float(maxi(NetworkTime.tickrate, 1))


func _ready() -> void:
	_build_environment()
	_drop_small_casters()
	set_process(cycling)
	apply(preset)


## Turns off sun-shadow casting on the arena's pieces under small_caster_size. Render-only:
## players and anything spawned later keep their shadows. Returns how many it turned off.
func _drop_small_casters() -> int:
	var arena: Node = get_parent()
	if arena == null or small_caster_size <= 0.0:
		return 0
	var n: int = 0
	for node: Node in arena.find_children("*", "GeometryInstance3D", true, false):
		var g: GeometryInstance3D = node as GeometryInstance3D
		if is_ancestor_of(g) or g.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF 				or g.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
			continue
		if (g.global_transform * g.get_aabb()).size.length() < small_caster_size:
			g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			n += 1
	return n


func _build_environment() -> void:
	_sky_mat = ShaderMaterial.new()
	_sky_mat.shader = SKY_SHADER
	_sky_mat.set_shader_parameter(&"cloud_noise", CLOUD_NOISE)
	var sky: Sky = Sky.new()
	sky.sky_material = _sky_mat
	sky.radiance_size = sky_radiance_size
	# Quality: the radiance map is redrawn only when a uniform changes (a preset applies). Automatic
	# picks incremental for a shader with custom uniforms, which updates it every frame.
	sky.process_mode = Sky.PROCESS_MODE_QUALITY
	var env: Environment = Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_white = 6.0
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_DEPTH
	env.fog_density = 1.0
	env.fog_sky_affect = 0.0
	env.fog_aerial_perspective = 0.0
	env.glow_enabled = true
	env.glow_hdr_threshold = 1.0
	env.glow_bloom = 0.0  # bloom only over the threshold (lit fixtures), never a haze on bright walls
	_world_env.environment = env
	# The player's brightness, glow and ambient occlusion (Video settings), now and on every change.
	_world_env.add_to_group(VideoQuality.GROUP)
	VideoQuality.apply_environment(env)
	_sun.shadow_enabled = true
	# Two cascades, not four: a low (dusk) sun's four splits tripled the street view's draw calls.
	_sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	_sun.directional_shadow_max_distance = shadow_distance
	_sun.shadow_normal_bias = 1.5
	_sun.shadow_blur = 1.5


## Applies p to the sky, sun or moon, ambient, fog, glow and the arena's tod_* lights.
func apply(p: TimeOfDay) -> void:
	if p == null:
		return
	preset = p
	if not is_node_ready():
		return
	for key: String in ["sky_top", "sky_horizon", "sky_ground", "sky_curve", "cloud_cover", "cloud_light",
			"cloud_shade", "stars", "disk_color", "disk_size", "disk_glow", "is_moon", "skyline_color",
			"skyline_windows"]:
		var v: Variant = p.get(key)
		_sky_mat.set_shader_parameter(StringName(key), v)
	var env: Environment = _world_env.environment
	env.ambient_light_color = p.ambient_color
	env.ambient_light_energy = p.ambient_energy
	env.fog_light_color = p.fog_color
	env.fog_depth_begin = p.fog_begin
	env.fog_depth_end = p.fog_end
	env.fog_depth_curve = p.fog_curve
	env.glow_intensity = p.glow_intensity
	env.tonemap_exposure = p.exposure
	env.adjustment_saturation = p.saturation  # VideoQuality turns adjustments on, with the brightness
	env.adjustment_contrast = p.contrast
	var dir: Vector3 = p.light_direction()
	_sky_mat.set_shader_parameter(&"light_dir", -dir)  # toward the light: the disk, glow, cloud rim
	var up: Vector3 = Vector3.UP if absf(dir.y) < 0.99 else Vector3.FORWARD
	_sun.global_basis = Basis.looking_at(dir, up)
	_sun.light_color = p.light_color
	_sun.light_energy = p.light_energy
	_sun.shadow_opacity = p.shadow_opacity
	apply_light_levels(p)


## Scales every tod_* light under the arena (this node's parent) by p's level for its group.
func apply_light_levels(p: TimeOfDay) -> void:
	var arena: Node = get_parent()
	if arena == null:
		return
	if not _lights_found or not cycling:  # fixed presets apply rarely: look afresh each time
		_lights.clear()
		for group: StringName in TimeOfDay.GROUPS:
			for n: Node in get_tree().get_nodes_in_group(group):
				if n is Light3D and arena.is_ancestor_of(n):
					_lights.append(n as Light3D)
		_find_glows(arena)
		_lights_found = cycling
	if MoverShadows.lamps_lit != (p.street_level >= 1.0):  # dusk and night; golden hour keeps its long shadows
		MoverShadows.lamps_lit = p.street_level >= 1.0
		MoverShadows.refresh(get_tree())
	for l: Light3D in _lights:
		if is_instance_valid(l):
			set_light_level(l, light_level(l, p.level(_group_of(l))))
	# The material is shared by every lit window (render-only, so a shared resource is fine).
	var glass: StandardMaterial3D = load(LIT_GLASS_PATH) as StandardMaterial3D
	glass.emission_energy_multiplier = LIT_GLASS_GLOW * p.level(TimeOfDay.GROUP_INTERIOR)
	for m: BaseMaterial3D in _glows:
		m.emission_energy_multiplier = (m.get_meta(BASE_GLOW_META) as float) * glow_gain(p.level(_glows[m]), is_soft_glow(m))


## Every fixture material under the arena, with its light group. A model's materials are shared
## by all its copies (render-only, like the lit glass), so there are few.
func _find_glows(arena: Node) -> void:
	_glows.clear()
	for n: Node in arena.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = n as MeshInstance3D
		if mi.mesh == null:
			continue
		for s: int in mi.mesh.get_surface_count():
			var m: BaseMaterial3D = mi.get_active_material(s) as BaseMaterial3D
			if m == null or not m.emission_enabled or _glows.has(m):
				continue
			var g: StringName = glow_group(m)
			if g == &"":
				continue
			if not m.has_meta(BASE_GLOW_META):
				m.set_meta(BASE_GLOW_META, m.emission_energy_multiplier)
			_glows[m] = g


## The light group a glowing material belongs to, or &"" when it is not a fixture (the lit window
## glass has its own rule; hazard blinkers and water are not lights).
static func glow_group(m: BaseMaterial3D) -> StringName:
	if m.resource_path == LIT_GLASS_PATH:
		return &""
	var key: String = m.resource_name.trim_prefix("bk_")
	if key.is_empty() or key in GLOW_FREE:
		return &""
	if key in GLOW_STREET:
		return TimeOfDay.GROUP_STREET
	if key in GLOW_NEON or key.begins_with("neon") or m.resource_path.contains(SIGN_MODELS):
		return TimeOfDay.GROUP_NEON
	return TimeOfDay.GROUP_INTERIOR


## True for a display (GLOW_SOFT): it glows softly.
static func is_soft_glow(m: BaseMaterial3D) -> bool:
	return m.resource_name.trim_prefix("bk_") in GLOW_SOFT


## How strongly a fixture glows at its light's level, as a factor of its own strength.
static func glow_gain(level: float, soft: bool = false) -> float:
	if soft:
		return lerpf(GLOW_OFF_SOFT, GLOW_ON_SOFT, clampf(level, 0.0, 1.0))
	return lerpf(GLOW_OFF, GLOW_ON, clampf(level, 0.0, 1.5))


static func _group_of(l: Node) -> StringName:
	for g: StringName in TimeOfDay.GROUPS:
		if l.is_in_group(g):
			return g
	return &""


## A light's level from its group's: a shop's fluorescents (tod_shop) never under SHOP_LEVEL.
static func light_level(n: Node, group_level: float) -> float:
	if n.is_in_group(TimeOfDay.GROUP_SHOP):
		return maxf(group_level, TimeOfDay.SHOP_LEVEL)
	return group_level


## One light at `level` x its own energy; hidden below OFF_LEVEL (a BlinkLight held dark).
static func set_light_level(l: Light3D, level: float) -> void:
	if not l.has_meta(BASE_ENERGY_META):
		var own: float = l.light_energy
		if l is FlickerLight:
			own = (l as FlickerLight).steady_energy()
		l.set_meta(BASE_ENERGY_META, own)
	var e: float = (l.get_meta(BASE_ENERGY_META) as float) * level
	if l is FlickerLight:
		(l as FlickerLight).set_steady_energy(e)
	else:
		l.light_energy = e
	if l is BlinkLight:
		(l as BlinkLight).lit = level >= OFF_LEVEL
		if not (l as BlinkLight).lit:
			l.visible = false
	else:
		l.visible = level >= OFF_LEVEL
