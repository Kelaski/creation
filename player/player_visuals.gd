class_name PlayerVisuals
extends Node3D
## The body others see (docs/decisions/2026-12-07-player-model-hitboxes.md): the cartoon model
## (player.glb, the "Body" child), one skinned mesh on a 17-bone skeleton. Hidden for your own player
## (first person) and while dead; the body takes the player's color. A PlayerAnimator moves it
## (docs/decisions/2026-12-08-player-animations.md): clips for what the player is doing, the aim
## bend, and the arms on the held gun. Drawn only: the hitboxes never follow the animation.

const OUTLINE_SHADER: Shader = preload("res://player/outline.gdshader")
const BODY_SHADER: Shader = preload("res://player/body.gdshader")
const BUBBLE_SHADER: Shader = preload("res://player/bubble.gdshader")
const DEFAULT_HIDER: HiderAbility = preload("res://abilities/active/hider.tres")
## How often a server with no player of its own poses the bodies: only ragdolls start from them there
## (docs/decisions/2026-12-19-server-unseen.md).
const SERVER_POSE_HZ: float = 30.0
## The Bubble's color (bubble.gdshader's tint; your own screen's vignette matches it).
const BUBBLE_COLOR: Color = Color(0.35, 0.9, 1.0)
## How fast the bubble's hit flash fades (per second).
const FLASH_FADE: float = 5.0

## How much the body glows in its own color, so players stand out in shade and at night (0 = none).
@export var self_light: float = 0.6
## The pale light along a living body's silhouette (body.gdshader): its strength, and how far from the
## player's color toward white it is.
@export var rim: float = 1.0
@export var rim_whiteness: float = 0.55
## The glow of a dead body: less than a living one's, so nobody takes it for a player.
const DEAD_SELF_LIGHT: float = 0.25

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
static var _stencil_shaders: Dictionary[Shader, Shader] = {}  ## body and outline shader -> the same, also writing HIGHLIGHT_STENCIL
var _live: ShaderMaterial  ## the living body's material (BODY_SHADER), in the player's color
var _skin: StandardMaterial3D  ## the dead body's (Ragdolls, Gore), in the same color without the rim
var _body: MeshInstance3D  ## the model's one skinned mesh
var _animator: PlayerAnimator
var _highlight: Dictionary[MeshInstance3D, MeshInstance3D] = {}  ## body mesh -> its "Highlight" child (Tag's wall highlight), made on first use
var _highlight_mat: StandardMaterial3D
var _stencil_mark: StandardMaterial3D  ## draws nothing; marks the held gun's pixels for the highlight's stencil test
## The stencil value the highlighted runner's visible body and gun write, so the highlight skips
## them (no glow on their own hands, or behind their gun) and draws each pixel once.
const HIGHLIGHT_STENCIL: int = 8
var _highlight_alpha: float = 0.0
@onready var _model: Node3D = get_node_or_null(^"Body") as Node3D
@onready var _world_model: WorldModel = get_node_or_null(^"WorldModel") as WorldModel


func _ready() -> void:
	if _model != null:
		_body = _model.find_child("body", true, false) as MeshInstance3D
		if _body != null:
			MoverShadows.want(_body, true)


## The model's meshes (one: the skinned body).
func body_meshes() -> Array[MeshInstance3D]:
	var out: Array[MeshInstance3D] = []
	if _body != null:
		out.append(_body)
	return out


## The model's skinned mesh (null if missing).
func body_mesh() -> MeshInstance3D:
	return _body


## Where the left hand is now, in this node's frame (`fallback` before the body has been posed):
## where another player's rope and magnet start.
func left_hand(fallback: Vector3) -> Vector3:
	var pose: PlayerPose = _animator.pose() if _animator != null else null
	if pose == null or not pose.posed or not pose.active:
		return fallback
	var sk: Skeleton3D = pose.get_skeleton()
	return global_transform.affine_inverse() * sk.global_transform * pose.final[sk.find_bone("hand_l")].origin


