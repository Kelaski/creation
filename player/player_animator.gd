class_name PlayerAnimator
extends Node
## Plays the body's clips for what the player is doing (docs/decisions/2026-12-08-player-animations.md).
## The clips come inside player.glb (assets/source/characters/player_py/player_anim.py); this node
## builds an AnimationTree over them and steers it from state every game already has of every
## player: the velocity, the motor's view state (crouching, sliding, wallrunning, mantle_t, the jump
## and land counters) and the aim's pitch. PlayerPose then adds what clips cannot know: the aim
## bend, the gun and the arms on it. Drawn only: nothing here is netfox state.
##
## The tree: `stand` and `crouch` are 8-direction blend spaces (idle in the middle, the cycles round
## it, by the velocity in the body's frame), each through a TimeScale so the feet keep pace; `state`
## cross-fades between them and the one-clip states; `land` and `walljump` play once over the top.

const STATES: Array[StringName] = [&"stand", &"crouch", &"slide", &"jump", &"fall", &"wallrun_l", &"wallrun_r", &"mantle", &"grapple"]
## Played once over whatever the body is doing, in the tree's order (the later ones on top).
const SHOTS: Array[StringName] = [&"land", &"walljump", &"doublejump", &"rocketjump", &"dash"]
## The bones the hunch (Phantom's prowl, Hider's huddle) takes over: the legs keep their cycle.
const HUNCH_BONES: Array[String] = ["spine", "chest", "neck", "head"]
const DIRS: Dictionary[String, Vector2] = {
	"f": Vector2(0.0, 1.0), "fr": Vector2(0.7071, 0.7071), "r": Vector2(1.0, 0.0), "br": Vector2(0.7071, -0.7071),
	"b": Vector2(0.0, -1.0), "bl": Vector2(-0.7071, -0.7071), "l": Vector2(-1.0, 0.0), "fl": Vector2(-0.7071, 0.7071),
}
const MOTION_STEP: float = 1.0 / 60.0  ## s motion_now looks ahead
const MOTION_MAX: float = 10.0  ## m/s a limb can move on the body (twice that in radians per second)
const ONCE: Array[StringName] = [&"jump", &"land", &"walljump", &"mantle", &"doublejump", &"rocketjump", &"dash"]  ## every other clip loops

## The run cycle is fully in from this speed (m/s); below it blends toward the idle.
@export var run_full_speed: float = 3.3
## The speed the run clip's cadence is made for (MoveTuning.sprint: a step every PlayerSounds.STEP_LEN).
@export var run_clip_speed: float = 7.4
@export var crouch_full_speed: float = 1.6
@export var crouch_clip_speed: float = 2.8
## The slowest and fastest a cycle is played, as a share of its own speed.
@export var min_rate: float = 0.45
@export var max_rate: float = 1.7
@export var xfade: float = 0.12
## Falling faster than this (m/s) for `fall_delay` s counts as airborne without a jump (a walked-off ledge).
@export var fall_speed: float = 3.0
@export var fall_delay: float = 0.12
## Airborne with next to no vertical speed for this long counts as landed (a missed land event).
@export var settle_delay: float = 0.25
## A landing softer than this (m/s) plays no landing squat.
@export var land_min_speed: float = 4.0
## How fast the legs turn toward the way a slide or wall run goes (radians per second) and how far.
@export var legs_turn_speed: float = 10.0
@export var legs_turn_max_deg: float = 75.0
## How fast a hand lets go of the gun or takes it back (per second).
@export var hand_speed: float = 8.0
## Abilities (docs/decisions/2026-12-08-player-animations.md). How hunched Phantom's prowl and
## Hider's huddle are (0..1), and how fast the body eases into and out of them (per second).
@export var phantom_hunch: float = 1.0
@export var hider_hunch: float = 0.65
@export var hunch_speed: float = 5.0
## Magnet and Interlink: the open left hand is punched out toward the target, UAV and Bubble: up at the
## sky. How long it takes (s), how far the hand goes (m), and when it is all the way out (s).
@export var cast_time: float = 0.6
@export var cast_reach: float = 0.75
@export var cast_punch: float = 0.14

## A hit's jerk: the damage that gives the full one, the least any hit gives, how fast the body is
## thrown into it and how fast it recovers (per second).
@export var jerk_damage: float = 50.0
@export var jerk_least: float = 0.3
@export var jerk_rise: float = 60.0
@export var jerk_fade: float = 8.0

