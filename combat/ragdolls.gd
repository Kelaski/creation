class_name Ragdolls
extends Node3D
## Dead bodies (docs/decisions/2026-12-17-body-animations.md): the host drops a Ragdoll for every
## death, sends its pose SEND_HZ times a second, and after LIFE seconds tells everyone it bursts
## (Gore). Looks only: bodies block nobody and no shot, hurt nobody, and nothing here is rolled back.
## Combat makes one, so it sits at the same path on every game.

## A body went down / blew up here (for the checks and sounds).
signal dropped(victim: int, body: Ragdoll)
signal burst(victim: int, at: Vector3)

const LIFE: float = 3.0
const SEND_HZ: float = 20.0
## How hard a kill throws the body (m/s), by weapon; and a shot or blast at a body already down.
const KILL_PUSH: Dictionary[String, float] = {"ar": 3.5, "shotgun": 8.0, "sniper": 8.0, "bat": 11.0}  ## a grenade's comes from blast()
const KILL_LIFT: float = 1.6
const SHOT_PUSH: Dictionary[String, float] = {"ar": 2.0, "shotgun": 2.5, "sniper": 6.0, "bat": 8.0}
const BLAST_PUSH: float = 6.5
const BLAST_RADIUS: float = 5.0
const MAX_SPEED: float = 30.0  ## m/s a body starts with at most

var gore: Gore
var _all: Dictionary[int, Ragdoll] = {}  ## victim id -> their body
var _since_send: float = 0.0


func _ready() -> void:
	gore = Gore.new()
	gore.name = "Gore"
	add_child(gore)


func body_of(id: int) -> Ragdoll:
	return _all.get(id)


## Host: `p` was just killed, thrown along `push` (m/s, zero for none), hit in `part`.
func drop(id: int, p: Player, push: Vector3, part: StringName) -> void:
	if not multiplayer.is_server() or p.visuals.body_mesh() == null:
		return
	_ev_dropped.rpc(id, p.visuals.packed_pose())
	var body: Ragdoll = _all.get(id)
	if body == null:
		return
	body.simulate(p.velocity.limit_length(MAX_SPEED))
	body.knock(part, push, 0.6)


@rpc("authority", "call_local", "reliable")
func _ev_dropped(id: int, pose: PackedByteArray) -> void:
	_remove(id)
	var p: Player = (get_parent() as Combat).player_of(id)
	if p == null or p.visuals.body_mesh() == null:
		return
	var body := Ragdoll.new()
	add_child(body)
	body.setup(p.visuals.body_mesh(), p.visuals.skin(), pose)
	_all[id] = body
	if p.input.is_multiplayer_authority():
		p.head.watch(body.center)
	dropped.emit(id, body)


func _physics_process(delta: float) -> void:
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
		var pose: PackedByteArray = body.record()
		body.feed(body.age, pose)
		if body.age >= LIFE:
			_ev_burst.rpc(id, randi())
		elif send:
			_ev_pose.rpc(id, body.age, pose)


@rpc("authority", "call_remote", "unreliable_ordered")
func _ev_pose(id: int, time: float, pose: PackedByteArray) -> void:
	if _all.has(id):
		_all[id].feed(time, pose)


@rpc("authority", "call_local", "reliable")
func _ev_burst(id: int, dice: int) -> void:
	var body: Ragdoll = _all.get(id)
	if body == null:
		return
	var at: Vector3 = body.center()
	gore.blow_up(body, dice)
	_remove(id)
	burst.emit(id, at)


func _remove(id: int) -> void:
	if _all.has(id):
		_all[id].queue_free()
		_all.erase(id)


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
	var body: Ragdoll = part.get_parent() as Ragdoll
	body.knock(part.name, (to - from).normalized() * float(SHOT_PUSH.get(weapon, 2.0)), 0.25)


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
