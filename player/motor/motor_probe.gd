class_name MotorProbe
extends RefCounted
## World queries Motor needs, ported from TagRush (player_movement.gd, player_state.gd):
## walls beside you, ledge tops, bounce pads, room to stand.

var _body: CharacterBody3D
var _shape: CollisionShape3D
var _t: MoveTuning
var _probe_shape: CapsuleShape3D
var _crouch_probe: CapsuleShape3D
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
	_crouch_probe = CapsuleShape3D.new()
	_crouch_probe.radius = _probe_shape.radius
	_crouch_probe.height = tuning.crouch_h - 0.1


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


## Inside a labeled room (BuildingLabels): your middle (1 m up) in a LabelRoom volume.
func indoors() -> bool:
	var q := PhysicsPointQueryParameters3D.new()
	q.position = _body.global_position + Vector3(0, 1.0, 0)
	q.collision_mask = Motor.L_INTERIOR
	q.collide_with_areas = true
	q.collide_with_bodies = false
	return not _space().intersect_point(q, 1).is_empty()


## A collider from a building whose rooms (meta META_ROOMS) or windows (META_WINDOWS) are labeled:
## the labels decide there, never the shape guesses.
static func labeled(c: Object, meta: StringName) -> bool:
	return c != null and c.has_meta(meta)


## You're inside a building, by the wall with normal n beside you: on a labeled building's wall,
## inside a labeled room (docs/decisions/2026-12-09-labeled-rooms-windows.md); elsewhere (unlabeled
## buildings, test walls) the older guess, under_roof(n, h).
func wall_indoors(n: Vector3, h: float) -> bool:
	var from: Vector3 = _body.global_position + Vector3(0, 1.0, 0)
	var into: Vector3 = -Vector3(n.x, 0.0, n.z).normalized() * (_t.radius + 0.6)
	var r: Dictionary = _space().intersect_ray(PhysicsRayQueryParameters3D.create(from, from + into, Motor.L_WALL | Motor.L_SOLID | Motor.L_BORDER, [_body.get_rid()]))
	if not r.is_empty() and labeled(r.collider, BuildingLabels.META_ROOMS):
		return indoors()
	return indoors() or under_roof(n, h)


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


const VAULT_FACE_HEIGHTS: Array[float] = [0.15, 0.5, 0.9, 1.25, 1.6, 2.0]  ## where (above your feet) to look for the window's wall
const VAULT_SIDE_SCAN: float = 1.5  ## how far along the wall to look for the opening's sides
const VAULT_DEPTH_MAX: float = 1.5  ## deepest sill looked across for the far side
const VAULT_DEPTH_STEP: float = 0.15
const VAULT_SILL_DEPTHS: Array[float] = [0.15, 0.06, 0.3]  ## past the face to look for the sill's top


## An open window (window vault, docs/decisions/2026-12-08-window-vault.md) just ahead while you
## move along `dir` looking along `look`: a wall face within `ahead` m of your capsule, met no more
## than max_deg off straight on, the opening within look_deg of your view, with a sill sill_min..sill_max above your feet and above it a gap a crouched body
## fits through, under a lintel at most lintel_max over the sill. Returns {} or:
##   into: straight through the wall; face: on the wall's face at the opening's middle (or at your
##   own spot along the wall when its sides are out of reach), at sill height; sill: its top (y);
##   exit: meters from `face` along `into` where you're clear of the far side; drop: the far floor
##   is more than drop_max below the sill (and your feet).
## Static geometry only, so a rollback replay gets the same answer.
func window_vault(dir: Vector3, look: Vector3, look_deg: float, ahead: float, sill_min: float, sill_max: float, max_deg: float, drop_max: float, lintel_max: float) -> Dictionary:
	var mask: int = (Motor.MASK_FULL | Motor.L_BORDER) & ~Motor.L_PLAYER & ~Motor.L_SKY
	var space := _space()
	var pos: Vector3 = _body.global_position
	var flat: Vector3 = Vector3(dir.x, 0.0, dir.z)
	if flat.length_squared() < 0.0001:
		return {}
	flat = flat.normalized()
	# A face straight ahead, lowest first: the wall under the sill, or, when you're level with the
	# opening or above its sill (high in a jump), its lintel or the wall beside it. Furniture
	# under a window (a bed) fails as a window, and the next face up is tried.
	# A labeled window (docs/decisions/2026-12-09-labeled-rooms-windows.md) decides on its own.
	var lw: Dictionary = _labeled_window(flat, look, look_deg, ahead, sill_min, sill_max, max_deg, drop_max, mask)
	if not lw.is_empty():
		return lw
	for h: float in VAULT_FACE_HEIGHTS:
		var from: Vector3 = pos + Vector3(0, h, 0)
		var q := PhysicsRayQueryParameters3D.create(from, from + flat * (_t.radius + ahead), mask, [_body.get_rid()])
		var hit: Dictionary = space.intersect_ray(q)
		if hit.is_empty() or labeled(hit.collider, BuildingLabels.META_WINDOWS):
			continue  # on a labeled building only its labeled windows vault
		var w: Dictionary = _window_from_face(hit, flat, look, look_deg, sill_min, sill_max, max_deg, drop_max, lintel_max, mask)
		if not w.is_empty():
			return w
	return {}


