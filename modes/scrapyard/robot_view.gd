class_name RobotView
extends Node3D
## A robot as players see it: a stand-in model (until the robot-art pass) placed from the server's
## snapshots, interpolated between the two around the shown time (RobotSwarm.render_time). Its parts
## are turned by the snapshots' pose (RobotPose): walks swing its legs, climbs raise its arms, and
## the server tests shots against the same pose (RobotHitboxes). All render-only.

## It began doing something else (Robot.Act), as shown now.
signal acted(act: int)

## Every robot view is in this group (UAV's highlight finds them here).
const GROUP: StringName = &"robot_views"
## Snapshots kept (s worth: about 0.5 s at 20 Hz).
const KEEP: int = 10
## Past the newest snapshot, keep moving along the last velocity this long at most (s).
const EXTRAPOLATE_S: float = 0.15

var kind: RobotKind
## Move state shown now (Robot.Move).
var state: int = Robot.Move.WALK

## What it is up to, shown now (Robot.Act).
var act: int = Robot.Act.NONE

var _times: PackedFloat64Array = PackedFloat64Array()
var _pos: PackedVector3Array = PackedVector3Array()
var _yaw: PackedFloat32Array = PackedFloat32Array()
var _states: PackedByteArray = PackedByteArray()
var _poses: PackedVector4Array = PackedVector4Array()
var _model: Node3D
var _legs: Array[Node3D] = []
var _arms: Array[Node3D] = []
var _head: Node3D
var _hip: float = 0.0  ## m up
var _parts: Dictionary[String, Node3D] = {}
var _hit_shapes: Array[MeshInstance3D] = []  ## the debug drawing of its hit shapes
var _highlight: Array[MeshInstance3D] = []  ## UAV's wall highlight: one shell per mesh, made on first use
var _highlight_mat: StandardMaterial3D
var _highlight_alpha: float = 0.0


static func create(k: RobotKind) -> RobotView:
	var v: RobotView = RobotView.new()
	v.add_to_group(GROUP)
	v.kind = k
	v._hip = RobotHitboxes.hip(k)
	if k.model != null:
		v._build_model()
	else:
		v._build()
	return v


## True if this view shows the kind's model (false: the stand-in).
func uses_model() -> bool:
	return not _parts.is_empty()


## One of the model's named parts (LegL, LegR, ArmL, ArmR, Head, Body), or null.
func part(part_name: String) -> Node3D:
	return _parts.get(part_name, null) as Node3D


## A snapshot of this robot: server time t, feet position, yaw, state (Robot.state_byte) and pose
## (RobotPose).
func push(t: float, at: Vector3, yaw: float, move_state: int, pose: Vector4) -> void:
	if not _times.is_empty() and t <= _times[_times.size() - 1]:
		return
	_times.append(t)
	_pos.append(at)
	_yaw.append(yaw)
	_states.append(move_state)
	_poses.append(pose)
	if _times.size() > KEEP:
		_times.remove_at(0)
		_pos.remove_at(0)
		_yaw.remove_at(0)
		_states.remove_at(0)
		_poses.remove_at(0)


## Where the robot was at server time `t`: between the snapshots around it, or a short
## extrapolation past the newest. [position, yaw, state, pose]; [] before any snapshot.
func sample(t: float) -> Array:
	var n: int = _times.size()
	if n == 0:
		return []
	if t <= _times[0] or n == 1:
		return [_pos[0], _yaw[0], int(_states[0]), _poses[0]]
	for i: int in range(1, n):
		if t <= _times[i]:
			var w: float = (t - _times[i - 1]) / maxf(_times[i] - _times[i - 1], 0.0001)
			return [_pos[i - 1].lerp(_pos[i], w), lerp_angle(_yaw[i - 1], _yaw[i], w), int(_states[i - 1] if w < 0.5 else _states[i]),
					RobotPose.blend(_poses[i - 1], _poses[i], w)]
	var dt: float = maxf(_times[n - 1] - _times[n - 2], 0.0001)
	var ahead: float = minf(t - _times[n - 1], EXTRAPOLATE_S)
	var vel: Vector3 = (_pos[n - 1] - _pos[n - 2]) / dt
	return [_pos[n - 1] + vel * ahead, _yaw[n - 1], int(_states[n - 1]),
			RobotPose.blend(_poses[n - 2], _poses[n - 1], 1.0 + ahead / dt)]


## Places the robot as it was at server time `t`.
func show_at(t: float) -> void:
	var s: Array = sample(t)
	if s.is_empty():
		return
	global_position = s[0] as Vector3
	rotation.y = s[1] as float
	state = (s[2] as int) & ((1 << Robot.ACT_SHIFT) - 1)
	show_pose(s[3] as Vector4)
	var now: int = (s[2] as int) >> Robot.ACT_SHIFT
	if now != act:
		act = now
		acted.emit(act)


