class_name PlayerVisuals
extends Node3D
## Placeholder body until the real model and animations exist: hidden for your own player
## (first person) and while dead, squashed while crouching, a quick squash on landing.

const BUBBLE_SHADER: Shader = preload("res://player/bubble.gdshader")
const DEFAULT_HIDER: HiderAbility = preload("res://abilities/active/hider.tres")
## The Bubble's color (bubble.gdshader's tint; your own screen's vignette matches it).
const BUBBLE_COLOR: Color = Color(0.35, 0.9, 1.0)
## How fast the bubble's hit flash fades (per second).
const FLASH_FADE: float = 5.0

@export var crouch_scale: float = 0.66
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


## A copy of the body as it stands now, every visible mesh drawn with `mat` (UAV's scan outline,
## Warp's afterimage). The caller adds it to the scene, at this node's global transform.
func copy_with(mat: Material) -> Node3D:
	var root := Node3D.new()
	for n: Node in find_children("*", "MeshInstance3D", true, false):
		var src := n as MeshInstance3D
		if src == _bubble or src.mesh == null or not src.is_visible_in_tree():  # not a stowed ability prop
			continue
		var m := MeshInstance3D.new()
		m.mesh = src.mesh
		m.material_override = mat
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.transform = global_transform.affine_inverse() * src.global_transform
		root.add_child(m)
	return root


## The body's color (the player's lobby color). The mesh keeps its shape; only its material changes.
func set_color(c: Color) -> void:
	var body := get_node_or_null(^"Body") as MeshInstance3D
	if body == null:
		return
	var mat := Cloak.own_material(body) as StandardMaterial3D
	if mat == null:
		mat = StandardMaterial3D.new()
		mat.roughness = 0.75
		Cloak.set_own_material(body, mat)
	mat.albedo_color = c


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
	scale.y = (crouch_scale if _crouched else 1.0) - _squash
	if _flash > 0.0:
		_flash = move_toward(_flash, 0.0, FLASH_FADE * delta)
		(_bubble.material_override as ShaderMaterial).set_shader_parameter(&"flash", _flash)
	var cs: float = cloak_strength()
	if cs >= 0.0:  # every frame while hidden: the held gun can be rebuilt
		if _cloak == null:
			_cloak = Cloak.material(false)
		_cloak.set_shader_parameter(&"cloak_strength", cs)
		Cloak.cover(self, _cloak, [_bubble])
		_set_shadow(false)
		_cloaked = true
	elif _cloaked:
		Cloak.uncover(self)
		_set_shadow(true)
		_cloaked = false


## A cloaked body casts no shadow: a full shadow would give a hidden player away.
func _set_shadow(on: bool) -> void:
	var body := get_node_or_null(^"Body") as GeometryInstance3D
	if body != null:
		body.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if on \
				else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
