extends MoveTestBase
## The body's animations (docs/decisions/2026-12-08-player-animations.md): the model carries every
## clip, the animator picks the state from what every game knows of a player (velocity and the
## motor's view state), the body bends with the aim, the gun points along it with both hands on it,
## and none of it runs for your own (first-person) player.
##   godot --headless --path . res://tests/headless/player_anim_check.tscn

const CLIPS: Array[String] = ["idle", "crouch_idle", "slide", "jump", "fall", "land", "wallrun_r", "wallrun_l", "walljump", "mantle"]
const DIRS: Array[String] = ["f", "fr", "r", "br", "b", "bl", "l", "fl"]

var _an: PlayerAnimator
var _pose: PlayerPose
var _sk: Skeleton3D


func _ready() -> void:
	await _setup()
	_p.visuals.setup(false)  # drawn as someone else
	_an = _p.visuals.animator()
	_check(_an != null and _an.pose() != null, "the body has an animator")
	if _an == null or _an.pose() == null:
		_finish()
		return
	_pose = _an.pose()
	_sk = _pose.get_skeleton()
	_clips()
	await _states()
	await _air()
	await _aim()
	await _copies()
	await _own_body()
	_finish()


func _frames(n: int) -> void:
	for i: int in n:
		await get_tree().process_frame


func _clips() -> void:
	var ap := _p.visuals.get_node(^"Body").find_child("AnimationPlayer", true, false) as AnimationPlayer
	var names: Array[String] = CLIPS.duplicate()
	for d: String in DIRS:
		names.append("run_" + d)
		names.append("crouch_" + d)
	for n: String in names:
		_check(ap.has_animation(n), "the model has the clip %s" % n)
	var run: Animation = ap.get_animation(&"run_f")
	var step: float = 2.0 * PlayerSounds.STEP_LEN / _p.motor.tuning.sprint
	_check(absf(run.length - step) < 0.04, "a run cycle is two footsteps long at a sprint (%.3f s, footsteps %.3f)" % [run.length, step])
	_check(run.loop_mode == Animation.LOOP_LINEAR and ap.get_animation(&"idle").loop_mode == Animation.LOOP_LINEAR, "cycles loop")
	_check(ap.get_animation(&"jump").loop_mode == Animation.LOOP_NONE and ap.get_animation(&"land").loop_mode == Animation.LOOP_NONE, "one-off moves play once")


func _reset() -> void:
	var m: Motor = _p.motor
	m.crouching = false
	m.sliding = false
	m.wallrunning = false
	m.wall_side = 0
	m.mantle_t = 0.0
	m.pitch = 0.0
	_p.velocity = Vector3.ZERO


func _states() -> void:
	var m: Motor = _p.motor
	var fwd: Vector3 = -_p.global_basis.z
	var right: Vector3 = _p.global_basis.x
	_reset()
	await _frames(20)
	_check(_an.state() == &"stand" and _an.blend().length() < 0.05, "standing still: idle (%s %s)" % [_an.state(), _an.blend()])
	_p.velocity = fwd * m.tuning.sprint
	await _frames(30)
	_check(_an.state() == &"stand" and _an.blend().distance_to(Vector2(0, 1)) < 0.05, "sprinting forward: the forward run (%s)" % _an.blend())
	_check(absf(_an.rate() - 1.0) < 0.05, "...at the clip's own pace (%.2f)" % _an.rate())
	_p.velocity = (right - fwd).normalized() * m.tuning.walk
	await _frames(30)
	_check(_an.blend().distance_to(Vector2(0.7071, -0.7071)) < 0.06, "walking back and right: that direction's cycle (%s)" % _an.blend())
	_check(_an.rate() < 0.8, "...slower than a sprint (%.2f)" % _an.rate())
	_check(absf(_pose.legs_yaw) < 0.01, "...the legs under the body, which keeps facing the aim")
	m.crouching = true
	_p.velocity = fwd * m.tuning.crouch_speed
	await _frames(30)
	_check(_an.state() == &"crouch" and _an.blend().distance_to(Vector2(0, 1)) < 0.05, "crouch walking: the crouch cycle (%s %s)" % [_an.state(), _an.blend()])
	m.sliding = true
	_p.velocity = (fwd + right).normalized() * 9.0
	await _frames(30)
	_check(_an.state() == &"slide", "sliding: the slide (%s)" % _an.state())
	_check(absf(_pose.legs_yaw - (-PI / 4.0)) < 0.05, "...legs turned the way the slide goes (%.2f)" % _pose.legs_yaw)
	_reset()
	m.wallrunning = true
	m.wall_side = 1
	_p.velocity = fwd * 8.0
	await _frames(10)
	_check(_an.state() == &"wallrun_r", "wall on the right: that wall run (%s)" % _an.state())
	m.wall_side = -1
	await _frames(10)
	_check(_an.state() == &"wallrun_l", "wall on the left: the mirrored one (%s)" % _an.state())
	_reset()
	m.mantle_t = 0.3
	await _frames(20)
	_check(_an.state() == &"mantle" and _pose.left_weight < 0.05, "mantling: the climb, the left hand off the gun (%s, %.2f)" % [_an.state(), _pose.left_weight])
	_reset()
	await _frames(20)
	_check(_an.state() == &"stand" and _pose.left_weight > 0.95, "...and back on it after")


