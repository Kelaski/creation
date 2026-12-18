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
## The queries and their answers, kept: these run for every player on every tick and every replayed
## one, and making new ones each time took longer than the query. A miss leaves an answer as it was,
## so read it only after a hit, and before the next query.
var _ray := PhysicsRayQueryParameters3D.new()
var _hit := PhysicsIntersectRayResult3D.new()  ## _cast's
var _room := PhysicsShapeQueryParameters3D.new()
var _touch := PhysicsIntersectShapeResult3D.new()
var _inside := PhysicsPointQueryParameters3D.new()
var _inside_hit := PhysicsIntersectPointResult3D.new()
var _sweep := PhysicsShapeQueryParameters3D.new()
var _sweep_box := BoxShape3D.new()
var _windows := PhysicsIntersectShapeResult3D.new()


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
	_ray.exclude = [body.get_rid()]
	_room.exclude = [body.get_rid()]
	_touch.max_intersections = 1
	_inside.collision_mask = Motor.L_INTERIOR
	_inside.collide_with_areas = true
	_inside.collide_with_bodies = false
	_inside_hit.max_intersections = 1
	_sweep.shape = _sweep_box
	_sweep.collision_mask = Motor.L_WINDOW
	_sweep.collide_with_areas = true
	_sweep.collide_with_bodies = false
	_windows.max_intersections = 8


func _space() -> PhysicsDirectSpaceState3D:
	return _body.get_world_3d().direct_space_state


## The first thing on `mask` between two points, into _hit. False when there is none.
func _cast(from: Vector3, to: Vector3, mask: int) -> bool:
	_ray.from = from
	_ray.to = to
	_ray.collision_mask = mask
	return _space().intersect_ray_into(_ray, _hit)


## Anything on `mask` where `shape` would be at `xf`.
func _touches(shape: Shape3D, xf: Transform3D, mask: int) -> bool:
	_room.shape = shape
	_room.transform = xf
	_room.collision_mask = mask
	return _space().intersect_shape_into(_room, _touch)


## Normal of a wall right beside you (to your left or right, within reach), or ZERO.
func side_wall(right: Vector3) -> Vector3:
	var from: Vector3 = _body.global_position + Vector3(0, 1.0, 0)
	for side: float in [1.0, -1.0]:
		if _cast(from, from + right * side * (_t.radius + 0.45), Motor.L_WALL | Motor.L_SOLID | Motor.L_BORDER) and absf(_hit.normal.y) < 0.3:
			return _hit_normal()
	return Vector3.ZERO


## _hit's normal; on the arena border's ring, the inward radial of the true circle there (the
## one Motor holds you to) rather than the flat facet's, which is up to 1.9 degrees off it. A wall
## run along the border then pushes straight out at the circle, and its speed never drifts with
## the facets.
func _hit_normal() -> Vector3:
	if _border_fn.is_valid():
		var b: ArenaBorder = _border_fn.call() as ArenaBorder
		if b != null and _hit.collider == b.body():
			var p: Vector3 = _hit.position
			var d: Vector3 = Vector3(b.global_position.x - p.x, 0.0, b.global_position.z - p.z)
			if d.length_squared() > 0.0:
				return d.normalized()
	return _hit.normal


## Meta set (at import) on the collision body of objects too small to wall-run on: fountains,
## planters, cars, bus stops, lamp posts, benches...
## How far out from the wall under_roof looks up: past the deepest eave or porch roof (1.2 m).
const ROOF_OUT: float = 1.5
const NO_WALLRUN_META: StringName = &"no_wallrun"
const RAY_HITS_MASK: int = Motor.L_WALL | Motor.L_FLOOR | Motor.L_SOLID | Motor.L_DOOR | Motor.L_BORDER  ## what ray_hits and ray_normal see


## The wall with normal n beside you can carry a wall run: none of what you'd run on (rays into it
## at shin, waist and head height) is a small object flagged no-wallrun.
func wall_runnable(n: Vector3) -> bool:
	var into: Vector3 = -Vector3(n.x, 0.0, n.z).normalized() * (_t.radius + 0.6)
	for h: float in [0.3, 1.0, 1.6]:
		var from: Vector3 = _body.global_position + Vector3(0, h, 0)
		if _cast(from, from + into, Motor.L_WALL | Motor.L_SOLID | Motor.L_BORDER):
			var c: Object = _hit.collider
			if c != null and c.has_meta(NO_WALLRUN_META):
				return false
	return true


## A building floor or roof (Motor.L_FLOOR) within `h` meters above a point ROOF_OUT meters out
## from the wall with normal n beside you: you're inside a building. Looking out from the wall, not
## straight up, so an eave or porch roof over an outside wall doesn't count, while a room's
## ceiling still does.
func under_roof(n: Vector3, h: float) -> bool:
	var from: Vector3 = _body.global_position + Vector3(0, 1.0, 0) + Vector3(n.x, 0.0, n.z).normalized() * ROOF_OUT
	return _cast(from, from + Vector3(0, h, 0), Motor.L_FLOOR)


