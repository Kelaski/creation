class_name PlayerVisuals
extends Node3D
## The body others see (docs/decisions/2026-12-07-player-model-hitboxes.md): the cartoon model
## (player.glb, the "Body" child) with one mesh per hitbox part. Hidden for your own player (first
## person) and while dead; the body takes the player's color; crouching eases every part
## into the crouched pose with PlayerHitboxes.part_transform, the same numbers the hitboxes use, and
## the arms and the held gun drop with the torso; a quick squash on landing.

const OUTLINE_SHADER: Shader = preload("res://player/outline.gdshader")
const BUBBLE_SHADER: Shader = preload("res://player/bubble.gdshader")
const DEFAULT_HIDER: HiderAbility = preload("res://abilities/active/hider.tres")
## The Bubble's color (bubble.gdshader's tint; your own screen's vignette matches it).
const BUBBLE_COLOR: Color = Color(0.35, 0.9, 1.0)
## How fast the bubble's hit flash fades (per second).
const FLASH_FADE: float = 5.0

## How long the body takes to ease into or out of the crouch pose (s). The hitboxes snap with
## the (rewound) crouch state; only the drawing eases, like the camera's eye height.
@export var crouch_time: float = 0.12
## How much the body glows in its own color, so players stand out in shade and at night (0 = none).
@export var self_light: float = 0.25
@export var land_squash: float = 0.15
@export var squash_recover: float = 4.0

var _crouched: bool = false
var _squash: float = 0.0
var _local: bool = false
var _dead: bool = false
var _bubble: MeshInstance3D
var _flash: float = 0.0  ## the bubble's hit flash, 1 on a hit fading to 0
var _slots: AbilitySlots
var _motor: Motor
var _life: Life  ## the body is hidden while this says dead (whatever events fired)
var _cloak: ShaderMaterial  ## Hider's cloak on this body (Cloak), made the first time it is hidden
var _cloaked: bool = false  ## drawn with the cloak now
static var _scan_mat: StandardMaterial3D
static var _outline_stencil: Shader  ## the outline, also writing HIGHLIGHT_STENCIL (made from OUTLINE_SHADER)
var _crouch_blend: float = 0.0  ## 0 standing .. 1 crouched, as drawn
var _parts: Dictionary = {}  ## hitbox part name -> its MeshInstance3D in the model
var _skin: StandardMaterial3D  ## the body's material, in the player's color
var _arms: MeshInstance3D  ## the arms holding the gun: drawn, not hittable; crouch by their "crouch" shape key
var _highlight: Dictionary[MeshInstance3D, MeshInstance3D] = {}  ## body mesh -> its "Highlight" child (Tag's wall highlight), made on first use
var _highlight_mat: StandardMaterial3D
var _stencil_mark: StandardMaterial3D  ## draws nothing; marks the held gun's pixels for the highlight's stencil test
## The stencil value the highlighted runner's visible body and gun write, so the highlight skips
## them (no glow on their own hands, or behind their gun) and draws each pixel once.
const HIGHLIGHT_STENCIL: int = 8
var _highlight_alpha: float = 0.0
var _crouch_keys: Dictionary[MeshInstance3D, int] = {}  ## MeshInstance3D -> its "crouch" shape key index (the arms, the chest's shoulders)
@onready var _world_model: Node3D = get_node_or_null(^"WorldModel") as Node3D


func _ready() -> void:
	var body: Node = get_node_or_null(^"Body")
	if body == null:
		return
	for part: Dictionary in PlayerHitboxes.PARTS:
		var mi := body.find_child(String(part.name), true, false) as MeshInstance3D
		if mi != null:
			_parts[part.name] = mi
	_arms = body.find_child("arms", true, false) as MeshInstance3D
	for mi: MeshInstance3D in body_meshes():
		var key: int = mi.find_blend_shape_by_name(&"crouch")
		if key >= 0:
			_crouch_keys[mi] = key
	_pose()


## The model's meshes: one per hitbox part, and the arms.
func body_meshes() -> Array[MeshInstance3D]:
	var out: Array[MeshInstance3D] = []
	for mi: MeshInstance3D in _parts.values():
		out.append(mi)
	if _arms != null:
		out.append(_arms)
	return out


## The model part for hitbox part `name`, or "arms" (null if missing).
func part_mesh(name: String) -> MeshInstance3D:
	if name == "arms":
		return _arms
	return _parts.get(name) as MeshInstance3D


