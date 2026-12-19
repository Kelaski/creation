extends MoveTestBase
## The body's animations (docs/decisions/2026-12-08-player-animations.md): the model carries every
## clip, the animator picks the state from what every game knows of a player (velocity and the
## motor's view state), the body bends with the aim, the gun points along it with both hands on it,
## and none of it runs for your own (first-person) player.
##   godot --headless --path . res://tests/headless/player_anim_check.tscn

const CLIPS: Array[String] = ["idle", "crouch_idle", "slide", "jump", "fall", "land", "wallrun_r", "wallrun_l", "walljump", "mantle",
		"doublejump", "rocketjump", "grapple", "dash", "hunch"]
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
	await _punches()
	await _abilities()
	await _hits()
	await _loading()
	await _bolting()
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
	# Both fists close on their holds, on every gun (keter, 2026-12-15): the front grip, not somewhere near it.
	var was: String = _p.weapon.weapon_id
	for id: String in ["ar", "shotgun", "sniper", "gl", "bat"]:
		_p.weapon.weapon_id = id
		for pitch: float in [0.0, 0.5, -0.5]:
			_p.motor.pitch = pitch
			await _frames(30)
			for h: StringName in [&"R", &"L"]:
				var fist: Vector3 = _pose.final[_sk.find_bone("hand" + PlayerPose.SIDES[h])] * PlayerPose.FIST[h]
				var d: float = fist.distance_to(wm.gun_transform() * wm.hand_point(h))
				_check(d < 0.02, "%s, aiming %.1f: hand %s holds it (%.1f cm off)" % [id, pitch, h, d * 100.0])
	_p.motor.pitch = 0.0
	# Each stance is the weapon's own: the launcher low at the hip, the bat over a coiled chest.
	var chest: int = _sk.find_bone("chest")
	_p.weapon.weapon_id = "ar"
	await _frames(30)
	var rifle: float = wm.gun_transform().origin.y
	_p.weapon.weapon_id = "gl"
	await _frames(30)
	_check(wm.gun_transform().origin.y < rifle - 0.05, "the launcher hangs lower than the rifle (%.2f, %.2f)" % [wm.gun_transform().origin.y, rifle])
	_p.weapon.weapon_id = "bat"
	await _frames(30)
	var coiled: float = (_pose.final[chest].basis * Vector3.FORWARD).x
	_check(coiled > 0.3, "the bat: the chest coiled to the right (%.2f)" % coiled)
	_p.weapon.shot_count += 1  # the bat, last: the fists stay on it through the swing
	var off: float = 0.0
	var through: float = 1.0
	for i: int in 90:
		await _frames(1)
		through = minf(through, (_pose.final[chest].basis * Vector3.FORWARD).x)
		for h: StringName in [&"R", &"L"]:
			off = maxf(off, (_pose.final[_sk.find_bone("hand" + PlayerPose.SIDES[h])] * PlayerPose.FIST[h]).distance_to(wm.gun_transform() * wm.hand_point(h)))
	_check(off < 0.04, "swinging the bat, both hands stay on it (%.1f cm off)" % (off * 100.0))
	_check(through < -0.2, "...and the chest is thrown round with it (%.2f)" % through)
	_p.weapon.weapon_id = was


## Both hands stay on the weapon all through its punch (WeaponModel.JAB).
func _punches() -> void:
	_reset()
	var wm: WorldModel = _p.world_model
	var was: String = _p.weapon.weapon_id
	for id: String in Weapons.ORDER:
		_p.weapon.weapon_id = id
		await _frames(30)
		for pitch: float in [0.0, 0.5, -0.5]:
			_p.motor.pitch = pitch
			var off: Dictionary[StringName, float] = {&"R": 0.0, &"L": 0.0}
			for at: float in [0.05, 0.11, 0.14, 0.17, 0.22, 0.28, 0.4, 0.55]:
				wm._act.punched(1.0e6)  # held there
				wm._act._jab = at
				await _frames(4)
				for h: StringName in off:
					var fist: Vector3 = _pose.final[_sk.find_bone("hand" + PlayerPose.SIDES[h])] * PlayerPose.FIST[h]
					off[h] = maxf(off[h], fist.distance_to(wm.gun_transform() * wm.hand_point(h)))
			_check(off[&"R"] < 0.04 and off[&"L"] < 0.04, "%s, aiming %.1f: both hands stay on it through a punch (%.1f and %.1f cm off)" % [id, pitch, off[&"R"] * 100.0, off[&"L"] * 100.0])
		wm._act.cut()
		wm._act._jab = -1.0
	_p.motor.pitch = 0.0
	_p.weapon.weapon_id = was
	await _frames(30)