## Inside a labeled room (BuildingLabels): your middle (1 m up) in a LabelRoom volume.
func indoors() -> bool:
	_inside.position = _body.global_position + Vector3(0, 1.0, 0)
	return _space().intersect_point_into(_inside, _inside_hit)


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
	if _cast(from, from + into, Motor.L_WALL | Motor.L_SOLID | Motor.L_BORDER) and labeled(_hit.collider, BuildingLabels.META_ROOMS):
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
		if not _cast(from, from - Vector3(0, max_h + 0.3 - _t.mantle_min, 0), mask) or _hit.normal.y < 0.7:
			continue
		var top: Vector3 = _hit.position
		var h: float = top.y - pos.y
		if h > max_h or h <= best:
			continue
		if not _touches(_probe_shape, Transform3D(Basis.IDENTITY, top + Vector3(0, _t.stand_h * 0.5 + 0.1, 0)), mask):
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
		if not _cast(from, from + flat * (_t.radius + ahead), mask) or labeled(_hit.collider, BuildingLabels.META_WINDOWS):
			continue  # on a labeled building only its labeled windows vault
		var w: Dictionary = _window_from_face(_hit.position, _hit.normal, flat, look, look_deg, sill_min, sill_max, max_deg, drop_max, lintel_max, mask)
		if not w.is_empty():
			return w
	return {}


## window_vault's answer for the wall face met at `face`, with normal `n`.
func _window_from_face(face: Vector3, n: Vector3, flat: Vector3, look: Vector3, look_deg: float, sill_min: float, sill_max: float, max_deg: float, drop_max: float, lintel_max: float, mask: int) -> Dictionary:
	var pos: Vector3 = _body.global_position
	if absf(n.y) > 0.3:
		return {}
	var into: Vector3 = -Vector3(n.x, 0.0, n.z).normalized()
	if flat.dot(into) < cos(deg_to_rad(max_deg)) - 0.0001:
		return {}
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
			if _cast(Vector3(px.x, start_y, px.z), Vector3(px.x, pos.y + sill_min, px.z), mask) and _hit.normal.y >= 0.7:
				var y: float = _hit.position.y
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
		var blocked: bool = _cast(scan_from, scan_from + along * s * VAULT_SIDE_SCAN, mask)
		sides.append(_hit.position.distance_to(scan_from) if blocked else -1.0)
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
	if not _cast(at + Vector3(0, 0.1, 0), at + Vector3(0, lintel_max, 0), mask):
		return {}
	return _vault_result(mid, into, sill, drop_max, mask)


## The vault through an opening whose face middle (at sill height) is mid: where the sill ends past
## it (exit, meters along into), and whether the far floor is a drop.
func _vault_result(mid: Vector3, into: Vector3, sill: float, drop_max: float, mask: int) -> Dictionary:
	var exit: float = VAULT_DEPTH_MAX + _t.radius
	var far_floor: float = sill
	var d: float = 0.3
	while d <= VAULT_DEPTH_MAX + 0.001:
		var p: Vector3 = mid + into * d
		var y: float = _hit.position.y if _cast(p + Vector3(0, 0.3, 0), p - Vector3(0, drop_max + 3.0, 0), mask) else -INF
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
	_sweep_box.size = Vector3(1.0 + 2.0 * VAULT_LABEL_SLACK, sill_max + 2.5, reach + 0.6)
	var b: Basis = Basis.looking_at(flat, Vector3.UP)
	_sweep.transform = Transform3D(b, pos + flat * (reach * 0.5) + Vector3(0, (sill_max + 2.5) * 0.5 + minf(sill_min, 0.0) - 0.3, 0))
	if not _space().intersect_shape_into(_sweep, _windows):
		return {}
	for i: int in _windows.get_intersection_count():
		var a: Node3D = _windows.get_collider(i) as Node3D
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
	return _touches(shape, Transform3D(Basis.IDENTITY, center), mask)


func ray_hits(from: Vector3, offset: Vector3) -> bool:
	return _cast(from, from + offset, RAY_HITS_MASK)


## Normal of what a ray from `from` along `offset` hits first (ray_hits' layers), or ZERO.
func ray_normal(from: Vector3, offset: Vector3) -> Vector3:
	return _hit_normal() if _cast(from, from + offset, RAY_HITS_MASK) else Vector3.ZERO


## Room to stand up here (nothing overhead within standing height).
func can_stand() -> bool:
	return not overlaps(_body.collision_mask & ~Motor.L_PLAYER)


## Something on these layers is where a standing body would be (Phantom ending inside a wall).
func overlaps(mask: int) -> bool:
	return _touches(_probe_shape, Transform3D(Basis.IDENTITY, _body.global_position + Vector3(0, _t.stand_h * 0.5 + 0.1, 0)), mask)


## Coming down onto a bounce pad this tick (its top, or any part of your body touching it).
## Bounce pads aren't in your collision mask: they're one-way, so you pass up through them.
## Lifts your feet onto the pad's top when you land on it.
func bounce_pad_hit(velocity: Vector3, delta: float) -> bool:
	var drop: float = maxf(-velocity.y * delta, 0.0) + 0.06
	var step: Vector3 = Vector3(velocity.x, 0.0, velocity.z) * delta
	var r7: float = _t.radius * 0.7
	for off: Vector3 in [Vector3.ZERO, Vector3(r7, 0, 0), Vector3(-r7, 0, 0), Vector3(0, 0, r7), Vector3(0, 0, -r7)]:
		var from: Vector3 = _body.global_position + off + step + Vector3(0, 0.35, 0)
		if _cast(from, from - Vector3(0, 0.35 + drop, 0), Motor.L_BOUNCE) and _hit.normal.y >= 0.5 and _hit.position.y <= _body.global_position.y + 0.3:
			_body.global_position.y = maxf(_body.global_position.y, _hit.position.y)
			return true
	return _touches(_shape.shape, _body.global_transform * _shape.transform, Motor.L_BOUNCE)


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