var _jolt: Vector2 = Vector2.ZERO  ## where the jerk is heading (PlayerPose.jerk chases it)
var _whip: Vector2 = Vector2.ZERO  ## and the head's
var _tree: AnimationTree
var _pose: PlayerPose
var _body: CharacterBody3D
var _motor: Motor
var _slots: AbilitySlots
var _skeleton: Skeleton3D
var _uses: int = 0
var _cast_t: float = 0.0
var _cast_up: bool = false  ## thrown up at the sky, not at a target
var _hunch: float = 0.0
var _state: StringName = &""
var _jumps: int = 0
var _lands: int = 0
var _air: bool = false
var _rising: bool = false  ## airborne from a jump and not yet falling
var _fall_t: float = 0.0
var _settle_t: float = 0.0
var _step: float = 0.0  ## seconds between poses (0: every frame)
var _due: float = 0.0
var _blend: Vector2 = Vector2.ZERO
var _rate: float = 1.0


## `model`: the instanced player.glb; `body`: the player (its velocity and facing); `motor`: its
## view state; `world_model`: the held gun PlayerPose places.
func setup(model: Node3D, body: CharacterBody3D, motor: Motor, world_model: WorldModel, slots: AbilitySlots = null) -> void:
	_body = body
	_motor = motor
	_slots = slots
	if slots != null:
		_uses = slots.active_use_count
	var player := model.find_child("AnimationPlayer", true, false) as AnimationPlayer
	var skeleton := model.find_child("Skeleton3D", true, false) as Skeleton3D
	if player == null or skeleton == null:
		return
	for clip: StringName in player.get_animation_list():
		player.get_animation(clip).loop_mode = Animation.LOOP_NONE if clip in ONCE else Animation.LOOP_LINEAR
	_skeleton = skeleton
	_pose = PlayerPose.new()
	_pose.name = "Pose"
	_pose.world_model = world_model
	skeleton.add_child(_pose)
	_tree = AnimationTree.new()
	_tree.name = "AnimationTree"
	_tree.tree_root = _build_tree(player)
	model.add_child(_tree)
	_tree.anim_player = _tree.get_path_to(player)
	_tree.active = true
	if motor != null:
		_jumps = motor.jump_count
		_lands = motor.land_count
	_set_state(&"stand")


## Poses the body, and the gun it holds, only every `seconds` instead of every frame. `first`: how
## long until the first time, so that not every player's falls in the same frame.
func set_step(seconds: float, first: float) -> void:
	if _tree == null:
		return
	_step = seconds
	_due = seconds - first
	_tree.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	_skeleton.modifier_callback_mode_process = Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_MANUAL
	if _pose.world_model != null:
		_pose.world_model.step = seconds


## The code-driven part of the pose (null before setup).
func pose() -> PlayerPose:
	return _pose


## The state the body is shown in now (one of STATES).
func state() -> StringName:
	return _state


## Where the 8-way blend is now: (right, forward), 0 still .. 1 at the full cycle.
func blend() -> Vector2:
	return _blend


## How fast the cycle plays now, as a share of the clip's own speed.
func rate() -> float:
	return _rate


## Whether the landing squat is playing.
func landing() -> bool:
	return _tree != null and bool(_tree.get("parameters/land/active"))


## Stops or resumes all of it (your own body is never drawn).
func set_active(on: bool) -> void:
	set_process(on)
	if _tree != null:
		_tree.active = on
	if _pose != null:
		_pose.active = on


## Puts the skeleton in the pose for this moment while it isn't being animated (your own body, about
## to become a ragdoll). The gun and the aim, which PlayerPose adds, are left out.
func pose_now() -> void:
	if _tree == null or _tree.active or _motor == null:
		return
	_jumps = _motor.jump_count
	_lands = _motor.land_count
	_air = not _motor.contact_floor
	_rising = _air and _body.velocity.y > 0.0
	_settle_t = 0.0
	_tree.active = true
	_update(0.2)
	_tree.advance(0.0)  # the state's change is asked for here...
	_tree.advance(xfade + 0.05)  # ...and done here
	_tree.active = false


