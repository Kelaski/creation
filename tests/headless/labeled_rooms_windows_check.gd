extends MoveTestBase
## Labeled rooms and windows (docs/decisions/2026-12-09-labeled-rooms-windows.md). Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/labeled_rooms_windows_check.tscn
## Built here, far from the test arena's own geometry, with labeled walls (META_ROOMS, META_WINDOWS) and the
## same BuildingLabels areas the building import makes.
## (a) A labeled window vaults straight on with jump held; so does a tall labeled shop window
##     (sill 0.7 m, 1.9 m gap), which the shape guess left stuck in the small arena.
## (b) A window-shaped gap in a labeled wall with no label never vaults; nor does a labeled window
##     with a fridge right behind it (the corner store's shop window: no vault onto the sill to stick).
## (c) In a labeled room with its ceiling 10 m up (past the old 6 m overhead check) a wall run
##     never starts; outside a labeled wall under a 2.5 m deep porch roof (no room) it does.
## (d) A run started outside along a labeled wall ends on entering a labeled room through a wide
##     doorway.
## (e) The small arena's regenerated buildings carry the labels: room and window areas on their
##     layers, and every collision body marked labeled; school's windows match its open-window records.

const WIN: Vector3 = Vector3(300, 30, 0)  ## labeled window: wall plane at WIN.z (thickness toward -z)
const SHOP: Vector3 = Vector3(300, 30, 40)  ## labeled tall shop window
const GAP: Vector3 = Vector3(300, 30, 80)  ## unlabeled window-shaped gap in a labeled wall
const BLOCKED: Vector3 = Vector3(300, 30, 120)  ## labeled window with a fridge right behind it
const HALL: Vector3 = Vector3(400, 30, 0)  ## labeled room, ceiling 10 m up; wall face at HALL.x, normal +x
const PORCH: Vector3 = Vector3(400, 30, 100)  ## labeled outside wall under a 2.5 m porch; face at PORCH.x, normal +x
const DOORWAY: Vector3 = Vector3(500, 30, 0)  ## labeled wall, face at x, normal +x; a room on its +x side from z > DOORWAY.z
const THICK: float = 0.3
const HALF_W: float = 0.8
const RUN_SPEED: float = 8.0
const SMALL: String = "res://maps/arena_small_01.tscn"
const PROUD_DIR: String = "res://assets/source/buildings/proud/"
const LABELED: PackedStringArray = ["school", "arcade", "house_north", "corner_store", "library", "bungalow", "fire_station", "motel", "diner", "gas_station", "laundromat", "cinema"]


func _ready() -> void:
	await _setup(300.0)
	_build()
	await get_tree().physics_frame
	await _labeled_windows()
	await _unlabeled_gap()
	await _rooms()
	await _run_into_doorway()
	_small_arena_labels()
	_finish()


func _box(layer: int, center: Vector3, size: Vector3, labeled: bool = true) -> void:
	var body := StaticBody3D.new()
	body.collision_layer = layer
	body.collision_mask = 0
	if labeled:
		body.set_meta(BuildingLabels.META_ROOMS, true)
		body.set_meta(BuildingLabels.META_WINDOWS, true)
	var cs := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = size
	cs.shape = shape
	body.add_child(cs)
	add_child(body)
	body.global_position = center


func _label(prefix: String, center: Vector3, size: Vector3, layer: int, out: Vector3 = Vector3.ZERO) -> void:
	add_child(BuildingLabels.make_area(prefix, Transform3D(Basis.IDENTITY, center), size, layer, out))