## A hit jerks the body away from where it came from, harder for a bigger one, and it is over quickly.
func _hits() -> void:
	_reset()
	await _frames(40)
	var chest: int = _sk.find_bone("chest")
	var head: int = _sk.find_bone("head")
	var still: Vector3 = _pose.final[head].origin
	var up: Vector3 = _pose.final[chest].basis.y
	var ahead: Vector3 = _p.global_position - _p.global_basis.z * 5.0
	_an.flinch(ahead, 60.0, false)
	await _frames(4)
	var back: float = _pose.final[head].origin.z - still.z
	_check(back > 0.06, "shot from the front: knocked back (%.2f m)" % back)
	await _frames(50)
	_check(_pose.final[chest].basis.y.angle_to(up) < 0.05, "...and upright again after (%.2f)" % _pose.final[chest].basis.y.angle_to(up))
	_an.flinch(_p.global_position + _p.global_basis.x * 5.0, 60.0, false)
	await _frames(4)
	_check(_pose.final[head].origin.x - still.x < -0.06, "shot from the right: knocked to the left (%.2f m)" % (_pose.final[head].origin.x - still.x))
	await _frames(50)
	_an.flinch(ahead, 8.0, false)
	await _frames(4)
	var small: float = _pose.final[head].origin.z - still.z
	_check(small > 0.01 and small < back * 0.7, "a small hit: a small jerk (%.2f m)" % small)
	await _frames(50)
	for i: int in 12:  # a whole burst
		_an.flinch(ahead, 60.0, true)
		await _frames(2)
	var lean: float = rad_to_deg(_pose.final[chest].basis.y.angle_to(up))
	_check(lean < 42.0, "a burst never folds the body over (%.0f degrees)" % lean)
	await _frames(60)
	_an.flinch(ahead, 0.0, false)
	await _frames(4)
	_check(absf(_pose.final[head].origin.z - still.z) < 0.02, "a hit the Bubble soaked: no jerk")


func _abilities() -> void:
	var m: Motor = _p.motor
	var s: AbilitySlots = _p.slots
	var hand: int = _sk.find_bone("hand_l")
	var shoulder: int = _sk.find_bone("upperarm_l")
	_reset()
	await _frames(20)
	for kind: Array in [[Motor.JumpKind.DOUBLE, &"doublejump"], [Motor.JumpKind.ROCKET, &"rocketjump"], [Motor.JumpKind.WALL, &"walljump"]]:
		m.last_jump_kind = int(kind[0])
		m.jump_count += 1
		_p.velocity = Vector3(0, 6, 0)
		await _frames(3)
		_check(_an.playing(kind[1] as StringName), "a %s plays its own move" % String(kind[1]))
		m.land_count += 1
		_p.velocity = Vector3.ZERO
		await _frames(50)
	# Grapple: the body trails on the rope, the left arm thrown at the hook.
	var hook: Vector3 = _p.global_position + _p.global_basis * Vector3(-3.0, 6.0, -4.0)
	s.grapple_state = AbilitySlots.GrappleState.ATTACHED
	s.grapple_point = hook
	await _frames(30)
	_check(_an.state() == &"grapple", "on the rope: the grapple pose (%s)" % _an.state())
	var to_hook: Vector3 = (_sk.global_transform.affine_inverse() * hook - _pose.final[shoulder].origin).normalized()
	var arm: Vector3 = (_pose.final[hand].origin - _pose.final[shoulder].origin).normalized()
	_check(arm.dot(to_hook) > 0.97, "...the left arm thrown at the hook (%.2f)" % arm.dot(to_hook))
	var rope_from: Vector3 = _p.visuals.global_transform * _p.visuals.left_hand(Vector3.ZERO)  # AbilityVisuals.hand_point for others
	_check(rope_from.distance_to(_sk.global_transform * _pose.final[hand].origin) < 0.02, "...and the rope starts in that hand")
	s.grapple_state = AbilitySlots.GrappleState.NONE
	await _frames(30)
	_check(_an.state() == &"stand" and _pose.left_reach < 0.05, "off the rope: the hand back on the gun")
	# Warp, Magnet, Interlink: the use itself.
	s.active = load("res://abilities/active/warp.tres") as Ability
	s.active_use_count += 1
	await _frames(3)
	_check(_an.playing(&"dash"), "Warp: the dash")
	await _frames(40)
	for path: String in ["res://abilities/active/magnet.tres", "res://abilities/active/interlink.tres"]:
		s.active = load(path) as Ability
		s.active_use_count += 1
		await _frames(15)
		var out: Vector3 = _pose.final[hand].origin - _pose.final[shoulder].origin
		_check(_pose.left_reach > 0.9 and out.z < -0.35, "%s: the left hand held out ahead (%.2f m)" % [path.get_file().get_basename(), -out.z])
		await _frames(60)
		_check(_pose.left_reach < 0.05 and _pose.thrust < 0.05, "...and back after")
	for path: String in ["res://abilities/active/uav.tres", "res://abilities/active/bubble.tres"]:
		s.active = load(path) as Ability
		s.active_use_count += 1
		await _frames(15)
		var up: Vector3 = _pose.final[hand].origin - _pose.final[shoulder].origin
		_check(_pose.left_reach > 0.9 and up.y > 0.35, "%s: the left arm thrown up (%.2f m)" % [path.get_file().get_basename(), up.y])
		await _frames(60)
		_check(_pose.left_reach < 0.05 and _pose.thrust < 0.05, "...and back after")
	# Phantom and Hider: hunched while they run.
	s.phasing = 2.0
	await _frames(30)
	_check(is_equal_approx(_an.hunch(), _an.phantom_hunch), "Phantom: a full hunch while phasing (%.2f)" % _an.hunch())
	var head: int = _sk.find_bone("head")
	var low: float = _pose.final[head].origin.y
	s.phasing = 0.0
	s.invis_t = 3.0
	await _frames(30)
	_check(is_equal_approx(_an.hunch(), _an.hider_hunch) and is_equal_approx(_pose.tuck, 1.0), "Hider: a lighter hunch, the gun hugged in (%.2f)" % _an.hunch())
	s.invis_t = 0.0
	await _frames(30)
	_check(_an.hunch() < 0.01 and _pose.final[head].origin.y > low + 0.03, "...and upright again after (head %.2f from %.2f)" % [_pose.final[head].origin.y, low])
	s.active = null