## bone -> [how fast its joint moves, how it turns (radians per second)], in the world, from the clips
## alone: what the next moment of them would do. It moves them on, so only for a body that just died.
func motion_now() -> Dictionary[StringName, PackedVector3Array]:
	var out: Dictionary[StringName, PackedVector3Array] = {}
	if _tree == null or _skeleton == null:
		return out
	var was_active: bool = _tree.active
	_tree.active = true
	_tree.advance(0.0)
	var before: Array[Transform3D] = _clip_pose()
	_tree.advance(MOTION_STEP)
	var after: Array[Transform3D] = _clip_pose()
	_tree.active = was_active
	var world: Basis = _skeleton.global_basis
	for i: int in before.size():
		var q: Quaternion = (after[i].basis * before[i].basis.inverse()).get_rotation_quaternion()
		var turn: Vector3 = q.get_axis() * wrapf(q.get_angle(), -PI, PI) / MOTION_STEP if not q.is_equal_approx(Quaternion.IDENTITY) else Vector3.ZERO
		out[_skeleton.get_bone_name(i)] = PackedVector3Array([
				(world * ((after[i].origin - before[i].origin) / MOTION_STEP)).limit_length(MOTION_MAX),
				(world * turn).limit_length(MOTION_MAX * 2.0)])
	return out


func _clip_pose() -> Array[Transform3D]:
	var out: Array[Transform3D] = []
	for i: int in _skeleton.get_bone_count():
		out.append(_skeleton.get_bone_global_pose(i))
	return out


func _process(delta: float) -> void:
	if _step <= 0.0:
		_update(delta)
		return
	_due += delta
	if _due < _step:
		return
	_update(_due)
	_tree.advance(_due)
	_skeleton.advance(_due)
	_due = 0.0


func _update(delta: float) -> void:
	if _tree == null or _motor == null or _body == null:
		return
	var v: Vector3 = _body.velocity
	var flat := Vector3(v.x, 0.0, v.z)
	var local: Vector3 = _body.global_basis.inverse() * flat
	_track_air(v, delta)
	var st: StringName = &"stand"
	var turn: float = 0.0
	if _motor.vault_t > 0.0:
		st = &"crouch"  # a window vault: low, so the head stays under the window's top
	elif _motor.mantle_t > 0.0:
		st = &"mantle"
	elif _motor.wallrunning:
		st = &"wallrun_r" if _motor.wall_side > 0 else &"wallrun_l"
		turn = _heading(local)
	elif _motor.sliding:
		st = &"slide"
		turn = _heading(local)
	elif _slots != null and _slots.grapple_state == AbilitySlots.GrappleState.ATTACHED:
		st = &"grapple"
	elif _air:
		st = &"jump" if _rising else &"fall"
	elif _motor.crouching:
		st = &"crouch"
	_set_state(st)
	var crouched: bool = st == &"crouch"
	var full: float = crouch_full_speed if crouched else run_full_speed
	var clip: float = crouch_clip_speed if crouched else run_clip_speed
	var want: Vector2 = (Vector2(local.x, -local.z) / maxf(full, 0.01)).limit_length(1.0)
	_blend = _blend.move_toward(want, 8.0 * delta)
	_rate = lerpf(1.0, clampf(flat.length() / maxf(clip, 0.01), min_rate, max_rate), _blend.length())
	var space: String = "crouch" if crouched else "stand"
	_tree.set("parameters/%s/blend_position" % space, _blend)
	_tree.set("parameters/%s_rate/scale" % space, _rate)
	_pose.pitch = _motor.pitch
	_pose.legs_yaw = rotate_toward(_pose.legs_yaw, turn, legs_turn_speed * delta)
	_pose.left_weight = move_toward(_pose.left_weight, 0.0 if st == &"mantle" else 1.0, hand_speed * delta)
	_jerk(delta)
	_abilities(delta)


## A hit for `amount` from `from` (world space): the body jerks away from it, the head too if it was hit.
func flinch(from: Vector3, amount: float, head: bool) -> void:
	if _pose == null or _body == null or amount <= 0.0 or not is_processing():
		return
	var away: Vector3 = _body.global_basis.inverse() * (_body.global_position - from)
	var push := Vector2(away.x, away.z)
	push = push.normalized() if push.length() > 0.05 else Vector2(0.0, 1.0)  # your own blast, a fall: straight back
	push *= clampf(amount / jerk_damage, jerk_least, 1.0)
	_jolt = (_jolt + push).limit_length(1.0)
	if head:
		_whip = (_whip + push).limit_length(1.0)


