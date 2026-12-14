extends Node
## A sidewalk never stops a door (keter 2026-12-11: doors next to a sidewalk got stuck part open;
## "maybe just have them clip through"). The street builder's sidewalk and curb body is in the
## group DoorSystem.PASS_GROUP, and a leaf's swing is measured without it: the leaf sweeps over
## the 15 cm curb and through it where it must.
## - On the medium arena (doors open onto sidewalks there) no door side is cut short by a body in
##   that group: every side short of DoorSystem.FULL_SWING is stopped by something else (a wall, a
##   stair), and the two front doors that used to stop at 12 degrees now open fully both ways.
## - Walls still count: at least one door on the map is still limited by a wall or stair.
##   tests/tools/run_headless.sh door_curb_check

const ARENA: String = "res://maps/arena_medium_01.tscn"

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
	add_child((load(ARENA) as PackedScene).instantiate())
	for i: int in 6:
		await get_tree().physics_frame
	var ds: DoorSystem = DoorSystem.find(get_tree())
	_check(ds != null and not ds.doors.is_empty(), "the medium arena has working doors")
	if ds == null:
		get_tree().quit(1)
		return
	ds.measure_swing()
	var passed: Array[Node] = get_tree().get_nodes_in_group(&"door_passes")
	_check(not passed.is_empty(), "the sidewalk body is in the group door_passes")
	var space: PhysicsDirectSpaceState3D = get_viewport().world_3d.direct_space_state
	var by_walk: PackedStringArray = []
	var by_other: int = 0
	for d: Door in ds.doors:
		for k: int in 2:
			if d.max_open[k] >= DoorSystem.FULL_SWING:
				continue
			var q := PhysicsShapeQueryParameters3D.new()
			var box := BoxShape3D.new()
			box.size = Vector3(maxf(0.1, d.width - DoorSystem.HINGE_CLEAR), maxf(0.1, d.height - DoorSystem.FLOOR_CLEAR * 2.0), Door.THICK)
			q.shape = box
			q.collision_mask = DoorSystem.MASK_SWING
			var side: float = -1.0 if k == 0 else 1.0
			q.transform = d.box_transform_at(side * (d.max_open[k] + 1.0 / DoorSystem.SWING_STEPS)) * Transform3D(Basis.IDENTITY, Vector3(DoorSystem.HINGE_CLEAR * 0.5, 0.0, 0.0))
			var walk: bool = false
			for hit: Dictionary in space.intersect_shape(q, 8):
				if (hit["collider"] as Node).is_in_group(&"door_passes"):
					walk = true
			if walk:
				by_walk.append("%d at %s (%.0f degrees)" % [d.index, d.global_position.snapped(Vector3.ONE * 0.01), d.max_open[k] * 90.0])
			else:
				by_other += 1
	_check(by_walk.is_empty(), "no door is stopped by a sidewalk: %s" % ", ".join(by_walk))
	_check(by_other > 0, "walls and stairs still stop a leaf (%d sides)" % by_other)
	for d: Door in ds.doors:
		if d.global_position.distance_to(Vector3(-5.85, 0.0, -24.0)) < 0.1 or d.global_position.distance_to(Vector3(-5.85, 0.0, -22.0)) < 0.1:
			_check(minf(d.max_open[0], d.max_open[1]) >= DoorSystem.FULL_SWING, "front door %d opens fully both ways (%.2f / %.2f)" % [d.index, d.max_open[0], d.max_open[1]])
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(0 if _failed == 0 else 1)
