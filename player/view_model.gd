class_name ViewModel
extends Node3D
## Your own gun in first person (WeaponModel), under Head so it follows the view. Shown
## only for the local, living player. Aiming (PlayerWeapon.ads_t) slides it to the centre and zooms
## the camera by the weapon's `zoom`; a shot kicks it back, a bat swing sweeps it across, a reload
## dips it; its moving parts (pump, bolt, magazine, drum) work. Purely visual: it reads rewound state and changes none.

@export var hip_position: Vector3 = Vector3(0.22, -0.2, -0.4)
@export var ads_position: Vector3 = Vector3(0.0, -0.13, -0.3)
## Metres the gun is thrown back per point of the weapon's `kick`.
@export var kick_back: float = 0.12
## Radians the muzzle flips up per point of `kick`.
@export var kick_pitch: float = 0.35
@export var kick_recover: float = 10.0
@export var reload_dip: float = 0.15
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
var _since_fire: float = 10.0  ## seconds since your last shot (the pump and bolt cycle)
var _drum_target: float = 0.0  ## launcher drum: one chamber (60 degrees) further per shot
var _drum_angle: float = 0.0
## How fast the launcher's drum turns to the next chamber (radians per second).
const DRUM_SPEED: float = 9.0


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
	_since_fire = 0.0
	_drum_target += TAU / 6.0


func _process(delta: float) -> void:
	if not _local or _weapon == null:
		return
	visible = _player.life.alive
	if _weapon.weapon_id != _built:
		_rebuild()
	var w: WeaponStats = _weapon.stats()
	var ads: float = _weapon.ads_t
	_kick = move_toward(_kick, 0.0, kick_recover * delta)
	var kick: float = w.kick if w != null else 0.0
	var pos: Vector3 = hip_position.lerp(ads_position, ads)
	pos.z += _kick * kick * kick_back * lerpf(1.0, 0.5, ads)
	var rot: Vector3 = Vector3(_kick * kick * kick_pitch, 0.0, 0.0)
	if _weapon.reloading > 0.0:
		pos.y -= reload_dip
		rot.x -= 0.4
	if _built == "bat":
		rot.y = -deg_to_rad(swing_deg) * _weapon.swing_t
		rot.x -= 0.5 * _weapon.swing_t
	position = pos
	rotation = rot
	_since_fire += delta
	_drum_angle = move_toward(_drum_angle, _drum_target, DRUM_SPEED * delta)
	var rt: float = _weapon.reload_time() if _weapon.reloading > 0.0 else 0.0
	var reload_frac: float = clampf(1.0 - _weapon.reloading / rt, 0.0, 1.0) if rt > 0.0 else -1.0
	WeaponModel.pose(_model, _built, _since_fire, reload_frac, _drum_angle)
	_camera.fov = lerpf(_camera.fov, target_fov(), clampf(fov_ease * delta, 0.0, 1.0))


## The field of view the camera eases towards now (as TagRush): base_fov, widened while sprinting
## or sliding, then zoomed by the weapon's `zoom` as you aim (a true zoom: tan of the half-angle).
func target_fov() -> float:
	var m: Motor = _player.motor
	var fov: float = (GameSettings.fov if GameSettings.loaded else base_fov) + (sprint_fov_add if m.sprinting or m.sliding else 0.0)
	var w: WeaponStats = _weapon.stats() if _weapon != null else null
	var zf: float = lerpf(1.0, maxf(w.zoom if w != null else 1.0, 0.01), _weapon.ads_t if _weapon != null else 0.0)
	return rad_to_deg(2.0 * atan(tan(deg_to_rad(fov) * 0.5) / zf))


func _rebuild() -> void:
	if _model != null:
		remove_child(_model)
		_model.free()
	_built = _weapon.weapon_id
	_model = WeaponModel.build(_built)
	add_child(_model)