## 0 standing .. 1 crouched, as the body is drawn now.
func crouch_blend() -> float:
	return _crouch_blend


## The components whose (rewound) state the body shows: Hider's invisibility.
func bind(slots: AbilitySlots, motor: Motor, life: Life = null) -> void:
	_slots = slots
	_motor = motor
	_life = life


## How visible the body is: 1, or Hider's opacity while hidden (the same on every game, as the time
## left, speed and stance are rewound state). Name tags and the tag beacon fade by it; the body
## itself is drawn with the cloak (cloak_strength) instead.
func opacity() -> float:
	var h: HiderAbility = _hider()
	return 1.0 if h == null else h.opacity(_motor)


## How strongly the cloak bends what is behind (cloak.gdshaderinc): -1 not hidden, 0 standing still
## (Hider's still opacity) up to 1 moving (its moving opacity).
func cloak_strength() -> float:
	var h: HiderAbility = _hider()
	if h == null:
		return -1.0
	if h.moving_opacity <= h.still_opacity:
		return 0.0
	return clampf(inverse_lerp(h.still_opacity, h.moving_opacity, h.opacity(_motor)), 0.0, 1.0)


## The Hider hiding this player now, or null. Hidden is the time left alone: a game that draws
## someone else with a stale ability (a mid-match join) still hides them, at Hider's numbers.
func _hider() -> HiderAbility:
	if _slots == null or _slots.invis_t <= 0.0 or _motor == null:
		return null
	var h: HiderAbility = _slots.active as HiderAbility
	return h if h != null else DEFAULT_HIDER


## UAV (placeholder): a copy of the body as it stands now, drawn only as an outline that shows
## through walls (TagRush body_copy with scan_outline.tres). The caller adds it to the scene.
func scan_copy() -> Node3D:
	if _scan_mat == null:
		_scan_mat = StandardMaterial3D.new()
		_scan_mat.render_priority = 10
		_scan_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		_scan_mat.no_depth_test = true
		_scan_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_scan_mat.cull_mode = BaseMaterial3D.CULL_FRONT
		_scan_mat.albedo_color = Color(1, 0.22, 0.18, 0.6)
		_scan_mat.grow = true
		_scan_mat.grow_amount = 0.035
	var root: Node3D = copy_with(_scan_mat)
	root.name = "ScanCopy"
	return root


## Tag's countdown wall highlight (docs/decisions/2026-12-08-tag-runner-highlight.md): the body
## drawn again as a glowing shell in `c` over everything, walls too, at `alpha` (0: off). Each body
## mesh gets a "Highlight" child with the same mesh, so it follows the pose and the crouch, and the
## cloak and Phantom leave it alone (the caller fades it with opacity() instead). TagView sets it
## every frame from the synced tag state. Render-only.
func set_highlight(c: Color, alpha: float) -> void:
	_highlight_alpha = maxf(alpha, 0.0)
	if _highlight_alpha <= 0.0 and _highlight.is_empty():
		return
	if _highlight_mat == null:
		_highlight_mat = StandardMaterial3D.new()
		_highlight_mat.render_priority = 10
		_highlight_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		# Only where something is in front of it: a wall, not the plain-sight body with its outline.
		_highlight_mat.depth_test = BaseMaterial3D.DEPTH_TEST_INVERTED
		_highlight_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_highlight_mat.cull_mode = BaseMaterial3D.CULL_BACK
		_highlight_mat.grow = true
		_highlight_mat.grow_amount = 0.035
		_highlight_mat.stencil_mode = BaseMaterial3D.STENCIL_MODE_CUSTOM
		_highlight_mat.stencil_flags = BaseMaterial3D.STENCIL_FLAG_READ | BaseMaterial3D.STENCIL_FLAG_WRITE
		_highlight_mat.stencil_compare = BaseMaterial3D.STENCIL_COMPARE_NOT_EQUAL
		_highlight_mat.stencil_reference = HIGHLIGHT_STENCIL
	if _highlight.is_empty():
		for mi: MeshInstance3D in body_meshes():
			var h := MeshInstance3D.new()
			h.name = "Highlight"
			h.mesh = mi.mesh
			h.material_override = _highlight_mat
			h.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.add_child(h)
			_highlight[mi] = h
		_pose()
	_highlight_mat.albedo_color = Color(c.r, c.g, c.b, _highlight_alpha)
	var on: bool = _highlight_alpha > 0.0
	for h: MeshInstance3D in _highlight.values():
		h.visible = on
	_mark_stencil(on)


