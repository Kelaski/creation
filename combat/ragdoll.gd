class_name Ragdoll
extends Node3D
## One dead player's body (docs/decisions/2026-12-17-body-animations.md and
## 2026-12-19-realistic-ragdolls.md). The host simulates it: a rigid body per part, joined, with muscles
## that hold the pose it died in and tire within `muscle_time`, passing through players. Every game, the host's too, draws the poses
## the host recorded, a moment late, so everyone sees the same fall. Ragdolls owns and feeds it.

## The bodies' own physics layer: nothing has it in its mask but the host's rays for shots at bodies.
const LAYER: int = 1024
const MASK: int = Combat.MASK_BODIES
## part bone -> [the bone its capsule reaches to ("": see TIPS), radius (m), mass (kg)]. Parents first.
const PARTS: Dictionary[StringName, Array] = {
	&"hips": [&"spine", 0.15, 12.0], &"chest": [&"neck", 0.17, 20.0], &"head": [&"", 0.12, 5.0],
	&"upperarm_r": [&"forearm_r", 0.055, 3.0], &"forearm_r": [&"hand_r", 0.045, 2.0], &"hand_r": [&"", 0.045, 0.6],
	&"upperarm_l": [&"forearm_l", 0.055, 3.0], &"forearm_l": [&"hand_l", 0.045, 2.0], &"hand_l": [&"", 0.045, 0.6],
	&"thigh_r": [&"shin_r", 0.085, 8.0], &"shin_r": [&"foot_r", 0.06, 4.0], &"foot_r": [&"", 0.045, 1.2],
	&"thigh_l": [&"shin_l", 0.085, 8.0], &"shin_l": [&"foot_l", 0.06, 4.0], &"foot_l": [&"", 0.045, 1.2],
}
## The parts with no bone to reach to: their capsule's two ends from their joint (the same twice: a ball).
const TIPS: Dictionary[StringName, Array] = {
	&"head": [Vector3(0.0, 0.09, -0.02), Vector3(0.0, 0.09, -0.02)],
	&"hand_r": [Vector3(-0.053, 0.003, -0.022), Vector3(-0.053, 0.003, -0.022)],
	&"hand_l": [Vector3(0.0447, -0.010, -0.023), Vector3(0.0447, -0.010, -0.023)],
	&"foot_r": [Vector3(0.008, -0.02, 0.01), Vector3(0.008, -0.02, -0.13)],
	&"foot_l": [Vector3(-0.008, -0.02, 0.01), Vector3(-0.008, -0.02, -0.13)],
}
## part -> [the part it hangs from, how far it bends one way and the other (degrees from how it is on the
## standing body, about BEND: a minus folds a knee back, a plus lifts a leg forward and bends an elbow),
## how far it turns about its own length, how far sideways, its muscles' strength (Nm per radian)].
const JOINTS: Dictionary[StringName, Array] = {
	&"chest": [&"hips", -50.0, 25.0, 25.0, 25.0, 420.0], &"head": [&"chest", -45.0, 40.0, 60.0, 35.0, 60.0],
	&"upperarm_r": [&"chest", -60.0, 60.0, 100.0, 100.0, 70.0], &"forearm_r": [&"upperarm_r", 10.0, 145.0, 5.0, 5.0, 40.0], &"hand_r": [&"forearm_r", -50.0, 50.0, 30.0, 30.0, 4.0],
	&"upperarm_l": [&"chest", -60.0, 60.0, 100.0, 100.0, 70.0], &"forearm_l": [&"upperarm_l", 10.0, 145.0, 5.0, 5.0, 40.0], &"hand_l": [&"forearm_l", -50.0, 50.0, 30.0, 30.0, 4.0],
	&"thigh_r": [&"hips", -30.0, 115.0, 35.0, 45.0, 320.0], &"shin_r": [&"thigh_r", -135.0, 3.0, 6.0, 6.0, 260.0], &"foot_r": [&"shin_r", -50.0, 30.0, 15.0, 20.0, 30.0],
	&"thigh_l": [&"hips", -30.0, 115.0, 35.0, 45.0, 320.0], &"shin_l": [&"thigh_l", -135.0, 3.0, 6.0, 6.0, 260.0], &"foot_l": [&"shin_l", -50.0, 30.0, 15.0, 20.0, 30.0],
}
## Parts that overlap on any body without being joined: they never push each other.
const TOUCHING: Array[Array] = [[&"thigh_r", &"thigh_l"], [&"thigh_r", &"chest"], [&"thigh_l", &"chest"]]
## How far `fold` bends a joint from the pose it died in (degrees, as JOINTS counts them).
const FOLD: Dictionary[StringName, float] = {&"chest": -28.0, &"head": -20.0, &"thigh_r": 50.0, &"shin_r": -80.0, &"thigh_l": 38.0, &"shin_l": -65.0}
const MUSCLE_DAMP: float = 0.12  ## s: a muscle's damping, as a share of its strength
const TIRE_STEPS: int = 12  ## the muscles let go in this many steps: setting them costs far more than it shows
const LEGS_TIRE: float = 0.6  ## the legs give way in this share of `muscle_time`
const HIT_KICK: float = 1.2  ## how much harder the part that was hit is pushed than the whole body
const HIT_TURN: float = 1.6  ## how much a push off the body's middle turns it (1/m)...
const HIT_SPIN: float = 8.0  ## ...the same round its own length, which takes far less
const HIT_TURN_MAX: float = 8.0  ## ...in radians per second at most
const OWN_FIRST: int = 14
const OWN_BITS: int = 16  ## each body has one of these layers to itself, from the 15th up (Motor.L_OPEN_FLOOR is the 14th), so only its own parts meet
const KEEP_FRAMES: int = 40
const QUAT_SCALE: float = 32767.0

