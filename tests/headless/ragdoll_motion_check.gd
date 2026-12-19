extends MoveTestBase
## How a ragdoll moves (docs/decisions/2026-12-19-realistic-ragdolls.md), on an offline host: its
## muscles hold the pose it died in and then give way, limbs carry on as they were moving, a hit pushes
## the part it landed on, elbows bend one way, hands and feet hang loose, and limbs stay out of the body.

const SPOT: Vector3 = Vector3(50, 0.05, 80)
const AWAY: Vector3 = Vector3(0, 0, -1)  ## from the shooter

var _combat: Combat
var _victim: Player
var _id: int = 0
var _now: int = 0


func _ready() -> void:
	await _setup(120.0)
	_combat = Combat.new()
	_combat.name = "Combat"
	_combat.now_tick = func() -> int: return _now
	add_child(_combat)
	_p.input.set_multiplayer_authority(1)
	_combat.register(_p)
	_victim = PLAYER_SCENE.instantiate() as Player
	_victim.name = "2"
	add_child(_victim)
	_victim.input.set_multiplayer_authority(2)
	_victim.visuals.set_color(Color.ORANGE)
	_combat.register(_victim)
	_id = _combat.id_of(_victim)
	await _anatomy()
	await _own_body()
	await _muscles()
	await _folds()
	await _limbs_keep_moving()
	await _hit_parts()
	await _real_shot()
	await _many_at_once()
	_finish()


## The victim alive again 6 m ahead, moving at `velocity`.
func _again(velocity: Vector3 = Vector3.ZERO) -> void:
	_combat.ragdolls._remove(_id)
	await _place(SPOT)
	_combat._dead.erase(_id)
	_combat._ev_respawned(_id, SPOT + AWAY * 6.0, NetworkTime.tick, 100.0, "t%d" % randi())
	_combat._hp[_id] = 100.0
	await _frames(3)
	_victim.life.alive = true
	_victim.global_position = SPOT + AWAY * 6.0
	_victim.velocity = velocity
	_victim.motor.contact_floor = true
	await _frames(40)


func _frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame


## Dropped plainly, hit at `at` (from the feet) by `push`.
func _drop(push: Vector3 = Vector3.ZERO, at: Vector3 = Vector3(0, 1.2, 0)) -> Ragdoll:
	var how := DeathStyle.new()
	how.push = push
	how.at = _victim.global_position + at
	_combat.ragdolls.drop(_id, _victim, how)
	return _combat.ragdolls.body_of(_id)


## How far `part` is turned from its pose on the standing body, as seen from the part it hangs from.
func _turn(body: Ragdoll, part: StringName) -> Quaternion:
	var on: RigidBody3D = body.bodies[Ragdoll.JOINTS[part][0]]
	return (on.global_basis.inverse() * body.bodies[part].global_basis).get_rotation_quaternion()


## How far the elbow is bent about its hinge (degrees): 0 straight, under 0 the way no elbow goes.
func _elbow(body: Ragdoll, side: String) -> float:
	var upper: Vector3 = body.rest_of(StringName("forearm_" + side)).origin - body.rest_of(StringName("upperarm_" + side)).origin
	var lower: Vector3 = body.rest_of(StringName("hand_" + side)).origin - body.rest_of(StringName("forearm_" + side)).origin
	var axis: Vector3 = upper.cross(lower).normalized()
	var q: Quaternion = _turn(body, StringName("forearm_" + side))
	return rad_to_deg(upper.angle_to(lower) + wrapf(2.0 * atan2(Vector3(q.x, q.y, q.z).dot(axis), q.w), -PI, PI))


func _anatomy() -> void:
	await _again()
	var body: Ragdoll = _drop()
	_check(body.bodies.has(&"hand_r") and body.bodies.has(&"foot_l"), "hands and feet are parts of their own")
	var least: float = 180.0
	var most: float = 0.0
	var foot: float = 0.0
	var dice := RandomNumberGenerator.new()
	dice.seed = 5
	for i: int in 130:
		if i % 12 == 0:  # thrown about, hard
			for side: String in ["r", "l"]:
				body.bodies[StringName("forearm_" + side)].linear_velocity += Vector3(dice.randfn(), dice.randfn(), dice.randfn()) * 6.0
		await get_tree().physics_frame
		for side: String in ["r", "l"]:
			least = minf(least, _elbow(body, side))
			most = maxf(most, _elbow(body, side))
			if body.bodies.has(&"foot_r"):
				foot = maxf(foot, rad_to_deg(_turn(body, StringName("foot_" + side)).get_angle()))
	_check(least > -12.0, "an elbow never bends backward (%.0f degrees)" % least)
	_check(least < 45.0 and most > 90.0, "...and goes from near straight to well bent (%.0f to %.0f)" % [least, most])
	_check(foot > 8.0, "the feet hang loose (%.0f degrees)" % foot)


