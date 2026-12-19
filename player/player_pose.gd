class_name PlayerPose
extends SkeletonModifier3D
## What code adds to the body's clips every frame (docs/decisions/2026-12-08-player-animations.md),
## after the AnimationTree has posed the skeleton:
## 1. the legs turn toward where the player is going (slides, wall runs) while the chest keeps facing the aim;
## 2. the spine, neck and head bend to look where the player aims (Player.seen_aim_dir's pitch);
## 3. with a long gun the shoulders turn side-on, the left one forward, so its hand gets to the front
##    grip (the gun itself stays where it is);
## 4. the held gun (WorldModel) is put in front of the shoulders, pointing along the aim;
## 5. both arms reach for their holds on the gun (two-bone IK), the left as far as `left_weight` says.
## Visual only: nothing here is netfox state and the hitboxes never see it.
##
## The skeleton's rest bones all have the same orientation (player_model.py), so a bone's global
## basis is simply its turn from rest.

## The share of the aim's pitch each bone takes; together 1, so the head looks right along the aim.
const AIM_SHARE: Dictionary[StringName, float] = {&"spine": 0.25, &"chest": 0.25, &"neck": 0.2, &"head": 0.3}
## The point between the shoulders (rest pose, skeleton space) the gun swings about as the aim tips.
const PIVOT_REST: Vector3 = Vector3(0.0, 1.30, -0.02)
## The middle of what each closed fist holds, from its wrist (rest pose; measured on player.glb).
const FIST: Dictionary[StringName, Vector3] = {&"R": Vector3(-0.053, 0.003, -0.022), &"L": Vector3(0.0447, -0.010, -0.023)}
## How far the gun comes in at full `tuck` (the aim's frame: down and back to the chest).
const TUCK: Vector3 = Vector3(0.0, -0.05, 0.11)
## How the upper body carries a weapon that isn't just shouldered: [tipped back (degrees) against its
## weight, turned (degrees, left shoulder forward) before a swing, and how far round a swing throws it].
const STANCE: Dictionary[String, Array] = {"gl": [6.0, 0.0, 0.0], "bat": [4.0, 38.0, 46.0]}
const STRAIGHT_STEPS: int = 4  ## rounds to settle a fist that follows its forearm
const SIDES: Dictionary[StringName, String] = {&"R": "_r", &"L": "_l"}
const PULL_STEPS: int = 6  ## rounds of both arms pulling a punch's gun back into reach

## Side-on with a long gun: how far the chest turns (degrees), and how far the left shoulder reaches
## forward out of it (m). The head keeps looking along the aim.
@export var side_on_deg: float = 44.0
@export var shoulder_reach: float = 0.06
## How far `thrust` turns the chest (degrees).
@export var thrust_deg: float = 34.0
## How far the hardest hit tips the chest, and how far a head shot snaps the head on top of it (degrees).
@export var jerk_deg: float = 40.0
@export var snap_deg: float = 46.0
## Aim pitch shown (radians, up positive), kept short of straight up and down.
@export var max_pitch_deg: float = 80.0
## The arms never stretch quite straight: this share of their length at most.
@export var max_reach: float = 0.985

var pitch: float = 0.0  ## the player's aim pitch (radians)
var legs_yaw: float = 0.0  ## how far the hips turn from the aim's heading (radians, left positive)
var left_weight: float = 1.0  ## 1: the left hand holds the gun; 0: the clip has it
var right_weight: float = 1.0
var left_reach: float = 0.0  ## 0..1: the left hand leaves the gun and reaches for `left_reach_at`
var left_reach_at: Vector3 = Vector3.ZERO  ## skeleton space (a grapple's hook, a Magnet's target)
var thrust: float = 0.0  ## 0..1: the left shoulder thrown in behind a hand gesture (Magnet, UAV)
var jerk: Vector2 = Vector2.ZERO  ## a hit's push, 1 at the hardest (x right, y back; the body's frame)
var snap: Vector2 = Vector2.ZERO  ## the head's own, from a head shot
var tuck: float = 0.0  ## 0..1: the gun pulled in against the chest (Hider's huddle)
var world_model: WorldModel  ## the held gun: placed here, and its hand holds read
## Every bone's final global pose this frame (what the body was drawn with): PlayerVisuals builds
## its frozen copies (the UAV outline, Warp's afterimage) from it.
var final: Array[Transform3D] = []
var posed: bool = false  ## `final` holds a drawn pose