## Turns the parts as `pose` (RobotPose) has them.
func show_pose(pose: Vector4) -> void:
	for i: int in _legs.size():
		_legs[i].rotation.x = RobotPose.turn("LegL" if i == 0 else "LegR", pose)
	for i: int in _arms.size():
		_arms[i].rotation.x = RobotPose.turn("ArmL" if i == 0 else "ArmR", pose)
	if _head != null:
		_head.rotation.x = RobotPose.turn("Head", pose)
	_model.transform = RobotPose.root(pose, _hip)


## Debug: draws the hit shapes the server tests shots against as wires over the model (they turn
## with its parts, whose pose the server shares).
func show_hit_shapes(on: bool) -> void:
	for m: MeshInstance3D in _hit_shapes:
		m.free()
	_hit_shapes.clear()
	if not on:
		return
	var mat: StandardMaterial3D = StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.no_depth_test = true
	mat.albedo_color = Color(0.1, 1.0, 1.0)
	for p: RobotHitboxes.Part in RobotHitboxes.parts(kind.id):
		var node: Node3D = part(p.name)
		if node == null:
			continue
		for h: RobotHitboxes.Hull in p.hulls:
			var m: MeshInstance3D = MeshInstance3D.new()
			m.mesh = RobotHitboxes.wire_mesh(h)
			m.material_override = mat
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			node.add_child(m)
			_hit_shapes.append(m)


func hit_shape_count() -> int:
	return _hit_shapes.size()


## UAV's wall highlight (docs/decisions/2026-12-10-playtest-tweaks.md): every mesh drawn again as a
## glowing shell in `c`, only where something stands in front of it (inverted depth test, as the
## player's), at `alpha` (0: off). The shells are children of the meshes, so they follow the
## animation. Render-only.
func set_highlight(c: Color, alpha: float) -> void:
	_highlight_alpha = maxf(alpha, 0.0)
	if _highlight_alpha <= 0.0 and _highlight.is_empty():
		return
	if _highlight_mat == null:
		_highlight_mat = StandardMaterial3D.new()
		_highlight_mat.render_priority = 10
		_highlight_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		_highlight_mat.depth_test = BaseMaterial3D.DEPTH_TEST_INVERTED
		_highlight_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_highlight_mat.cull_mode = BaseMaterial3D.CULL_BACK
		_highlight_mat.grow = true
		_highlight_mat.grow_amount = 0.035
	if _highlight.is_empty():
		for n: Node in find_children("*", "MeshInstance3D", true, false):
			var mi := n as MeshInstance3D
			if mi.mesh == null or mi.name == &"Highlight":
				continue
			var h := MeshInstance3D.new()
			h.name = "Highlight"
			h.mesh = mi.mesh
			h.material_override = _highlight_mat
			h.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.add_child(h)
			var sk: Node = mi.get_node_or_null(mi.skeleton)
			if mi.skin != null and sk != null:
				h.skin = mi.skin
				h.skeleton = h.get_path_to(sk)
			_highlight.append(h)
	_highlight_mat.albedo_color = Color(c.r, c.g, c.b, _highlight_alpha)
	for h: MeshInstance3D in _highlight:
		h.visible = _highlight_alpha > 0.0


## The wall highlight's alpha as last set (0: off).
func highlight_alpha() -> float:
	return _highlight_alpha


## The wall highlight is on and drawn through walls.
func highlight_draws_over_walls() -> bool:
	return _highlight_mat != null and _highlight_mat.depth_test == BaseMaterial3D.DEPTH_TEST_INVERTED \
			and not _highlight.is_empty() and _highlight_alpha > 0.0


# --- the generated model ---------------------------------------------------------------------

func _build_model() -> void:
	_model = Node3D.new()
	_model.name = "Model"
	add_child(_model)
	_model.add_child(kind.model.instantiate())
	for n: Node in _model.find_children("*", "Node3D", true, false):
		if n.name in [&"Body", &"Head", &"ArmL", &"ArmR", &"LegL", &"LegR"]:
			_parts[String(n.name)] = n as Node3D
	# Left first, as the stand-in's swing expects.
	for key: String in ["LegL", "LegR"]:
		if _parts.has(key):
			_legs.append(_parts[key])
	for key: String in ["ArmL", "ArmR"]:
		if _parts.has(key):
			_arms.append(_parts[key])
	_head = part("Head")


# --- the stand-in model ----------------------------------------------------------------------