static var muscle_time: float = 0.6  ## s until the muscles have let go
static var muscle: float = 1.0  ## how strong they start
static var fold: float = 1.0  ## 1: they fold the body up (FOLD) as it goes over; 0: they hold the pose it died in
static var _next_bit: int = 0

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
var hit_at: Vector3 = Vector3.INF  ## host: where the last push landed (world)
var _muscles: Dictionary[StringName, Generic6DOFJoint3D] = {}  ## host: the joints still holding
var _tired: float = 0.0  ## s they have been at it
var _held: Dictionary[StringName, Transform3D] = {}  ## host: what stand() keeps up, and where
var _held_t: float = 0.0
var _held_for: float = 0.0
var _held_foot: Vector3
var _held_shake: bool = false
var _held_after: Vector3
var _held_at: Array = []  ## [part, where on it] the push after it lands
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


## Host: makes the bodies in the pose it is drawn in, moving at `velocity`, each part as `motion` adds
## (PlayerAnimator.motion_now: [its joint's speed, its turning]).
func simulate(velocity: Vector3, motion: Dictionary[StringName, PackedVector3Array] = {}) -> void:
	delay = 1.0 / Engine.physics_ticks_per_second
	var own: int = 1 << (OWN_FIRST + _next_bit)
	_next_bit = (_next_bit + 1) % OWN_BITS
	# Joined standing, then put in the pose: the joints' limits are measured from how a body stands.
	for part: StringName in PARTS:
		if not has_part(part):
			continue
		var info: Array = PARTS[part]
		var b := RigidBody3D.new()
		b.name = part
		b.top_level = true
		b.collision_layer = LAYER | own
		b.collision_mask = MASK | own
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
			var ends: Array = TIPS[part]
			var long: Vector3 = (ends[1] as Vector3) - (ends[0] as Vector3)
			if long.is_zero_approx():
				var ball := SphereShape3D.new()
				ball.radius = info[1]
				shape.shape = ball
			else:
				var sole := CapsuleShape3D.new()
				sole.radius = info[1]
				sole.height = long.length() + 2.0 * float(info[1])
				shape.shape = sole
				shape.basis = Basis(Quaternion(Vector3.UP, long.normalized()))
			shape.position = ((ends[0] as Vector3) + (ends[1] as Vector3)) * 0.5
		else:
			var along: Vector3 = rest.affine_inverse() * rest_of(info[0]).origin
			var capsule := CapsuleShape3D.new()
			capsule.radius = info[1]
			capsule.height = maxf(along.length() + float(info[1]), 2.05 * float(info[1]))
			shape.shape = capsule
			shape.transform = Transform3D(Basis(Quaternion(Vector3.UP, along.normalized())), along * 0.5)
		b.add_child(shape)
		add_child(b)
		PhysicsServer3D.body_set_space(b.get_rid(), RID())  # joined out of the world: in it, every limit builds its joint anew
		b.global_transform = rest
		bodies[part] = b
	for part: StringName in JOINTS:
		if bodies.has(part) and bodies.has(JOINTS[part][0]):
			_join(part, JOINTS[part])
	for pair: Array in TOUCHING:
		if bodies.has(pair[0]) and bodies.has(pair[1]):
			bodies[pair[0]].add_collision_exception_with(bodies[pair[1]])
	var space: RID = get_world_3d().space
	for part: StringName in bodies:
		var at: Transform3D = skeleton.global_transform * skeleton.get_bone_global_pose(skeleton.find_bone(part))
		at = at.orthonormalized()
		var b: RigidBody3D = bodies[part]
		b.global_transform = at
		PhysicsServer3D.body_set_state(b.get_rid(), PhysicsServer3D.BODY_STATE_TRANSFORM, at)
		PhysicsServer3D.body_set_space(b.get_rid(), space)
		b.linear_velocity = velocity
		if motion.has(part):
			b.angular_velocity = motion[part][1]
			b.linear_velocity += motion[part][0] + motion[part][1].cross(_middle(b) - at.origin)
	_aim_muscles(fold)


