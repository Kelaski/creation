class_name AbilityFx
extends Node3D
## The effects of the abilities that have no object (docs/decisions/2026-12-05-ability-effects.md),
## as others see them, drawn every frame from the player's rewound ability state (AbilitySlots view
## state), so every game shows the same thing and nothing here is state. Your own screen's side of
## them is AbilityScreenFx (the HUD); Interlink's tether is LinkBeams (it needs both players).
## - Warp: a trail others can follow: where you blinked from, a violet afterimage of you, with
##   fainter echoes along the way; a streak from there to where you landed and sparkles hanging
##   along it, lingering about a second; a ring bursting out where you land.
## - Phantom: a ghostly mint glow over the body (phantom.gdshader) and wisps trailing off it while
##   phasing; red and throbbing while stuck inside something.
## - Hider: a puff of cartoon smoke where you vanish and where you come back.
## The afterimage, streak, ring and puffs are world effects (top level); the glow and the wisps are
## on the body, so they hide with it (your own in first person, the dead). Made and bound by Player.

## An effect went out (for the checks): "afterimage", "streak", "sparks", "ring" or "puff".
signal spawned(kind: String, node: Node3D)

const WARP_COLOR: Color = Color(0.78, 0.4, 1.0)
const PHANTOM_COLOR: Color = Color(0.45, 1.0, 0.75)
const PHANTOM_STUCK_COLOR: Color = Color(1.0, 0.25, 0.2)
const HIDER_COLOR: Color = Color(0.62, 0.66, 0.78)
const PHANTOM_SHADER: Shader = preload("res://player/phantom.gdshader")

const WARP_WINDOW: float = 0.5  ## s after a Warp use in which a jump of the drawn body is the blink
const WARP_MIN_JUMP: float = 1.5  ## m in one frame that counts as the blink (running is far less)
const AFTERIMAGE_TIME: float = 1.0  ## s the afterimage takes to fade
const ECHOES: int = 2  ## fainter afterimages spaced along the path between start and end
const STREAK_TIME: float = 1.2  ## s the streak lingers, so others can follow where they went
const SPARKS_PER_M: float = 4.0  ## sparkles left hanging along the path
const SPARK_TIME: float = 1.4
const STREAK_RADIUS: float = 0.22
const RING_TIME: float = 0.35
const RING_SIZE: float = 2.2  ## m across when it's done
const PHANTOM_FADE: float = 0.15  ## s the glow takes to come and go
const PUFF_TIME: float = 0.7  ## s a smoke puff lasts

var _p: Player
var _last_pos: Vector3
var _was_alive: bool = false
var _use_count: int = 0
var _warp_left: float = 0.0  ## s left of WARP_WINDOW
var _hidden: bool = false
var _phantom_mat: ShaderMaterial
var _phantom_strength: float = 0.0
var _stuck: float = 0.0
var _wisps: CPUParticles3D
var _overlay_on: bool = false  ## the Phantom glow is on the body's meshes
var _shared: Dictionary = {}  ## meshes and materials made once


func bind(p: Player) -> void:
	_p = p
	_last_pos = _body_pos()
	_use_count = p.slots.active_use_count
	_was_alive = p.life.alive
	_phantom_mat = ShaderMaterial.new()
	_phantom_mat.shader = PHANTOM_SHADER
	_phantom_mat.set_shader_parameter(&"tint", PHANTOM_COLOR)
	_phantom_mat.set_shader_parameter(&"stuck_tint", PHANTOM_STUCK_COLOR)
	_phantom_mat.set_shader_parameter(&"strength", 0.0)
	_wisps = _make_wisps()
	p.visuals.add_child(_wisps)


func _process(delta: float) -> void:
	if _p != null:
		update(delta)


