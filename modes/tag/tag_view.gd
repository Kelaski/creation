class_name TagView
extends Node3D
## The tag as it looks in the world, on every game (a placeholder until it has a model): a
## glowing gem, a tall beam of light over it while it lies on the ground, and a light. It also
## carries the runner's heartbeat (TagHeartbeat, sound only).
##
## What it shows comes from the TagMatch's state, read every frame:
## * countdown, before the first pickup, and dropped: the gem turns and bobs over the tag's
##   place, with the beacon on;
## * held: the gem rides on the runner's back. It follows the runner's Player node as this game
##   displays it, not the state's tag position (only the host keeps that up to date while the
##   tag is carried). It fades with a runner hidden by Hider, light and all (as in TagRush).
##   Hidden on the runner's own screen, and while the runner is dead or isn't
##   in this game yet. In the clock's last seconds (TagTuning.highlight_time) the runner's body
##   also shows through walls in their team's color, pulsing faster toward 0 and fading with
##   Hider like the gem (PlayerVisuals.set_highlight;
##   docs/decisions/2026-12-08-tag-runner-highlight.md);
## * no match (free-for-all), and after a round or match is won: nothing. A round won on the
##   clock leaves the tag with nobody and its position at the runner's last place; popping the
##   gem off their back for the end screen would only look wrong.

@export var tag_match: TagMatch

@export_group("Worn")
## Height above the runner's feet (m).
@export var worn_height: float = 1.25
## Distance behind the runner (m).
@export var back_offset: float = 0.32

@export_group("On the ground")
## Height of the gem above the tag's place (m).
@export var hover_height: float = 1.0
## The gem bobs this far up and down from there (m).
@export var bob_height: float = 0.15
## Seconds for one bob up and down.
@export var bob_time: float = 2.0
## Turning speed (radians a second).
@export var spin_speed: float = 2.0

@export_group("Look")
@export var color: Color = Color(1.0, 0.8, 0.15)
## The gem's height (m); it is 0.8 times as wide.
@export var gem_size: float = 0.55
@export var glow: float = 2.5
@export var beacon_height: float = 40.0
@export var beacon_radius: float = 0.16
## How see-through the beacon is (0: invisible, 1: solid).
@export var beacon_alpha: float = 0.3
@export var light_range: float = 6.0
@export var light_energy: float = 2.0

@export_group("Runner highlight")
## The wall highlight's alpha (before Hider's fade). Solid, so overlapping limbs don't stack up
## into brighter patches; the pulse brightens the color instead.
@export var highlight_alpha: float = 1.0
## How far toward white the team color goes at the top of each pulse (0 at the bottom).
@export var pulse_whiten: float = 0.35
## Pulses a second as the highlight starts (15 s left) and as the clock reaches 0.
@export var pulse_slow: float = 1.0
@export var pulse_fast: float = 4.0

var gem: MeshInstance3D
var beacon: MeshInstance3D
var light: OmniLight3D
var heartbeat: TagHeartbeat  ## the runner's heartbeat (sound only)

var _time: float = 0.0
var _pulse_phase: float = 0.0  ## radians, moved on at pulse_rate
var _lit: Player  ## the runner whose wall highlight is on


func _ready() -> void:
	process_priority = 100  # after every player's TickInterpolator: the runner as this frame draws them
	gem = _build_gem()
	add_child(gem)
	beacon = _build_beacon()
	add_child(beacon)
	light = OmniLight3D.new()
	light.name = "Light"
	light.light_color = color
	light.light_energy = light_energy
	light.omni_range = light_range
	light.shadow_enabled = false
	gem.add_child(light)
	heartbeat = TagHeartbeat.new()
	heartbeat.name = "Heartbeat"
	heartbeat.tag_match = tag_match
	add_child(heartbeat)
	refresh(0.0)


func _process(delta: float) -> void:
	refresh(delta)


