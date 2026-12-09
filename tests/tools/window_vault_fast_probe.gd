extends MoveTestBase
## Fast run-ins (jump held) at every broken window of the small arena with floor in reach, from
## both sides: speeds, heights, offsets and angles. Prints each window side's misses.
##   godot --headless --fixed-fps 60 --path . res://tests/tools/window_vault_fast_probe.tscn

const SMALL: String = "res://maps/arena_small_01.tscn"
const PROUD_DIR: String = "res://assets/source/buildings/proud/"
const OC = preload("res://tests/headless/openings_check.gd")
const MODELS: PackedStringArray = ["school", "arcade", "house_north", "corner_store", "library", "bungalow"]


func _ready() -> void:
	NetworkTime._tickrate = roundi(1.0 / DT)
	get_tree().create_timer(1200.0).timeout.connect(func() -> void: get_tree().quit(1))
	var arena: Node3D = (load(SMALL) as PackedScene).instantiate() as Node3D
	add_child(arena)
	_p = PLAYER_SCENE.instantiate() as Player
	add_child(_p)
	for i: int in 3:
		await get_tree().physics_frame
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	var total: int = 0
	var missed: int = 0
	for b: Node in arena.find_children("*", "Building", true, false):
		var name: String = String((b as Building).building_type)
		if name not in MODELS:
			continue
		var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(PROUD_DIR + name + ".json")) as Dictionary
		var origin: Array = data["origin"] as Array
		for rec: Array in data.get("openings", []) as Array:
			if rec[0] != "open":
				continue
			var o: Array = OC._placed(rec, Vector3(float(origin[0]), float(origin[1]), float(origin[2])), (b as Node3D).global_transform)
			for side: float in [1.0, -1.0]:
				_label = "%s %s a %.2f..%.2f y %.2f %s" % [name, OC._face(o), o[4], o[5], o[6], "out" if side > 0 else "in"]
				if OS.has_environment("WIN") and OS.get_environment("WIN") != _label:
					continue
				var r: Array = await _try_side(space, o, side)
				if r.is_empty():
					continue
				total += int(r[0])
				missed += (r[1] as PackedStringArray).size()
				if not (r[1] as PackedStringArray).is_empty():
					print("%s %s a %.2f..%.2f y %.2f %s: %d/%d missed: %s" % [name, OC._face(o), o[4], o[5], o[6], "out" if side > 0 else "in", (r[1] as PackedStringArray).size(), r[0], ", ".join(r[1])])
	print("TOTAL %d tries, %d missed" % [total, missed])
	get_tree().quit(0)


var _label: String = ""


## A standing capsule at `from` overlaps nothing and can sweep to `to` (at from's height) unhit.
func _clear_run(space: PhysicsDirectSpaceState3D, from: Vector3, to: Vector3) -> bool:
	var cap := CapsuleShape3D.new()
	cap.radius = 0.32
	cap.height = 1.5
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = cap
	q.collision_mask = Motor.MASK_FULL & ~Motor.L_PLAYER
	q.transform = Transform3D(Basis.IDENTITY, from + Vector3(0, 0.8, 0))
	if not space.intersect_shape(q, 1).is_empty():
		return false
	q.motion = Vector3(to.x - from.x, 0.0, to.z - from.z)
	var f: PackedFloat32Array = space.cast_motion(q)
	return f[0] >= 0.999


func _try_side(space: PhysicsDirectSpaceState3D, o: Array, side: float) -> Array:
	var t: float = float(o[8])
	var a_mid: float = (float(o[4]) + float(o[5])) * 0.5
	var sill: float = float(o[6])
	var face_d: float = 0.0 if side > 0 else -t
	var near: Vector3 = OC._p(o, a_mid, sill + 0.5, face_d + side * 1.0)
	var r: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(near, near - Vector3(0, 4.0, 0), Motor.MASK_FULL & ~Motor.L_PLAYER))
	if r.is_empty():
		return []
	var floor_y: float = (r.position as Vector3).y
	if sill - floor_y > 1.9 or sill - floor_y < 0.3:
		return []
	var target: Vector3 = OC._p(o, a_mid, sill, -t * 0.5)
	var into: Vector3 = (target - near)
	into.y = 0.0
	into = into.normalized()
	var along: Vector3 = Vector3(-into.z, 0.0, into.x)
	var fails: PackedStringArray = []
	var n: int = 0
	for speed: float in [8.0, 12.0, 16.0]:
		for height: float in [0.0, 0.6, 1.1]:
			for lateral: float in [0.0, 0.4]:
				for deg: float in [0.0, 15.0]:
					var dir: Vector3 = into.rotated(Vector3.UP, deg_to_rad(deg))
					var back: float = 5.0
					var start: Vector3 = target + along * lateral - dir * (back + t * 0.5)
					# clear path back there? skip starts inside geometry
					start.y = floor_y + 0.05 + height
					if not _clear_run(space, start, target + along * lateral - dir * (t * 0.5 + 0.4)):
						continue  # something in the way of the run-in (furniture, a planter), or no floor
					var ground: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(start + Vector3(0, 0.3, 0), start - Vector3(0, 0.5, 0), Motor.MASK_FULL & ~Motor.L_PLAYER))
					if height == 0.0 and ground.is_empty():
						continue
					n += 1
					var yaw: float = atan2(-dir.x, -dir.z)
					await _place(start, dir * speed + Vector3(0, 0.0 if height == 0.0 else 1.5, 0), yaw)
					var ok: bool = false
					var tag: String = "%.0f h%.1f o%.1f %.0fd" % [speed, height, lateral, deg]
					var dbg: bool = OS.get_environment("CASE") == tag
					for i: int in 90:
						_set_input(Vector2(0, -1), yaw, false, true)
						await _step()
						if dbg:
							var rel: Vector3 = _p.global_position - target
							print("t%d depth %.2f lat %.2f y %.2f v %.2f vy %.2f vault %.2f mantle %.2f crouch %s floor %s" % [i, rel.dot(into), rel.dot(along), rel.y, Vector2(_p.velocity.x, _p.velocity.z).length(), _p.velocity.y, _p.motor.vault_t, _p.motor.mantle_t, _p.motor.crouching, _p.is_on_floor()])
						if (_p.global_position - target).dot(into) > t * 0.5 + 0.5:
							ok = true
							break
					if not ok:
						fails.append("%.0f h%.1f o%.1f %.0fd%s" % [speed, height, lateral, deg, " v" if _p.motor.mantle_count > 0 else ""])
	return [n, fails]