## Loading the shotgun's shells the left wrist stays nearly straight, the hand on the shell.
func _loading() -> void:
	_reset()
	var w: PlayerWeapon = _p.weapon
	w.weapon_id = "shotgun"
	w.ammo = 3
	await _frames(30)
	w.reload_full = false
	var hand: int = _sk.find_bone("hand_l")
	var forearm: int = _sk.find_bone("forearm_l")
	var along: Vector3 = _sk.get_bone_global_rest(hand).origin - _sk.get_bone_global_rest(forearm).origin
	var bend: float = 0.0
	var off: float = 0.0
	for k: int in 2:
		for i: int in 48:
			w.reloading = w.reload_duration() * (1.0 - float(i) / 48.0)
			await _frames(1)
			if k == 0:
				continue
			var f: Transform3D = _pose.final[forearm]
			var h: Transform3D = _pose.final[hand]
			bend = maxf(bend, rad_to_deg((f.basis * along).angle_to(h.basis * along)))
			var gun: Transform3D = _p.world_model.gun_transform()
			if i > 15 and i < 37:
				off = maxf(off, (h * PlayerPose.FIST[&"L"]).distance_to(gun * _p.world_model.hand_point(&"L")))
	w.reloading = 0.0
	_check(bend < 45.0, "loading the shotgun the left wrist is never folded (%.0f degrees)" % bend)
	_check(off < 0.03, "...and the hand is on the shell (%.1f cm off)" % (off * 100.0))
	await _frames(30)


## Reloading the sniper the right wrist stays nearly straight, the hand on the bolt and the round.
func _bolting() -> void:
	_reset()
	var w: PlayerWeapon = _p.weapon
	w.weapon_id = "sniper"
	w.ammo = 0
	await _frames(30)
	var hand: int = _sk.find_bone("hand_r")
	var forearm: int = _sk.find_bone("forearm_r")
	var along: Vector3 = _sk.get_bone_global_rest(hand).origin - _sk.get_bone_global_rest(forearm).origin
	var bend: float = 0.0
	var off: float = 0.0
	var rest: float = _stock_gap()
	var gap: float = INF
	var turned: float = 0.0
	var still: Basis = _p.world_model.gun_transform().basis.orthonormalized()
	for i: int in 150:
		w.reloading = w.reload_duration() * (1.0 - float(i) / 150.0)
		await _frames(1)
		gap = minf(gap, _stock_gap())
		turned = maxf(turned, rad_to_deg(still.get_rotation_quaternion().angle_to(_p.world_model.gun_transform().basis.orthonormalized().get_rotation_quaternion())))
		var t: float = float(i) / 150.0
		if not (t > 0.12 and t < 0.22 or t > 0.44 and t < 0.55 or t > 0.64 and t < 0.77):
			continue
		var f: Transform3D = _pose.final[forearm]
		var h: Transform3D = _pose.final[hand]
		bend = maxf(bend, rad_to_deg((f.basis * along).angle_to(h.basis * along)))
		off = maxf(off, (h * PlayerPose.FIST[&"R"]).distance_to(_p.world_model.gun_transform() * _p.world_model.hand_point(&"R")))
	w.reloading = 0.0
	_check(bend < 45.0, "reloading the sniper the right wrist is never folded (%.0f degrees)" % bend)
	_check(off < 0.03, "...and the hand is on the bolt and the round (%.1f cm off)" % (off * 100.0))
	_check(gap > rest - 0.15, "...the stock stays out of the body (%.2f, at rest %.2f)" % [gap, rest])
	_check(turned > 18.0, "...and the gun is still seen to be swung up (%.0f degrees)" % turned)
	await _frames(30)


## How near the sniper's stock comes to the middle of the body: 1 is the chest's skin (an oval 34 by 24 cm round the spine).
func _stock_gap() -> float:
	var chest: Vector3 = (_pose.final[_sk.find_bone("chest")] as Transform3D).origin
	var gun: Transform3D = _p.world_model.gun_transform()
	var least: float = INF
	for i: int in 9:
		var at: Vector3 = gun * Vector3(0.0, -0.02, 0.15 + 0.03 * i) - chest
		least = minf(least, Vector2(at.x / 0.17, at.z / 0.12).length())
	return least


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