## Puts the gem, beacon and light where the match's state says, `delta` seconds on.
func refresh(delta: float) -> void:
	_time += delta
	heartbeat.tag_match = tag_match
	var shown: bool = false
	var on_ground: bool = false
	var opacity: float = 1.0
	var lit: Player = null
	var lit_fraction: float = -1.0
	var state: TagRound = tag_match.state if tag_match != null else null
	if state != null:
		match state.phase:
			TagRound.Phase.PREROUND, TagRound.Phase.RUSH, TagRound.Phase.DROPPED:
				shown = true
				on_ground = true
				var bob: float = sin(_time * TAU / bob_time) * bob_height
				gem.global_position = state.tag_pos + Vector3(0.0, hover_height + bob, 0.0)
				beacon.global_position = state.tag_pos + Vector3(0.0, beacon_height * 0.5, 0.0)
			TagRound.Phase.HELD:
				var runner: Player = _player(state.holder)
				if runner != null and runner.life.alive and state.holder != multiplayer.get_unique_id():
					shown = true
					opacity = runner.visuals.opacity()  # a hidden (Hider) runner's tag fades with them
					gem.global_position = runner.global_position + Vector3(0.0, worn_height, 0.0) + runner.global_basis.z * back_offset
					lit_fraction = state.highlight_fraction(int(tag_match.now_tick.call()))
					if lit_fraction >= 0.0:
						lit = runner
	if _lit != null and _lit != lit and is_instance_valid(_lit):
		_lit.visuals.set_highlight(Color.BLACK, 0.0)
	_lit = lit
	if lit != null:
		_pulse_phase = wrapf(_pulse_phase + delta * TAU * pulse_rate(lit_fraction), 0.0, TAU)
		var team: int = clampi(state.holding_team, 0, 1)
		lit.visuals.set_highlight(pulse_color(PlayerColors.TEAM[team], pulse_value()), highlight_alpha * opacity)
	else:
		_pulse_phase = 0.0
	if shown:
		gem.rotation.y = wrapf(_time * spin_speed, 0.0, TAU)
	gem.transparency = 1.0 - opacity  # solid and fully lit again on the ground
	light.light_energy = light_energy * opacity
	gem.visible = shown
	light.visible = shown
	beacon.visible = on_ground


## Pulses a second with `fraction` of the highlight window left (1 as it starts, 0 at the end).
func pulse_rate(fraction: float) -> float:
	return lerpf(pulse_fast, pulse_slow, clampf(fraction, 0.0, 1.0))


## Where in its pulse the highlight is now: 1 at the top, 0 at the bottom.
func pulse_value() -> float:
	return 0.5 + 0.5 * cos(_pulse_phase)


## The highlight's color for team color `team` at pulse value `v`.
func pulse_color(team: Color, v: float) -> Color:
	return team.lerp(Color.WHITE, pulse_whiten * clampf(v, 0.0, 1.0))


func _player(id: int) -> Player:
	if id == 0 or tag_match.combat == null:
		return null
	return tag_match.combat.player_of(id)


## An eight-sided gem: a sphere with four segments and one ring.
func _build_gem() -> MeshInstance3D:
	var mesh: SphereMesh = SphereMesh.new()
	mesh.radius = gem_size * 0.4
	mesh.height = gem_size
	mesh.radial_segments = 4
	mesh.rings = 1
	var mat: StandardMaterial3D = StandardMaterial3D.new()
	mat.albedo_color = color
	mat.roughness = 0.3
	mat.emission_enabled = true
	mat.emission = color
	mat.emission_energy_multiplier = glow
	var m: MeshInstance3D = MeshInstance3D.new()
	m.name = "Gem"
	m.mesh = mesh
	m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return m


## A thin see-through column, lit from within, that shows where the tag lies from far away.
func _build_beacon() -> MeshInstance3D:
	var mesh: CylinderMesh = CylinderMesh.new()
	mesh.top_radius = beacon_radius
	mesh.bottom_radius = beacon_radius
	mesh.height = beacon_height
	mesh.radial_segments = 8
	mesh.rings = 1
	mesh.cap_top = false
	mesh.cap_bottom = false
	var mat: StandardMaterial3D = StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mat.albedo_color = Color(color.r, color.g, color.b, beacon_alpha)
	var m: MeshInstance3D = MeshInstance3D.new()
	m.name = "Beacon"
	m.mesh = mesh
	m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return m