## The two arms thrown at the belly from outside.
func _own_body() -> void:
	await _again()
	var body: Ragdoll = _drop()
	var deepest: float = 0.0
	for i: int in 100:
		for side: String in ["r", "l"]:
			var arm: RigidBody3D = body.bodies[StringName("forearm_" + side)]
			if i % 10 == 0:
				arm.linear_velocity += (body.bodies[&"chest"].global_position - arm.global_position).normalized() * 5.0
		await get_tree().physics_frame
		for side: String in ["r", "l"]:
			deepest = maxf(deepest, _overlap(body, StringName("forearm_" + side), &"chest"))
		deepest = maxf(deepest, _overlap(body, &"shin_r", &"shin_l"))
	_check(deepest < 0.06, "no limb goes into the body it is on (%.3f m)" % deepest)
	var other := Ragdoll.new()
	_combat.ragdolls.add_child(other)
	other.setup(_victim.visuals.body_mesh(), _victim.visuals.skin(), _victim.visuals.packed_pose())
	other.simulate(Vector3.ZERO)
	_check(other.bodies[&"chest"].collision_mask & body.bodies[&"chest"].collision_layer == 0, "two bodies pass through each other")
	other.free()
	# every body's own layer, not only the first one's: none may be one a player, a shot or a body meets
	var own: int = ((1 << Ragdoll.OWN_BITS) - 1) << Ragdoll.OWN_FIRST
	_check(own & (Motor.MASK_FULL | Combat.MASK_WALLS | Ragdoll.MASK | Motor.L_PLAYER | Ragdoll.LAYER) == 0, "the bodies' own layers are nobody else's")


## How deep two parts' capsules are in each other (m).
func _overlap(body: Ragdoll, a: StringName, b: StringName) -> float:
	var ends: Array[PackedVector3Array] = []
	var radii: float = 0.0
	for part: StringName in [a, b]:
		var shape: CollisionShape3D = body.bodies[part].get_child(0) as CollisionShape3D
		var capsule: CapsuleShape3D = shape.shape as CapsuleShape3D
		var half: Vector3 = shape.global_basis.y * (capsule.height * 0.5 - capsule.radius)
		ends.append(PackedVector3Array([shape.global_position - half, shape.global_position + half]))
		radii += capsule.radius
	var near: PackedVector3Array = Geometry3D.get_closest_points_between_segments(ends[0][0], ends[0][1], ends[1][0], ends[1][1])
	return radii - near[0].distance_to(near[1])


func _muscles() -> void:
	await _again()
	var body: Ragdoll = _drop(AWAY * 4.0)
	var died: Dictionary[StringName, Quaternion] = {}
	for part: StringName in Ragdoll.JOINTS:
		died[part] = _turn(body, part)
	await _frames(7)
	var soon: float = _change(body, died)
	_check(soon < 14.0, "just after the death the muscles still hold the pose (%.0f degrees off it)" % soon)
	await _frames(70)
	var late: float = _change(body, died)
	_check(late > 22.0, "...and then give way (%.0f)" % late)
	_check(body.bodies[&"chest"].global_position.y < 0.75, "...so it ends up on the ground (%.2f)" % body.bodies[&"chest"].global_position.y)


## With Ragdoll.fold the knees give and the body folds up as it goes over, not stiff as a board.
func _folds() -> void:
	var was: float = Ragdoll.fold
	var bent: Array[float] = []
	for fold: float in [0.0, 1.0]:
		Ragdoll.fold = fold
		await _again()
		var body: Ragdoll = _drop(AWAY * 5.0 + Vector3.UP * 1.6)
		await _frames(16)
		var sum: float = 0.0
		for side: String in ["r", "l"]:
			var down: Vector3 = body.bodies[StringName("thigh_" + side)].global_basis.y
			sum += rad_to_deg(down.angle_to(body.bodies[StringName("shin_" + side)].global_basis.y)) * 0.5
		bent.append(sum)
	Ragdoll.fold = was
	_check(bent[1] > bent[0] + 20.0, "a folding body's knees give (%.0f degrees, %.0f without)" % [bent[1], bent[0]])


## The mean turn of every joint since `died` (degrees).
func _change(body: Ragdoll, died: Dictionary[StringName, Quaternion]) -> float:
	var sum: float = 0.0
	for part: StringName in died:
		sum += rad_to_deg(_turn(body, part).angle_to(died[part])) / died.size()
	return sum


