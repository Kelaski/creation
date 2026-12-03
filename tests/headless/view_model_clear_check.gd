extends MoveTestBase
## No gun is ever seen cut by the camera's near plane: for every weapon, at the hip and aimed, through
## every reload, pump, bolt, drum, kick, swing and twirl moment, no triangle of the view model reaches
## into the 1 cm just beyond the near plane inside the view (a gun may run past the camera only where
## it cannot be seen). Run at 100 deg, 106 (sprinting) and the widest setting plus sprint, on 16:9 and
## 21:9 screens. Also: at the hip each gun sits close, low and right (as Counter-Strike) with only a
## sliver of its stock showing, its muzzle turned in towards the crosshair.
##   tests/tools/run_headless.sh view_model_clear_check

const IDS: Array[String] = ["ar", "shotgun", "sniper", "gl", "bat"]
const STEPS: int = 12
const CLEAR: float = 0.01  ## m beyond the near plane no visible triangle may reach
const FOVS: Array[float] = [100.0, 106.0, GameSettings.FOV_MAX + 6.0]
const ASPECTS: Array[Vector2i] = [Vector2i(1920, 1080), Vector2i(2560, 1080)]

var _vm: ViewModel
var _w: PlayerWeapon
var _cam: Camera3D
var _hits: int = 0
var _where: String = ""


func _ready() -> void:
	await _setup(170.0)
	_vm = _p.view_model
	_vm.setup(_p, true)
	_w = _p.weapon
	_cam = _p.head.camera
	for size: Vector2i in ASPECTS:
		get_tree().root.size = size
		await get_tree().process_frame
		var got: Vector2 = _cam.get_viewport().get_visible_rect().size
		_check(absf(got.x / got.y - float(size.x) / size.y) < 0.01, "the screen is %dx%d (%.2f)" % [size.x, size.y, got.x / got.y])
		for fov: float in FOVS:
			for id: String in IDS:
				_equip(id, fov)
				if fov == 100.0 and size.x == 1920:
					_hip_hold(id)
				_hits = 0
				_sweep(id, fov)
				_check(_hits == 0, "%s at %.0f deg, %dx%d: never seen cut by the near plane (%d poses, e.g. %s)" % [id, fov, size.x, size.y, _hits, _where])
	_finish()


func _equip(id: String, fov: float) -> void:
	_w.weapon_id = id
	_w.ads_t = 0.0
	_vm._process(0.0)  # rebuilds for the weapon
	_cam.fov = fov


## At the hip (as Counter-Strike): the grip low right, close, only a sliver of the stock in view and
## the muzzle turned in towards the crosshair.
func _hip_hold(id: String) -> void:
	_pose_state(0.0, -1.0, true, 0.0, 10.0, 0.0)
	var half_v: float = tan(deg_to_rad(_cam.fov) * 0.5)
	var size: Vector2 = _cam.get_viewport().get_visible_rect().size
	var half_h: float = half_v * size.x / size.y
	var grip: Vector3 = _to_cam(_vm.global_position)
	var gx: float = grip.x / (-grip.z * half_h)  # share of the half-width right of centre
	var gy: float = grip.y / (-grip.z * half_v)  # share of the half-height above centre
	_check(gx > 0.6 and gx < 0.9 and gy < -0.6 and gy > -0.9, "%s: at the hip the grip sits low right (%.2f across, %.2f down; %.2f m out)" % [id, gx, -gy, -grip.z])
	if id == "bat":
		return
	var m: Vector3 = _to_cam(_vm.muzzle().global_position)
	var mx: float = m.x / (-m.z * half_h)
	_check(mx < gx - 0.2 and mx > 0.0, "%s: the muzzle turns in towards the crosshair (%.2f across, grip %.2f)" % [id, mx, gx])
	# The stock: everything behind the grip. Only a sliver of it may be in view.
	var body := _vm.get_node(NodePath("Model_%s/Body" % id)) as MeshInstance3D
	var to_cam: Transform3D = _cam.global_transform.affine_inverse() * body.global_transform
	var behind: int = 0
	var seen: int = 0
	for v: Vector3 in _verts(body.mesh):
		if v.z < 0.04:
			continue
		behind += 1
		var p: Vector3 = to_cam * v
		if p.z < -_cam.near and absf(p.x) <= -p.z * half_h and absf(p.y) <= -p.z * half_v:
			seen += 1
	var share: float = float(seen) / maxf(behind, 1)
	_check(share < 0.3, "%s: only a sliver of the stock shows at the hip (%.0f%% of it in view)" % [id, share * 100.0])


