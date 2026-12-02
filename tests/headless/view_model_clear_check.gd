extends MoveTestBase
## No gun ever reaches into the camera: for every weapon, at the hip and aimed, through every
## reload, pump, bolt, drum, kick, swing and twirl moment, every vertex of the view model sits more
## than the camera's near plane + 1 cm in front of the eye. Also: at the hip each gun sits close
## and low right (as Counter-Strike), its muzzle turned in towards the crosshair.
##   tests/tools/run_headless.sh view_model_clear_check

const IDS: Array[String] = ["ar", "shotgun", "sniper", "gl", "bat"]
const STEPS: int = 20

var _vm: ViewModel
var _w: PlayerWeapon
var _cam: Camera3D
var _worst: float = -INF  ## the nearest any vertex came (camera-space z; must stay below -(near + 0.01))
var _where: String = ""


func _ready() -> void:
	await _setup(120.0)
	_vm = _p.view_model
	_vm.setup(_p, true)
	_w = _p.weapon
	_cam = _p.head.camera
	for id: String in IDS:
		_w.weapon_id = id
		_w.ads_t = 0.0
		_vm._process(0.0)  # rebuilds for the weapon
		_hip_hold(id)
		_worst = -INF
		_sweep(id)
		var limit: float = -(_cam.near + 0.01)
		_check(_worst < limit, "%s: every vertex stays %.0f cm+ in front of the eye in every pose (nearest z %.3f at %s)" % [id, (_cam.near + 0.01) * 100.0, _worst, _where])
	_finish()


## At the hip (as Counter-Strike): the grip low and right on screen and close (under half a metre,
## as near as the stock allows), the muzzle turned in nearer the crosshair than the grip.
func _hip_hold(id: String) -> void:
	_pose_state(0.0, -1.0, true, 0.0, 10.0, 0.0)
	var m: Vector3 = _to_cam(_vm.muzzle().global_position)
	var grip: Vector3 = _to_cam(_vm.global_position)
	var half: float = tan(deg_to_rad(_cam.fov) * 0.5)  # screen half-height at 1 m
	var gx: float = grip.x / (-grip.z * half)  # screen position, in half-heights from the centre
	var gy: float = grip.y / (-grip.z * half)
	_check(gx > 0.3 and gy < -0.3 and grip.z > -0.5, "%s: at the hip the grip sits low right and close (screen %.2f, %.2f; %.2f m out)" % [id, gx, gy, -grip.z])
	if id != "bat":
		var mx: float = m.x / (-m.z * half)
		_check(mx < gx - 0.1 and mx > 0.0, "%s: the muzzle turns in towards the crosshair (screen x %.2f, grip %.2f)" % [id, mx, gx])


## Every pose this weapon can take, hip and aimed.
func _sweep(id: String) -> void:
	for ads: float in [0.0, 0.5, 1.0]:
		var rel: String = "ads %.1f" % ads
		for k: int in STEPS + 1:  # between shots: pump, bolt, drum snap, kick
			var f: float = float(k) / STEPS
			_pose_state(ads, -1.0, true, 0.0, f * _interval(), 1.0 - f)
			_measure("%s cycle %.2f" % [rel, f])
		if id == "bat":
			for k: int in STEPS + 1:
				_pose_state(ads, -1.0, true, 0.0, 10.0, 0.0)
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
				_pose_state(ads, f, empty, 1.0, 10.0, 0.0)
				_measure("%s reload %.2f%s" % [rel, f, " empty" if empty else ""])
				_pose_state(ads, f, empty, 1.0, 10.0, 1.0)
				_measure("%s reload %.2f kicked" % [rel, f])
	_w.reloading = 0.0


## Sets the weapon's state and runs one ViewModel frame (no time passes).
func _pose_state(ads: float, reload_frac: float, empty: bool, hold: float, since_fire: float, kick: float) -> void:
	_w.ads_t = ads
	var rt: float = _w.reload_time()
	_w.reloading = rt * (1.0 - reload_frac) if reload_frac >= 0.0 else 0.0
	if reload_frac >= 0.0 and _w.reloading <= 0.0:
		_w.reloading = 0.0001
	_vm._reloading = reload_frac >= 0.0
	_vm._empty = empty
	_vm._last_frac = reload_frac
	_vm._hold = hold if reload_frac >= 0.0 else 0.0
	_vm._reload_w = 1.0 if reload_frac >= 0.0 else 0.0
	_vm._since_fire = since_fire
	_vm._kick = kick
	_vm._process(0.0)


func _interval() -> float:
	return _w.shot_interval() if _w.stats() != null else 1.0


func _to_cam(p: Vector3) -> Vector3:
	return _cam.global_transform.affine_inverse() * p


## The nearest vertex of the shown gun this frame.
func _measure(what: String) -> void:
	var model := _vm.get_node_or_null(NodePath("Model_" + _w.weapon_id)) as Node3D
	if model == null or not model.visible:
		return
	var to_cam: Transform3D = _cam.global_transform.affine_inverse()
	for part: Node in model.get_children():
		var mi := part as MeshInstance3D
		if mi == null or mi.mesh == null or not mi.visible:
			continue
		var xf: Transform3D = to_cam * mi.global_transform
		for i: int in mi.mesh.get_surface_count():
			for v: Vector3 in mi.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX] as PackedVector3Array:
				var z: float = (xf * v).z
				if z > _worst:
					_worst = z
					_where = what