func _build() -> void:
	_model = Node3D.new()
	_model.name = "Model"
	add_child(_model)
	var h: float = kind.height
	var w: float = kind.radius * 2.0
	var paint: StandardMaterial3D = _mat(kind.color, 0.35, 0.55)
	var steel: StandardMaterial3D = _mat(Color(0.22, 0.23, 0.26), 0.6, 0.4)
	var eye: StandardMaterial3D = _mat(Color(1.0, 0.25, 0.1), 0.0, 0.3)
	eye.emission_enabled = true
	eye.emission = Color(1.0, 0.3, 0.1)
	eye.emission_energy_multiplier = 3.0
	var leg_h: float = h * 0.38
	var torso_h: float = h * 0.36
	var head_h: float = h * 0.2
	# Legs: hip pivots, a thigh piston and a wide foot each.
	for side: float in [-1.0, 1.0]:
		var hip: Node3D = Node3D.new()
		hip.position = Vector3(side * w * 0.25, leg_h, 0.0)
		_model.add_child(hip)
		_box(hip, Vector3(w * 0.2, leg_h * 0.9, w * 0.2), Vector3(0, -leg_h * 0.45, 0), steel)
		_box(hip, Vector3(w * 0.3, leg_h * 0.12, w * 0.45), Vector3(0, -leg_h + leg_h * 0.06, -w * 0.06), paint)
		_cyl(hip, w * 0.09, w * 0.24, Vector3(0, -leg_h * 0.5, 0), steel, Vector3(0, 0, PI / 2))
		_legs.append(hip)
	# Torso: a rounded drum with a chest plate, a vent and a bolted belt.
	_box(_model, Vector3(w * 0.8, h * 0.06, w * 0.6), Vector3(0, leg_h + h * 0.03, 0), steel)
	_cyl(_model, w * 0.42, torso_h, Vector3(0, leg_h + torso_h * 0.5 + h * 0.05, 0), paint)
	_box(_model, Vector3(w * 0.5, torso_h * 0.5, w * 0.08), Vector3(0, leg_h + torso_h * 0.55, -w * 0.4), steel)
	for i: int in 3:
		_box(_model, Vector3(w * 0.36, torso_h * 0.04, w * 0.04), Vector3(0, leg_h + torso_h * (0.42 + 0.09 * i), -w * 0.45), paint)
	# Head: a box with a visor slot, two glowing eyes and an antenna with a lit tip.
	var head_y: float = leg_h + torso_h + h * 0.07 + head_h * 0.5
	_box(_model, Vector3(w * 0.6, head_h, w * 0.55), Vector3(0, head_y, 0), paint)
	_box(_model, Vector3(w * 0.5, head_h * 0.35, w * 0.05), Vector3(0, head_y + head_h * 0.05, -w * 0.28), steel)
	for side: float in [-1.0, 1.0]:
		_sphere(_model, w * 0.07, Vector3(side * w * 0.13, head_y + head_h * 0.05, -w * 0.31), eye)
	_cyl(_model, w * 0.02, head_h * 0.8, Vector3(w * 0.18, head_y + head_h * 0.85, 0), steel)
	_sphere(_model, w * 0.05, Vector3(w * 0.18, head_y + head_h * 1.3, 0), eye)
	# Arms: shoulder pivots with a long forearm and a three-finger claw.
	for side: float in [-1.0, 1.0]:
		var sh: Node3D = Node3D.new()
		sh.position = Vector3(side * w * 0.55, leg_h + torso_h * 0.9, 0)
		_model.add_child(sh)
		_sphere(sh, w * 0.14, Vector3.ZERO, steel)
		_box(sh, Vector3(w * 0.16, h * 0.32, w * 0.16), Vector3(0, -h * 0.17, 0), paint)
		for f: int in 3:
			_box(sh, Vector3(w * 0.05, h * 0.08, w * 0.05), Vector3((f - 1) * w * 0.06, -h * 0.36, -w * 0.04), steel)
		_arms.append(sh)


func _mat(c: Color, metal: float, rough: float) -> StandardMaterial3D:
	var m: StandardMaterial3D = StandardMaterial3D.new()
	m.albedo_color = c
	m.metallic = metal
	m.roughness = rough
	return m


func _box(parent: Node3D, size: Vector3, at: Vector3, m: Material) -> void:
	var b: BoxMesh = BoxMesh.new()
	b.size = size
	_add(parent, b, at, m)


func _cyl(parent: Node3D, r: float, h: float, at: Vector3, m: Material, rot: Vector3 = Vector3.ZERO) -> void:
	var c: CylinderMesh = CylinderMesh.new()
	c.top_radius = r
	c.bottom_radius = r
	c.height = h
	c.radial_segments = 12
	_add(parent, c, at, m, rot)


func _sphere(parent: Node3D, r: float, at: Vector3, m: Material) -> void:
	var s: SphereMesh = SphereMesh.new()
	s.radius = r
	s.height = r * 2.0
	s.radial_segments = 10
	s.rings = 6
	_add(parent, s, at, m)


func _add(parent: Node3D, mesh: Mesh, at: Vector3, m: Material, rot: Vector3 = Vector3.ZERO) -> void:
	var mi: MeshInstance3D = MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = m
	mi.position = at
	mi.rotation = rot
	parent.add_child(mi)
