class_name RobotPose
extends RefCounted
## How a robot's parts are turned (docs/decisions/2026-12-07-scrapyard-mode.md, "Robot hit shapes"):
## one pure function of three numbers, so the model players see (RobotView) and the shapes the
## server tests shots against (RobotHitboxes) always agree. The server moves the numbers on
## (Robot.advance_pose), keeps them in its history and sends them in every snapshot.
##
## A pose is a Vector3: x the stride's phase (radians, 0..TAU), y how far the limbs swing (radians),
## z how far into its climbing pose it is (0 on its feet .. 1 on a wall, arms raised).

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

## Arms: carried a little forward, raised over the head on a wall.
const ARM_CARRY: float = -0.4
const ARM_RAISED: float = -2.6
const ARM_SWING: float = 0.8  ## of the legs' swing, at a walk
## On a wall the whole robot leans in, and its head tips back to look up.
const CLIMB_LEAN: float = -0.25
const CLIMB_LOOK: float = 0.35
const HEAD_BOB: float = 0.12

## A pose packs into this many bytes in a snapshot.
const BYTES: int = 3


## The pose `delta` seconds on, having moved `flat` m over the ground, on a wall or not.
static func step(pose: Vector3, delta: float, flat: float, climbing: bool) -> Vector3:
	var speed: float = flat / maxf(delta, 0.0001)
	var swing: float = CLIMB_SWING if climbing else minf(speed * SWING_PER_SPEED, WALK_SWING)
	return Vector3(
			fposmod(pose.x + (CLIMB_RATE * delta if climbing else flat * STRIDE_PER_M), TAU),
			move_toward(pose.y, swing, SWING_RATE * delta),
			move_toward(pose.z, 1.0 if climbing else 0.0, CLIMB_BLEND_RATE * delta))


## Between two poses (`w` past 1 carries on the stride a little, for a view ahead of its snapshots).
static func blend(a: Vector3, b: Vector3, w: float) -> Vector3:
	var part: float = clampf(w, 0.0, 1.0)
	return Vector3(fposmod(lerp_angle(a.x, b.x, w), TAU), lerpf(a.y, b.y, part), lerpf(a.z, b.z, part))


## How far the whole model leans about its feet (radians about x).
static func lean(pose: Vector3) -> float:
	return CLIMB_LEAN * pose.z


## How far a part is turned about its pivot (radians about x).
static func turn(part: String, pose: Vector3) -> float:
	var swing: float = sin(pose.x) * pose.y
	match part:
		"LegL":
			return swing
		"LegR":
			return -swing
		"ArmL":
			return lerpf(ARM_CARRY - swing * ARM_SWING, ARM_RAISED + swing, pose.z)
		"ArmR":
			return lerpf(ARM_CARRY + swing * ARM_SWING, ARM_RAISED - swing, pose.z)
		"Head":
			return CLIMB_LOOK * pose.z + absf(swing) * HEAD_BOB
	return 0.0


static func pack(pose: Vector3) -> PackedByteArray:
	return PackedByteArray([
			roundi(fposmod(pose.x, TAU) / TAU * 256.0) % 256,
			roundi(clampf(pose.y, 0.0, 1.0) * 255.0),
			roundi(clampf(pose.z, 0.0, 1.0) * 255.0)])


## The `i`-th pose packed into `bytes` (standing if it isn't there).
static func unpack(bytes: PackedByteArray, i: int) -> Vector3:
	if bytes.size() < (i + 1) * BYTES:
		return Vector3.ZERO
	return Vector3(bytes[i * BYTES] / 256.0 * TAU, bytes[i * BYTES + 1] / 255.0, bytes[i * BYTES + 2] / 255.0)
