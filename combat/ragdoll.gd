class_name Ragdoll
extends Node3D
## One dead player's body (docs/decisions/2026-12-17-body-animations.md). The host simulates it: a
## rigid body per part, joined, passing through players. Every game, the host's too, draws the poses
## the host recorded, a moment late, so everyone sees the same fall. Ragdolls owns and feeds it.

## The bodies' own physics layer: nothing has it in its mask but the host's rays for shots at bodies.
const LAYER: int = 1024
const MASK: int = Combat.MASK_BODIES
## part bone -> [the bone its capsule reaches to ("" for a ball), radius (m), mass (kg)]. Parents first.
const PARTS: Dictionary[StringName, Array] = {
	&"hips": [&"spine", 0.15, 12.0], &"chest": [&"neck", 0.17, 20.0], &"head": [&"", 0.12, 5.0],
	&"upperarm_r": [&"forearm_r", 0.055, 3.0], &"forearm_r": [&"hand_r", 0.045, 2.5],
	&"upperarm_l": [&"forearm_l", 0.055, 3.0], &"forearm_l": [&"hand_l", 0.045, 2.5],
	&"thigh_r": [&"shin_r", 0.085, 8.0], &"shin_r": [&"foot_r", 0.06, 5.0],
	&"thigh_l": [&"shin_l", 0.085, 8.0], &"shin_l": [&"foot_l", 0.06, 5.0],
}
## part -> [the part it hangs from, how far it swings (degrees), how far it twists]; knees are hinges.
const JOINTS: Dictionary[StringName, Array] = {
	&"chest": [&"hips", 35.0, 20.0], &"head": [&"chest", 40.0, 35.0],
	&"upperarm_r": [&"chest", 80.0, 40.0], &"forearm_r": [&"upperarm_r", 65.0, 10.0],
	&"upperarm_l": [&"chest", 80.0, 40.0], &"forearm_l": [&"upperarm_l", 65.0, 10.0],
	&"thigh_r": [&"hips", 60.0, 20.0], &"shin_r": [&"thigh_r", 0.0, 0.0],
	&"thigh_l": [&"hips", 60.0, 20.0], &"shin_l": [&"thigh_l", 0.0, 0.0],
}
const KNEE_DEG: float = 125.0
const KEEP_FRAMES: int = 40
const QUAT_SCALE: float = 32767.0

## How far behind the newest pose it is drawn (s): enough to ride out late packets on a client.
var delay: float = 0.1
var age: float = 0.0  ## s since the death (the host's clock for the burst)
var skeleton: Skeleton3D
var body_mesh: MeshInstance3D
var bodies: Dictionary[StringName, RigidBody3D] = {}  ## host only
var gone: Array[StringName] = []  ## the pieces (Gore.PIECES) it went down without
var root: StringName = &"hips"  ## the part whose place is sent: the chest, for a top half
var whole: Mesh  ## the player's own mesh, which Gore cuts
var to_wall: bool = false  ## host: sent flying by the bat, it bursts on the first wall
var _held: Dictionary[StringName, Transform3D] = {}  ## host: what stand() keeps up, and where
var _held_t: float = 0.0
var _held_for: float = 0.0
var _held_foot: Vector3
var _held_shake: bool = false
var _held_after: Vector3
var _waist: Quaternion = Quaternion.IDENTITY  ## the hips' turn from the chest's at the death
var _frames: Array[Array] = []  ## [time (s), PackedByteArray], oldest first
var _clock: float = 0.0
var _part_bones: PackedInt32Array = []
var _local: Array[Quaternion] = []  ## each bone's turn from its parent at the death: the bones without a part keep it
var _offset: Array[Vector3] = []  ## each bone's joint in its parent's frame