func _limbs_keep_moving() -> void:
	await _again()
	var fastest: float = 0.0
	for i: int in 4:  # somewhere in the stride a leg is swinging
		_victim.velocity = AWAY * 7.0
		await _frames(9 + i * 4)
		var body: Ragdoll = _drop()
		for part: StringName in [&"shin_r", &"shin_l"]:
			fastest = maxf(fastest, (body.bodies[part].linear_velocity - body.bodies[&"hips"].linear_velocity).length())
	_check(fastest > 1.5 and fastest < 13.0, "a runner's legs go on swinging (%.1f m/s past the hips)" % fastest)
	await _again()
	var still: Ragdoll = _drop()
	fastest = 0.0
	for b: RigidBody3D in still.bodies.values():
		fastest = maxf(fastest, b.linear_velocity.length())
	_check(fastest < 1.0, "...and someone standing still just goes down (%.1f m/s)" % fastest)


func _hit_parts() -> void:
	await _again()
	var body: Ragdoll = _drop(AWAY * 6.0, Vector3(0.14, 0.3, 0.0))
	_check(_along(body, &"shin_r") > _along(body, &"head") + 3.0, "hit in the shin: the leg is swept away (%.1f m/s, the head %.1f)" % [_along(body, &"shin_r"), _along(body, &"head")])
	_check(_along(body, &"shin_r") < 20.0, "...but not off the map")
	await _again()
	body = _drop(AWAY * 6.0, Vector3(0.0, 1.5, 0.0))
	_check(_along(body, &"head") > _along(body, &"shin_r") + 3.0, "hit in the head: the top goes over backward (%.1f m/s, the shin %.1f)" % [_along(body, &"head"), _along(body, &"shin_r")])
	await _again()
	body = _drop(AWAY * 6.0, Vector3(0.2, 1.25, 0.0))
	_check(_along(body, &"upperarm_r") > _along(body, &"upperarm_l") + 1.5, "hit in the right shoulder: spun round by it (%.1f, the left %.1f)" % [_along(body, &"upperarm_r"), _along(body, &"upperarm_l")])


func _along(body: Ragdoll, part: StringName) -> float:
	return body.bodies[part].linear_velocity.dot(AWAY)


## Where a real shot lands reaches the body.
func _real_shot() -> void:
	await _again()
	_p.weapon.weapon_id = "ar"
	_combat._hp[_id] = 1.0
	_now = 500
	_combat.record_history(_now)
	_p.input.view_tick = _now
	var eye: Vector3 = _p.motor.eye_position()
	var leg: Vector3 = _victim.global_position + Vector3(0.15, 0.3, 0.0)
	_combat._on_shot(_now, PackedVector3Array([(leg - eye).normalized()]), _p)
	var body: Ragdoll = _combat.ragdolls.body_of(_id)
	_check(body != null, "a real shot kills")
	if body != null:
		await _frames(26)  # shaken on its feet first
		_check(body.hit_at.distance_to(leg) < 0.35, "...and the body is hit where it landed (%.2f m off)" % body.hit_at.distance_to(leg))

## Bodies are costly to make, so of many deaths in one tick only a few are made at once; the others
## follow within a few ticks, moving as their player was at the death.
func _many_at_once() -> void:
	await _again()
	var crowd: Array[Player] = [_victim]
	for i: int in 5:
		var p: Player = PLAYER_SCENE.instantiate() as Player
		p.name = str(i + 3)
		add_child(p)
		p.input.set_multiplayer_authority(i + 3)
		_combat.register(p)
		p.global_position = SPOT + Vector3(2.0 * (i + 1), 0.0, -6.0)
		crowd.append(p)
	await _frames(5)
	var made: Callable = func() -> int:
		return crowd.filter(func(p: Player) -> bool: return not _combat.ragdolls.body_of(_combat.id_of(p)).bodies.is_empty()).size()
	await get_tree().physics_frame
	for p: Player in crowd:
		p.velocity = AWAY * 5.0
		_combat.ragdolls.drop(_combat.id_of(p), p, DeathStyle.new())
		p.velocity = Vector3.ZERO
	var first: int = made.call()
	_check(first >= 1 and first <= 2, "six deaths in one tick: a body or two is made at once (%d)" % first)
	var most: int = 0
	var before: int = first
	for i: int in 4:
		await _frames(1)
		var now: int = made.call()
		most = maxi(most, now - before)
		before = now
	_check(most <= 2, "...no more than two in any tick after (%d)" % most)
	_check(before == 6, "...and all of them soon (%d)" % before)
	var last: Ragdoll = _combat.ragdolls.body_of(_combat.id_of(crowd[-1]))
	_check(not last.bodies.is_empty() and last.bodies[&"chest"].linear_velocity.dot(AWAY) > 2.5, "...the last one still flying as it was")