var _idx: Dictionary[StringName, int] = {}
var _rest: Dictionary[StringName, Vector3] = {}  ## bone -> rest joint (skeleton space)


func _ready() -> void:
	_cache()


func _skeleton_changed(_old: Skeleton3D, _new: Skeleton3D) -> void:
	_cache()


func _cache() -> void:
	var sk: Skeleton3D = get_skeleton()
	_idx.clear()
	_rest.clear()
	if sk == null:
		return
	for i: int in sk.get_bone_count():
		var n := StringName(sk.get_bone_name(i))
		_idx[n] = i
		_rest[n] = sk.get_bone_global_rest(i).origin
	final.resize(sk.get_bone_count())


## The gun's swing point now (skeleton space): PIVOT_REST carried by the chest.
func pivot() -> Vector3:
	var sk: Skeleton3D = get_skeleton()
	if sk == null or not _idx.has(&"chest"):
		return PIVOT_REST
	return sk.get_bone_global_pose(_idx[&"chest"]) * (PIVOT_REST - _rest[&"chest"])


func _process_modification_with_delta(_delta: float) -> void:
	var sk: Skeleton3D = get_skeleton()
	if sk == null or not _idx.has(&"hips"):
		return
	var p: float = clampf(pitch, -deg_to_rad(max_pitch_deg), deg_to_rad(max_pitch_deg))
	if absf(legs_yaw) > 0.001:
		_turn(sk, &"hips", Basis(Vector3.UP, legs_yaw))
		_turn(sk, &"spine", Basis(Vector3.UP, -legs_yaw * 0.5))
		_turn(sk, &"chest", Basis(Vector3.UP, -legs_yaw * 0.5))
	for b: StringName in AIM_SHARE:
		_turn(sk, b, Basis(Vector3.RIGHT, p * AIM_SHARE[b]))
	var aim := Basis(Vector3.RIGHT, p)
	var stance: Array = STANCE.get(world_model.held(), [0.0, 0.0, 0.0]) if world_model != null else [0.0, 0.0, 0.0]
	var carried: float = minf(left_weight, right_weight) * (1.0 - left_reach) * (1.0 - tuck)
	var back: float = deg_to_rad(stance[0] as float) * carried
	if back > 0.0:
		_turn(sk, &"chest", Basis(Vector3.RIGHT, back))
		_turn(sk, &"neck", Basis(Vector3.RIGHT, -back))
	if jerk != Vector2.ZERO:
		var tip: Vector3 = _tip(jerk) * deg_to_rad(jerk_deg)
		_turn(sk, &"spine", _by(tip * 0.5))
		_turn(sk, &"chest", _by(tip * 0.5))
		_turn(sk, &"neck", _by(tip * -0.4))  # the head stays behind a little
	if snap != Vector2.ZERO:
		_turn(sk, &"neck", _by(_tip(snap) * deg_to_rad(snap_deg) * 0.4))
		_turn(sk, &"head", _by(_tip(snap) * deg_to_rad(snap_deg) * 0.6))
	var hang: Vector3 = pivot()  # before the shoulders turn: the gun doesn't go with them
	var side: float = (left_weight * (1.0 - left_reach) * (1.0 - tuck)) if world_model != null and world_model.two_handed() else 0.0
	if side > 0.0:
		var up: Vector3 = Basis(Vector3.RIGHT, p * 0.5) * Vector3.UP
		var turn: float = deg_to_rad(side_on_deg) * side
		_turn(sk, &"spine", Basis(up, -turn * 0.35))
		_turn(sk, &"chest", Basis(up, -turn * 0.65))
		_turn(sk, &"neck", Basis(up, turn * 0.5))
		_turn(sk, &"head", Basis(up, turn * 0.5))
		var arm: Transform3D = sk.get_bone_global_pose(_idx[&"upperarm_l"])
		arm.origin += aim * Vector3(0.0, 0.0, -shoulder_reach * side)
		sk.set_bone_global_pose(_idx[&"upperarm_l"], arm)
	var coil: float = deg_to_rad(lerpf(stance[1] as float, -(stance[2] as float), world_model.swung())) * carried if stance[1] != 0.0 else 0.0
	if coil != 0.0:
		_turn(sk, &"spine", Basis(Vector3.UP, -coil * 0.4))
		_turn(sk, &"chest", Basis(Vector3.UP, -coil * 0.6))
		_turn(sk, &"neck", Basis(Vector3.UP, coil * 0.5))
		_turn(sk, &"head", Basis(Vector3.UP, coil * 0.5))
	if thrust > 0.0:
		var by: float = deg_to_rad(thrust_deg) * thrust
		_turn(sk, &"spine", Basis(Vector3.UP, -by * 0.4))
		_turn(sk, &"chest", Basis(Vector3.UP, -by * 0.6))
		_turn(sk, &"head", Basis(Vector3.UP, by))
	if world_model != null:
		world_model.transform = Transform3D(aim, hang) * Transform3D(Basis.IDENTITY, TUCK * tuck - PIVOT_REST)
		if world_model.punching() and carried > 0.0:
			world_model.position += _pull_in(sk) * carried
		for h: StringName in SIDES:
			var w: float = left_weight if h == &"L" else right_weight
			var reach: float = left_reach if h == &"L" else 0.0
			if w > 0.0 or reach > 0.0:
				_arm(sk, h, world_model.gun_transform(), w, reach)
	for i: int in final.size():
		final[i] = sk.get_bone_global_pose(i)
	posed = true


