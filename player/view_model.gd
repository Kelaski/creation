class_name ViewModel
extends Node3D
## Your own gun in first person (WeaponModel), under Head so it follows the view. Shown
## only for the local, living player. At the hip it sits close, low and right with the muzzle
## turned in towards the crosshair (as Counter-Strike); aiming (PlayerWeapon.ads_t) slides it to the
## centre, its sights on the middle of the screen (WeaponModel.ads_position; the HUD hides the
## crosshair then), and zooms the camera by the weapon's `zoom`. A shot kicks it back, a bat swing
## sweeps it across. Reloads, the pump and bolt between shots, the launcher drum's turn and the bat
## twirl are WeaponModel's keyframed tracks, fed here from the weapon's state. The gun sits so close
## its stock runs past the camera, but the player never sees it cut by the near plane: each frame it
## moves out along the view as far as WeaponModel.eye_push says. A scoped gun (the sniper) hides
## itself once aimed and the HUD draws the full-screen scope (scope_active) over the zoomed view.
## Purely visual: it reads rewound state and changes none.

## Render layer the view model is drawn on (20).
const VIEW_LAYER: int = 1 << 19
## Aim share (ads_t, less the reload's pull-out) past which a scoped gun shows the scope.
const SCOPE_ON: float = 0.6

## The hip hold, grip position (WeaponModel.HIP adds each gun's own offset).
@export var hip_position: Vector3 = Vector3(0.2, -0.15, -0.15)
## The hip hold's turn (degrees): the muzzle in towards the crosshair.
@export var hip_rotation: Vector3 = Vector3(3.0, 4.0, 0.0)
@export var ads_position: Vector3 = Vector3(0.0, -0.13, -0.3)
## Metres the gun is thrown back per point of the weapon's `kick`.
@export var kick_back: float = 0.12
## Radians the muzzle flips up per point of `kick`.
@export var kick_pitch: float = 0.35
@export var kick_recover: float = 10.0
## How fast a round-by-round reload's held tilt blends in and out (per second).
@export var hold_speed: float = 4.0
@export var swing_deg: float = 70.0
## Camera field of view (degrees, vertical), as TagRush's default.
@export_range(60.0, 130.0, 1.0) var base_fov: float = 100.0
## Extra degrees while sprinting or sliding, so speed reads on screen.
@export_range(0.0, 20.0, 0.5) var sprint_fov_add: float = 6.0
## How fast the field of view eases to its target (per second).
@export var fov_ease: float = 14.0

var _player: Player
var _local: bool = false
var _weapon: PlayerWeapon
var _camera: Camera3D
var _built: String = ""
var _model: Node3D
var _kick: float = 0.0  ## 0..1+, falls to 0 after a shot
var _since_fire: float = 10.0  ## seconds since your last shot (the pump, bolt and drum spin)
var _drum_base: float = 0.0  ## the launcher drum's angle before the current spin and load turn
var _reloading: bool = false
var _empty: bool = true  ## the reload started with the gun empty (the rifle racks its handle)
var _last_frac: float = -1.0  ## the reload progress last frame (a round-by-round reload wraps)
var _hold: float = 0.0  ## round-by-round reloads' held tilt, 0..1
var _flourish: float = -1.0  ## the bat twirl's progress, -1 when not twirling
var _ads_target: Vector3 = Vector3.ZERO  ## where the gun sits aimed (its sights on the axis)
var _reload_w: float = 0.0  ## 0..1: a reload eases the gun out of the aimed position
var _jolt: float = 0.0  ## the launcher's drum locking home: 1, falling to 0
var _hip_target: Vector3 = Vector3.ZERO  ## this gun's hip position (hip_position, its offset, clear of the eye)
var _hip_rot: Vector3 = Vector3.ZERO  ## this gun's hip turn (radians)
var _scoped: bool = false  ## aimed in with a scoped gun: the gun hidden, the HUD's scope up


func setup(player: Player, local: bool) -> void:
	_player = player
	_local = local
	_weapon = player.weapon
	_camera = player.head.camera
	if local:
		_camera.fov = base_fov
	visible = local
	if local:
		_rebuild()


## The barrel tip of your gun (null if there is none, or this is not your own player).
func muzzle() -> Node3D:
	if _model == null:
		return null
	return _model.get_node_or_null(^"Muzzle") as Node3D


## PlayerEvents.fired on your own player.
func on_fired() -> void:
	_kick = 1.0
	_drum_base += WeaponModel.drum_shot_turn(_cycle())  # keep where the last turn got to
	_since_fire = 0.0


func _process(delta: float) -> void:
	if not _local or _weapon == null:
		return
	visible = _player.life.alive
	if _weapon.weapon_id != _built:
		_rebuild()
	var w: WeaponStats = _weapon.stats()
	_reload_w = move_toward(_reload_w, 1.0 if _weapon.reloading > 0.0 else 0.0, 6.0 * delta)
	var ads: float = _weapon.ads_t * (1.0 - _reload_w)  # no aiming down the sights mid-reload
	_kick = move_toward(_kick, 0.0, kick_recover * delta)
	var kick: float = w.kick if w != null else 0.0
	var pos: Vector3 = _hip_target.lerp(_ads_target, ads)
	pos.z += _kick * kick * kick_back * lerpf(1.0, 0.5, ads)
	var rot: Vector3 = _hip_rot * (1.0 - ads) + Vector3(_kick * kick * kick_pitch, 0.0, 0.0)
	if _built == "bat":
		rot.y = -deg_to_rad(swing_deg) * _weapon.swing_t
		rot.x -= 0.5 * _weapon.swing_t
	var off: Array = _animate(delta)
	_jolt = move_toward(_jolt, 0.0, 6.0 * delta)
	position = pos + (off[0] as Vector3) + Vector3(0.0, 0.01 * _jolt, 0.0)
	rotation = rot + (off[1] as Vector3) + Vector3(0.1 * _jolt, 0.0, 0.0)
	_scoped = _model != null and WeaponModel.has_scope(_model) and ads > SCOPE_ON and _player.life.alive
	if _model != null:
		_model.visible = not _scoped
	_keep_clear()  # after the scope hides or shows the gun, so the frame it comes back is checked too
	_camera.fov = lerpf(_camera.fov, target_fov(), clampf(fov_ease * delta, 0.0, 1.0))