func _air() -> void:
	var m: Motor = _p.motor
	_reset()
	await _frames(10)
	m.last_jump_kind = Motor.JumpKind.GROUND
	m.jump_count += 1
	_p.velocity = Vector3(0, 8, 0)
	await _frames(5)
	_check(_an.state() == &"jump", "a jump: the jump (%s)" % _an.state())
	_p.velocity = Vector3(0, -6, 0)
	await _frames(5)
	_check(_an.state() == &"fall", "coming down: the fall (%s)" % _an.state())
	m.last_land_speed = 9.0
	m.land_count += 1
	_p.velocity = Vector3.ZERO
	await _frames(3)
	_check(_an.state() == &"stand" and _an.landing(), "landing: back on the feet with the landing squat (%s)" % _an.state())
	await _frames(40)
	_check(not _an.landing(), "...which ends")
	_p.velocity = Vector3(0, -7, 0)  # walked off a ledge: no jump event
	await _frames(15)
	_check(_an.state() == &"fall", "falling without a jump: the fall (%s)" % _an.state())
	_p.velocity = Vector3.ZERO  # and no land event either (a missed one)
	await _frames(25)
	_check(_an.state() == &"stand", "...and standing again once the fall stops (%s)" % _an.state())


func _aim() -> void:
	_reset()
	await _frames(20)
	var head: int = _sk.find_bone("head")
	var wm: WorldModel = _p.world_model
	for pitch: float in [0.6, -0.6]:
		_p.motor.pitch = pitch
		await _frames(10)
		var look: Vector3 = _pose.final[head].basis * Vector3.FORWARD
		_check(absf(asin(look.y) - pitch) < 0.12, "aiming %.1f: the head looks along the aim (%.2f)" % [pitch, asin(look.y)])
		var gun: Vector3 = wm.gun_transform().basis.orthonormalized() * Vector3.FORWARD
		_check(absf(asin(gun.y) - pitch) < 0.2, "...and the gun points along it (%.2f)" % asin(gun.y))
		for h: StringName in [&"R", &"L"]:
			var hand: int = _sk.find_bone("hand" + PlayerPose.SIDES[h])
			# its hold, or as near to it along the gun as the arm reaches (a long gun's handguard)
			var at: Vector3 = _pose.final[hand].origin
			var d: float = Geometry3D.get_closest_point_to_segment(at, wm.gun_transform() * wm.near_point(h), wm.gun_transform() * wm.hand_point(h)).distance_to(at)
			_check(d < 0.1, "...hand %s on the gun (%.3f m from its hold)" % [h, d])
	_p.motor.pitch = 0.0


func _copies() -> void:
	await _frames(2)
	var copy: Node3D = _p.visuals.copy_with(StandardMaterial3D.new())
	add_child(copy)
	var sk := copy.find_child("*", true, false) as Skeleton3D
	var skinned: int = 0
	for n: Node in copy.find_children("*", "MeshInstance3D", true, false):
		if (n as MeshInstance3D).skin != null and n.get_parent() is Skeleton3D:
			skinned += 1
			sk = n.get_parent() as Skeleton3D
	_check(skinned == 1 and sk != null, "a copy of the body (UAV outline, Warp afterimage) has the skinned mesh (%d)" % skinned)
	if sk != null:
		var hand: int = sk.find_bone("hand_l")
		_check(sk.get_bone_global_pose(hand).origin.distance_to(_pose.final[hand].origin) < 0.01, "...frozen in the pose the body was drawn in")
	copy.queue_free()


func _own_body() -> void:
	_p.visuals.setup(true)
	var tree := _p.visuals.get_node(^"Body").find_child("AnimationTree", true, false) as AnimationTree
	_check(tree != null and not tree.active and not _pose.active, "your own body is not animated (first person)")
	_p.visuals.setup(false)
	_check(tree != null and tree.active and _pose.active, "...and someone else's is")
	await _frames(1)