## The axis a push (x right, y back) tips the body about, as long as the push.
static func _tip(push: Vector2) -> Vector3:
	return Vector3.UP.cross(Vector3(push.x, 0.0, push.y))


static func _by(turn: Vector3) -> Basis:
	var a: float = turn.length()
	return Basis(turn / a, a) if a > 0.0001 else Basis.IDENTITY


## Turns a bone (and so everything below it) about its own joint, in skeleton space.
func _turn(sk: Skeleton3D, bone: StringName, by: Basis) -> void:
	var i: int = _idx[bone]
	var g: Transform3D = sk.get_bone_global_pose(i)
	sk.set_bone_global_pose(i, Transform3D(by * g.basis, g.origin))


## How far a punch's gun has to come back for both hands to stay on it: its own view throws it farther
## out than these arms are long.
func _pull_in(sk: Skeleton3D) -> Vector3:
	var gun: Transform3D = world_model.gun_transform()
	var by: Vector3 = Vector3.ZERO
	for _i: int in PULL_STEPS:
		for h: StringName in SIDES:
			var up: Vector3 = _rest[StringName("upperarm" + SIDES[h])]
			var fo: Vector3 = _rest[StringName("forearm" + SIDES[h])]
			var ha: Vector3 = _rest[StringName("hand" + SIDES[h])]
			var reach: float = (up.distance_to(fo) + fo.distance_to(ha)) * max_reach
			var root: Vector3 = sk.get_bone_global_pose(_idx[StringName("upperarm" + SIDES[h])]).origin
			var arm: Vector3 = gun * (world_model.hand_point(h) - world_model.hand_turn(h) * FIST[h]) + by - root
			if arm.length() > reach:
				by -= arm.normalized() * (arm.length() - reach)
	return by