## One frame of every effect (the checks call it directly).
func update(delta: float) -> void:
	var s: AbilitySlots = _p.slots
	var alive: bool = _p.life.alive
	var pos: Vector3 = _body_pos()
	if s.active_use_count > _use_count and s.active is WarpAbility:
		_warp_left = WARP_WINDOW
	_use_count = s.active_use_count
	if _warp_left > 0.0:
		_warp_left -= delta
		var jump: float = pos.distance_to(_last_pos)
		var reach: float = (s.active as WarpAbility).dist + 1.0 if s.active is WarpAbility else 0.0
		if alive and _was_alive and jump >= WARP_MIN_JUMP and jump <= reach:
			_warp_left = 0.0
			warp_fx(_last_pos, pos)
	var hidden: bool = s.invis_t > 0.0 and alive
	if hidden != _hidden and alive and _was_alive and not _local():
		puff(pos)  # not a death or a respawn: Hider going on or off
	_hidden = hidden
	_last_pos = pos
	_was_alive = alive
	_update_phantom(delta, alive)


## How strong the Phantom glow is now (0 none, 1 full).
func phantom_strength() -> float:
	return _phantom_strength


## How red the Phantom glow is now (0 phasing, 1 stuck).
func phantom_stuck() -> float:
	return _stuck


func wisps_node() -> CPUParticles3D:
	return _wisps


## The Warp effects for a blink from `from` to `to` (feet). Your own are left out: you see your
## blink on your screen (AbilityScreenFx).
func warp_fx(from: Vector3, to: Vector3) -> void:
	if _local():
		return
	_afterimage(from - to, 0.55, AFTERIMAGE_TIME)
	for k: int in ECHOES:  # fainter and shorter-lived toward where they landed
		var f: float = float(k + 1) / float(ECHOES + 1)
		_afterimage((from - to) * (1.0 - f), 0.55 * (1.0 - f * 0.6), AFTERIMAGE_TIME * (1.0 - f * 0.5))
	_streak(from + Vector3.UP * 0.9, to + Vector3.UP * 0.9)
	_sparks(from + Vector3.UP * 0.9, to + Vector3.UP * 0.9)
	_ring(to + Vector3.UP * 0.9, (to - from).normalized())


## A puff of smoke at `at` (feet): Hider going on or off.
func puff(at: Vector3) -> void:
	var c := CPUParticles3D.new()
	c.name = "HiderPuff"
	c.top_level = true
	c.emitting = false
	c.one_shot = true
	c.amount = 14
	c.lifetime = PUFF_TIME
	c.explosiveness = 0.95
	c.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	c.emission_sphere_radius = 0.45
	c.direction = Vector3.UP
	c.spread = 180.0
	c.initial_velocity_min = 0.6
	c.initial_velocity_max = 1.6
	c.gravity = Vector3(0.0, 0.6, 0.0)
	c.damping_min = 1.5
	c.damping_max = 2.5
	c.scale_amount_min = 0.7
	c.scale_amount_max = 1.3
	var curve := Curve.new()
	curve.add_point(Vector2(0.0, 0.5))
	curve.add_point(Vector2(0.3, 1.0))
	curve.add_point(Vector2(1.0, 0.0))
	c.scale_amount_curve = curve
	c.color_ramp = _fade_out()
	c.mesh = _ball(0.22)
	c.material_override = _soft(HIDER_COLOR, 0.75, "puff")
	c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(c)
	c.global_position = at + Vector3.UP * 0.9
	c.finished.connect(c.queue_free)
	c.emitting = true
	spawned.emit("puff", c)


func _local() -> bool:
	return _p.input.is_multiplayer_authority()


## Where the body is drawn now (RemoteView moves it for other players).
func _body_pos() -> Vector3:
	return _p.global_position


func _update_phantom(delta: float, alive: bool) -> void:
	var s: AbilitySlots = _p.slots
	var phasing: bool = s.phasing > 0.0 and alive
	_phantom_strength = move_toward(_phantom_strength, 1.0 if phasing else 0.0, delta / PHANTOM_FADE)
	_stuck = move_toward(_stuck, 1.0 if phasing and s.phase_stuck else 0.0, delta / PHANTOM_FADE)
	_wisps.emitting = phasing and not _local()
	_wisps.color = PHANTOM_COLOR.lerp(PHANTOM_STUCK_COLOR, _stuck)
	_phantom_mat.set_shader_parameter(&"strength", _phantom_strength)
	_phantom_mat.set_shader_parameter(&"stuck", _stuck)
	var on: bool = _phantom_strength > 0.0
	if not on and not _overlay_on:
		return
	_overlay_on = on
	for n: Node in _p.visuals.find_children("*", "MeshInstance3D", true, false):
		var m := n as MeshInstance3D
		if n.name == &"Bubble":
			continue
		if on:
			m.material_overlay = _phantom_mat
		elif m.material_overlay == _phantom_mat:
			m.material_overlay = null


