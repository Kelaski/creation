extends MoveTestBase
## Your gun stays on screen whatever you do, at every pairing of world FOV and Weapon FOV and on
## every screen shape: standing, walking, sprinting (and its chest carry), crouching, sliding, wall
## running, flying fast (jump pads, grapple, warp, rocket jump), hard landings and jump lifts,
## fast flicks of the mouse, and with the rope or magnet in your left hand. Each frame of each
## movement the gun is shown, nothing of it is culled, and it covers at least MIN_ON_SCREEN of the
## screen (as the Weapon FOV draws it, with ViewModel's slide). Aimed is view_model_clear_check's.
##   tests/tools/run_headless.sh view_model_motion_check

const IDS: Array[String] = ["ar", "shotgun", "sniper", "gl", "bat"]
const WORLD_FOVS: Array[float] = [GameSettings.FOV_MIN, 110.0, GameSettings.FOV_MAX]
const GUN_FOVS: Array[float] = [GameSettings.WEAPON_FOV_MIN, 80.0, 100.0, GameSettings.WEAPON_FOV_MAX]
const ASPECTS: Array[Vector2i] = [Vector2i(1920, 1080), Vector2i(2560, 1080), Vector2i(1280, 1024)]
const DT_FRAME: float = 1.0 / 60.0
## The least share of the screen the gun covers in any frame (the launcher carried at the chest
## on 21:9 is about 0.09; the bat at Weapon FOV 60 was 0 before the slide).
const MIN_ON_SCREEN: float = 0.04
## Guns carried low on purpose, out of the way: only a bit must stay in view.
const MIN_FOR: Dictionary = {"shotgun": 0.008}

var _vm: ViewModel
var _w: PlayerWeapon
var _cam: Camera3D
var _vert_cache: Dictionary = {}
var _worst: Dictionary = {}  ## id -> [share, where]
var _problems: Dictionary = {}  ## id -> Array[String]


func _ready() -> void:
	await _setup(600.0)
	_vm = _p.view_model
	_vm.setup(_p, true)
	_w = _p.weapon
	_cam = _p.head.camera
	for id: String in IDS:
		_worst[id] = [INF, ""]
		_problems[id] = [] as Array[String]
		_w.weapon_id = id
		_w.ads_t = 0.0
		_vm._process(0.0)
		# Where the gun shows depends on the Weapon FOV and the screen shape; the world FOV only
		# decides culling, so it turns over with each movement instead of multiplying them.
		for size: Vector2i in ASPECTS:
			get_tree().root.size = size
			for gun: float in GUN_FOVS:
				GameSettings.weapon_fov = gun
				_run_moves(id, "%dx%d weapon %d" % [size.x, size.y, gun])
		var w: Array = _worst[id]
		var probs: Array = _problems[id]
		_check(probs.is_empty(), "%s: shown and never culled in every movement (%d frames not: %s)" % [id, probs.size(), ", ".join(probs.slice(0, 3))])
		var least: float = float(MIN_FOR.get(id, MIN_ON_SCREEN))
		_check(float(w[0]) >= least, "%s: covers at least %.1f%% of the screen in every frame of every movement (least %.1f%%, %s)" % [id, least * 100.0, float(w[0]) * 100.0, w[1]])
	_vm.base_fov = 100.0
	GameSettings.weapon_fov = 100.0
	get_tree().root.size = ASPECTS[0]
	_finish()


## Every movement, one after another, each for its own frames.
func _run_moves(id: String, tag: String) -> void:
	_reset_view()
	var m: Motor = _p.motor
	# name, frames, velocity, on floor, sprinting, crouching, sliding, wall running, yaw turn per frame, pitch, left hold
	var moves: Array = [
		["stand", 30, Vector3.ZERO, true, false, false, false, false, 0.0, 0.0, &""],
		["walk", 150, Vector3(0, 0, -4.5), true, false, false, false, false, 0.0, 0.0, &""],
		["sprint", 180, Vector3(0, 0, -7.4), true, true, false, false, false, 0.0, 0.0, &""],
		["sprint at the speed cap", 60, Vector3(0, 0, -20.0), true, true, false, false, false, 0.0, 0.0, &""],
		["crouch walk", 60, Vector3(0, 0, -2.5), true, false, true, false, false, 0.0, 0.0, &""],
		["slide", 90, Vector3(0, 0, -14.0), true, false, true, true, false, 0.0, 0.0, &""],
		["wall run", 90, Vector3(0, 0.5, -9.0), false, false, false, false, true, 0.0, 0.0, &""],
		["wall run, wall on the other side", 90, Vector3(0, 0.5, -9.0), false, false, false, false, true, 0.0, 0.0, &""],
		["jump", 30, Vector3(0, 6.0, -7.0), false, false, false, false, false, 0.0, 0.0, &""],
		["flying fast (pad, warp, rocket jump)", 60, Vector3(10, 8.0, -25.0), false, false, false, false, false, 0.0, 0.0, &""],
		["falling", 60, Vector3(0, -30.0, -5.0), false, false, false, false, false, 0.0, 0.0, &""],
		["hard landing", 40, Vector3(0, 0, -5.0), true, false, false, false, false, 0.0, 0.0, &""],
		["grapple (rope in hand)", 90, Vector3(0, 4.0, -18.0), false, false, false, false, false, 0.0, 0.0, &"rope"],
		["magnet in hand", 60, Vector3(0, 0, -7.4), true, true, false, false, false, 0.0, 0.0, &"magnet"],
		["flick right", 20, Vector3(0, 0, -7.4), true, true, false, false, false, -0.35, 0.0, &""],
		["flick left", 20, Vector3(0, 0, -7.4), true, true, false, false, false, 0.35, 0.0, &""],
		["look up", 20, Vector3(0, 0, -7.4), true, true, false, false, false, 0.0, 1.4, &""],
		["look down", 20, Vector3(0, 0, -7.4), true, true, false, false, false, 0.0, -1.4, &""],
		["circle while sprinting", 60, Vector3(0, 0, -7.4), true, true, false, false, false, 0.12, 0.0, &""],
	]
	for k: int in moves.size():
		var mv: Array = moves[k]
		var name: String = "%s (world %d)" % [mv[0], WORLD_FOVS[k % WORLD_FOVS.size()]]
		_vm.base_fov = GameSettings.vertical_fov(WORLD_FOVS[k % WORLD_FOVS.size()])  # the FOV setting itself is not loaded here
		m.sprinting = mv[4]
		m.crouching = mv[5]
		m.sliding = mv[6]
		m.wallrunning = mv[7]
		m.wall_side = (-1 if String(mv[0]).contains("other side") else 1) if m.wallrunning else 0
		m._on_floor = mv[3]
		_p.velocity = mv[2]
		_vm.set_left_hold(mv[10])
		var pitch_to: float = mv[9]
		for f: int in int(mv[1]):
			_p.input.yaw = wrapf(_p.input.yaw + float(mv[8]), -PI, PI)
			if pitch_to != 0.0:
				_p.input.pitch = lerpf(0.0, pitch_to, minf(float(f + 1) / 6.0, 1.0))
			_p.head._process(DT_FRAME)  # the view leans, and the gun with it
			_vm._process(DT_FRAME)
			_measure(id, "%s, %s frame %d" % [tag, name, f])
		_p.input.pitch = 0.0
	_vm.set_left_hold(&"")


