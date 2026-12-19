class_name Ragdolls
extends Node3D
## Dead bodies (docs/decisions/2026-12-17-body-animations.md): the host drops a Ragdoll for every
## death (DeathStyle: each weapon its own), sends its pose SEND_HZ times a second, and after LIFE seconds tells everyone it bursts
## (Gore). Looks only: bodies block nobody and no shot, hurt nobody, and nothing here is rolled back.
## Combat makes one, so it sits at the same path on every game.

## A body went down / blew up here (for the checks and sounds).
signal dropped(victim: int, body: Ragdoll)
signal burst(victim: int, at: Vector3)

const LIFE: float = 2.5
const SEND_HZ: float = 20.0
const STAND_HEAD: float = 0.75  ## s a body without its head sways before it drops
const STAND_LEGS: float = 0.55  ## s the legs alone do
const STAND_SHAKE: float = 0.35  ## s the rifle shakes one
const WALL_SPEED: float = 7.0  ## m/s the bat's victim must still have for a wall to burst them
## How hard a shot or blast throws a body already down (m/s).
const SHOT_PUSH: Dictionary[String, float] = {"ar": 2.0, "shotgun": 2.5, "sniper": 6.0, "bat": 8.0}
const BLAST_PUSH: float = 6.5
const BLAST_RADIUS: float = 5.0
const BODIES_A_TICK: int = 2  ## deaths whose bodies are made in one tick: more wait, in the pose they died in, for the next
const MAX_SPEED: float = 30.0  ## m/s a body starts with at most

var gore: Gore
var _all: Dictionary[int, Ragdoll] = {}  ## victim id -> their body
var blast_at: Vector3 = Vector3.ZERO  ## host: where the last grenade went off
var _prepared: Mesh  ## the body already cut
var _since_send: float = 0.0
var _waiting: Array[Callable] = []  ## host: the deaths whose bodies are still to be made
var _made: int = 0  ## ...and how many were this tick


func _ready() -> void:
	gore = Gore.new()
	gore.name = "Gore"
	add_child(gore)


## Makes what `p`'s first death needs ahead of it: their burned skin, and the cut body (the same for
## everyone), one cut a frame, as each takes longer than a frame should.
func prepare(p: Player) -> void:
	var skin := p.visuals.skin() as BaseMaterial3D
	if skin != null:
		Gore.burned(skin)
	var mesh: MeshInstance3D = p.visuals.body_mesh()
	if mesh == null or _prepared == mesh.mesh:
		return
	_prepared = mesh.mesh
	var sk := mesh.get_node(mesh.skeleton) as Skeleton3D
	var jobs: Array[Callable] = [Gore.cut.bind(mesh.mesh, mesh.skin, sk, Gore.PIECES), Gore.cut.bind(mesh.mesh, mesh.skin, sk, Gore.BITS),
			Gore.chunks.bind(mesh.mesh, mesh.skin, sk)]
	var without: Array = [[&"head"], DeathStyle.UPPER, DeathStyle.LOWER]
	for l: StringName in DeathStyle.LIMBS:
		without.append([l])
	for gone: Array in without:
		var pieces: Array[StringName] = []
		pieces.assign(gone)
		jobs.append(Gore.mesh_without.bind(mesh.mesh, mesh.skin, sk, pieces))
	for job: Callable in jobs:
		await get_tree().process_frame
		if not is_inside_tree() or not is_instance_valid(sk):
			return
		job.call()


func body_of(id: int) -> Ragdoll:
	return _all.get(id)


## Host: `p` was just killed, the way `how` says.
func drop(id: int, p: Player, how: DeathStyle) -> void:
	if not multiplayer.is_server() or p.visuals.body_mesh() == null:
		return
	var pose: PackedByteArray = p.visuals.packed_pose()
	var motion: Dictionary[StringName, PackedVector3Array] = p.visuals.motion_now()  # after the pose: it moves the clips on
	_ev_dropped.rpc(id, pose, how.kind, how.limb, how.push, randi())
	var body: Ragdoll = _all.get(id)
	if body == null:
		return
	var velocity: Vector3 = p.velocity.limit_length(MAX_SPEED)
	var stands: bool = p.motor.contact_floor and velocity.length() < 4.0
	var still: bool = stands and how.kind in [DeathStyle.Kind.HEAD_POP, DeathStyle.Kind.CUT, DeathStyle.Kind.RIDDLED]
	var start: Callable = _start.bind(id, body, how, velocity, still, stands, motion)
	if _made < BODIES_A_TICK:
		start.call()
	else:
		_waiting.append(start)