## A labeled wall along x at z = o.z (thickness toward -z), 4 m tall, with an opening |x| < HALF_W
## from sill to top (heights over o.y), the floor both sides; label: a LabelWindow over the opening.
func _window_wall(o: Vector3, sill: float, top: float, label: bool) -> void:
	_box(Motor.L_SOLID, o + Vector3(0, -0.25, 0), Vector3(20, 0.5, 20))
	var zc: float = o.z - THICK * 0.5
	var side_w: float = 9.0 - HALF_W
	_box(Motor.L_WALL, Vector3(o.x - HALF_W - side_w * 0.5, o.y + 2.0, zc), Vector3(side_w, 4.0, THICK))
	_box(Motor.L_WALL, Vector3(o.x + HALF_W + side_w * 0.5, o.y + 2.0, zc), Vector3(side_w, 4.0, THICK))
	_box(Motor.L_WALL, Vector3(o.x, o.y + sill * 0.5, zc), Vector3(HALF_W * 2.0, sill, THICK))
	_box(Motor.L_WALL, Vector3(o.x, o.y + (top + 4.0) * 0.5, zc), Vector3(HALF_W * 2.0, 4.0 - top, THICK))
	if label:
		_label("LabelWindow", Vector3(o.x, o.y + (sill + top) * 0.5, zc), Vector3(HALF_W * 2.0, top - sill, THICK), Motor.L_WINDOW, Vector3(0, 0, 1))


func _build() -> void:
	_window_wall(WIN, 1.0, 2.4, true)
	_window_wall(SHOP, 0.7, 2.6, true)
	_window_wall(GAP, 1.0, 2.4, false)
	_window_wall(BLOCKED, 0.7, 2.6, true)
	_box(Motor.L_WALL, BLOCKED + Vector3(0, 0.95, -THICK - 0.45), Vector3(1.8, 1.9, 0.8))
	# (c) The hall: a 30 m labeled wall, a 10 m ceiling (L_FLOOR) over a 12 m deep room, labeled.
	_box(Motor.L_SOLID, HALL + Vector3(6, -0.25, 0), Vector3(30, 0.5, 40))
	_box(Motor.L_WALL, HALL + Vector3(-0.5, 6, 0), Vector3(1, 12, 30))
	_box(Motor.L_FLOOR, HALL + Vector3(6, 10.25, 0), Vector3(12, 0.5, 30))
	_label("LabelRoom", HALL + Vector3(6, 5, 0), Vector3(12, 10, 30), Motor.L_INTERIOR)
	# The porch: a labeled outside wall, a 2.5 m deep porch roof 3.5 m up, no room.
	_box(Motor.L_SOLID, PORCH + Vector3(6, -0.25, 0), Vector3(30, 0.5, 40))
	_box(Motor.L_WALL, PORCH + Vector3(-0.5, 6, 0), Vector3(1, 12, 30))
	_box(Motor.L_FLOOR, PORCH + Vector3(1.25, 3.65, 0), Vector3(2.5, 0.3, 30))
	# (d) A 60 m labeled wall; a room (no ceiling within the old check's reach) on its +x side past z.
	_box(Motor.L_SOLID, DOORWAY + Vector3(6, -0.25, 0), Vector3(30, 0.5, 80))
	_box(Motor.L_WALL, DOORWAY + Vector3(-0.5, 6, 0), Vector3(1, 12, 60))
	_label("LabelRoom", DOORWAY + Vector3(6, 6, 15), Vector3(12, 12, 30), Motor.L_INTERIOR)


func _run(ticks: int, yaw: float) -> bool:
	var vaulted: bool = false
	for i: int in ticks:
		_set_input(Vector2(0, -1), yaw, false, true)
		await _step()
		vaulted = vaulted or _p.motor.vault_t > 0.0
	return vaulted


func _labeled_windows() -> void:
	for o: Vector3 in [WIN, SHOP]:
		var what: String = "labeled window" if o == WIN else "labeled shop window"
		await _place(Vector3(o.x, o.y + 0.05, o.z + 4.0))
		var vaulted: bool = await _run(90, 0.0)
		_check(vaulted, "(a) %s: vault starts" % what)
		_check(_p.global_position.z < o.z - THICK - 0.3, "(a) %s: through (z %.2f)" % [what, _p.global_position.z - o.z])