## What moves the body (null before bind).
func animator() -> PlayerAnimator:
	return _animator


## The components whose (rewound) state the body shows: Hider's invisibility, and what the motor
## is doing (the animator's clips).
func bind(slots: AbilitySlots, motor: Motor, life: Life = null) -> void:
	_slots = slots
	_motor = motor
	_life = life
	if _animator == null and _model != null and motor != null:
		_animator = PlayerAnimator.new()
		_animator.name = "Animator"
		add_child(_animator)
		_animator.setup(_model, get_parent() as CharacterBody3D, motor, _world_model, slots)
		_animator.set_active(not _local)
		if Lobby.dedicated:
			_animator.set_step(1.0 / SERVER_POSE_HZ, randf() / SERVER_POSE_HZ)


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
			var sk: Node = mi.get_node_or_null(mi.skeleton)
			if mi.skin != null and sk != null:  # on the body's skeleton, so it follows the animation
				h.skin = mi.skin
				h.skeleton = h.get_path_to(sk)
			_highlight[mi] = h
	_highlight_mat.albedo_color = Color(c.r, c.g, c.b, _highlight_alpha)
	var on: bool = _highlight_alpha > 0.0
	for h: MeshInstance3D in _highlight.values():
		h.visible = on
	_mark_stencil(on)


## Makes this runner's visible body and held gun write HIGHLIGHT_STENCIL (on) or stop (off).
func _mark_stencil(on: bool) -> void:
	if _live != null:
		_live.shader = _with_stencil(BODY_SHADER) if on else BODY_SHADER
		(_live.next_pass as ShaderMaterial).shader = _with_stencil(OUTLINE_SHADER) if on else OUTLINE_SHADER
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


## `shader`, also writing HIGHLIGHT_STENCIL; made once.
static func _with_stencil(shader: Shader) -> Shader:
	if not _stencil_shaders.has(shader):
		var made := Shader.new()
		var at: int = shader.code.find(";", shader.code.find("shader_type")) + 1
		made.code = shader.code.insert(at, "\nstencil_mode write, compare_always, %d;" % HIGHLIGHT_STENCIL)
		_stencil_shaders[shader] = made
	return _stencil_shaders[shader]


## Whether the visible body writes the highlight's stencil (it does while highlighted).
func body_marks_stencil() -> bool:
	return _live != null and _live.shader == _with_stencil(BODY_SHADER) \
			and (_live.next_pass as ShaderMaterial).shader == _with_stencil(OUTLINE_SHADER)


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
	var inv: Transform3D = global_transform.affine_inverse()
	for n: Node in find_children("*", "MeshInstance3D", true, false):
		var src := n as MeshInstance3D
		if src == _bubble or src.name == &"Highlight" or src.mesh == null or not src.is_visible_in_tree():  # not a stowed ability prop
			continue
		var m := MeshInstance3D.new()
		m.mesh = src.mesh
		m.material_override = mat
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var sk := src.get_node_or_null(src.skeleton) as Skeleton3D
		if src.skin != null and sk != null:  # the body: on a skeleton frozen in this frame's pose
			var frozen: Skeleton3D = _frozen(sk)
			frozen.transform = inv * sk.global_transform
			root.add_child(frozen)
			m.skin = src.skin
			m.transform = sk.global_transform.affine_inverse() * src.global_transform
			frozen.add_child(m)
			m.skeleton = ^".."
		else:
			m.transform = inv * src.global_transform
			root.add_child(m)
	return root


## The body's pose as last drawn, for its ragdoll: the hips' place and every bone's turn, in the world.
func packed_pose() -> PackedByteArray:
	var sk := _body.get_node(_body.skeleton) as Skeleton3D
	if _animator != null:
		_animator.pose_now()
	var frozen: Skeleton3D = _frozen(sk)
	var turns: Array[Quaternion] = []
	for i: int in frozen.get_bone_count():
		turns.append((sk.global_basis * frozen.get_bone_global_pose(i).basis).get_rotation_quaternion())
	var hips: Vector3 = sk.global_transform * frozen.get_bone_global_pose(frozen.find_bone("hips")).origin
	frozen.free()
	return Ragdoll.pack_pose(hips, turns)