## The muscles hold the pose the body is in now, folded up by `folded` (0..1).
func _aim_muscles(folded: float) -> void:
	for part: StringName in _muscles:
		var on: Basis = bodies[JOINTS[part][0]].global_basis
		var now: Quaternion = (on.inverse() * bodies[part].global_basis).get_rotation_quaternion()
		_muscles[part].set_angular_target_rotation(Quaternion(Vector3.RIGHT, deg_to_rad(FOLD.get(part, 0.0) * folded)) * now)


## The middle of one body part (world): where its speed is measured.
static func _middle(b: RigidBody3D) -> Vector3:
	return (b.get_child(0) as Node3D).global_position


## Where `bone` is on the standing body.
func rest_of(bone: StringName) -> Transform3D:
	return skeleton.get_bone_global_rest(skeleton.find_bone(bone))


## The axis `part` bends about, as on the standing body: side to side, but for an elbow the hinge between
## its two bones, and for a shoulder the arm's own length (it swings every way round that).
func _bend_axis(part: StringName) -> Vector3:
	var side: String = String(part).right(2)
	if not String(part).contains("arm") and not String(part).contains("hand"):
		return Vector3.RIGHT
	var elbow: Vector3 = rest_of(StringName("forearm" + side)).origin
	var upper: Vector3 = elbow - rest_of(StringName("upperarm" + side)).origin
	var lower: Vector3 = rest_of(StringName("hand" + side)).origin - elbow
	return upper.normalized() if String(part).begins_with("upperarm") else upper.cross(lower).normalized()


func _join(part: StringName, info: Array) -> void:
	var j := Generic6DOFJoint3D.new()  # everything is set before it goes in: after that each limit builds it anew
	j.top_level = true
	var at: Vector3 = rest_of(part).origin
	var bend: Vector3 = _bend_axis(part)
	var next: StringName = PARTS[part][0]
	var along: Vector3 = rest_of(next).origin - at if next != &"" else Vector3.UP
	if absf(along.normalized().dot(bend)) > 0.95:
		along = Vector3.BACK
	var long: Vector3 = along.slide(bend).normalized()
	j.transform = Transform3D(Basis(bend, long, bend.cross(long)), at)
	var low: float = info[1]
	var high: float = info[2]
	if String(part).begins_with("forearm"):  # counted from straight: the standing body's arms are bent
		var side: String = String(part).right(2)
		var bent: float = rad_to_deg((at - rest_of(StringName("upperarm" + side)).origin).angle_to(rest_of(StringName("hand" + side)).origin - at))
		low -= bent
		high -= bent
	# Godot counts these the other way round (clockwise).
	j.set_param_x(Generic6DOFJoint3D.PARAM_ANGULAR_LOWER_LIMIT, deg_to_rad(-high))
	j.set_param_x(Generic6DOFJoint3D.PARAM_ANGULAR_UPPER_LIMIT, deg_to_rad(-low))
	j.set_param_y(Generic6DOFJoint3D.PARAM_ANGULAR_LOWER_LIMIT, deg_to_rad(-float(info[3])))
	j.set_param_y(Generic6DOFJoint3D.PARAM_ANGULAR_UPPER_LIMIT, deg_to_rad(info[3]))
	j.set_param_z(Generic6DOFJoint3D.PARAM_ANGULAR_LOWER_LIMIT, deg_to_rad(-float(info[4])))
	j.set_param_z(Generic6DOFJoint3D.PARAM_ANGULAR_UPPER_LIMIT, deg_to_rad(info[4]))
	j.node_a = bodies[info[0]].get_path()
	j.node_b = bodies[part].get_path()
	_spring(j, true)
	_strength(j, float(info[5]) * muscle)
	add_child(j)
	_muscles[part] = j


static func _spring(j: Generic6DOFJoint3D, on: bool) -> void:
	j.set_flag_x(Generic6DOFJoint3D.FLAG_ENABLE_ANGULAR_SPRING, on)
	j.set_flag_y(Generic6DOFJoint3D.FLAG_ENABLE_ANGULAR_SPRING, on)
	j.set_flag_z(Generic6DOFJoint3D.FLAG_ENABLE_ANGULAR_SPRING, on)


