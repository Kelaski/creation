class_name MotorProbe
extends RefCounted
## World queries Motor needs, ported from TagRush (player_movement.gd, player_state.gd):
## walls beside you, ledge tops, bounce pads, room to stand.

var _body: CharacterBody3D
var _shape: CollisionShape3D
var _t: MoveTuning
var _probe_shape: CapsuleShape3D
var _border_fn: Callable  ## () -> ArenaBorder (Motor.arena_border), or empty


## `border_fn` returns the arena border keeping the body in (or null): a wall ray that meets its
## ring reads the true circle's normal (see _hit_normal).
func _init(body: CharacterBody3D, shape: CollisionShape3D, tuning: MoveTuning, border_fn: Callable = Callable()) -> void:
	_body = body
	_shape = shape
	_t = tuning
	_border_fn = border_fn
	_probe_shape = CapsuleShape3D.new()
	_probe_shape.radius = tuning.radius - 0.06
	_probe_shape.height = tuning.stand_h - 0.25


func _space() -> PhysicsDirectSpaceState3D:
	return _body.get_world_3d().direct_space_state


## Normal of a wall right beside you (to your left or right, within reach), or ZERO.
func side_wall(right: Vector3) -> Vector3:
	var from: Vector3 = _body.global_position + Vector3(0, 1.0, 0)
	for side: float in [1.0, -1.0]:
		var q := PhysicsRayQueryParameters3D.create(from, from + right * side * (_t.radius + 0.45), Motor.L_WALL | Motor.L_SOLID | Motor.L_BORDER, [_body.get_rid()])
		var r: Dictionary = _space().intersect_ray(q)
		if not r.is_empty() and absf((r.normal as Vector3).y) < 0.3:
			return _hit_normal(r)
	return Vector3.ZERO


## A ray hit's normal; on the arena border's ring, the inward radial of the true circle there (the
## one Motor holds you to) rather than the flat facet's, which is up to 1.9 degrees off it. A wall
## run along the border then pushes straight out at the circle, and its speed never drifts with
## the facets.
func _hit_normal(r: Dictionary) -> Vector3:
	if _border_fn.is_valid():
		var b: ArenaBorder = _border_fn.call() as ArenaBorder
		if b != null and r.collider == b.body():
			var p: Vector3 = r.position
			var d: Vector3 = Vector3(b.global_position.x - p.x, 0.0, b.global_position.z - p.z)
			if d.length_squared() > 0.0:
				return d.normalized()
	return r.normal


## Meta set (at import) on the collision body of objects too small to wall-run on: fountains,
## planters, cars, bus stops, lamp posts, benches...
## How far out from the wall under_roof looks up: past the deepest eave or porch roof (1.2 m).
const ROOF_OUT: float = 1.5
const NO_WALLRUN_META: StringName = &"no_wallrun"


## The wall with normal n beside you can carry a wall run: none of what you'd run on (rays into it
## at shin, waist and head height) is a small object flagged no-wallrun.
func wall_runnable(n: Vector3) -> bool:
	var into: Vector3 = -Vector3(n.x, 0.0, n.z).normalized() * (_t.radius + 0.6)
	for h: float in [0.3, 1.0, 1.6]:
		var from: Vector3 = _body.global_position + Vector3(0, h, 0)
		var q := PhysicsRayQueryParameters3D.create(from, from + into, Motor.L_WALL | Motor.L_SOLID | Motor.L_BORDER, [_body.get_rid()])
		var r: Dictionary = _space().intersect_ray(q)
		if not r.is_empty():
			var c: Object = r.collider
			if c != null and c.has_meta(NO_WALLRUN_META):
				return false
	return true


## A building floor or roof (Motor.L_FLOOR) within `h` meters above a point ROOF_OUT meters out
## from the wall with normal n beside you: you're inside a building. Looking out from the wall, not
## straight up, so an eave or porch roof over an outside wall doesn't count, while a room's
## ceiling still does.
func under_roof(n: Vector3, h: float) -> bool:
	var from: Vector3 = _body.global_position + Vector3(0, 1.0, 0) + Vector3(n.x, 0.0, n.z).normalized() * ROOF_OUT
	var q := PhysicsRayQueryParameters3D.create(from, from + Vector3(0, h, 0), Motor.L_FLOOR, [_body.get_rid()])
	return not _space().intersect_ray(q).is_empty()


