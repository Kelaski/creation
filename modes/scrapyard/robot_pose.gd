class_name RobotPose
extends RefCounted
## How a robot's parts are turned (docs/decisions/2026-12-07-scrapyard-mode.md, "Robot hit shapes"):
## one pure function of four numbers, so the model players see (RobotView) and the shapes the
## server tests shots against (RobotHitboxes) always agree. The server moves the numbers on
## (Robot.advance_pose), keeps them in its history and sends them in every snapshot.
##
## A pose is a Vector4: x the stride's phase (radians, 0..TAU), y how far the limbs swing (radians),
## z how far into its climbing pose it is (0 on its feet .. 1 on a wall, arms raised) or, below 0,
## how far it stoops to sneak (-1: all the way), w how far it leans sideways (-1 left .. 1 right).
## Revving up, it stoops and its legs spin where it stands.

## The stride goes on this much per meter walked, and per second on a wall (radians).
const STRIDE_PER_M: float = 2.2
const CLIMB_RATE: float = 12.0
## The legs swing this far each way at a walk and on a wall (radians).
const WALK_SWING: float = 0.7
const CLIMB_SWING: float = 0.5
## Walking slower than WALK_SWING over this (m/s) swings the limbs less.
const SWING_PER_SPEED: float = 0.5
## How fast the swing (radians/s) and the climbing pose (1/s) come and go.
const SWING_RATE: float = 6.0
const CLIMB_BLEND_RATE: float = 8.0
## Revving up: the legs go round this fast (radians/s) and swing this far (radians).
const REV_RATE: float = 30.0
const REV_SWING: float = 0.6

## Arms: carried a little forward, raised over the head on a wall.
const ARM_CARRY: float = -0.4
const ARM_RAISED: float = -2.6
const ARM_SWING: float = 0.8  ## of the legs' swing, at a walk
## On a wall the whole robot leans in, and its head tips back to look up.
const CLIMB_LEAN: float = -0.25
const CLIMB_LOOK: float = 0.35
const HEAD_BOB: float = 0.12
## Sneaking, it bends this far over at the hip, its head up to look ahead and its arms hanging.
const STOOP: float = -0.65
const STOOP_LOOK: float = 0.5
const STOOP_ARM: float = 0.35
## Dodging sideways, the whole robot leans this far into it.
const SIDE_LEAN: float = 0.4
const SIDE_RATE: float = 10.0  ## how fast that comes and goes (1/s)

## A pose packs into this many bytes in a snapshot.
const BYTES: int = 4


## The pose `delta` seconds on, having moved `flat` m over the ground, on a wall or not, up to `act`
## (Robot.Act); `side`: which way it dodges (-1 left, 1 right).
static func step(pose: Vector4, delta: float, flat: float, climbing: bool, act: int = Robot.Act.NONE, side: float = 0.0) -> Vector4:
	var revving: bool = act == Robot.Act.REV and not climbing
	var stooped: bool = revving or (act == Robot.Act.SNEAK and not climbing)
	var speed: float = flat / maxf(delta, 0.0001)
	var swing: float = CLIMB_SWING if climbing else minf(speed * SWING_PER_SPEED, WALK_SWING)
	var turned: float = flat * STRIDE_PER_M
	if climbing:
		turned = CLIMB_RATE * delta
	elif revving:
		turned = REV_RATE * delta
		swing = REV_SWING
	return Vector4(
			fposmod(pose.x + turned, TAU),
			move_toward(pose.y, swing, SWING_RATE * delta),
			move_toward(pose.z, 1.0 if climbing else (-1.0 if stooped else 0.0), CLIMB_BLEND_RATE * delta),
			move_toward(pose.w, 0.0 if climbing else side, SIDE_RATE * delta))


## Between two poses (`w` past 1 carries on the stride a little, for a view ahead of its snapshots).
static func blend(a: Vector4, b: Vector4, w: float) -> Vector4:
	var part: float = clampf(w, 0.0, 1.0)
	return Vector4(fposmod(lerp_angle(a.x, b.x, w), TAU), lerpf(a.y, b.y, part), lerpf(a.z, b.z, part), lerpf(a.w, b.w, part))


## How the whole model is turned about its feet, its hips `hip` m up: leaning in on a wall or into a
## dodge, bent over at the hip to sneak.
static func root(pose: Vector4, hip: float) -> Transform3D:
	var lean: Basis = Basis(Vector3.BACK, -SIDE_LEAN * pose.w) * Basis(Vector3.RIGHT, CLIMB_LEAN * maxf(pose.z, 0.0))
	var bend: Basis = Basis(Vector3.RIGHT, _stoop(pose) * STOOP)
	var at: Vector3 = Vector3.UP * hip
	return Transform3D(lean, Vector3.ZERO) * Transform3D(bend, at - bend * at)


static func _stoop(pose: Vector4) -> float:
	return maxf(-pose.z, 0.0)


## How far a part is turned about its pivot (radians about x).
static func turn(part: String, pose: Vector4) -> float:
	var swing: float = sin(pose.x) * pose.y
	var climb: float = maxf(pose.z, 0.0)
	var stoop: float = _stoop(pose)
	match part:
		"LegL":
			return swing - stoop * STOOP  # upright under the bent body
		"LegR":
			return -swing - stoop * STOOP
		"ArmL":
			return lerpf(ARM_CARRY - swing * ARM_SWING, ARM_RAISED + swing, climb) + stoop * STOOP_ARM
		"ArmR":
			return lerpf(ARM_CARRY + swing * ARM_SWING, ARM_RAISED - swing, climb) + stoop * STOOP_ARM
		"Head":
			return CLIMB_LOOK * climb + STOOP_LOOK * stoop + absf(swing) * HEAD_BOB
	return 0.0


static func pack(pose: Vector4) -> PackedByteArray:
	return PackedByteArray([
			roundi(fposmod(pose.x, TAU) / TAU * 256.0) % 256,
			roundi(clampf(pose.y, 0.0, 1.0) * 255.0),
			roundi(clampf(pose.z, -1.0, 1.0) * 127.0) + 127,
			roundi(clampf(pose.w, -1.0, 1.0) * 127.0) + 127])


## The `i`-th pose packed into `bytes` (standing if it isn't there).
static func unpack(bytes: PackedByteArray, i: int) -> Vector4:
	if bytes.size() < (i + 1) * BYTES:
		return Vector4.ZERO
	return Vector4(bytes[i * BYTES] / 256.0 * TAU, bytes[i * BYTES + 1] / 255.0,
			(bytes[i * BYTES + 2] - 127) / 127.0, (bytes[i * BYTES + 3] - 127) / 127.0)