func _reset_view() -> void:
	var m: Motor = _p.motor
	m.sprinting = false
	m.crouching = false
	m.sliding = false
	m.wallrunning = false
	m._on_floor = true
	_p.velocity = Vector3.ZERO
	_p.input.yaw = 0.0
	_p.input.pitch = 0.0
	_w.ads_t = 0.0
	_w.reloading = 0.0
	for i: int in 60:
		_vm._process(DT_FRAME)


func _measure(id: String, where: String) -> void:
	var model := _vm.get_node_or_null(NodePath("Model_" + id)) as Node3D
	if model == null or not model.is_visible_in_tree():
		(_problems[id] as Array).append("hidden: " + where)
		return
	var planes: Array[Plane] = _cam.get_frustum()
	for n: Node in model.find_children("*", "GeometryInstance3D", true, false):
		var gi := n as GeometryInstance3D
		if not gi.is_visible_in_tree():
			continue
		var box: AABB = gi.global_transform * gi.get_aabb().grow(gi.extra_cull_margin)
		for pl: Plane in planes:
			var out: bool = true
			for i: int in 8:
				if not pl.is_point_over(box.get_endpoint(i)):
					out = false
					break
			if out:
				(_problems[id] as Array).append("culled %s: %s" % [gi.name, where])
				break
	var share: float = on_screen(model)
	var w: Array = _worst[id]
	if share < float(w[0]):
		_worst[id] = [share, where]


## How much of the screen the gun (not the hands) covers now, 0..1: each part's outline (the hull of
## its points ahead of the eye, as the Weapon FOV draws them, slide included) cut to the screen.
func on_screen(model: Node3D) -> float:
	var half_v: float = tan(deg_to_rad(GameSettings.weapon_fov) * 0.5)
	var size: Vector2 = _cam.get_viewport().get_visible_rect().size
	var aspect: float = size.x / maxf(size.y, 1.0)
	var shift: Vector2 = ViewModel.view_shift()  # the drawing's slide on screen
	var to_cam: Transform3D = _cam.global_transform.affine_inverse()
	var screen := PackedVector2Array([Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)])
	var area: float = 0.0
	for n: Node in model.find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		if mi.mesh == null or not mi.is_visible_in_tree() or String(mi.name).begins_with("Hand"):
			continue
		var t: Transform3D = to_cam * mi.global_transform
		var pts := PackedVector2Array()
		for v: Vector3 in _verts(mi.mesh):
			var q: Vector3 = t * v
			if q.z < -0.01:
				pts.append(Vector2((q.x / -q.z + shift.x) / (half_v * aspect), (q.y / -q.z + shift.y) / half_v))
		if pts.size() < 3:
			continue
		var hull: PackedVector2Array = Geometry2D.convex_hull(pts)
		for part: PackedVector2Array in Geometry2D.intersect_polygons(hull, screen):
			area += absf(_area(part))
	return area / 4.0


func _area(poly: PackedVector2Array) -> float:
	var a: float = 0.0
	for i: int in poly.size():
		a += poly[i].cross(poly[(i + 1) % poly.size()])
	return a * 0.5


func _verts(mesh: Mesh) -> PackedVector3Array:
	if _vert_cache.has(mesh):
		return _vert_cache[mesh] as PackedVector3Array
	# The part's convex hull points: every extreme any projection of the part can have, so the
	# outline is exact and quick. (It once kept every Nth vertex, about 300 a part; smooth shading
	# welds a curved part's corners, so the stride skipped other points and the outline shrank.)
	var out: PackedVector3Array = mesh.create_convex_shape(true, false).points
	_vert_cache[mesh] = out
	return out