func _window_from_face(hit: Dictionary, flat: Vector3, look: Vector3, look_deg: float, sill_min: float, sill_max: float, max_deg: float, drop_max: float, lintel_max: float, mask: int) -> Dictionary:
	var space := _space()
	var pos: Vector3 = _body.global_position
	var n: Vector3 = hit.normal
	if absf(n.y) > 0.3:
		return {}
	var into: Vector3 = -Vector3(n.x, 0.0, n.z).normalized()
	if flat.dot(into) < cos(deg_to_rad(max_deg)) - 0.0001:
		return {}
	var face: Vector3 = hit.position
	# The sill: a flat top just inside the face (a few depths in: a shop window's wall is thin).
	var probe_x: Vector3 = Vector3.ZERO
	var sill: float = -INF
	# The ray down starts high enough for any sill in reach; when the face hit was a lintel (above
	# your feet) and that start lies inside the wall over the opening, again from just under it.
	var starts: Array[float] = [pos.y + sill_max + 0.3]
	if face.y > pos.y + 0.3:
		starts.append(face.y - 0.05)
	for start_y: float in starts:
		for depth: float in VAULT_SILL_DEPTHS:
			var px: Vector3 = face + into * depth
			var q2 := PhysicsRayQueryParameters3D.create(Vector3(px.x, start_y, px.z), Vector3(px.x, pos.y + sill_min, px.z), mask, [_body.get_rid()])
			var top: Dictionary = space.intersect_ray(q2)
			if not top.is_empty() and (top.normal as Vector3).y >= 0.7:
				var y: float = (top.position as Vector3).y
				if y - pos.y <= sill_max and y - pos.y >= sill_min:
					probe_x = px
					sill = y
					break
		if sill != -INF:
			break
	if sill == -INF:
		return {}
	# The opening's sides, at crouched-chest height above the sill: aim for the middle.
	var along: Vector3 = Vector3(-into.z, 0.0, into.x)
	var mid_y: float = sill + _t.crouch_h * 0.5
	var scan_from: Vector3 = Vector3(probe_x.x, mid_y, probe_x.z)
	var sides: Array[float] = []
	for s: float in [1.0, -1.0]:
		var q3 := PhysicsRayQueryParameters3D.create(scan_from, scan_from + along * s * VAULT_SIDE_SCAN, mask, [_body.get_rid()])
		var r3: Dictionary = space.intersect_ray(q3)
		sides.append(-1.0 if r3.is_empty() else (r3.position as Vector3).distance_to(scan_from))
	var shift: float = 0.0
	if sides[0] >= 0.0 and sides[1] >= 0.0:
		if sides[0] + sides[1] < 2.0 * _t.radius + 0.04:
			return {}  # too narrow to get through
		shift = (sides[0] - sides[1]) * 0.5
	var mid: Vector3 = Vector3(face.x, sill, face.z) + along * shift
	# You must be looking at the window: its middle within look_deg of your view.
	if not _in_view(look, mid - pos, mid - pos, look_deg):
		return {}
	# Room for a crouched body on the sill, under a lintel: open sky over it is a wall's top (the
	# mantle's, with jump held), not a window.
	var at: Vector3 = mid + into * (probe_x - face).dot(into)
	if _shape_hits(_crouch_probe, at + Vector3(0, _crouch_probe.height * 0.5 + 0.06, 0), mask):
		return {}
	var q5 := PhysicsRayQueryParameters3D.create(at + Vector3(0, 0.1, 0), at + Vector3(0, lintel_max, 0), mask, [_body.get_rid()])
	if space.intersect_ray(q5).is_empty():
		return {}
	return _vault_result(mid, into, sill, drop_max, mask)


## The vault through an opening whose face middle (at sill height) is mid: where the sill ends past
## it (exit, meters along into), and whether the far floor is a drop.
func _vault_result(mid: Vector3, into: Vector3, sill: float, drop_max: float, mask: int) -> Dictionary:
	var space := _space()
	var exit: float = VAULT_DEPTH_MAX + _t.radius
	var far_floor: float = sill
	var d: float = 0.3
	while d <= VAULT_DEPTH_MAX + 0.001:
		var p: Vector3 = mid + into * d
		var q4 := PhysicsRayQueryParameters3D.create(p + Vector3(0, 0.3, 0), p - Vector3(0, drop_max + 3.0, 0), mask, [_body.get_rid()])
		var r4: Dictionary = space.intersect_ray(q4)
		var y: float = -INF if r4.is_empty() else (r4.position as Vector3).y
		if y < sill - 0.25:
			exit = d + _t.radius + 0.05
			far_floor = y
			break
		d += VAULT_DEPTH_STEP
	return {
		"into": into, "face": mid, "sill": sill, "exit": exit,
		"drop": far_floor < minf(sill, _body.global_position.y) - drop_max,
	}