static func _strength(j: Generic6DOFJoint3D, stiff: float) -> void:
	j.set_param_x(Generic6DOFJoint3D.PARAM_ANGULAR_SPRING_STIFFNESS, stiff)
	j.set_param_y(Generic6DOFJoint3D.PARAM_ANGULAR_SPRING_STIFFNESS, stiff)
	j.set_param_z(Generic6DOFJoint3D.PARAM_ANGULAR_SPRING_STIFFNESS, stiff)
	j.set_param_x(Generic6DOFJoint3D.PARAM_ANGULAR_SPRING_DAMPING, stiff * MUSCLE_DAMP)
	j.set_param_y(Generic6DOFJoint3D.PARAM_ANGULAR_SPRING_DAMPING, stiff * MUSCLE_DAMP)
	j.set_param_z(Generic6DOFJoint3D.PARAM_ANGULAR_SPRING_DAMPING, stiff * MUSCLE_DAMP)


## The muscles at these shares of their strength.
func _flex(legs: float, others: float) -> void:
	for part: StringName in _muscles.keys():
		var share: float = legs if _is_leg(part) else others
		var j: Generic6DOFJoint3D = _muscles[part]
		if share <= 0.0:
			_spring(j, false)
			_muscles.erase(part)
			continue
		_strength(j, float(JOINTS[part][5]) * muscle * share)


static func _is_leg(part: StringName) -> bool:
	return String(part).begins_with("thigh") or String(part).begins_with("shin") or String(part).begins_with("foot")


## Host, every physics tick: the muscles tire (not while stand() holds the body up).
func tire(delta: float) -> void:
	if _muscles.is_empty() or not _held.is_empty():
		return
	var step: int = int(_tired / maxf(muscle_time, 0.001) * TIRE_STEPS)
	_tired += delta
	if int(_tired / maxf(muscle_time, 0.001) * TIRE_STEPS) == step:
		return
	var left: float = 1.0 - _tired / maxf(muscle_time, 0.001)
	var legs: float = 1.0 - _tired / maxf(muscle_time * LEGS_TIRE, 0.001)
	_flex(maxf(legs, 0.0) ** 2, maxf(left, 0.0) ** 2)


## Host: a push of `dv` (m/s) landing at `at` (world): the part there takes the most of it and drags the
## rest, which gets `rest_share`, and the further from the body's middle, the more the body turns.
func hit(at: Vector3, dv: Vector3, rest_share: float = 0.6) -> void:
	hit_at = at
	var part: StringName = part_near(at)
	var mass: float = 0.0
	var middle := Vector3.ZERO
	for b: RigidBody3D in bodies.values():
		mass += b.mass
		middle += _middle(b) * b.mass
	middle /= mass
	var turn: Vector3 = (at - middle).cross(dv) * rest_share
	var spine: Vector3 = bodies[root].global_basis.y
	var omega: Vector3 = (turn.slide(spine) * HIT_TURN + turn.project(spine) * HIT_SPIN).limit_length(HIT_TURN_MAX)
	for b: RigidBody3D in bodies.values():
		b.linear_velocity += dv * rest_share + omega.cross(_middle(b) - middle)
		b.angular_velocity += omega
	bodies[part].linear_velocity += dv * HIT_KICK * (1.0 - rest_share)


## The part whose middle line is nearest to `at`, by its surface.
func part_near(at: Vector3) -> StringName:
	var best: StringName = root
	var least: float = INF
	for part: StringName in bodies:
		var shape := bodies[part].get_child(0) as CollisionShape3D
		var half := Vector3.ZERO
		if shape.shape is CapsuleShape3D:
			half = shape.global_basis.y * ((shape.shape as CapsuleShape3D).height * 0.5 - (shape.shape as CapsuleShape3D).radius)
		var on: Vector3 = Geometry3D.get_closest_point_to_segment(at, shape.global_position - half, shape.global_position + half)
		var off: float = on.distance_to(at) - float(PARTS[part][1])
		if off < least:
			least = off
			best = part
	return best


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
## `after` (m/s), landing at `at` (world, where it is now), throws it and it drops.
func stand(seconds: float, shake: bool, after: Vector3, at: Vector3) -> void:
	for part: StringName in bodies:
		if not String(part).contains("arm") and not String(part).contains("hand"):
			_held[part] = bodies[part].global_transform
	_held_for = seconds
	_aim_muscles(0.0)
	_held_shake = shake
	_held_after = after
	var on: StringName = part_near(at)
	_held_at = [on, bodies[on].global_transform.affine_inverse() * at]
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
		_aim_muscles(fold)
		hit(bodies[_held_at[0]].global_transform * (_held_at[1] as Vector3), _held_after)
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