func _jerk(delta: float) -> void:
	var rise: float = 1.0 - exp(-jerk_rise * delta)
	var fade: float = exp(-jerk_fade * delta)
	_pose.jerk = _pose.jerk.lerp(_jolt, rise) if _jolt.length() > 0.001 else Vector2.ZERO
	_pose.snap = _pose.snap.lerp(_whip, rise) if _whip.length() > 0.001 else Vector2.ZERO
	_jolt *= fade
	_whip *= fade


## What the abilities add: the left arm thrown at a grapple's hook or thrown out for a Magnet or an
## Interlink and up for a UAV or a Bubble, Warp's dash, and the hunch of Phantom's prowl and Hider's huddle.
func _abilities(delta: float) -> void:
	if _slots == null:
		return
	if _slots.active_use_count != _uses:
		_uses = _slots.active_use_count
		if _slots.active is WarpAbility:
			_tree.set("parameters/dash/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE)
		elif _slots.active is MagnetAbility or _slots.active is InterlinkAbility:
			_cast_t = cast_time
			_cast_up = false
		elif _slots.active is UavAbility or _slots.active is BubbleAbility:
			_cast_t = cast_time
			_cast_up = true
	_cast_t = maxf(0.0, _cast_t - delta)
	var reach: float = 0.0
	var thrust: float = 0.0
	if _slots.grapple_state != AbilitySlots.GrappleState.NONE:
		var tip: Vector3 = _slots.grapple_point
		if _slots.grapple_state == AbilitySlots.GrappleState.FLYING:
			tip = _slots.hook_pos + _slots.hook_dir * _slots.hook_dist
		_pose.left_reach_at = _skeleton.global_transform.affine_inverse() * tip
		reach = 1.0
	elif _cast_t > 0.0:
		# Wound up at the shoulder, punched out a little too far, then held.
		var since: float = cast_time - _cast_t
		var out: float = lerpf(0.35, 1.12, smoothstep(0.0, cast_punch, since)) - 0.12 * smoothstep(cast_punch, cast_punch + 0.12, since)
		var p: float = 1.35 if _cast_up else clampf(_motor.pitch, -1.2, 1.2)
		_pose.left_reach_at = Vector3(-0.22, 1.36, 0.0) + Basis(Vector3.RIGHT, p) * Vector3(0.0, 0.0, -cast_reach * out)
		reach = 1.0
		thrust = smoothstep(0.0, cast_punch, since) - 0.45 * smoothstep(cast_punch, cast_punch + 0.15, since)
	_pose.thrust = move_toward(_pose.thrust, thrust, hand_speed * 1.5 * delta)
	_pose.left_reach = move_toward(_pose.left_reach, reach, hand_speed * delta)
	var hunch: float = 0.0
	if _slots.phasing > 0.0:
		hunch = phantom_hunch
	elif _slots.invis_t > 0.0:
		hunch = hider_hunch
	_hunch = move_toward(_hunch, hunch, hunch_speed * delta)
	_tree.set("parameters/hunch/blend_amount", _hunch)
	_pose.tuck = move_toward(_pose.tuck, 1.0 if _slots.invis_t > 0.0 else 0.0, hunch_speed * delta)


## How hunched the body is now (0..1).
func hunch() -> float:
	return _hunch


## Whether the one-off move `shot` (one of SHOTS) is playing.
func playing(shot: StringName) -> bool:
	return _tree != null and bool(_tree.get("parameters/%s/active" % shot))


## Follows whether the player is in the air, from the jump and land counters (events every game
## gets) and the vertical speed (walking off a ledge has no event).
func _track_air(v: Vector3, delta: float) -> void:
	if _motor.jump_count != _jumps:
		_jumps = _motor.jump_count
		_air = true
		_rising = true
		_settle_t = 0.0
		if _motor.last_jump_kind == Motor.JumpKind.WALL:
			_tree.set("parameters/walljump/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE)
		elif _motor.last_jump_kind == Motor.JumpKind.DOUBLE:
			_tree.set("parameters/doublejump/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE)
		elif _motor.last_jump_kind == Motor.JumpKind.ROCKET:
			_tree.set("parameters/rocketjump/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE)
		elif _state == &"jump":
			_tree.set("parameters/state/transition_request", "jump")  # a second jump in the air starts the clip again
	if _motor.land_count != _lands:
		_lands = _motor.land_count
		_air = false
		if _motor.last_land_speed >= land_min_speed:
			_tree.set("parameters/land/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE)
	if _rising and v.y < -1.5:
		_rising = false
	if not _air:
		_fall_t = _fall_t + delta if v.y < -fall_speed else 0.0
		if _fall_t >= fall_delay:
			_air = true
			_rising = false
			_settle_t = 0.0
	else:
		_fall_t = 0.0
		_settle_t = _settle_t + delta if absf(v.y) < 0.3 else 0.0
		if _settle_t >= settle_delay:
			_air = false
	if _motor.sliding or _motor.wallrunning or _motor.mantle_t > 0.0 or _motor.vault_t > 0.0 or \
			(_slots != null and _slots.grapple_state == AbilitySlots.GrappleState.ATTACHED):
		_air = false
		_rising = false


## How far the way the player moves is turned from the way they face (radians, left positive),
## within legs_turn_max_deg: what the legs turn by in a slide or a wall run.
func _heading(local: Vector3) -> float:
	if Vector2(local.x, local.z).length() < 0.5:
		return 0.0
	var lim: float = deg_to_rad(legs_turn_max_deg)
	return clampf(atan2(-local.x, -local.z), -lim, lim)


func _set_state(st: StringName) -> void:
	if st == _state:
		return
	_state = st
	_tree.set("parameters/state/transition_request", String(st))


func _build_tree(player: AnimationPlayer) -> AnimationNodeBlendTree:
	var root := AnimationNodeBlendTree.new()
	for space: String in ["stand", "crouch"]:
		var bs := AnimationNodeBlendSpace2D.new()
		bs.blend_mode = AnimationNodeBlendSpace2D.BLEND_MODE_INTERPOLATED
		bs.set(&"sync_mode", 1)  # Independent: every cycle keeps running, so the directions stay in step
		bs.add_blend_point(_clip("idle" if space == "stand" else "crouch_idle"), Vector2.ZERO, -1, &"idle")
		for d: String in DIRS:
			bs.add_blend_point(_clip(("run_" if space == "stand" else "crouch_") + d), DIRS[d], -1, StringName(d))
		root.add_node(StringName(space), bs)
		root.add_node(StringName(space + "_rate"), AnimationNodeTimeScale.new())
		root.connect_node(StringName(space + "_rate"), 0, StringName(space))
	var tr := AnimationNodeTransition.new()
	tr.xfade_time = xfade
	tr.input_count = STATES.size()
	root.add_node(&"state", tr)
	for i: int in STATES.size():
		var st: StringName = STATES[i]
		tr.set_input_name(i, String(st))
		if st == &"stand" or st == &"crouch":
			root.connect_node(&"state", i, StringName(String(st) + "_rate"))
		else:
			assert(player.has_animation(st), "player.glb has no clip %s" % st)
			root.add_node(StringName("clip_" + st), _clip(String(st)))
			root.connect_node(&"state", i, StringName("clip_" + st))
	var below: StringName = &"state"
	for once: StringName in SHOTS:
		var shot := AnimationNodeOneShot.new()
		shot.fadein_time = 0.05
		shot.fadeout_time = 0.15
		root.add_node(once, shot)
		root.add_node(StringName("clip_" + once), _clip(String(once)))
		root.connect_node(once, 0, below)
		root.connect_node(once, 1, StringName("clip_" + once))
		below = once
	var hunch_node := AnimationNodeBlend2.new()
	hunch_node.filter_enabled = true
	for bone: String in HUNCH_BONES:
		hunch_node.set_filter_path(NodePath("Rig/Skeleton3D:" + bone), true)
	root.add_node(&"hunch", hunch_node)
	root.add_node(&"clip_hunch", _clip("hunch"))
	root.connect_node(&"hunch", 0, below)
	root.connect_node(&"hunch", 1, &"clip_hunch")
	root.connect_node(&"output", 0, &"hunch")
	return root


static func _clip(name: String) -> AnimationNodeAnimation:
	var a := AnimationNodeAnimation.new()
	a.animation = StringName(name)
	return a