## Makes this runner's visible body and held gun write HIGHLIGHT_STENCIL (on) or stop (off).
func _mark_stencil(on: bool) -> void:
	if _skin != null:
		_skin.stencil_mode = BaseMaterial3D.STENCIL_MODE_CUSTOM if on else BaseMaterial3D.STENCIL_MODE_DISABLED
		_skin.stencil_flags = BaseMaterial3D.STENCIL_FLAG_WRITE
		_skin.stencil_compare = BaseMaterial3D.STENCIL_COMPARE_ALWAYS
		_skin.stencil_reference = HIGHLIGHT_STENCIL
		var line := _skin.next_pass as ShaderMaterial
		if line != null:
			if _outline_stencil == null:
				_outline_stencil = Shader.new()
				var code: String = OUTLINE_SHADER.code
				var at: int = code.find(";", code.find("render_mode")) + 1
				_outline_stencil.code = code.insert(at, "\nstencil_mode write, compare_always, %d;" % HIGHLIGHT_STENCIL)
			line.shader = _outline_stencil if on else OUTLINE_SHADER
	if _world_model == null:
		return
	if on and _stencil_mark == null:
		_stencil_mark = StandardMaterial3D.new()
		_stencil_mark.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		_stencil_mark.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_stencil_mark.albedo_color = Color(0, 0, 0, 0)
		_stencil_mark.render_priority = -10  # before the highlight (10)
		_stencil_mark.stencil_mode = BaseMaterial3D.STENCIL_MODE_CUSTOM
		_stencil_mark.stencil_flags = BaseMaterial3D.STENCIL_FLAG_WRITE
		_stencil_mark.stencil_compare = BaseMaterial3D.STENCIL_COMPARE_ALWAYS
		_stencil_mark.stencil_reference = HIGHLIGHT_STENCIL
	for n: Node in _world_model.find_children("*", "MeshInstance3D", true, false):
		var g := n as MeshInstance3D
		if on and g.material_overlay == null:  # Phantom's glow keeps the overlay while it's on
			g.material_overlay = _stencil_mark
		elif not on and g.material_overlay != null and g.material_overlay == _stencil_mark:
			g.material_overlay = null


## Whether the visible body writes the highlight's stencil (it does while highlighted).
func body_marks_stencil() -> bool:
	return _skin != null and _skin.stencil_mode == BaseMaterial3D.STENCIL_MODE_CUSTOM \
			and (_skin.next_pass as ShaderMaterial).shader.code.contains("stencil_mode write")


## The wall highlight's alpha as last set (0: off).
func highlight_alpha() -> float:
	return _highlight_alpha


## The wall highlight's color as last set (no alpha).
func highlight_color() -> Color:
	if _highlight_mat == null:
		return Color.BLACK
	var c: Color = _highlight_mat.albedo_color
	return Color(c.r, c.g, c.b)


## The wall highlight ignores depth, so walls don't hide it.
func highlight_draws_over_walls() -> bool:
	return _highlight_mat != null and _highlight_mat.depth_test == BaseMaterial3D.DEPTH_TEST_INVERTED and not _highlight.is_empty()


## A copy of the body as it stands now, every visible mesh drawn with `mat` (UAV's scan outline,
## Warp's afterimage). The caller adds it to the scene, at this node's global transform.
func copy_with(mat: Material) -> Node3D:
	var root := Node3D.new()
	for n: Node in find_children("*", "MeshInstance3D", true, false):
		var src := n as MeshInstance3D
		if src == _bubble or src.name == &"Highlight" or src.mesh == null or not src.is_visible_in_tree():  # not a stowed ability prop
			continue
		var m := MeshInstance3D.new()
		m.mesh = src.mesh
		m.material_override = mat
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.transform = global_transform.affine_inverse() * src.global_transform
		root.add_child(m)
	return root