func _make_wisps() -> CPUParticles3D:
	var c := CPUParticles3D.new()
	c.name = "PhantomWisps"
	c.emitting = false
	c.amount = 18
	c.lifetime = 0.8
	c.local_coords = false  # they trail behind as you move
	c.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	c.emission_box_extents = Vector3(0.35, 0.8, 0.35)
	c.position = Vector3(0.0, 0.9, 0.0)
	c.direction = Vector3.UP
	c.spread = 25.0
	c.initial_velocity_min = 0.4
	c.initial_velocity_max = 1.0
	c.gravity = Vector3.ZERO
	var curve := Curve.new()
	curve.add_point(Vector2(0.0, 1.0))
	curve.add_point(Vector2(1.0, 0.0))
	c.scale_amount_curve = curve
	c.color_ramp = _fade_out()
	c.mesh = _ball(0.06)
	c.material_override = _glow_vertex_color("wisp")
	c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return c


## A copy of your body `offset` from where it is now (where you blinked from, or an echo along the
## way), starting `alpha` opaque and fading over `time`.
func _afterimage(offset: Vector3, alpha: float, time: float) -> void:
	var mat := StandardMaterial3D.new()  # its own: it fades
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.albedo_color = Color(WARP_COLOR, alpha)
	mat.cull_mode = BaseMaterial3D.CULL_BACK
	var copy: Node3D = _p.visuals.copy_with(mat)
	copy.name = "WarpAfterimage"
	copy.top_level = true
	add_child(copy)
	copy.global_transform = _p.visuals.global_transform.translated(offset)
	var t: Tween = copy.create_tween().set_parallel()
	t.tween_property(mat, "albedo_color:a", 0.0, time).set_ease(Tween.EASE_IN)
	t.tween_property(copy, "scale", Vector3(0.6, 1.25, 0.6), time).set_ease(Tween.EASE_IN)
	t.chain().tween_callback(copy.queue_free)
	spawned.emit("afterimage", copy)


## A streak from where you were to where you are, thinning and fading.
func _streak(from: Vector3, to: Vector3) -> void:
	var d: Vector3 = to - from
	var dist: float = d.length()
	if dist < 0.01:
		return
	var root := Node3D.new()
	root.name = "WarpStreak"
	root.top_level = true
	var mi := MeshInstance3D.new()
	var c := CylinderMesh.new()
	c.top_radius = STREAK_RADIUS * 0.35  # thin at the start, thick where you landed
	c.bottom_radius = STREAK_RADIUS
	c.height = 1.0
	c.radial_segments = 10
	c.rings = 1
	mi.mesh = c
	var mat := StandardMaterial3D.new()  # its own: it fades
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	mat.albedo_color = Color(WARP_COLOR, 0.9)
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.rotation_degrees = Vector3(-90.0, 0.0, 0.0)  # the cylinder's +y along the root's -z
	mi.position = Vector3(0.0, 0.0, -0.5)
	root.add_child(mi)
	add_child(root)
	var dir: Vector3 = d / dist
	var up: Vector3 = Vector3.UP if absf(dir.y) < 0.99 else Vector3.RIGHT
	root.global_transform = Transform3D(Basis.looking_at(dir, up) * Basis.from_scale(Vector3(1.0, 1.0, dist)), from)
	var t: Tween = root.create_tween().set_parallel()
	t.tween_property(mat, "albedo_color:a", 0.0, STREAK_TIME).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	t.tween_property(mi, "scale", Vector3(0.3, 1.0, 0.3), STREAK_TIME).set_ease(Tween.EASE_IN)
	t.chain().tween_callback(root.queue_free)
	spawned.emit("streak", root)