## Every pose this weapon can take, hip and aimed.
func _sweep(id: String, fov: float) -> void:
	for ads: float in [0.0, 0.5, 1.0]:
		var rel: String = "ads %.1f" % ads
		for k: int in STEPS + 1:  # between shots: pump, bolt, drum turn, kick
			var f: float = float(k) / STEPS
			_pose_state(ads, -1.0, true, 0.0, f * _interval(), 1.0 - f, fov)
			_measure("%s cycle %.2f" % [rel, f])
		if id == "bat":
			for k: int in STEPS + 1:
				_pose_state(ads, -1.0, true, 0.0, 10.0, 0.0, fov)
				_vm._flourish = float(k) / STEPS - 0.001
				_w.swing_t = float(k) / STEPS
				_vm._process(0.0)
				_measure("%s twirl/swing %.2f" % [rel, float(k) / STEPS])
			_vm._flourish = -1.0
			_w.swing_t = 0.0
			continue
		for empty: bool in [true, false]:
			for k: int in STEPS + 1:
				var f: float = float(k) / STEPS
				_pose_state(ads, f, empty, 1.0, 10.0, 0.0, fov)
				_measure("%s reload %.2f%s" % [rel, f, " empty" if empty else ""])
				_pose_state(ads, f, empty, 1.0, 10.0, 1.0, fov)
				_measure("%s reload %.2f kicked" % [rel, f])
	_w.reloading = 0.0
	_w.reload_full = false


## Sets the weapon's state and runs one ViewModel frame (no time passes). An empty shotgun reload is
## the full one.
func _pose_state(ads: float, reload_frac: float, empty: bool, hold: float, since_fire: float, kick: float, fov: float = -1.0) -> void:
	_w.ads_t = ads
	_w.reload_full = reload_frac >= 0.0 and empty and _w.stats().empty_reload_rounds > 0.0 and _w.stats().reload_per_round > 0.0
	var rt: float = _w.reload_duration()
	_w.reloading = maxf(rt * (1.0 - reload_frac), 0.0001) if reload_frac >= 0.0 else 0.0
	_vm._reloading = reload_frac >= 0.0
	_vm._empty = empty
	_vm._last_frac = reload_frac
	_vm._hold = hold if reload_frac >= 0.0 else 0.0
	_vm._reload_w = 1.0 if reload_frac >= 0.0 else 0.0
	_vm._since_fire = since_fire
	_vm._kick = kick
	if fov > 0.0:
		_cam.fov = fov
	_vm.fov_ease = 0.0  # hold the camera at the field of view under test
	_vm._process(0.0)


func _interval() -> float:
	return _w.shot_interval() if _w.stats() != null else 1.0


func _to_cam(p: Vector3) -> Vector3:
	return _cam.global_transform.affine_inverse() * p


## Every triangle of the shown gun this frame, against the slab just beyond the near plane in view.
func _measure(what: String) -> void:
	var model := _vm.get_node_or_null(NodePath("Model_" + _w.weapon_id)) as Node3D
	if model == null or not model.visible:
		return
	var half_v: float = tan(deg_to_rad(_cam.fov) * 0.5)
	var size: Vector2 = _cam.get_viewport().get_visible_rect().size
	var near: float = _cam.near
	var h: float = (near + CLEAR) * half_v
	var w: float = h * size.x / size.y
	var to_cam: Transform3D = _cam.global_transform.affine_inverse()
	for part: Node in model.get_children():
		var mi := part as MeshInstance3D
		if mi == null or mi.mesh == null or not mi.visible:
			continue
		var tris: PackedVector3Array = (to_cam * mi.global_transform) * _tris(mi.mesh)
		for i: int in range(0, tris.size(), 3):
			var a: Vector3 = tris[i]
			var b: Vector3 = tris[i + 1]
			var c: Vector3 = tris[i + 2]
			if a.z < -(near + CLEAR) and b.z < -(near + CLEAR) and c.z < -(near + CLEAR):
				continue
			if WeaponModel.tri_in_slab(a, b, c, -(near + CLEAR), -near, w, h):
				_hits += 1
				_where = "%s, %s triangle at %s" % [what, mi.name, a]
				return


var _tri_cache: Dictionary = {}


func _tris(mesh: Mesh) -> PackedVector3Array:
	if _tri_cache.has(mesh):
		return _tri_cache[mesh] as PackedVector3Array
	var out := PackedVector3Array()
	for s: int in mesh.get_surface_count():
		var arr: Array = mesh.surface_get_arrays(s)
		var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
		var idx: PackedInt32Array = arr[Mesh.ARRAY_INDEX] if arr[Mesh.ARRAY_INDEX] != null else PackedInt32Array()
		if idx.is_empty():
			out.append_array(v)
		else:
			for i: int in idx:
				out.append(v[i])
	_tri_cache[mesh] = out
	return out


func _verts(mesh: Mesh) -> PackedVector3Array:
	var out := PackedVector3Array()
	for s: int in mesh.get_surface_count():
		out.append_array(mesh.surface_get_arrays(s)[Mesh.ARRAY_VERTEX] as PackedVector3Array)
	return out
