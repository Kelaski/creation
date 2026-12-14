extends MoveTestBase
## Your own hitscan tracers, as the screen shows them, during a held AR spray at a wide camera FOV
## (120) and a low Weapon FOV (60), the recoil pattern turning the view every shot:
##   - the frame a tracer first shows, its tail sits on the barrel tip as the gun is drawn there
##     (no gap between the gun and its streak);
##   - each later frame's streak starts where the last one ended or behind it (no hole along the
##     path, however far it flies in a frame);
##   - it flies hitscan-quick, 1000 m/s or more.
## The screen is read at the start of each frame, after the last frame's tweens: what was drawn.
##   godot --headless --path . res://tests/headless/tracer_barrel_check.tscn

const SHOTS: int = 12
const SEAM_PX: float = 3.0  ## the most a first frame's tail may sit off the drawn barrel tip

var _combat: Combat
var _fx: Effects
var _cam: Camera3D
## tracer instance id -> [frames seen, where its head was drawn last frame]
var _seen: Dictionary = {}
var _worst_seam: float = 0.0
var _gaps: int = 0
var _first_frames: int = 0


func _ready() -> void:
	await _setup(60.0)
	_combat = Combat.new()
	_combat.name = "Combat"
	add_child(_combat)
	_p.input.set_multiplayer_authority(1)
	_combat.register(_p)
	_fx = Effects.new()
	_fx.name = "Effects"
	_fx.combat = _combat
	add_child(_fx)
	_p.head.setup(_p, true)
	_p.view_model.setup(_p, true)
	_p.view_model.base_fov = 120.0
	GameSettings.weapon_fov = GameSettings.WEAPON_FOV_MIN
	await _place(Vector3(50, 0.05, 80))
	_p.weapon.weapon_id = "ar"
	for i: int in 90:  # the camera eases to 120 and the gun is built at the Weapon FOV
		await get_tree().process_frame
	_cam = _p.head.camera
	_check(absf(_cam.fov - 120.0) < 0.5, "the camera is at 120 deg (%.1f)" % _cam.fov)
	for s: int in SHOTS:
		_p.input.yaw += 0.01  # the mouse turns a little too
		_p.weapon.shot_count += 1
		_p.weapon.last_shot_tick = 100 + s * 12
		for f: int in 5:  # about the AR's fire rate at 60 fps
			await get_tree().process_frame
			_read_screen()
	for f: int in 30:
		await get_tree().process_frame
		_read_screen()
	_check(_first_frames >= SHOTS, "every shot's tracer showed (%d of %d)" % [_first_frames, SHOTS])
	_check(_worst_seam <= SEAM_PX, "a tracer's first frame starts on the barrel tip as drawn (worst %.1f px off)" % _worst_seam)
	_check(_gaps == 0, "a tracer leaves no hole along its path from one frame to the next (%d gaps)" % _gaps)
	var slowest: float = INF
	for id: int in _seen:
		var s: Array = _seen[id]
		if int(s[0]) >= 3:
			slowest = minf(slowest, (s[2] as Vector3).distance_to(s[1] as Vector3) / ((int(s[0]) - 1) / 60.0))
	_check(slowest >= 1000.0 and slowest < INF, "tracers are hitscan-quick, 1000 m/s or more (slowest %.0f m/s)" % slowest)
	_check(get_tree().get_nodes_in_group(&"fx_tracer").is_empty(), "no tracer is left once the spray ends")
	GameSettings.weapon_fov = GameSettings.WEAPON_FOV_DEFAULT
	_finish()


## Where your gun's point `world` is drawn: the view-model shader's projection (view_model.gdshaderinc),
## the Weapon FOV and the slide, worked out here on its own.
func _drawn(world: Vector3) -> Vector2:
	var p: Vector3 = _cam.global_transform.affine_inverse() * world
	var d: float = -p.z
	var size: Vector2 = get_viewport().get_visible_rect().size
	var t: float = tan(deg_to_rad(ViewModel._view_fov) * 0.5)
	var shift: Vector2 = ViewModel.view_shift()
	var ndc := Vector2((p.x / d + shift.x) / (t * size.x / size.y), (p.y / d + shift.y) / t)
	return Vector2((ndc.x + 1.0) * 0.5 * size.x, (1.0 - ndc.y) * 0.5 * size.y)


func _read_screen() -> void:
	var muzzle: Node3D = _p.view_model.muzzle()
	for n: Node in get_tree().get_nodes_in_group(&"fx_tracer"):
		var tr := n as MeshInstance3D
		if tr == null or not tr.visible or tr.is_queued_for_deletion():
			continue
		var z: Vector3 = tr.global_transform.basis.z * 0.5
		var tail: Vector3 = tr.global_position + z
		var head: Vector3 = tr.global_position - z
		var dir: Vector3 = (head - tail).normalized()
		var id: int = tr.get_instance_id()
		if not _seen.has(id):
			_first_frames += 1
			_seen[id] = [1, head, tail]
			if muzzle != null:
				_worst_seam = maxf(_worst_seam, _cam.unproject_position(tail).distance_to(_drawn(muzzle.global_position)))
			continue
		var s: Array = _seen[id]
		s[0] = int(s[0]) + 1
		if (tail - (s[1] as Vector3)).dot(dir) > 0.05:  # this frame's tail is past where the last head got to
			_gaps += 1
		s[1] = head