## Sparkles hanging along the path from `from` to `to`, drifting and fading.
func _sparks(from: Vector3, to: Vector3) -> void:
	var d: Vector3 = to - from
	var dist: float = d.length()
	if dist < 0.01:
		return
	var c := CPUParticles3D.new()
	c.name = "WarpSparks"
	c.top_level = true
	c.emitting = false
	c.one_shot = true
	c.amount = maxi(4, roundi(dist * SPARKS_PER_M))
	c.lifetime = SPARK_TIME
	c.explosiveness = 1.0
	c.local_coords = false
	c.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	c.emission_box_extents = Vector3(0.25, 0.5, dist * 0.5)  # along the node's z: the path
	c.direction = Vector3.UP
	c.spread = 180.0
	c.initial_velocity_min = 0.1
	c.initial_velocity_max = 0.5
	c.gravity = Vector3(0.0, -0.4, 0.0)
	c.scale_amount_min = 0.7
	c.scale_amount_max = 1.4
	c.color = WARP_COLOR
	c.color_ramp = _fade_out()
	c.mesh = _ball(0.05)
	c.material_override = _glow_vertex_color("spark")
	c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(c)
	var dir: Vector3 = d / dist
	var up: Vector3 = Vector3.UP if absf(dir.y) < 0.99 else Vector3.RIGHT
	c.global_transform = Transform3D(Basis.looking_at(dir, up), from + d * 0.5)
	c.finished.connect(c.queue_free)
	c.emitting = true
	spawned.emit("sparks", c)


## A ring bursting out where you landed, facing the way you blinked.
func _ring(at: Vector3, dir: Vector3) -> void:
	var mi := MeshInstance3D.new()
	mi.name = "WarpRing"
	mi.top_level = true
	var torus := TorusMesh.new()
	torus.inner_radius = 0.42
	torus.outer_radius = 0.5
	torus.rings = 24
	torus.ring_segments = 6
	mi.mesh = torus
	var mat := StandardMaterial3D.new()  # its own: it fades
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	mat.albedo_color = WARP_COLOR
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	var axis: Vector3 = dir if dir.length() > 0.5 else Vector3.FORWARD
	var up: Vector3 = Vector3.UP if absf(axis.y) < 0.99 else Vector3.RIGHT
	# The torus lies in its xz plane: turn its y onto the blink's direction.
	mi.global_transform = Transform3D(Basis.looking_at(axis, up) * Basis(Vector3.RIGHT, PI * 0.5), at)
	var t: Tween = mi.create_tween().set_parallel()
	t.tween_property(mi, "scale", Vector3.ONE * RING_SIZE, RING_TIME).from(Vector3.ONE * 0.4).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	t.tween_property(mat, "albedo_color:a", 0.0, RING_TIME).set_ease(Tween.EASE_IN)
	t.chain().tween_callback(mi.queue_free)
	spawned.emit("ring", mi)


## White, fading to clear: a particle's color over its life (multiplied by `color`).
func _fade_out() -> Gradient:
	if not _shared.has("fade"):
		var g := Gradient.new()
		g.set_color(0, Color(1, 1, 1, 1))
		g.set_color(1, Color(1, 1, 1, 0))
		_shared["fade"] = g
	return _shared["fade"] as Gradient


func _ball(r: float) -> SphereMesh:
	var key: String = "ball %f" % r
	if not _shared.has(key):
		var m := SphereMesh.new()
		m.radius = r
		m.height = r * 2.0
		m.radial_segments = 8
		m.rings = 4
		_shared[key] = m
	return _shared[key] as SphereMesh


## A soft, flat-lit cartoon material (the smoke).
func _soft(col: Color, alpha: float, key: String) -> StandardMaterial3D:
	if not _shared.has(key):
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.vertex_color_use_as_albedo = true  # the particles fade it out
		m.albedo_color = Color(col, alpha)
		_shared[key] = m
	return _shared[key] as StandardMaterial3D


## A glowing material that takes the particles' color (the wisps).
func _glow_vertex_color(key: String) -> StandardMaterial3D:
	if not _shared.has(key):
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		m.vertex_color_use_as_albedo = true
		_shared[key] = m
	return _shared[key] as StandardMaterial3D