## Builds the drawn body from the player's: same mesh and skin, on its own skeleton, in `pose`
## (pack_pose of all bones), without the pieces in `without`.
func setup(source: MeshInstance3D, material: Material, pose: PackedByteArray, without: Array[StringName] = []) -> void:
	gone = without
	whole = source.mesh
	if &"hips" in gone:
		root = &"chest"
	var from := source.get_node(source.skeleton) as Skeleton3D
	skeleton = Skeleton3D.new()
	for i: int in from.get_bone_count():
		skeleton.add_bone(from.get_bone_name(i))
		skeleton.set_bone_parent(i, from.get_bone_parent(i))
		skeleton.set_bone_rest(i, from.get_bone_rest(i))
		_offset.append(from.get_bone_rest(i).origin)
	add_child(skeleton)
	body_mesh = MeshInstance3D.new()
	body_mesh.mesh = source.mesh if gone.is_empty() else Gore.mesh_without(source.mesh, source.skin, from, gone)
	body_mesh.skin = source.skin
	MoverShadows.want(body_mesh, true)
	skeleton.add_child(body_mesh)
	body_mesh.skeleton = ^".."
	for i: int in source.mesh.get_surface_count():
		body_mesh.set_surface_override_material(i, material)
	body_mesh.extra_cull_margin = 2.0
	for part: StringName in PARTS:
		_part_bones.append(skeleton.find_bone(part))
	var turns: Array[Quaternion] = []
	for i: int in skeleton.get_bone_count():
		turns.append(_turn_at(pose, i))
	for i: int in turns.size():
		var parent: int = skeleton.get_bone_parent(i)
		_local.append(turns[i] if parent < 0 else turns[parent].inverse() * turns[i])
	_waist = turns[skeleton.find_bone(&"chest")].inverse() * turns[skeleton.find_bone(&"hips")]
	_draw(_origin_of(pose), turns)


## Whether `part` is still on it.
func has_part(part: StringName) -> bool:
	for piece: StringName in gone:
		if part in Gore.PIECES[piece]:
			return false
	return true


## Host: makes the bodies in the pose it is drawn in, moving at `velocity`.
func simulate(velocity: Vector3) -> void:
	delay = 1.0 / Engine.physics_ticks_per_second
	# Joined standing, then put in the pose: the joints' limits are measured from how a body stands.
	for part: StringName in PARTS:
		if not has_part(part):
			continue
		var info: Array = PARTS[part]
		var b := RigidBody3D.new()
		b.name = part
		b.top_level = true
		b.collision_layer = LAYER
		b.collision_mask = MASK
		b.mass = info[2]
		b.continuous_cd = true
		b.linear_damp = 0.1
		b.angular_damp = 1.5
		b.can_sleep = false
		var grip := PhysicsMaterial.new()
		grip.friction = 0.9
		b.physics_material_override = grip
		var shape := CollisionShape3D.new()
		var rest: Transform3D = rest_of(part)
		if info[0] == &"":
			var ball := SphereShape3D.new()
			ball.radius = info[1]
			shape.shape = ball
			shape.position = rest.basis.inverse() * Vector3(0.0, 0.09, -0.02)
		else:
			var along: Vector3 = rest.affine_inverse() * rest_of(info[0]).origin
			var capsule := CapsuleShape3D.new()
			capsule.radius = info[1]
			capsule.height = maxf(along.length() + float(info[1]), 2.05 * float(info[1]))
			shape.shape = capsule
			shape.transform = Transform3D(Basis(Quaternion(Vector3.UP, along.normalized())), along * 0.5)
		b.add_child(shape)
		add_child(b)
		b.global_transform = rest
		bodies[part] = b
	for part: StringName in JOINTS:
		if bodies.has(part) and bodies.has(JOINTS[part][0]):
			_join(part, JOINTS[part])
	for part: StringName in bodies:
		var at: Transform3D = skeleton.global_transform * skeleton.get_bone_global_pose(skeleton.find_bone(part))
		at = at.orthonormalized()
		var b: RigidBody3D = bodies[part]
		b.global_transform = at
		PhysicsServer3D.body_set_state(b.get_rid(), PhysicsServer3D.BODY_STATE_TRANSFORM, at)
		b.linear_velocity = velocity


## Where `bone` is on the standing body.
func rest_of(bone: StringName) -> Transform3D:
	return skeleton.get_bone_global_rest(skeleton.find_bone(bone))