## How each bone is moving on the body right now (world; not the player's own speed): see
## PlayerAnimator.motion_now. Only for a body that is about to become a ragdoll.
func motion_now() -> Dictionary[StringName, PackedVector3Array]:
	return _animator.motion_now() if _animator != null else {} as Dictionary[StringName, PackedVector3Array]


## Where `bone`'s joint is as last drawn (world).
func bone_at(bone: StringName) -> Vector3:
	var sk := _body.get_node(_body.skeleton) as Skeleton3D
	var i: int = sk.find_bone(bone)
	var pose: PlayerPose = _animator.pose() if _animator != null else null
	if pose != null and pose.posed and pose.active:
		return sk.global_transform * pose.final[i].origin
	return sk.global_transform * sk.get_bone_global_pose(i).origin


## The material of this player's dead body, in their color (null before set_color).
func skin() -> Material:
	return _skin


## A copy of `sk` holding the pose the body was last drawn in (PlayerPose.final: the clips plus
## the aim bend and the arms), or its plain pose where nothing has posed it yet.
func _frozen(sk: Skeleton3D) -> Skeleton3D:
	var out := Skeleton3D.new()
	var pose: PlayerPose = _animator.pose() if _animator != null else null
	var posed: bool = pose != null and pose.posed and pose.final.size() == sk.get_bone_count()
	for i: int in sk.get_bone_count():
		out.add_bone(sk.get_bone_name(i))
		out.set_bone_parent(i, sk.get_bone_parent(i))
		out.set_bone_rest(i, sk.get_bone_rest(i))
		out.set_bone_pose(i, sk.get_bone_pose(i))
	if posed:
		for i: int in sk.get_bone_count():  # parents come first in the model
			out.set_bone_global_pose(i, pose.final[i])
	return out


## The player's lobby color on the whole body (a plain figure, no clothes yet), set as surface
## overrides, so Hider's cloak (material_override) still covers it.
func set_color(c: Color) -> void:
	if _skin == null:
		_skin = StandardMaterial3D.new()
		_skin.roughness = 0.7
		_skin.emission_enabled = true
		_skin.emission_energy_multiplier = DEAD_SELF_LIGHT
		var line := ShaderMaterial.new()
		line.shader = OUTLINE_SHADER
		_skin.next_pass = line
		_live = ShaderMaterial.new()
		_live.shader = BODY_SHADER
		_live.set_shader_parameter(&"self_light", self_light)
		_live.set_shader_parameter(&"rim", rim)
		_live.next_pass = line.duplicate() as ShaderMaterial  # part of the skin, so the cloak (material_override) hides it too
	_skin.albedo_color = c
	_skin.emission = c
	_live.set_shader_parameter(&"body_color", c)
	_live.set_shader_parameter(&"rim_color", c.lerp(Color.WHITE, rim_whiteness))
	for mi: MeshInstance3D in body_meshes():
		for i: int in mi.mesh.get_surface_count():
			var m: Material = mi.mesh.surface_get_material(i)
			if m != null and m.resource_name.ends_with("body"):
				mi.set_surface_override_material(i, _live)


## The body's color now (the player's color).
func body_color() -> Color:
	return _skin.albedo_color if _skin != null else Color.WHITE


func setup(local: bool) -> void:
	_local = local
	if _animator != null:
		_animator.set_active(not local)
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


func _process(delta: float) -> void:
	if _life != null and _life.alive == _dead:
		set_dead(not _life.alive)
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


## A cloaked body casts no shadow: a full shadow would give a hidden player away.
func _set_shadow(on: bool) -> void:
	for mi: MeshInstance3D in body_meshes():
		MoverShadows.want(mi, on)
