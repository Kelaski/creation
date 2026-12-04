class_name PlayerVisuals
extends Node3D
## Placeholder body until the real model and animations exist: hidden for your own player
## (first person) and while dead, squashed while crouching, a quick squash on landing.

@export var crouch_scale: float = 0.66
@export var land_squash: float = 0.15
@export var squash_recover: float = 4.0

var _crouched: bool = false
var _squash: float = 0.0
var _local: bool = false
var _dead: bool = false
var _bubble: MeshInstance3D
var _slots: AbilitySlots
var _motor: Motor
var _life: Life  ## the body is hidden while this says dead (whatever events fired)
var _drawn_opacity: float = 1.0  ## the opacity the body is drawn at now
static var _scan_mat: StandardMaterial3D


## The components whose (rewound) state the body shows: Hider's invisibility.
func bind(slots: AbilitySlots, motor: Motor, life: Life = null) -> void:
	_slots = slots
	_motor = motor
	_life = life


## How opaque the body is drawn: 1, or Hider's opacity while hidden (the same on every game, as
## the time left, speed and stance are rewound state).
func opacity() -> float:
	if _slots == null or _slots.invis_t <= 0.0 or not (_slots.active is HiderAbility):
		return 1.0
	return (_slots.active as HiderAbility).opacity(_motor)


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
	var root := Node3D.new()
	root.name = "ScanCopy"
	for n: Node in find_children("*", "MeshInstance3D", true, false):
		var src := n as MeshInstance3D
		if src == _bubble or src.mesh == null:
			continue
		var m := MeshInstance3D.new()
		m.mesh = src.mesh
		m.material_override = _scan_mat
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.transform = global_transform.affine_inverse() * src.global_transform
		root.add_child(m)
	return root


## The body's colour (the player's lobby colour). The mesh keeps its shape; only its material changes.
func set_color(c: Color) -> void:
	var body := get_node_or_null(^"Body") as MeshInstance3D
	if body == null:
		return
	var mat := body.material_override as StandardMaterial3D
	if mat == null:
		mat = StandardMaterial3D.new()
		mat.roughness = 0.75
		body.material_override = mat
	mat.albedo_color = c


func setup(local: bool) -> void:
	_local = local
	visible = not _local and not _dead


## Follows the bound Life every frame (see _process); callable directly without one.
func set_dead(dead: bool) -> void:
	_dead = dead
	visible = not _local and not _dead


## PlayerEvents bubble_changed: a translucent sphere round the body (placeholder).
func set_bubble(up: bool) -> void:
	if _bubble == null:
		_bubble = MeshInstance3D.new()
		var mesh := SphereMesh.new()
		mesh.radius = 1.1
		mesh.height = 2.2
		_bubble.mesh = mesh
		var mat := StandardMaterial3D.new()
		mat.albedo_color = Color(0.4, 0.75, 1.0, 0.3)
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_bubble.material_override = mat
		_bubble.position = Vector3(0, 0.9, 0)
		add_child(_bubble)
	_bubble.visible = up


func set_crouched(crouching: bool) -> void:
	_crouched = crouching


func on_landed(fall_speed: float) -> void:
	_squash = clampf(fall_speed / 60.0, 0.0, land_squash)


func _process(delta: float) -> void:
	if _life != null and _life.alive == _dead:
		set_dead(not _life.alive)
	_squash = move_toward(_squash, 0.0, squash_recover * land_squash * delta)
	scale.y = (crouch_scale if _crouched else 1.0) - _squash
	var o: float = opacity()
	if o < 1.0 or _drawn_opacity < 1.0:  # every frame while hidden: the held gun can be rebuilt
		_drawn_opacity = o
		for n: Node in find_children("*", "GeometryInstance3D", true, false):
			if n != _bubble:
				(n as GeometryInstance3D).transparency = 1.0 - o
