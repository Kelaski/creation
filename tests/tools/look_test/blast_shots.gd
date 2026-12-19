extends "res://tests/tools/look_test/trail_shots.gd"
## Clips of the grenade's blast looks (BlastFx.Look) on the small map at 1920x1080, each from the same
## three places: beside a player it goes off next to, from your own eyes against a wall, and at dusk.
##   tools/run_background.sh res://tests/tools/look_test/blast_shots.tscn --fixed-fps 60 -- --out=<dir> [--look=0,1,2] [--every=1]

var _looks: PackedInt32Array = [0, 1, 2]
var _every: int = 1


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
		elif a.begins_with("--look="):
			_looks = []
			for n: String in a.trim_prefix("--look=").split(","):
				_looks.append(int(n))
		elif a.begins_with("--every="):
			_every = int(a.trim_prefix("--every="))
	get_window().size = Vector2i(1920, 1080)
	var arena: Node3D = ARENA.instantiate() as Node3D
	add_child(arena)
	var tod := arena.get_node(^"TimeOfDay") as ArenaTimeOfDay
	tod.use_preset("day")
	_cam = Camera3D.new()
	_cam.far = 600.0
	add_child(_cam)
	_cam.make_current()
	for i: int in 30:
		await get_tree().process_frame
	_find_lane()
	var other: Player = await _player(false, "ar", _at(1.9, 0, 10.4), _yaw + PI)
	var me: Player = await _player(true, "gl", _at(0, 0, 2.0), _yaw)
	for k: int in _looks:
		tod.use_preset("day")
		_cam.make_current()
		_cam.fov = 60.0
		_cam.look_at_from_position(_at(2.6, 1.7, 3.4), _at(0.2, 1.5, 10.0))
		await _shot("%d_side" % k, k, _at(0.0, 2.2, 1.0), _at(0.0, 0.1, 10.0))
		me.head.camera.make_current()
		await _shot("%d_own" % k, k, Vector3.INF, Vector3.ZERO)
		tod.use_preset("dusk")
		_cam.make_current()
		await _shot("%d_dusk" % k, k, _at(0.0, 2.2, 1.0), _at(0.0, 0.1, 10.0))
	other.queue_free()
	me.queue_free()
	get_tree().quit()


## One grenade from `from` to `to` (INF: fired down the middle of your view), and its blast.
func _shot(called: String, look: int, from: Vector3, to: Vector3) -> void:
	_dir = "%s/%s" % [_out, called]
	DirAccess.make_dir_recursive_absolute(_dir)
	_n = 0
	for i: int in 40:
		await get_tree().process_frame
	var speed: float = 25.0
	var start: Vector3 = from
	var vel: Vector3
	if from == Vector3.INF:
		start = _at(0.15, 1.5, 2.6)
		to = _at(0.0, 0.1, 10.0)
		vel = (to - start) / (8.0 / speed) + Vector3.UP * 0.5 * 9.8 * 8.0 / speed
	else:
		var t: float = from.distance_to(to) / speed
		vel = (to - from) / t + Vector3.UP * 0.5 * 9.8 * t
	var g := Grenade.new()
	g.setup(1, 2, start, vel, 0)
	add_child(g)
	var fx: BlastFx
	var left: int = 170
	var i: int = 0
	while left > 0:
		if fx == null and g.step(_cam.get_world_3d().direct_space_state, DT):
			var up: Vector3 = _surface(g.pos)
			print(called, " burst ", g.pos, " off ", up)
			fx = BlastFx.create(look as BlastFx.Look, 2.25, up if up != Vector3.ZERO else Vector3.UP, up != Vector3.ZERO, 11)
			fx.set_process(false)
			fx.position = g.pos
			add_child(fx)
			g.queue_free()
		elif fx != null:
			fx.step(DT)
			left -= 1
		await get_tree().process_frame
		if i % _every == 0:
			await _keep()
		i += 1
	fx.queue_free()


func _surface(at: Vector3) -> Vector3:
	var best: float = 0.6
	var up: Vector3 = Vector3.ZERO
	for d: Vector3 in [Vector3.DOWN, Vector3.UP, Vector3.LEFT, Vector3.RIGHT, Vector3.FORWARD, Vector3.BACK]:
		var hit: Dictionary = _cam.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(at, at + d * 0.6, Grenade.MASK))
		if not hit.is_empty() and at.distance_to(hit.position) < best:
			best = at.distance_to(hit.position)
			up = hit.normal
	return up
