extends MoveTestBase
## Ragdoll deaths (docs/decisions/2026-12-17-body-animations.md) on an offline host: a kill drops a
## body that falls, stays joined and above the floor, blocks nobody and no shot, is thrown by shots and
## blasts, and bursts after 2.5 s into pieces, drops and splats that go away.

const SPOT: Vector3 = Vector3(50, 0.05, 80)

var _combat: Combat
var _victim: Player
var _bursts: Array[Vector3] = []
var _drops: int = 0


func _ready() -> void:
	await _setup(120.0)
	_combat = Combat.new()
	_combat.name = "Combat"
	add_child(_combat)
	_p.input.set_multiplayer_authority(1)
	_combat.register(_p)
	_victim = PLAYER_SCENE.instantiate() as Player
	_victim.name = "2"
	add_child(_victim)
	_victim.input.set_multiplayer_authority(2)
	_victim.visuals.set_color(Color.ORANGE)
	_combat.register(_victim)
	await _place(SPOT)
	_victim.global_position = SPOT + Vector3(0, 0, -6)
	for i: int in 20:
		await get_tree().physics_frame
	var all: Ragdolls = _combat.ragdolls
	all.dropped.connect(func(_v: int, _b: Ragdoll) -> void: _drops += 1)
	all.burst.connect(func(_v: int, at: Vector3) -> void: _bursts.append(at))
	var id: int = _combat.id_of(_victim)
	var before: Vector3 = _victim.global_position
	_combat.hurt(id, 1, 1000.0, false, "thrown")  # the plain fall: unique_deaths_check has the others
	var body: Ragdoll = all.body_of(id)
	_check(_drops == 1 and body != null, "a kill drops one body")
	if body == null:
		_finish()
		return
	_check(body.bodies.size() == Ragdoll.PARTS.size(), "the host simulates every part (%d)" % body.bodies.size())
	_check(body.center().distance_to(before + Vector3.UP) < 0.35, "it starts where the player stood (%s)" % (body.center() - before))
	for b: RigidBody3D in body.bodies.values():
		_check(b.collision_layer & (Motor.MASK_FULL | Combat.MASK_WALLS | Motor.L_PLAYER) == 0 and b.collision_mask & Motor.L_PLAYER == 0, "%s blocks no player and no shot" % b.name)
	var worst_gap: float = 0.0
	var lowest: float = 10.0
	var fold: float = 180.0
	for i: int in 110:
		await get_tree().physics_frame
		for part: StringName in Ragdoll.JOINTS:
			var on: StringName = Ragdoll.JOINTS[part][0]
			var joint: Vector3 = body.rest_of(on).affine_inverse() * body.rest_of(part).origin
			worst_gap = maxf(worst_gap, (body.bodies[on].global_transform * joint).distance_to(body.bodies[part].global_position))
		for b: RigidBody3D in body.bodies.values():
			lowest = minf(lowest, b.global_position.y)
		for s: String in ["r", "l"]:
			fold = minf(fold, _knee(body, s))
	_check(worst_gap < 0.08, "the parts stay joined (%.3f m apart at worst)" % worst_gap)
	_check(lowest > before.y - 0.1, "nothing falls through the floor (%.2f)" % lowest)
	_check(fold > -25.0, "the knees never bend forward (%.0f degrees)" % fold)
	var moved: Vector3 = body.center() - before
	_check(moved.z < -0.7, "the shot threw it away from the shooter (%s)" % moved)
	_check(moved.y < 0.55, "it lies on the ground (%.2f)" % moved.y)
	var sk: Skeleton3D = body.skeleton
	var drawn: Vector3 = sk.global_transform * sk.get_bone_global_pose(sk.find_bone("hips")).origin
	_check(drawn.distance_to(body.bodies[&"hips"].global_position) < 0.1, "it is drawn where it lies")
	var ends := PackedVector3Array()
	var eye: Vector3 = _p.motor.eye_position()
	var at: Vector3 = body.bodies[&"chest"].global_position
	_combat._hitscan(get_viewport().find_world_3d().direct_space_state, eye, at - eye, 60.0, 0, false, 0, func(_v: Player) -> bool: return true, ends)
	_check(ends[0].distance_to(eye) > at.distance_to(eye), "a shot goes through it")
	all.shot(eye, at + (at - eye).normalized(), "sniper")
	var fastest: float = 0.0
	for b: RigidBody3D in body.bodies.values():
		fastest = maxf(fastest, b.linear_velocity.length())
	_check(fastest > 4.0, "...and throws it (%.1f m/s)" % fastest)
	all.blast(at + Vector3(0.5, -0.1, 0))
	_check(body.bodies[&"chest"].linear_velocity.y > 2.0, "a blast throws it up (%.1f)" % body.bodies[&"chest"].linear_velocity.y)
	_check(_bursts.is_empty(), "no burst before 2.5 s")
	var waited: int = 110
	while _bursts.is_empty() and waited < 300:
		await get_tree().physics_frame
		waited += 1
	_check(absi(waited - 150) < 8, "it blows up after 2.5 s (%.2f)" % (waited / 60.0))
	if _bursts.is_empty():
		_finish()
		return
	_check(all.body_of(id) == null, "the body is gone")
	_check(all.gore.piece_count() == 7, "into 7 pieces (%d)" % all.gore.piece_count())
	for p: Gore.Piece in all.gore._pieces:
		var mesh: ArrayMesh = (p.node.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
		_check(mesh.get_surface_count() == 2 and mesh.surface_get_format(0) == mesh.surface_get_format(1), "%s is closed with blood where it was cut" % p.node.name)
	var verts: int = 0
	for p: Gore.Piece in all.gore._pieces:
		verts += ((p.node.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh as ArrayMesh).surface_get_array_len(0)
	var of_body: int = (_victim.visuals.body_mesh().mesh as ArrayMesh).surface_get_array_len(0)
	_check(verts < of_body * 1.5, "each with only its own part of the body's points (%d of %d)" % [verts, of_body])
	_check(all.gore.drop_count() > 50, "with blood (%d drops)" % all.gore.drop_count())
	var hp: float = _combat.hp_of(1)
	for i: int in 60:
		await get_tree().physics_frame
	_check(all.gore.splat_count() > 5, "that stains where it lands (%d)" % all.gore.splat_count())
	_check(is_equal_approx(_combat.hp_of(1), hp), "and hurts nobody")
	for p: Gore.Piece in all.gore._pieces:
		_check(p.at.y > -0.05 and p.at.distance_to(_bursts[0]) < 12.0, "%s stays in the world (%s)" % [p.node.name, p.at - _bursts[0]])
	for i: int in 60 * 3:
		await get_tree().physics_frame
	for p: Gore.Piece in all.gore._pieces:
		if p.along != Vector3.ZERO and p.resting:
			_check(absf((p.node.global_basis * p.along).normalized().y) < 0.3, "%s lies down" % p.node.name)
	for i: int in 60 * 9:
		await get_tree().physics_frame
	_check(all.gore.piece_count() == 0 and all.gore.drop_count() == 0 and all.gore.splat_count() == 0 and all.gore.find_children("*", "Skeleton3D", true, false).is_empty(), "all of it goes away")
	_cutting()
	_packing()
	_finish()


## The first death of each kind cuts the body: never a hitch.
func _cutting() -> void:
	Gore._cut.clear()
	Gore._chunk_cut.clear()
	var mesh: MeshInstance3D = _victim.visuals.body_mesh()
	var sk := mesh.get_node(mesh.skeleton) as Skeleton3D
	for groups: Dictionary[StringName, Array] in [Gore.PIECES, Gore.BITS]:
		var t: int = Time.get_ticks_usec()
		Gore.cut(mesh.mesh, mesh.skin, sk, groups)
		print("INFO cutting into %d: %.1f ms" % [groups.size(), (Time.get_ticks_usec() - t) / 1000.0])
	var t: int = Time.get_ticks_usec()
	Gore.mesh_without(mesh.mesh, mesh.skin, sk, [&"head"])
	print("INFO cutting the head off: %.1f ms" % ((Time.get_ticks_usec() - t) / 1000.0))


## How far the shin is folded back behind the thigh (degrees); < 0: forward, the way no knee goes.
func _knee(body: Ragdoll, side: String) -> float:
	var thigh := StringName("thigh_" + side)
	var shin := StringName("shin_" + side)
	var t: Basis = body.bodies[thigh].global_basis * body.rest_of(thigh).basis.inverse()  # the turn from standing
	var s: Basis = body.bodies[shin].global_basis * body.rest_of(shin).basis.inverse()
	return rad_to_deg(-(t.x.dot((-t.y).cross(-s.y).normalized())) * (-t.y).angle_to(-s.y))


func _packing() -> void:
	var q := Quaternion(Vector3(1, 2, -1).normalized(), 3.6)
	var p: PackedByteArray = Ragdoll.pack_pose(Vector3(1, 2, 3), [q])
	_check(Ragdoll._origin_of(p).is_equal_approx(Vector3(1, 2, 3)) and Ragdoll._turn_at(p, 0).angle_to(q) < 0.001, "a pose survives being sent")