## Host: makes the body of a death and throws it.
func _start(id: int, body: Ragdoll, how: DeathStyle, velocity: Vector3, still: bool, stands: bool, motion: Dictionary[StringName, PackedVector3Array]) -> void:
	_made += 1
	body.simulate(Vector3.ZERO if still else velocity, motion)
	var at: Vector3 = how.at
	if how.kind in [DeathStyle.Kind.HEAD_POP, DeathStyle.Kind.HEAD_OFF]:
		at = body.drawn(&"neck")
	elif not at.is_finite():
		at = body.drawn(&"chest") if body.bodies.has(&"chest") else body.center()
	match how.kind:
		DeathStyle.Kind.HEAD_POP when stands:
			body.stand(STAND_HEAD, false, how.push * 0.7, at)
		DeathStyle.Kind.RIDDLED when stands:
			body.stand(STAND_SHAKE, true, how.push, at)
		DeathStyle.Kind.CUT:
			if stands:
				body.stand(STAND_LEGS, false, how.push * 0.2, body.drawn(&"spine"))
			var top: Ragdoll = _all[-id]
			top.simulate(velocity, motion)
			top.knock(&"chest", how.push + Vector3.UP * 1.8, 0.9)
			top.spin(Vector3.UP.cross(how.push).normalized() * randf_range(-9.0, -5.0) + Vector3.UP * randf_range(-5.0, 5.0))
		DeathStyle.Kind.HOME_RUN:
			body.knock(&"chest", how.push, 0.95)
			body.spin(Vector3.UP.cross(how.push).normalized() * randf_range(-7.0, 7.0) + Vector3.UP * randf_range(-4.0, 4.0))
			body.to_wall = true
		DeathStyle.Kind.HEAD_OFF:
			body.hit(at, how.push, 0.8)
			body.spin(Vector3.UP * (12.0 if randf() < 0.5 else -12.0))
		_:
			body.hit(at, how.push)


## Everyone: `kind` is a DeathStyle.Kind. What flies off is thrown from `dice`, so it looks the same.
@rpc("authority", "call_local", "reliable")
func _ev_dropped(id: int, pose: PackedByteArray, kind: int, limb: StringName, push: Vector3, dice: int) -> void:
	_remove(id)
	var p: Player = (get_parent() as Combat).player_of(id)
	if p == null or p.visuals.body_mesh() == null:
		return
	var how := DeathStyle.new()
	how.kind = kind as DeathStyle.Kind
	how.limb = limb
	how.push = push
	var body := Ragdoll.new()
	add_child(body)
	body.setup(p.visuals.body_mesh(), p.visuals.skin(), pose, how.gone())
	var watched: Ragdoll = body
	if not how.instant():
		_all[id] = body
	if how.kind == DeathStyle.Kind.CUT:
		watched = Ragdoll.new()
		add_child(watched)
		watched.setup(p.visuals.body_mesh(), p.visuals.skin(), pose, DeathStyle.LOWER)
		_all[-id] = watched
	var at: Vector3 = body.center()
	if p.input.is_multiplayer_authority():
		p.head.watch((func() -> Vector3: return at) if how.instant() else watched.center)
	dropped.emit(id, body)
	if not Lobby.dedicated:  # nobody sees a server's blood
		gore.kill(body, _all.get(-id), how, dice)
	if how.instant():
		body.queue_free()
		burst.emit(id, at)


