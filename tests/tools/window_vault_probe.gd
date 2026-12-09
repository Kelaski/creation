extends MoveTestBase
## Tries the window vault at every broken (open) window of the small arena's detailed buildings,
## from outside and from inside: a player 3 m out on the floor below, running straight at the
## window's middle with jump held. Prints one line per window side.
##   godot --headless --fixed-fps 60 --path . res://tests/tools/window_vault_probe.tscn

const SMALL: String = "res://maps/arena_small_01.tscn"
const PROUD_DIR: String = "res://assets/source/buildings/proud/"
const OC = preload("res://tests/headless/openings_check.gd")
const MODELS: PackedStringArray = ["school", "arcade", "house_north", "corner_store", "library", "bungalow"]


func _ready() -> void:
	NetworkTime._tickrate = roundi(1.0 / DT)
	get_tree().create_timer(600.0).timeout.connect(func() -> void: get_tree().quit(1))
	var arena: Node3D = (load(SMALL) as PackedScene).instantiate() as Node3D
	add_child(arena)
	_p = PLAYER_SCENE.instantiate() as Player
	add_child(_p)
	for i: int in 3:
		await get_tree().physics_frame
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	var totals: Dictionary[String, int] = {}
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
				var res: String = await _try(space, o, side)
				totals[res] = totals.get(res, 0) + 1
				print("%s %s a %.2f..%.2f y %.2f..%.2f %s: %s" % [name, OC._face(o), o[4], o[5], o[6], o[7], "out" if side > 0 else "in", res])
	print("TOTALS ", totals)
	get_tree().quit(0)


func _try(space: PhysicsDirectSpaceState3D, o: Array, side: float) -> String:
	var t: float = float(o[8])
	var a: float = (float(o[4]) + float(o[5])) * 0.5
	var sill: float = float(o[6])
	# Outer face is d = 0, inner face d = -t; start 3 m out from whichever face.
	var d_start: float = 1.6 if side > 0 else -t - 1.6
	var p: Vector3 = OC._p(o, a, sill + 0.5, d_start)
	var q := PhysicsRayQueryParameters3D.create(p, p - Vector3(0, 4.0, 0), Motor.MASK_FULL & ~Motor.L_PLAYER)
	var r: Dictionary = space.intersect_ray(q)
	if r.is_empty():
		return "no floor"
	var floor_y: float = (r.position as Vector3).y
	if sill - floor_y > 1.95:
		return "sill %.2f up: out of reach" % (sill - floor_y)
	var target: Vector3 = OC._p(o, a, sill, -t * 0.5)
	var d: Vector3 = target - p
	var yaw: float = atan2(-d.x, -d.z)
	var start_d: float = Vector2(d.x, d.z).length()
	for jump: bool in [true]:  # forward alone never vaults (keter, 2026-12-08)
		await _place(Vector3(p.x, floor_y + 0.05, p.z), Vector3.ZERO, yaw)
		var vaulted: bool = false
		for i: int in 120:
			_set_input(Vector2(0, -1), yaw, false, jump)
			await _step()
			vaulted = vaulted or _p.motor.vault_t > 0.0 or _p.motor.mantle_t > 0.0
		var past: Vector3 = _p.global_position - target
		var through: bool = Vector2(past.x, past.z).dot(Vector2(d.x, d.z) / start_d) > 0.6
		if through:
			return "%s (sill %.2f, gap %.2f)" % ["THROUGH forward" if not jump else "THROUGH jump-held", sill - floor_y, float(o[7]) - sill]
	return "STUCK (sill %.2f, gap %.2f) at %s from %s" % [sill - floor_y, float(o[7]) - sill, _p.global_position, p]