func _join(part: StringName, info: Array) -> void:
	var j: Joint3D
	if float(info[1]) <= 0.0:
		var h := HingeJoint3D.new()
		h.set_flag(HingeJoint3D.FLAG_USE_LIMIT, true)
		h.set_param(HingeJoint3D.PARAM_LIMIT_LOWER, 0.0)
		h.set_param(HingeJoint3D.PARAM_LIMIT_UPPER, deg_to_rad(KNEE_DEG))
		j = h
	else:
		var c := ConeTwistJoint3D.new()
		c.set_param(ConeTwistJoint3D.PARAM_SWING_SPAN, deg_to_rad(info[1]))
		c.set_param(ConeTwistJoint3D.PARAM_TWIST_SPAN, deg_to_rad(info[2]))
		j = c
	j.top_level = true
	add_child(j)
	var at: Vector3 = rest_of(part).origin
	if j is HingeJoint3D:  # its axis is z: the shin folds backward about the body's side to side
		j.global_transform = Transform3D(Basis(Vector3.UP, Vector3.BACK, Vector3.RIGHT), at)
	else:  # the twist is about x: along the limb
		var next: StringName = PARTS[part][0]
		var along: Vector3 = (rest_of(next).origin - at).normalized() if next != &"" else Vector3.UP
		j.global_transform = Transform3D(Basis(Quaternion(Vector3.RIGHT, along)), at)
	j.node_a = j.get_path_to(bodies[info[0]])
	j.node_b = j.get_path_to(bodies[part])


## Host: knocks `part` by `dv` (m/s), and the rest of the body by a share of it.
func knock(part: StringName, dv: Vector3, rest_share: float = 0.35) -> void:
	for name_: StringName in bodies:
		bodies[name_].linear_velocity += dv if name_ == part else dv * rest_share


## Host: spins the whole body by `omega` (radians per second) about its middle.
func spin(omega: Vector3) -> void:
	var middle: Vector3 = bodies[root].global_position
	for part: StringName in bodies:
		var b: RigidBody3D = bodies[part]
		b.linear_velocity += omega.cross(b.global_position - middle)
		b.angular_velocity += omega


## Host: stays on its feet for `seconds`, swaying (or shaking, hit after hit), only the arms limp; then
## `after` (m/s) throws it and it drops.
func stand(seconds: float, shake: bool, after: Vector3) -> void:
	for part: StringName in bodies:
		if not String(part).contains("arm"):
			_held[part] = bodies[part].global_transform
	_held_for = seconds
	_held_shake = shake
	_held_after = after
	var feet: Vector3 = (drawn(&"foot_r") + drawn(&"foot_l")) * 0.5
	_held_foot = feet


## Host, every physics tick: moves what stand() holds.
func hold_up(delta: float) -> void:
	if _held.is_empty():
		return
	_held_t += delta
	if _held_t >= _held_for:
		for part: StringName in _held:
			bodies[part].linear_velocity = Vector3.ZERO
			bodies[part].angular_velocity = Vector3.ZERO
		_held.clear()
		knock(&"chest" if bodies.has(&"chest") else root, _held_after, 0.6)
		return
	var t: float = _held_t
	var grow: float = minf(t * 4.0, 1.0) * (0.5 + t / _held_for)
	var lean := Vector3(sin(t * 8.0) * 0.12, sin(t * 5.0) * 0.15, sin(t * 6.3 + 0.6) * 0.15) * grow
	if _held_shake:
		lean = Vector3(sin(t * 61.0) * 0.12 + 0.06, sin(t * 47.0) * 0.25, sin(t * 53.0) * 0.10)
	var turn := Basis(lean.normalized(), lean.length()) if lean.length() > 0.0001 else Basis.IDENTITY
	var way := Transform3D(turn, _held_foot - turn * _held_foot)
	for part: StringName in _held:
		var b: RigidBody3D = bodies[part]
		var want: Transform3D = way * _held[part]
		b.linear_velocity = (want.origin - b.global_position) / delta * 0.5
		var by: Quaternion = (want.basis * b.global_basis.inverse()).orthonormalized().get_rotation_quaternion()
		var angle: float = wrapf(by.get_angle(), -PI, PI)
		b.angular_velocity = by.get_axis() * angle / delta * 0.5 if absf(angle) > 0.0001 else Vector3.ZERO