## The player's lobby color on the whole body (a plain figure, no clothes yet), set as surface
## overrides, so Hider's cloak (material_override) still covers it.
func set_color(c: Color) -> void:
	if _skin == null:
		_skin = StandardMaterial3D.new()
		_skin.roughness = 0.7
		_skin.emission_enabled = true
		_skin.emission_energy_multiplier = self_light
		var line := ShaderMaterial.new()
		line.shader = OUTLINE_SHADER
		_skin.next_pass = line  # part of the skin, so the cloak (material_override) hides it too
	_skin.albedo_color = c
	_skin.emission = c
	for mi: MeshInstance3D in body_meshes():
		for i: int in mi.mesh.get_surface_count():
			var m: Material = mi.mesh.surface_get_material(i)
			if m != null and m.resource_name.ends_with("body"):
				mi.set_surface_override_material(i, _skin)


## The body's color now (the player's color).
func body_color() -> Color:
	return _skin.albedo_color if _skin != null else Color.WHITE


func setup(local: bool) -> void:
	_local = local
	visible = not _local and not _dead


## Follows the bound Life every frame (see _process); callable directly without one.
func set_dead(dead: bool) -> void:
	_dead = dead
	visible = not _local and not _dead


## PlayerEvents bubble_changed: the Bubble shield round the body (bubble.gdshader).
func set_bubble(up: bool) -> void:
	if _bubble == null:
		_bubble = MeshInstance3D.new()
		_bubble.name = "Bubble"
		var mesh := SphereMesh.new()
		mesh.radius = 1.1
		mesh.height = 2.2
		mesh.radial_segments = 48
		mesh.rings = 24
		_bubble.mesh = mesh
		var mat := ShaderMaterial.new()
		mat.shader = BUBBLE_SHADER
		mat.set_shader_parameter(&"tint", BUBBLE_COLOR)
		_bubble.material_override = mat
		_bubble.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_bubble.position = Vector3(0, 0.9, 0)
		add_child(_bubble)
	_bubble.visible = up
	if not up:
		_flash = 0.0


## Health struck: a hit landed, so an up bubble flashes white.
func on_struck() -> void:
	if _bubble != null and _bubble.visible:
		_flash = 1.0


## How white the bubble's hit flash is now (1 just hit, 0 none).
func bubble_flash() -> float:
	return _flash


func set_crouched(crouching: bool) -> void:
	_crouched = crouching


func on_landed(fall_speed: float) -> void:
	_squash = clampf(fall_speed / 60.0, 0.0, land_squash)


func _process(delta: float) -> void:
	if _life != null and _life.alive == _dead:
		set_dead(not _life.alive)
	_squash = move_toward(_squash, 0.0, squash_recover * land_squash * delta)
	var target: float = 1.0 if _crouched else 0.0
	if _crouch_blend != target:
		_crouch_blend = move_toward(_crouch_blend, target, delta / maxf(crouch_time, 0.001))
		_pose()
	scale.y = 1.0 - _squash
	if _flash > 0.0:
		_flash = move_toward(_flash, 0.0, FLASH_FADE * delta)
		(_bubble.material_override as ShaderMaterial).set_shader_parameter(&"flash", _flash)
	var cs: float = cloak_strength()
	if cs >= 0.0:  # every frame while hidden: the held gun can be rebuilt
		if _cloak == null:
			_cloak = Cloak.material(false)
		_cloak.set_shader_parameter(&"cloak_strength", cs)
		var skip: Array[Node] = [_bubble]
		skip.append_array(_highlight.values())  # Tag's wall highlight fades with opacity() instead
		Cloak.cover(self, _cloak, skip)
		_set_shadow(false)
		_cloaked = true
	elif _cloaked:
		Cloak.uncover(self)
		_set_shadow(true)
		_cloaked = false


## Puts every model part, and the held gun with the torso, at the drawn crouch blend.
func _pose() -> void:
	for part: Dictionary in PlayerHitboxes.PARTS:
		var mi := _parts.get(part.name) as MeshInstance3D
		if mi != null:
			mi.transform = PlayerHitboxes.part_transform(part, _crouch_blend)
	for mi: MeshInstance3D in _crouch_keys:
		mi.set_blend_shape_value(_crouch_keys[mi], _crouch_blend)
		var h: MeshInstance3D = _highlight.get(mi)
		if h != null:
			h.set_blend_shape_value(_crouch_keys[mi], _crouch_blend)
	if _world_model != null:
		_world_model.position = PlayerHitboxes.ARMS_CROUCH_SHIFT * _crouch_blend


## A cloaked body casts no shadow: a full shadow would give a hidden player away.
func _set_shadow(on: bool) -> void:
	for mi: MeshInstance3D in body_meshes():
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if on \
				else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
