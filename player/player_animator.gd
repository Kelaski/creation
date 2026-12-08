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

const STATES: Array[StringName] = [&"stand", &"crouch", &"slide", &"jump", &"fall", &"wallrun_l", &"wallrun_r", &"mantle"]
const DIRS: Dictionary[String, Vector2] = {
	"f": Vector2(0.0, 1.0), "fr": Vector2(0.7071, 0.7071), "r": Vector2(1.0, 0.0), "br": Vector2(0.7071, -0.7071),
	"b": Vector2(0.0, -1.0), "bl": Vector2(-0.7071, -0.7071), "l": Vector2(-1.0, 0.0), "fl": Vector2(-0.7071, 0.7071),
}
const ONCE: Array[StringName] = [&"jump", &"land", &"walljump", &"mantle"]  ## every other clip loops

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

var _tree: AnimationTree
var _pose: PlayerPose
var _body: CharacterBody3D
var _motor: Motor
var _state: StringName = &""
var _jumps: int = 0
var _lands: int = 0
var _air: bool = false
var _rising: bool = false  ## airborne from a jump and not yet falling
var _fall_t: float = 0.0
var _settle_t: float = 0.0
var _blend: Vector2 = Vector2.ZERO
var _rate: float = 1.0


## `model`: the instanced player.glb; `body`: the player (its velocity and facing); `motor`: its
## view state; `world_model`: the held gun PlayerPose places.
func setup(model: Node3D, body: CharacterBody3D, motor: Motor, world_model: WorldModel) -> void:
	_body = body
	_motor = motor
	var player := model.find_child("AnimationPlayer", true, false) as AnimationPlayer
	var skeleton := model.find_child("Skeleton3D", true, false) as Skeleton3D
	if player == null or skeleton == null:
		return
	for clip: StringName in player.get_animation_list():
		player.get_animation(clip).loop_mode = Animation.LOOP_NONE if clip in ONCE else Animation.LOOP_LINEAR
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


func _process(delta: float) -> void:
	if _tree == null or _motor == null or _body == null:
		return
	var v: Vector3 = _body.velocity
	var flat := Vector3(v.x, 0.0, v.z)
	var local: Vector3 = _body.global_basis.inverse() * flat
	_track_air(v, delta)
	var st: StringName = &"stand"
	var turn: float = 0.0
	if _motor.mantle_t > 0.0:
		st = &"mantle"
	elif _motor.wallrunning:
		st = &"wallrun_r" if _motor.wall_side > 0 else &"wallrun_l"
		turn = _heading(local)
	elif _motor.sliding:
		st = &"slide"
		turn = _heading(local)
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
	if _motor.sliding or _motor.wallrunning or _motor.mantle_t > 0.0:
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
	for once: StringName in [&"land", &"walljump"]:
		var shot := AnimationNodeOneShot.new()
		shot.fadein_time = 0.05
		shot.fadeout_time = 0.15
		root.add_node(once, shot)
		root.add_node(StringName("clip_" + once), _clip(String(once)))
		root.connect_node(once, 0, below)
		root.connect_node(once, 1, StringName("clip_" + once))
		below = once
	root.connect_node(&"output", 0, below)
	return root


static func _clip(name: String) -> AnimationNodeAnimation:
	var a := AnimationNodeAnimation.new()
	a.animation = StringName(name)
	return a
