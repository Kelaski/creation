extends MoveTestBase
## Your shotgun in first person while it reloads: you see each shell and the hand that feeds it go
## into the gun uncovered (shell by shell and from empty), and the muzzle points down, out of the way.

## Share of the half-screen a thing's middle must be within to count as seen.
const MARGIN: float = 0.92
const ASPECT: float = 16.0 / 9.0


func _ready() -> void:
	await _setup(60.0)
	await _place(Vector3(0.0, 1.0, 0.0))
	var vm: ViewModel = _p.view_model
	vm.setup(_p, true)
	vm.set_process(false)  # posed by hand, one moment at a time
	_p.weapon.weapon_id = "shotgun"
	vm._process(0.0)
	for t: float in [0.06, 0.15, 0.25]:
		_moment(vm, t, false)
	for k: int in 5:  # each of the five shells the empty reload shows
		for t: float in [0.06, 0.1]:
			_moment(vm, t + 0.15 * k, true)
	_finish()


func _moment(vm: ViewModel, t: float, full: bool) -> void:
	var w: PlayerWeapon = _p.weapon
	w.ammo = 0 if full else 1
	w.reload_full = full
	w.reloading = w.reload_duration() * (1.0 - t)
	vm._reloading = true
	vm._hold = 1.0
	for i: int in 6:  # the hand's reach settles; a 0 delta leaves the pose where it is
		vm._hands.update(vm._animate(0.0)[2] as Dictionary, 0.05)
	vm._process(0.0)
	var what: String = "%s reload at %.2f" % ["empty" if full else "shell", t]
	var shell := vm._model.get_node(^"Shell") as Node3D
	_check(shell.visible and _on_screen(shell.global_position), what + ": the shell going in is on screen " + _at(shell.global_position))
	var hand: Vector3 = vm._hands.node(&"L").global_position
	_check(_on_screen(hand), what + ": the hand feeding it is on screen " + _at(hand))
	# The ball hand holds the shell from below: it must not sit in front of it.
	var a: Vector3 = _share(shell.global_position)
	var b: Vector3 = _share(hand)
	var radius: float = ViewHands.RADIUS / (b.z * tan(deg_to_rad(GameSettings.weapon_fov) * 0.5))
	var apart: float = Vector2((a.x - b.x) * ASPECT, a.y - b.y).length()
	_check(apart > radius * 1.25, what + ": the hand does not cover the shell (%.2f apart, hand %.2f)" % [apart, radius])
	var cam: Transform3D = _p.head.camera.global_transform.affine_inverse()
	var dir: Vector3 = cam * vm.muzzle().global_position - cam * vm._model.global_position
	var pitch: float = rad_to_deg(atan2(dir.y, Vector2(dir.x, dir.z).length()))
	_check(pitch < -4.0, what + ": the muzzle points down (%.0f degrees)" % pitch)


## Where a point of the gun shows, as shares of the half-screen (1 is the edge).
func _share(world: Vector3) -> Vector3:
	var p: Vector3 = _p.head.camera.global_transform.affine_inverse() * world
	var half_v: float = tan(deg_to_rad(GameSettings.weapon_fov) * 0.5)
	var d: float = -p.z
	if d <= 0.02:
		return Vector3(INF, INF, d)
	var shift: Vector2 = ViewModel.view_shift()
	return Vector3((p.x / d + shift.x) / (half_v * ASPECT), (p.y / d + shift.y) / half_v, d)


func _on_screen(world: Vector3) -> bool:
	var s: Vector3 = _share(world)
	return absf(s.x) < MARGIN and absf(s.y) < MARGIN


func _at(world: Vector3) -> String:
	var s: Vector3 = _share(world)
	return "(x %.2f, y %.2f of the half-screen)" % [s.x, s.y]