const VAULT_LABEL_SLACK: float = 0.5  ## how far past a labeled window's side your line may cross its wall (the vault pulls you to its middle)


## A labeled open window (BuildingLabels LabelWindow area) ahead, by the rules window_vault states,
## taken from the label: its box gives the sill, the sides and the way through. {} when none fits.
func _labeled_window(flat: Vector3, look: Vector3, look_deg: float, ahead: float, sill_min: float, sill_max: float, max_deg: float, drop_max: float, mask: int) -> Dictionary:
	var pos: Vector3 = _body.global_position
	var reach: float = _t.radius + ahead
	var sweep := PhysicsShapeQueryParameters3D.new()
	var box: BoxShape3D = BoxShape3D.new()
	box.size = Vector3(1.0 + 2.0 * VAULT_LABEL_SLACK, sill_max + 2.5, reach + 0.6)
	sweep.shape = box
	var b: Basis = Basis.looking_at(flat, Vector3.UP)
	sweep.transform = Transform3D(b, pos + flat * (reach * 0.5) + Vector3(0, (sill_max + 2.5) * 0.5 + minf(sill_min, 0.0) - 0.3, 0))
	sweep.collision_mask = Motor.L_WINDOW
	sweep.collide_with_areas = true
	sweep.collide_with_bodies = false
	for r: Dictionary in _space().intersect_shape(sweep, 8):
		var a: Node3D = r.collider as Node3D
		if a == null or not a.has_meta(BuildingLabels.META_OUT):
			continue
		# The box is axis-aligned in the building: out (local) is along x or z, the width along the other.
		var size: Vector3 = a.get_meta(BuildingLabels.META_SIZE) as Vector3
		var out_l: Vector3 = a.get_meta(BuildingLabels.META_OUT) as Vector3
		var thick: float = absf(out_l.x) * size.x + absf(out_l.z) * size.z
		var width: float = absf(out_l.z) * size.x + absf(out_l.x) * size.z
		var xf: Transform3D = a.global_transform.orthonormalized()
		var n: Vector3 = xf.basis * out_l
		n = Vector3(n.x, 0.0, n.z).normalized()
		var side: Vector3 = Vector3(n.z, 0.0, -n.x)
		if (pos - xf.origin).dot(n) < 0.0:
			n = -n  # coming from inside: out is toward you
		var into: Vector3 = -n
		if flat.dot(into) < cos(deg_to_rad(max_deg)) - 0.0001 or width < 2.0 * _t.radius + 0.04:
			continue
		var sill: float = xf.origin.y - size.y * 0.5
		if sill - pos.y < sill_min or sill - pos.y > sill_max:
			continue
		var face: Vector3 = xf.origin + n * (thick * 0.5)
		var dist: float = (face - pos).dot(into)
		if dist > reach or dist < -0.2:
			continue
		# Where your line meets the wall: on the window, or close enough to be pulled to its middle.
		var cross: Vector3 = pos + flat * (dist / flat.dot(into))
		if absf((cross - face).dot(side)) > width * 0.5 + VAULT_LABEL_SLACK:
			continue
		var mid: Vector3 = Vector3(face.x, sill, face.z)
		if not _in_view(look, mid - pos, mid - pos, look_deg):
			continue
		# Room for a crouched body on the sill and just either side of the wall: a window blocked by
		# a fridge behind it or a hanging door in front of it is no way through (no vault that
		# leaves you stuck on the sill).
		var lift: Vector3 = Vector3(0, _crouch_probe.height * 0.5 + 0.06, 0)
		var clear: bool = true
		for d: float in [-(_t.radius + 0.15), thick * 0.5, thick + _t.radius + 0.15]:
			if _shape_hits(_crouch_probe, mid + into * d + lift, mask):
				clear = false
				break
		if not clear:
			continue
		return _vault_result(mid, into, sill, drop_max, mask)
	return {}


## Whether the segment between offsets a and b (from you, flattened) lies within deg of `look`.
static func _in_view(look: Vector3, a: Vector3, b: Vector3, deg: float) -> bool:
	var l: Vector3 = Vector3(look.x, 0.0, look.z).normalized()
	var fa: Vector3 = Vector3(a.x, 0.0, a.z)
	var fb: Vector3 = Vector3(b.x, 0.0, b.z)
	if fa.length_squared() < 0.0001 or fb.length_squared() < 0.0001:
		return true
	var aa: float = l.signed_angle_to(fa, Vector3.UP)
	var ab: float = l.signed_angle_to(fb, Vector3.UP)
	if signf(aa) != signf(ab) and absf(aa) < PI * 0.5 and absf(ab) < PI * 0.5:
		return true  # your line of sight crosses it
	return minf(absf(aa), absf(ab)) <= deg_to_rad(deg) + 0.0001


func _shape_hits(shape: Shape3D, center: Vector3, mask: int) -> bool:
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = shape
	q.transform = Transform3D(Basis.IDENTITY, center)
	q.collision_mask = mask
	q.exclude = [_body.get_rid()]
	return not _space().intersect_shape(q, 1).is_empty()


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
