extends Node
## The rebuilt small map's hidden slide-only holes (docs/decisions/2026-12-10-small-map-redesign.md:
## "4 to 5 hidden slide-only holes, alley to interior, none facing a spawn or zone").
## For each hole (HOLES: building, the hole's middle on its wall at floor level and the way in, both
## in the building's own frame = its generator's coordinates less its origin):
## - a sliding player gets through: a crouch-height capsule fits every STEP m along the hole's
##   middle, from REACH_OUT outside the wall to REACH_IN inside it;
## - it is slide-only: a standing capsule does not fit in the wall's thickness;
## - it faces no spawn or zone: from its outer mouth no clear line (Combat.MASK_WALLS) runs to a
##   Spawns or TeamZones marker within FACING m.
## The negative: a crate pushed into a hole is caught.
##   tests/tools/run_headless.sh slide_hole_check

const SMALL_ARENA: String = "res://maps/arena_small_01.tscn"
const TUNING: MoveTuning = preload("res://player/motor/move_tuning.tres")
const HOLES: Array[Array] = [
	["FireStation", Vector3(6.55, 0.0, -1.4), Vector3(-1, 0, 0)],
	["Motel", Vector3(-8.85, 0.0, 7.0), Vector3(1, 0, 0)],
	["GasStation", Vector3(-4.85, 0.0, 5.5), Vector3(1, 0, 0)],
	["Laundromat", Vector3(3.65, 0.0, 5.35), Vector3(0, 0, -1)],
	["Cinema", Vector3(-3.0, 0.0, 6.65), Vector3(0, 0, -1)],
]
## From the wall's middle: REACH_OUT outside (a dumpster or rubble may hide a hole from there on),
## REACH_IN inside (the cinema's comes out in the 0.9 m gap behind its screen).
const REACH_OUT: float = 0.9
const REACH_IN: float = 0.7
const STEP: float = 0.1
const LIFT: float = 0.06
const FACING: float = 25.0
const MASK: int = Motor.L_FLOOR | Motor.L_WALL | Motor.L_SOLID | Motor.L_DOOR

var _failed: int = 0


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print(("PASS " if ok else "FAIL ") + what)
	if not ok:
		_failed += 1


func _ready() -> void:
	get_tree().create_timer(100.0).timeout.connect(func() -> void:
		print("TEST FAIL: timed out")
		get_tree().quit(1))
	var arena: Node3D = (load(SMALL_ARENA) as PackedScene).instantiate() as Node3D
	add_child(arena)
	for i: int in 3:
		await get_tree().physics_frame
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	var markers: Array[Node3D] = []
	for group: String in ["Spawns", "TeamZones"]:
		var g: Node = arena.get_node_or_null(NodePath(group))
		for c: Node in g.get_children() if g != null else []:
			markers.append(c as Node3D)
	_check(markers.size() >= 8, "the arena has spawn and zone markers (%d)" % markers.size())
	_check(HOLES.size() >= 4 and HOLES.size() <= 5, "4 to 5 slide holes (%d)" % HOLES.size())
	for h: Array in HOLES:
		var b: Building = arena.get_node_or_null(NodePath("Buildings/" + (h[0] as String))) as Building
		_check(b != null, "small arena has Buildings/%s" % h[0])
		if b == null:
			continue
		var mid: Vector3 = b.global_transform * (h[1] as Vector3)
		var into: Vector3 = (b.global_basis * (h[2] as Vector3)).normalized()
		var stuck: String = _slide_block(space, mid, into)
		_check(stuck == "", "%s: a sliding player gets through its hole (%s)" % [h[0], stuck])
		_check(not _fits(space, mid, TUNING.stand_h), "%s: its hole is slide-only (no room to stand in it)" % h[0])
		var mouth: Vector3 = mid - into * 0.6 + Vector3(0, 0.6, 0)
		var seen: PackedStringArray = []
		for m: Node3D in markers:
			if m.global_position.distance_to(mouth) > FACING:
				continue
			for up: float in [0.9, 1.6]:
				if space.intersect_ray(PhysicsRayQueryParameters3D.create(mouth, m.global_position + Vector3(0, up, 0), Combat.MASK_WALLS)).is_empty():
					seen.append("%s (%.0f m)" % [m.name, m.global_position.distance_to(mouth)])
					break
		_check(seen.is_empty(), "%s: its hole faces no spawn or zone (%s)" % [h[0], ", ".join(seen)])
	# The negative: a crate in the first hole.
	var b0: Building = arena.get_node(NodePath("Buildings/" + (HOLES[0][0] as String))) as Building
	var crate: StaticBody3D = StaticBody3D.new()
	crate.collision_layer = Motor.L_WALL
	var cs: CollisionShape3D = CollisionShape3D.new()
	var box: BoxShape3D = BoxShape3D.new()
	box.size = Vector3(0.6, 0.6, 0.6)
	cs.shape = box
	crate.add_child(cs)
	b0.add_child(crate)
	crate.position = (HOLES[0][1] as Vector3) + Vector3(0, 0.3, 0)
	await get_tree().physics_frame
	await get_tree().physics_frame
	_check(_slide_block(space, b0.global_transform * (HOLES[0][1] as Vector3), (b0.global_basis * (HOLES[0][2] as Vector3)).normalized()) != "", "a crate in a hole is caught")
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


## "" when a crouch-height capsule fits all the way through; else where it first does not.
func _slide_block(space: PhysicsDirectSpaceState3D, mid: Vector3, into: Vector3) -> String:
	var d: float = -REACH_OUT
	while d <= REACH_IN + 0.001:
		if not _fits(space, mid + into * d, TUNING.crouch_h):
			return "blocked %.1f m %s the wall" % [absf(d), "outside" if d < 0.0 else "inside"]
		d += STEP
	return ""


func _fits(space: PhysicsDirectSpaceState3D, foot: Vector3, height: float) -> bool:
	var cap: CapsuleShape3D = CapsuleShape3D.new()
	cap.radius = TUNING.radius
	cap.height = height
	var q: PhysicsShapeQueryParameters3D = PhysicsShapeQueryParameters3D.new()
	q.shape = cap
	q.collision_mask = MASK
	q.transform = Transform3D(Basis.IDENTITY, foot + Vector3(0, LIFT + height * 0.5, 0))
	return space.intersect_shape(q, 1).is_empty()