## Host: the bodies' pose now, as sent.
func record() -> PackedByteArray:
	var turns: Array[Quaternion] = []
	for part: StringName in PARTS:
		if bodies.has(part):
			turns.append(bodies[part].global_basis.get_rotation_quaternion())
		elif part == &"hips":  # a top half: its waist stays as it was
			turns.append(bodies[&"chest"].global_basis.get_rotation_quaternion() * _waist)
		else:
			turns.append(Quaternion.IDENTITY)
	return pack_pose(bodies[root].global_position, turns)


## A pose from the host, `time` s after the death.
func feed(time: float, pose: PackedByteArray) -> void:
	if pose.size() != 12 + PARTS.size() * 6 or (not _frames.is_empty() and time <= float(_frames[-1][0])):
		return
	if _frames.is_empty():
		_clock = time - delay
	_frames.append([time, pose])
	if _frames.size() > KEEP_FRAMES:
		_frames.pop_front()


func _process(delta: float) -> void:
	if _frames.is_empty():
		return
	_clock += delta
	var behind: float = (float(_frames[-1][0]) - delay) - _clock
	_clock += behind if absf(behind) > 0.3 else behind * minf(4.0 * delta, 1.0)
	var i: int = _frames.size() - 1
	while i > 0 and float(_frames[i - 1][0]) > _clock:
		i -= 1
	var b: Array = _frames[i]
	var a: Array = _frames[maxi(i - 1, 0)]
	var span: float = float(b[0]) - float(a[0])
	var t: float = clampf((_clock - float(a[0])) / span, 0.0, 1.0) if span > 0.0 else 1.0
	var turns: Array[Quaternion] = []
	for bone: int in _local.size():
		var part: int = _part_bones.find(bone)
		if part >= 0:
			turns.append(_turn_at(a[1], part).slerp(_turn_at(b[1], part), t))
		else:
			turns.append(turns[skeleton.get_bone_parent(bone)] * _local[bone])
	var at: Vector3 = _origin_of(a[1]).lerp(_origin_of(b[1]), t)
	var up: int = skeleton.find_bone(root)  # from the root part's place down to the hips'
	while skeleton.get_bone_parent(up) >= 0:
		at -= turns[skeleton.get_bone_parent(up)] * _offset[up]
		up = skeleton.get_bone_parent(up)
	_draw(at, turns)


## The middle of the body as drawn (world).
func center() -> Vector3:
	return drawn(&"spine")


## Where `bone`'s joint is drawn (world).
func drawn(bone: StringName) -> Vector3:
	return skeleton.global_transform * skeleton.get_bone_global_pose(skeleton.find_bone(bone)).origin


func _draw(hips: Vector3, turns: Array[Quaternion]) -> void:
	for i: int in turns.size():  # parents come first in the model
		var parent: int = skeleton.get_bone_parent(i)
		if parent < 0:
			skeleton.set_bone_pose(i, Transform3D(Basis(turns[i]), hips))
		else:
			skeleton.set_bone_pose(i, Transform3D(Basis(turns[parent].inverse() * turns[i]), _offset[i]))


# ---- What is sent: the hips' place (3 floats), then each turn as 3 signed shorts

static func pack_pose(hips: Vector3, turns: Array[Quaternion]) -> PackedByteArray:
	var out := PackedByteArray()
	out.resize(12 + turns.size() * 6)
	for k: int in 3:
		out.encode_float(k * 4, hips[k])
	for i: int in turns.size():
		var q: Quaternion = turns[i].normalized()
		if q.w < 0.0:
			q = -q
		out.encode_s16(12 + i * 6, roundi(q.x * QUAT_SCALE))
		out.encode_s16(14 + i * 6, roundi(q.y * QUAT_SCALE))
		out.encode_s16(16 + i * 6, roundi(q.z * QUAT_SCALE))
	return out


static func _origin_of(p: PackedByteArray) -> Vector3:
	return Vector3(p.decode_float(0), p.decode_float(4), p.decode_float(8))


static func _turn_at(p: PackedByteArray, i: int) -> Quaternion:
	var v := Vector3(p.decode_s16(12 + i * 6), p.decode_s16(14 + i * 6), p.decode_s16(16 + i * 6)) / QUAT_SCALE
	return Quaternion(v.x, v.y, v.z, sqrt(maxf(1.0 - v.length_squared(), 0.0))).normalized()