## How high (above your feet) the top of a ledge just ahead in dir is, if you can mantle onto it
## (a flat top mantle_min..max_h up, with room to stand), or -1. It looks inside the wall's
## thickness and just past it, and takes the highest top with room.
func mantle_height(dir: Vector3, max_h: float) -> float:
	var mask: int = (Motor.MASK_FULL | Motor.L_BORDER) & ~Motor.L_PLAYER & ~Motor.L_SKY  # the ring too: no mantling onto a gate behind it
	var best: float = -1.0
	var pos: Vector3 = _body.global_position
	for reach: float in _t.mantle_reach:
		var from: Vector3 = pos + Vector3(0, max_h + 0.3, 0) + dir * (_t.radius + reach)
		var q := PhysicsRayQueryParameters3D.create(from, from - Vector3(0, max_h + 0.3 - _t.mantle_min, 0), mask, [_body.get_rid()])
		var r: Dictionary = _space().intersect_ray(q)
		if r.is_empty() or (r.normal as Vector3).y < 0.7:
			continue
		var top: Vector3 = r.position
		var h: float = top.y - pos.y
		if h > max_h or h <= best:
			continue
		var room := PhysicsShapeQueryParameters3D.new()
		room.shape = _probe_shape
		room.transform = Transform3D(Basis.IDENTITY, top + Vector3(0, _t.stand_h * 0.5 + 0.1, 0))
		room.collision_mask = mask
		room.exclude = [_body.get_rid()]
		if _space().intersect_shape(room, 1).is_empty():
			best = h
	return best


func ray_hits(from: Vector3, offset: Vector3) -> bool:
	return not _ray(from, offset).is_empty()


## Normal of what a ray from `from` along `offset` hits first (ray_hits' layers), or ZERO.
func ray_normal(from: Vector3, offset: Vector3) -> Vector3:
	var r: Dictionary = _ray(from, offset)
	return Vector3.ZERO if r.is_empty() else _hit_normal(r)


func _ray(from: Vector3, offset: Vector3) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(from, from + offset, Motor.L_WALL | Motor.L_FLOOR | Motor.L_SOLID | Motor.L_DOOR | Motor.L_BORDER, [_body.get_rid()])
	return _space().intersect_ray(q)


## Room to stand up here (nothing overhead within standing height).
func can_stand() -> bool:
	return not overlaps(_body.collision_mask & ~Motor.L_PLAYER)


## Something on these layers is where a standing body would be (Phantom ending inside a wall).
func overlaps(mask: int) -> bool:
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = _probe_shape
	q.transform = Transform3D(Basis.IDENTITY, _body.global_position + Vector3(0, _t.stand_h * 0.5 + 0.1, 0))
	q.collision_mask = mask
	q.exclude = [_body.get_rid()]
	return not _space().intersect_shape(q, 1).is_empty()


## Coming down onto a bounce pad this tick (its top, or any part of your body touching it).
## Bounce pads aren't in your collision mask: they're one-way, so you pass up through them.
## Lifts your feet onto the pad's top when you land on it.
func bounce_pad_hit(velocity: Vector3, delta: float) -> bool:
	var space := _space()
	var drop: float = maxf(-velocity.y * delta, 0.0) + 0.06
	var step: Vector3 = Vector3(velocity.x, 0.0, velocity.z) * delta
	var r7: float = _t.radius * 0.7
	for off: Vector3 in [Vector3.ZERO, Vector3(r7, 0, 0), Vector3(-r7, 0, 0), Vector3(0, 0, r7), Vector3(0, 0, -r7)]:
		var from: Vector3 = _body.global_position + off + step + Vector3(0, 0.35, 0)
		var q := PhysicsRayQueryParameters3D.create(from, from - Vector3(0, 0.35 + drop, 0), Motor.L_BOUNCE, [_body.get_rid()])
		var r: Dictionary = space.intersect_ray(q)
		if not r.is_empty() and (r.normal as Vector3).y >= 0.5 and (r.position as Vector3).y <= _body.global_position.y + 0.3:
			_body.global_position.y = maxf(_body.global_position.y, (r.position as Vector3).y)
			return true
	var q2 := PhysicsShapeQueryParameters3D.new()
	q2.shape = _shape.shape
	q2.transform = _body.global_transform * _shape.transform
	q2.collision_mask = Motor.L_BOUNCE
	q2.exclude = [_body.get_rid()]
	return not space.intersect_shape(q2, 1).is_empty()


## A slide rides up over anything up to slide_step_max high in its way (a planter box). Only a
## wall-like face counts: a walkable slope (a stair flight's ramp) is left to move_and_slide, so the
## slide stays on it and slows going up like on any slope, instead of popping up the flight in hops.
func slide_step(hvel: Vector3, delta: float) -> void:
	if hvel.length() < 1.0:
		return
	var dir: Vector3 = hvel.normalized()
	if not _wall_ahead(hvel * delta + dir * 0.15):
		return
	var h: float = mantle_height(dir, _t.slide_step_max)
	if h > 0.05:
		_body.global_position.y += h + 0.02


## A face too steep to walk on, turned against `motion`, in the way of moving the body by it.
func _wall_ahead(motion: Vector3) -> bool:
	var hit: KinematicCollision3D = _body.move_and_collide(motion, true, _body.safe_margin, false, 4)
	if hit == null:
		return false
	var walkable_y: float = cos(_body.floor_max_angle) - 0.01
	for i: int in hit.get_collision_count():
		var n: Vector3 = hit.get_normal(i)
		if n.y < walkable_y and n.dot(motion) < 0.0:
			return true
	return false
