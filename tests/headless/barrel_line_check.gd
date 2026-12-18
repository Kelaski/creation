extends MoveTestBase
## Held at the hip, your gun points where your shots go: the line its barrel makes on screen, drawn
## out far ahead, meets the crosshair at every Weapon FOV (a tilted hold points past it, and a lower
## Weapon FOV magnifies how far). The level hold also means the aim doesn't wander as the slider moves.
##   tests/tools/run_headless.sh barrel_line_check

const GUNS: Array[String] = ["ar", "shotgun", "sniper", "gl"]
const GUN_FOVS: Array[float] = [36.0, 43.0, 50.0, 58.7]
const MAX_PX: float = 4.0  ## at 1080p

var _cam: Camera3D


func _ready() -> void:
	await _setup(60.0)
	get_tree().root.size = Vector2i(1920, 1080)
	var vm: ViewModel = _p.view_model
	vm.setup(_p, true)
	_cam = _p.head.camera
	for id: String in GUNS:
		_p.weapon.weapon_id = id
		var worst: float = 0.0
		for fov: float in GUN_FOVS:
			GameSettings.weapon_fov = fov
			for i: int in 60:  # bob and sway settle
				vm._process(1.0 / 60.0)
			var off: Vector2 = _points_at(vm.muzzle())
			print("INFO %s %.1f aim %s shift %s tip %s" % [id, fov, off, ViewModel.view_shift(), _tip(vm.muzzle())])
			worst = maxf(worst, off.length())
		_check(worst <= MAX_PX, "%s: the barrel points at the crosshair at every Weapon FOV (worst %.1f px off)" % [id, worst])
	GameSettings.weapon_fov = GameSettings.WEAPON_FOV_DEFAULT
	_finish()


## Where the barrel's line leads on screen, off the middle (pixels; right and up positive): the
## view-model shader's projection (view_model.gdshaderinc) of its direction.
func _points_at(muzzle: Node3D) -> Vector2:
	var dir: Vector3 = _cam.global_transform.basis.inverse() * -muzzle.global_transform.basis.z
	var t: float = tan(deg_to_rad(ViewModel._view_fov) * 0.5)
	return (Vector2(dir.x, dir.y) / -dir.z + ViewModel.view_shift()) / t * 540.0


func _tip(muzzle: Node3D) -> Vector2:
	var p: Vector3 = _cam.global_transform.affine_inverse() * muzzle.global_position
	return (Vector2(p.x, p.y) / -p.z + ViewModel.view_shift()) / tan(deg_to_rad(ViewModel._view_fov) * 0.5) * 540.0