func _unlabeled_gap() -> void:
	await _place(Vector3(GAP.x, GAP.y + 0.05, GAP.z + 4.0))
	var vaulted: bool = await _run(90, 0.0)
	_check(not vaulted, "(b) unlabeled gap in a labeled wall: no vault")
	await _place(Vector3(BLOCKED.x, BLOCKED.y + 0.05, BLOCKED.z + 4.0))
	vaulted = await _run(90, 0.0)
	_check(not vaulted, "(b) labeled window blocked behind: no vault")


## Airborne beside the wall (face at x, normal +x), moving along +z: does a run start?
func _run_along(face_x: float, at: Vector3) -> bool:
	var yaw: float = PI  # facing +z
	await _place(Vector3(face_x + 0.6, at.y + 2.0, at.z), Vector3(0, 2, RUN_SPEED), yaw)
	for i: int in 40:
		_set_input(Vector2(0, -1), yaw)
		await _step()
		if _p.motor.wallrunning:
			return true
	return false


func _rooms() -> void:
	_check(not await _run_along(HALL.x, HALL + Vector3(0, 0, -10)), "(c) in a labeled room under a 10 m ceiling: no run")
	_check(await _run_along(PORCH.x, PORCH + Vector3(0, 0, -10)), "(c) under a 2.5 m porch outside a labeled wall: run starts")


func _run_into_doorway() -> void:
	var started: bool = await _run_along(DOORWAY.x, DOORWAY + Vector3(0, 0, -6))
	_check(started, "(d) run starts outside the room")
	var ended_inside: bool = false
	for i: int in 120:
		_set_input(Vector2(0, -1), PI)
		await _step()
		if not _p.motor.wallrunning:
			ended_inside = _p.global_position.z > DOORWAY.z - 0.3
			break
	_check(ended_inside, "(d) the run ends on entering the room (z %.2f)" % (_p.global_position.z - DOORWAY.z))


func _small_arena_labels() -> void:
	var arena: Node3D = (load(SMALL) as PackedScene).instantiate() as Node3D
	for bn: Node in arena.find_children("*", "Building", true, false):
		var b: Building = bn as Building
		var name: String = String(b.building_type)
		if name not in LABELED:
			continue
		var rooms: Array[Node] = b.find_children(BuildingLabels.ROOM_PREFIX + "*", "Area3D", true, false)
		var wins: Array[Node] = b.find_children(BuildingLabels.WINDOW_PREFIX + "*", "Area3D", true, false)
		_check(not rooms.is_empty(), "(e) %s: has room labels (%d)" % [name, rooms.size()])
		var layers_ok: bool = true
		for r: Node in rooms:
			layers_ok = layers_ok and (r as Area3D).collision_layer == Motor.L_INTERIOR
		for w: Node in wins:
			layers_ok = layers_ok and (w as Area3D).collision_layer == Motor.L_WINDOW and w.has_meta(BuildingLabels.META_OUT)
		_check(layers_ok, "(e) %s: labels on their layers" % name)
		var unlabeled: int = 0
		for body: Node in b.find_children("*", "StaticBody3D", true, false):
			if not (body.has_meta(BuildingLabels.META_ROOMS) and body.has_meta(BuildingLabels.META_WINDOWS)) and not _dressing(body, b):
				unlabeled += 1
		_check(unlabeled == 0, "(e) %s: every collision body labeled (%d not)" % [name, unlabeled])
		var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(PROUD_DIR + name + ".json")) as Dictionary
		var open: int = 0
		for rec: Array in data.get("openings", []) as Array:
			if rec[0] == "open":
				open += 1
		_check(wins.size() == open, "(e) %s: %d window labels for %d open windows" % [name, wins.size(), open])
	arena.free()


## Furniture and the sign carrier: added in Godot, not part of the generated model.
func _dressing(n: Node, top: Node) -> bool:
	var p: Node = n.get_parent()
	while p != null and p != top:
		if String(p.name) == "Furniture" or p is SignCarrier:
			return true
		p = p.get_parent()
	return false