func _physics_process(delta: float) -> void:
	_made = 0
	while _made < BODIES_A_TICK and not _waiting.is_empty():
		var start: Callable = _waiting.pop_front()
		if is_instance_valid(start.get_bound_arguments()[1]) and _all.get(start.get_bound_arguments()[0]) == start.get_bound_arguments()[1]:
			start.call()
	if _all.is_empty() or not multiplayer.has_multiplayer_peer() or not multiplayer.is_server():
		return
	_since_send += delta
	var send: bool = _since_send >= 1.0 / SEND_HZ
	if send:
		_since_send = fmod(_since_send, 1.0 / SEND_HZ)
	for id: int in _all.keys():
		var body: Ragdoll = _all[id]
		if body.bodies.is_empty():
			continue
		body.age += delta
		body.hold_up(delta)
		body.tire(delta)
		var pose: PackedByteArray = body.record()
		body.feed(body.age, pose)
		var wall: Dictionary = _wall_ahead(body, delta) if body.to_wall else {}
		if body.age >= LIFE or not wall.is_empty():
			_ev_burst.rpc(id, randi(), wall.get("position", Vector3.ZERO), wall.get("normal", Vector3.ZERO))
		elif send:
			_ev_pose.rpc(id, body.age, pose)


@rpc("authority", "call_remote", "unreliable_ordered")
func _ev_pose(id: int, time: float, pose: PackedByteArray) -> void:
	if _all.has(id):
		_all[id].feed(time, pose)


## `wall`, `normal`: the wall it hit (a zero normal: none).
@rpc("authority", "call_local", "reliable")
func _ev_burst(id: int, dice: int, wall: Vector3, normal: Vector3) -> void:
	var body: Ragdoll = _all.get(id)
	if body == null:
		return
	var at: Vector3 = body.center()
	if not Lobby.dedicated:
		gore.blow_up(body, dice, wall, normal)
	_all.erase(id)
	body.queue_free()
	if id > 0:  # not a top half
		burst.emit(id, at)


## Host: the wall the body is about to fly into, still fast (empty: none).
func _wall_ahead(body: Ragdoll, delta: float) -> Dictionary:
	var chest: RigidBody3D = body.bodies[&"chest"]
	var v: Vector3 = chest.linear_velocity
	if v.length() < WALL_SPEED:
		return {}
	var to: Vector3 = chest.global_position + v * delta * 2.0 + v.normalized() * 0.45
	var hit: Dictionary = get_world_3d().direct_space_state.intersect_ray(
			PhysicsRayQueryParameters3D.create(chest.global_position, to, Combat.MASK_WALLS))
	return hit if not hit.is_empty() and absf((hit.normal as Vector3).y) < 0.6 else {}


func _remove(id: int) -> void:
	for i: int in [id, -id]:
		if _all.has(i):
			_all[i].queue_free()
			_all.erase(i)


# ---- Host: shots and blasts at bodies already down

## A shot along `from` -> `to` throws the bodies it goes through.
func shot(from: Vector3, to: Vector3, weapon: String) -> void:
	if _all.is_empty() or from.is_equal_approx(to):
		return
	var q := PhysicsRayQueryParameters3D.create(from, to, Ragdoll.LAYER)
	var hit: Dictionary = get_world_3d().direct_space_state.intersect_ray(q)
	if hit.is_empty():
		return
	var part := hit.collider as RigidBody3D
	(part.get_parent() as Ragdoll).hit(hit.position, (to - from).normalized() * float(SHOT_PUSH.get(weapon, 2.0)), 0.25)


func blast(at: Vector3) -> void:
	for body: Ragdoll in _all.values():
		for part: RigidBody3D in body.bodies.values():
			var away: Vector3 = part.global_position - at
			var near: float = 1.0 - away.length() / BLAST_RADIUS
			if near > 0.0:
				part.linear_velocity += (away.normalized() + Vector3.UP * 0.5) * BLAST_PUSH * near


## The bat's box (`basis`, `half` round `center`) swept a body: thrown along `dir`. True if any was.
func swing(center: Vector3, basis_: Basis, half: Vector3, dir: Vector3) -> bool:
	var any: bool = false
	for body: Ragdoll in _all.values():
		for part: StringName in body.bodies:
			var v: Vector3 = (basis_.inverse() * (body.bodies[part].global_position - center)).abs()
			if v.x < half.x and v.y < half.y and v.z < half.z:
				body.knock(part, dir * SHOT_PUSH["bat"] + Vector3.UP * 2.0, 0.6)
				any = true
				break
	return any