## Runs the weapon's animations one frame on: returns the gun's offset [position, rotation].
func _animate(delta: float) -> Array:
	_since_fire += delta
	var reloading: bool = _weapon.reloading > 0.0
	if reloading and not _reloading:
		_empty = _weapon.ammo == 0
	var rt: float = _weapon.reload_duration() if reloading else 0.0
	var frac: float = clampf(1.0 - _weapon.reloading / rt, 0.0, 1.0) if rt > 0.0 else -1.0
	# A launcher round that went in (its reload wrapped to the next round, or ended) leaves its
	# chamber turn behind.
	if _built == "gl" and _last_frac >= 0.72 and (frac < 0.0 or frac < _last_frac - 0.5):
		_drum_base += WeaponModel.DRUM_STEP
	_reloading = reloading
	_last_frac = frac
	var was_held: float = _hold
	_hold = move_toward(_hold, 1.0 if reloading else 0.0, hold_speed * delta)
	if _built == "gl" and was_held > 0.0 and _hold == 0.0:
		_jolt = 1.0  # the drum swung home and locks
	# The bat never reloads: Reload twirls it (this script only shows; nothing is sent).
	if _built == "bat" and _flourish < 0.0 and _player.life.alive and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED 			and not PlayerInput.menu_open and Input.is_action_just_pressed(&"reload"):
		_flourish = 0.0
	if _flourish >= 0.0:
		_flourish += delta / WeaponModel.FLOURISH_TIME
		if _flourish >= 1.0 or _built != "bat":
			_flourish = -1.0
	return WeaponModel.pose(_model, _built, {
		"cycle": _cycle(),
		"reload": frac,
		"empty": _empty,
		"full": _weapon.reload_full,
		"hold": _hold,
		"drum": _drum_base + WeaponModel.drum_shot_turn(_cycle()) + WeaponModel.drum_load_turn(frac),
		"flourish": _flourish,
	})


## Time since your last shot over the time between shots (1 or more: ready again).
func _cycle() -> float:
	var interval: float = _weapon.shot_interval() if _weapon.stats() != null else 1.0
	return _since_fire / maxf(interval, 0.01)


## The field of view the camera eases towards now (as TagRush): base_fov, widened while sprinting
## or sliding, then zoomed by the weapon's `zoom` as you aim (a true zoom: tan of the half-angle).
func target_fov() -> float:
	var m: Motor = _player.motor
	var fov: float = (GameSettings.fov if GameSettings.loaded else base_fov) + (sprint_fov_add if m.sprinting or m.sliding else 0.0)
	var w: WeaponStats = _weapon.stats() if _weapon != null else null
	var zoom: float = w.zoom if w != null else 1.0
	var zf: float = lerpf(1.0, maxf(zoom, 0.01), _weapon.ads_t if _weapon != null else 0.0)
	return rad_to_deg(2.0 * atan(tan(deg_to_rad(fov) * 0.5) / zf))


func _rebuild() -> void:
	if _model != null:
		remove_child(_model)
		_model.free()
	_built = _weapon.weapon_id
	_model = WeaponModel.build(_built)
	add_child(_model)
	_set_layer(_model)
	_ads_target = WeaponModel.ads_position(_model, ads_position)
	var hip: Array = WeaponModel.HIP.get(_built, [Vector3.ZERO, Vector3.ZERO]) as Array
	_hip_rot = (hip_rotation + (hip[1] as Vector3)) * (PI / 180.0)
	_hip_target = hip_position + (hip[0] as Vector3)


## Your gun on VIEW_LAYER only.
func _set_layer(n: Node) -> void:
	if n is VisualInstance3D:
		(n as VisualInstance3D).layers = VIEW_LAYER
	for c: Node in n.get_children():
		_set_layer(c)


## Moves the gun out along the view until no part of it, as posed this frame, shows cut by the
## camera's near plane (a kick, a reload's swing, the bolt pulled back, the bat twirl).
func _keep_clear() -> void:
	if _model == null or _camera == null or not _model.visible:
		return
	var size: Vector2 = _camera.get_viewport().get_visible_rect().size
	var aspect: float = size.x / maxf(size.y, 1.0)
	var to_cam: Transform3D = _camera.transform.affine_inverse() * transform * _model.transform
	var push: float = WeaponModel.eye_push(_model, to_cam, _camera.near, tan(deg_to_rad(_camera.fov) * 0.5), aspect)
	if push > 0.0:
		position -= _camera.transform.basis.z * push


## Aimed in with a scoped gun: the gun is hidden and the HUD draws the scope.
func scope_active() -> bool:
	return _scoped