## One arm's IK onto its hold on the gun (`gun`: the gun model's transform in skeleton space).
func _arm(sk: Skeleton3D, h: StringName, gun: Transform3D, weight: float, reach_w: float = 0.0) -> void:
	var s: String = SIDES[h]
	var up: StringName = StringName("upperarm" + s)
	var fo: StringName = StringName("forearm" + s)
	var ha: StringName = StringName("hand" + s)
	var root: Vector3 = sk.get_bone_global_pose(_idx[up]).origin
	var l1: float = _rest[up].distance_to(_rest[fo])
	var l2: float = _rest[fo].distance_to(_rest[ha])
	var reach: float = (l1 + l2) * max_reach
	# The hold, pulled back along the gun toward its grip until the arm reaches it (the long guns'
	# handguards are out of this body's reach).
	var want: Vector3 = world_model.hand_point(h)
	var near: Vector3 = world_model.near_point(h)
	var turn: Basis = world_model.hand_turn(h)
	var back: Vector3 = -(turn * FIST[h])  # from the hold to the wrist, in the gun's frame
	var wrist: Vector3 = gun * (want + back)
	if root.distance_to(wrist) > reach:
		var lo: float = 0.0
		var hi: float = 1.0
		for _i: int in 7:
			var mid: float = (lo + hi) * 0.5
			if root.distance_to(gun * (near.lerp(want, mid) + back)) > reach:
				hi = mid
			else:
				lo = mid
		wrist = gun * (near.lerp(want, lo) + back)
	var clip_hand: Transform3D = sk.get_bone_global_pose(_idx[ha])
	var target: Vector3 = clip_hand.origin.lerp(wrist, weight).lerp(left_reach_at, reach_w)
	var chest: Basis = sk.get_bone_global_pose(_idx[&"chest"]).basis
	var pole_rest: Vector3 = _elbow_rest(up, fo, ha)
	var a: Vector3 = (_rest[fo] - _rest[up]).normalized()
	var b: Vector3 = (_rest[ha] - _rest[fo]).normalized()
	var sol: Array = ik2(root, target, l1, l2, chest * pole_rest, a, b, pole_rest)
	var held: Basis = gun.basis.orthonormalized() * turn
	var straight: float = world_model.hand_straight(h)
	if straight > 0.0:  # a fist that follows its forearm: turning it moves the wrist, which turns the forearm
		var on: Vector3 = wrist + held * FIST[h]
		for _i: int in STRAIGHT_STEPS:
			var fist: Basis = held.slerp((sol[1] as Basis).orthonormalized(), straight)
			target = clip_hand.origin.lerp(on - fist * FIST[h], weight).lerp(left_reach_at, reach_w)
			sol = ik2(root, target, l1, l2, chest * pole_rest, a, b, pole_rest)
		held = held.slerp((sol[1] as Basis).orthonormalized(), straight)
	sk.set_bone_global_pose(_idx[up], Transform3D(sol[0] as Basis, root))
	sk.set_bone_global_pose(_idx[fo], Transform3D(sol[1] as Basis, sol[2] as Vector3))
	var hand: Basis = clip_hand.basis.slerp(held, weight)
	if reach_w > 0.0:  # a reaching hand lies along its forearm, open toward what it reaches for
		hand = hand.slerp((sol[1] as Basis).orthonormalized(), reach_w)
	sk.set_bone_global_pose(_idx[ha], Transform3D(hand, sol[3] as Vector3))


## Which way the elbow points in the rest pose: its offset from the shoulder-wrist line.
func _elbow_rest(up: StringName, fo: StringName, ha: StringName) -> Vector3:
	var u: Vector3 = (_rest[ha] - _rest[up]).normalized()
	var e: Vector3 = _rest[fo] - _rest[up]
	var p: Vector3 = e - u * e.dot(u)
	return p.normalized() if p.length() > 0.005 else Vector3(0.0, -0.3, 1.0).normalized()


## Two-bone IK (player_anim.py's ik2): [upper turn, lower turn, middle joint, end reached], the
## turns from rest. `pole` is where the middle joint bends toward; the `_rest` arguments say how the
## limb lies at rest.
static func ik2(root: Vector3, target: Vector3, l1: float, l2: float, pole: Vector3,
		d1_rest: Vector3, d2_rest: Vector3, pole_rest: Vector3) -> Array:
	var v: Vector3 = target - root
	var dist: float = clampf(v.length(), absf(l1 - l2) + 0.0001, l1 + l2 - 0.0001)
	var u: Vector3 = v.normalized() if v.length() > 0.000001 else Vector3.DOWN
	var a: float = (l1 * l1 - l2 * l2 + dist * dist) / (2.0 * dist)
	var hgt: float = sqrt(maxf(l1 * l1 - a * a, 0.0))
	var n: Vector3 = pole - u * pole.dot(u)
	if n.length() < 0.000001:
		n = Vector3.FORWARD - u * Vector3.FORWARD.dot(u)
	n = n.normalized()
	var mid: Vector3 = root + u * a + n * hgt
	var end: Vector3 = root + u * dist
	var g1: Basis = _frame((mid - root).normalized(), n) * _frame(d1_rest, pole_rest).transposed()
	var g2: Basis = _frame((end - mid).normalized(), n) * _frame(d2_rest, pole_rest).transposed()
	return [g1, g2, mid, end]


static func _frame(d: Vector3, pole: Vector3) -> Basis:
	var n: Vector3 = pole - d * pole.dot(d)
	if n.length() < 0.000001:
		n = Vector3.RIGHT - d * d.x
	n = n.normalized()
	return Basis(d, n, d.cross(n))
