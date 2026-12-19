class_name ViewModel
extends Node3D
## Your own gun in first person (WeaponModel), under Head so it follows the view. Shown
## only for the local, living player. At the hip it is held out low and right, the muzzle just under the
## crosshair (WeaponModel.HIP), and lowered while you sprint on the ground (WeaponModel.LOWERED); aiming (PlayerWeapon.ads_t) brings
## its sights up to the eye, on the middle of the screen (WeaponModel.ads_position; the HUD hides the
## crosshair then), and zooms the camera by the weapon's `zoom`. A shot kicks it back, a bat swing
## brings the raised bat down across. Reloads, the pump and bolt between shots, the launcher drum's
## turn and the bat twirl are WeaponModel's keyframed tracks, fed here from the weapon's state. On
## top: a small bob with your steps, a dip when you land and a lift when you jump, and a sway that
## trails your look (all much smaller aimed, none scoped).
##
## The gun draws with its own depth range (view_model.gdshader on every surface): the near plane
## never cuts it and it draws over the world, so it never sinks into a wall and never has to move
## away from the eye; its distance from the eye stays the same whatever you do. A scoped gun (the
## sniper) hides itself once aimed and the HUD draws the full-screen scope (scope_active) over the
## zoomed view. Purely visual: it reads rewound state and changes none.

signal beat(sound: String)  ## a moment of the gun's handling that is heard (WeaponModel.BEATS)

## Render layer the view model is drawn on (20).
const VIEW_LAYER: int = 1 << 19
## The push that starts the jolt, times the spring's own rate, for a peak of about 1.
const JOLT_PUSH: float = 2.0
## How far out (share of the half-screen) the gun's middle may show before the whole drawing slides
## in (_update_shift): 1, the screen's edge.
const FRAMING_LIMIT: float = 1.0
## Meters every view-model surface's culling box is grown by. The gun is drawn at the Weapon FOV
## and past the near plane (view_model.gdshader), but Godot culls it against the camera's own FOV
## and near plane, so a narrow world FOV with a wide Weapon FOV (or a part nearer than the near
## plane) left pieces culled that should show. Grown this far, every box holds the eye, so nothing
## of the gun is ever culled; it is only a handful of small meshes.
const CULL_MARGIN: float = 16.0
## Aim share (ads_t, less the reload's pull-out) past which a scoped gun shows the scope.
const ASIDE_RATE: float = 14.0  ## per second, how fast the gun eases to RELOAD_ASIDE and back
const CATCH_RATE: float = 22.0  ## per second: a punch takes over from where a reload had the gun
const AWAY_TIME: float = 0.22  ## s to or from WeaponModel.RELOAD_AWAY
const SCOPE_ON: float = 0.6
const SHADER: Shader = preload("res://player/view_model.gdshader")
## A red dot sight's lens ("Lens" part): tinted glass with the collimated dot (2026-12-10-ak-red-dot.md).
const LENS_SHADER: Shader = preload("res://player/view_lens.gdshader")
const TRAIL_SHADER: Shader = preload("res://player/view_trail.gdshader")
## The left hand's ability holds (docs/decisions/2026-12-04-ability-models.md): where it goes in your
## view (the head's frame, so the same whatever you hold) instead of its grip, and the AbilityModel
## prop it carries ("" none). The rope starts at the hand (AbilityVisuals); the magnet hangs from it.
const LEFT_HOLDS: Dictionary = {
	&"rope": [Vector3(-0.2, -0.08, -0.54), ""],
	&"magnet": [Vector3(-0.18, -0.085, -0.55), "magnet"],
}
## The held magnet: its scale, and how it sits in your view (the bend in the palm, poles tipped up
## and forward so the U shows), kept so whatever the gun is doing.
const MAGNET_SCALE: float = 0.55
const MAGNET_ON_HAND: Vector3 = Vector3(0.0, 0.02, -0.02)
const MAGNET_TURN_DEG: Vector3 = Vector3(55.0, 0.0, 20.0)

@export var ads_position: Vector3 = Vector3(0.0, -0.13, -0.3)
## Meters the gun is thrown back per point of the weapon's `kick`, and at most.
@export var kick_back: float = 0.012
@export var kick_back_max: float = 0.035
## From the hip, where the gun is held further out, it is thrown back this many times as far.
@export var hip_back: float = 1.8
## Share of every nod and swing (kick, sway, lean, jolt) the gun turns by at the hip: the narrower
## Weapon FOV and the longer reach show a turn that much bigger on screen than aimed. Not its roll.
@export var hip_turn: float = 0.45
## Radians the muzzle flips up per point of `kick`.
@export var kick_pitch: float = 0.12
@export var kick_recover: float = 10.0
## How fast a round-by-round reload's held tilt blends in and out (per second).
@export var hold_speed: float = 4.0
## The bat at the moment of its swing: where the raised bat comes down to (degrees), and its grip.
## Camera field of view (degrees, vertical) when no settings are loaded (headless checks); in the game
## it comes from the FOV setting (GameSettings.vertical_fov).
@export_range(60.0, 130.0, 1.0) var base_fov: float = 100.0
## Extra degrees while sprinting or sliding, so speed reads on screen.
@export_range(0.0, 20.0, 0.5) var sprint_fov_add: float = 6.0
## The same at the speed cap: past a sprint it grows with your speed, in the air too.
@export_range(0.0, 20.0, 0.5) var top_speed_fov_add: float = 20.0
## Degrees the view is pushed wider as a slide starts at a sprint or faster (about two thirds of it
## shows). Jumps don't push it: the view coming back in on every hop felt like slowing down.
@export_range(0.0, 30.0, 0.5) var kick_fov_slide: float = 14.0
## Seconds without sliding before a slide start kicks again, so a run of slide hops kicks only once.
@export var kick_fov_rest: float = 1.5
## How long a push takes to let go (seconds), and how fast the view follows it (see SmoothDamp).
@export var kick_fov_time: float = 0.45
@export var kick_fov_ease: float = 18.0
## How fast the field of view eases to its target (see SmoothDamp).
@export var fov_ease: float = 28.0

@export_group("Bob and sway")
## Ground speed (m/s) at which the step bob is full size (the sprint speed).
@export var bob_full_speed: float = 7.4
## Step bob at full speed (m): up and down, and side to side (a figure eight).
@export var bob_up: float = 0.006
@export var bob_side: float = 0.004
## Steps per second at a standstill's edge, and more per m/s.
@export var bob_rate: float = 1.0
@export var bob_rate_per_speed: float = 0.16
## How fast the bob eases in and out (share per second).
@export var bob_ease: float = 4.0
## The gun rolls this far (degrees) while sprinting.
@export var sprint_tilt_deg: float = 4.0
## Landing dip (m per m/s of fall, at most land_max) and jump lift (m), springing back.
@export var land_per_speed: float = 0.003
@export var land_max: float = 0.02
@export var jump_lift: float = 0.008
@export var spring_k: float = 140.0
@export var spring_damp: float = 18.0
## Look sway: degrees the gun trails per degree you turn in a frame, at most sway_max, and how fast it
## comes back (per second).
@export var sway_per_deg: float = 0.25
@export var sway_max_deg: float = 3.0
@export var sway_return: float = 9.0
## The gun rolls this much further than the view leans (PlayerCamera.lean; 0.8 = 80% more), none aimed.
@export var lean_share: float = 0.8
## The same while it is lowered, near the screen's bottom edge.
@export var lean_share_chest: float = 0.5
## Rolling about its own barrel hardly shows, so the gun also hangs to the low side (m per radian of
## lean: sideways, down) and its muzzle swings into the lean (radians per radian).
@export var lean_hang: Vector2 = Vector2(0.2, 0.1)
@export var lean_swing: float = 0.5
## Starting a slide or a wall run jolts the gun: down (m) and nose-down and rolled with the lean
## (degrees) at the peak, springing back. None aimed; scaled by Camera motion.
@export var jolt_down: float = 0.018
@export var jolt_pitch_deg: float = 4.0
@export var jolt_roll_deg: float = 5.0
## Share of the jolt left while the gun is lowered.
@export var jolt_chest_share: float = 0.25
@export var jolt_spring_k: float = 160.0
@export var jolt_spring_damp: float = 14.0
## Share of the bob and sway left when fully aimed.
@export var ads_bob_share: float = 0.2
## Sprinting on the ground for chest_delay seconds lowers the gun (WeaponModel.LOWERED), easing in at
## chest_ease. It comes back up at chest_rise when you slide, jump, wall run or slow down, and snaps
## up (chest_drop per second) the moment you press fire or aim, or reload, staying up chest_fire_hold
## seconds after a shot so a burst never bobs. Leaving the ground for less than chest_air_grace (a
## bump, a stair's edge) does not count. Not the bat (it stays raised).
@export var chest_ease: float = 5.0
@export var chest_rise: float = 8.0
@export var chest_drop: float = 40.0
@export var chest_fire_hold: float = 0.45
@export var chest_delay: float = 0.2
@export var chest_air_grace: float = 0.1

var _player: Player
var _local: bool = false
var _weapon: PlayerWeapon
var _camera: Camera3D
var _built: String = ""
var _model: Node3D
var _hands: ViewHands = ViewHands.new()
var _hand_base: StandardMaterial3D = ViewHands.base_material()  ## their material, in your color
var _hand_color: Color = ViewHands.COLOR
var _left_hold: StringName = &""  ## see set_left_hold
var _cloak_s: float = -1.0  ## Hider's cloak strength on your body now (-1: not hidden); see set_cloak
var _cloaked: bool = false  ## your gun and hands are drawn with the cloak now
static var _cloak: ShaderMaterial  ## the cloak your gun and hands are drawn with (Cloak, view_cloak.gdshader)
var _left_item: Node3D  ## what your left glove holds (the magnet)
var _kick: float = 0.0  ## 0..1+, falls to 0 after a shot
var _kick_side: float = 0.0  ## which way this shot's punch rolls the gun, -1..1 (WeaponModel.PUNCH)
var _since_fire: float = 10.0  ## seconds since your last shot (the pump, bolt and drum spin)
var _reloading: bool = false
var _empty: bool = true  ## the reload started with the gun empty (the rifle racks its handle)
var _last_frac: float = -1.0  ## the reload progress last frame (a round-by-round reload wraps)
var _hold: float = 0.0  ## round-by-round reloads' held tilt, 0..1
var _show: GunShow = GunShow.new()  ## the draw and the inspect
var _punches: int = 0  ## PlayerWeapon.melee_count last seen: a new one punches
var _catch: Transform3D = Transform3D.IDENTITY  ## from the gun's pose to where a reload had it as a punch began, easing to none
var _respawns: int = 0  ## Life.respawn_count last seen: a new one draws the gun
var _ads_target: Vector3 = Vector3.ZERO  ## where the gun sits aimed (its sights on the axis)
var _sight: Vector3 = Vector3.ZERO  ## the rear sight in the gun's frame (aimed kick pivots on it)
var _act: GunAct = GunAct.new()  ## the reload thrown open and flung shut, and its beats
var _full: bool = false  ## the reload going on loads the whole magazine at once
var _reload_w: float = 0.0  ## 0..1: a reload eases the gun out of the aimed position
var _jolt: float = 0.0  ## the launcher's drum locking home: 1, falling to 0
var _hip_target: Vector3 = Vector3.ZERO  ## this gun's hip position
var _hip_rot: Vector3 = Vector3.ZERO  ## this gun's hip turn (radians)
var _hip_anchor: Vector3 = Vector3.ZERO  ## the gun's middle as held at the hip (_update_shift)
var _away: Vector3 = Vector3.ZERO  ## WeaponModel.RELOAD_AWAY of this gun
var _aside: Vector3 = Vector3.ZERO  ## WeaponModel.RELOAD_ASIDE of this gun (radians)
var _aside_now: Vector3 = Vector3.ZERO  ## the turn it has now
var _away_w: float = 0.0  ## how far it is there, 0..1
var _busy_anchor: Vector3 = Vector3.ZERO  ## the same with the reload's turn
var _scoped: bool = false  ## aimed in with a scoped gun: the gun hidden, the HUD's scope up
# Bob and sway (visual state only).
var _bob_w: float = 0.0  ## 0..1: how much of the step bob shows (eases with speed)
var _chest_w: float = 0.0  ## 0..1: how far the chest carry has eased in
var _sprint_for: float = 0.0  ## seconds you have kept sprinting on the ground without shooting
var _air_for: float = 0.0  ## seconds since you were last on the ground
var _bob_phase: float = 0.0
var _sprint_w: float = 0.0
var _was_floor: bool = true
var _spring: float = 0.0  ## landing dip / jump lift (m), springing back to 0
var _spring_v: float = 0.0
var _slid: bool = false  ## sliding last frame
var _wallran: bool = false  ## wall running last frame
var _react: float = 0.0  ## the slide / wall run jolt, about 1 at its peak, springing back to 0
var _react_v: float = 0.0
var _react_side: float = 1.0  ## which way that jolt rolls the gun
var _fov_push: float = 0.0  ## degrees of view kick wanted now, falling to 0
var _fov_fall: float = 0.0  ## how fast that falls (degrees per second)
var _since_slide: float = INF  ## seconds since you last slid
var _fov_v: float = 0.0  ## how fast the field of view is changing
var _fov_kick: Vector2 = Vector2.ZERO  ## the degrees shown, and their speed, following _fov_push
var _look: Vector2 = Vector2.ZERO  ## last frame's yaw and pitch (radians)
var _sway: Vector2 = Vector2.ZERO  ## the gun trailing your look (radians: yaw, pitch)
var _bob: Vector3 = Vector3.ZERO  ## this frame's bob and sway position offset


func _ready() -> void:
	_act.beat.connect(func(sound: String, bump: Vector2) -> void:
		_player.head.bump(bump)
		if sound != "":
			beat.emit(sound))


func setup(player: Player, local: bool) -> void:
	_player = player
	_local = local
	_weapon = player.weapon
	_camera = player.head.camera
	if local:
		_camera.fov = base_fov
	visible = local
	if local:
		_look = Vector2(player.input.yaw, player.input.pitch)
		_respawns = player.life.respawn_count
		_punches = _weapon.melee_count
		_rebuild()


## The barrel tip of your gun (null if there is none, or this is not your own player).
func muzzle() -> Node3D:
	if _model == null:
		return null
	return _model.get_node_or_null(^"Muzzle") as Node3D


## Your gun's model (null if there is none, or this is not your own player).
func gun() -> Node3D:
	return _model


## A shot is about to be drawn: a gun still lowered from a sprint comes up now, not over the next
## frames, so the shot leaves a barrel that points at the crosshair (sprint_shot_check).
func raise_for_shot() -> void:
	if not _local or (_chest_w <= 0.0 and not _show.active() and _hold <= 0.0 and _reload_w <= 0.0 and not _act.active()):
		return
	_show.stop(true)
	_act.cut()
	_reloading = false
	_last_frac = -1.0
	_hold = 0.0
	_reload_w = 0.0
	_jolt = 0.0
	_player.head.steady()
	_chest_w = 0.0
	_sprint_for = 0.0
	_process(0.0)


## Plays your gun's inspect, unless it is busy; whether it did.
func inspect() -> bool:
	return _show_off(GunShow.INSPECT)


## The same for the bat's twirl: it has nothing to reload.
func twirl() -> bool:
	return _built == "bat" and not _show.active() and _show_off(GunShow.TWIRL)


func _show_off(kind: StringName) -> bool:
	if not _local or not _player.life.alive or _busy() or _hold > 0.0 or _left_hold != &"":
		return false
	_show.play(kind, _built)
	return _show.active()


## Whether the draw or the inspect is playing.
func showing() -> bool:
	return _show.active()


## Firing, aiming, reloading, or just fired: the gun is held up and nothing is shown off.
func _busy() -> bool:
	var pi: PlayerInput = _player.input
	return pi.fire_held or pi.ads_held or _since_fire < chest_fire_hold or _weapon.ads_t > 0.01 or _weapon.reloading > 0.0 or _act.jabbing()


## PlayerEvents.fired on your own player.
func on_fired() -> void:
	_kick = 1.0
	_kick_side = randf_range(-1.0, 1.0)
	_act.shot(_weapon.ammo <= 0)
	_since_fire = 0.0


## This frame's bob, landing spring and sway as a position offset (m).
func bob_offset() -> Vector3:
	return _bob


## How far the Weapon FOV is below its default: 0 there and above, 1 at the lowest.
func narrow_share() -> float:
	return clampf((GameSettings.WEAPON_FOV_DEFAULT - _view_fov) / (GameSettings.WEAPON_FOV_DEFAULT - GameSettings.WEAPON_FOV_MIN), 0.0, 1.0)


## Keeps the gun on screen at every Weapon FOV and screen shape. A low Weapon FOV, or a screen
## narrower than 16:9, pushes a gun held to the side out past the edge. When the gun's middle, as held
## at the hip, would show past it (FRAMING_LIMIT), the gun comes in until it is at the edge. At the hip
## the gun itself moves, so its barrel still points at the crosshair; lowered, reloading and for the
## bat, which point elsewhere anyway, the whole drawing (gun, hands, held prop) slides (view_shift).
## Aimed (`ads` 1) neither happens: the sights stay on the crosshair.
func _update_shift(ads: float) -> void:
	# The anchors are the gun's middle as held, not where it is now: the same slide in every pose (a
	# carry pulls the gun near the eye, where its angle on screen would swing wildly).
	var hip: float = 1.0 - ads
	if _built == "bat":
		set_view_shift(_slide(_hip_anchor) * hip)
		return
	var held: float = (1.0 - chest_weight()) * (1.0 - _reload_w)
	var ahead: float = -(_camera.transform.affine_inverse() * _hip_anchor).z
	var by: Vector2 = _slide(_hip_anchor) * hip * held * ahead
	position += Vector3(by.x, by.y, 0.0)
	set_view_shift(_slide(_busy_anchor) * hip * (1.0 - held))


## How far a gun with its middle at `anchor` must slide (tangent units) to show on screen.
func _slide(anchor: Vector3) -> Vector2:
	var a: Vector3 = _camera.transform.affine_inverse() * anchor
	if a.z > -0.001:
		return Vector2.ZERO
	var half_v: float = tan(deg_to_rad(_view_fov) * 0.5)
	var size: Vector2 = _camera.get_viewport().get_visible_rect().size
	var lim: Vector2 = Vector2(half_v * size.x / maxf(size.y, 1.0), half_v) * FRAMING_LIMIT
	var at := Vector2(a.x, a.y) / -a.z
	return at.clamp(-lim, lim) - at


## The turn (radians) this gun's reload poses add to the level hold.
func _reload_tilt() -> Vector3:
	return (WeaponModel.RELOAD_TILT.get(_built, Vector3.ZERO) as Vector3) * (PI / 180.0)


func _single_rounds() -> bool:
	return WeaponModel.ROUND.has(_built) and not _full


## The turn (radians) the reload wants now: WeaponModel.RELOAD_ASIDE, then ASIDE_RACK, then none. Loading
## single rounds it stays turned.
func _aside_want() -> Vector3:
	var tac: bool = not _empty and WeaponModel.ASIDE_UNTIL.has(_built + "_tac")
	var until: float = WeaponModel.ASIDE_UNTIL.get(_built + ("_tac" if tac else ""), 2.0)
	if _last_frac < until or _single_rounds():
		return _aside
	var rack: Array = WeaponModel.ASIDE_RACK.get(_built, []) as Array
	if not tac and not rack.is_empty() and _last_frac < float(rack[1]):
		return (rack[0] as Vector3) * (PI / 180.0)
	return Vector3.ZERO


## How far the gun is lowered now, 0 (hip or aimed) .. 1, eased.
func chest_weight() -> float:
	return _chest_w * _chest_w * (3.0 - 2.0 * _chest_w)


func _process(delta: float) -> void:
	if not _local or _weapon == null:
		return
	visible = _player.life.alive
	if _weapon.weapon_id != _built:
		_rebuild()
	_apply_cloak()
	if _player.life.respawn_count != _respawns:
		_respawns = _player.life.respawn_count
		_act.reset(_built)
		_show.play(GunShow.DRAW, _built)
	var held: Transform3D = transform
	var caught: bool = false
	if _weapon.melee_count != _punches:
		_punches = _weapon.melee_count
		caught = _reloading or _hold > 0.0
		if _weapon.reloading <= 0.0:  # it broke off the reload
			_reloading = false
			_last_frac = -1.0
			_hold = 0.0
		_act.punched(_weapon.stats().melee_interval)
	if _busy():
		_show.stop(_player.input.fire_held)
	_show.step(delta)
	var w: WeaponStats = _weapon.stats()
	_reload_w = move_toward(_reload_w, 1.0 if _weapon.reloading > 0.0 else 0.0, 6.0 * delta)
	var ads: float = _weapon.ads_t * (1.0 - _reload_w)  # no aiming down the sights mid-reload
	if _built == "bat":
		ads = 0.0  # the bat has no sights: it stays raised
	# The Weapon FOV setting at the hip, the gun's own fixed FOV aimed: the same sight picture for everyone.
	var gun_fov: float = lerpf(GameSettings.weapon_fov, WeaponModel.ads_fov(_built), ads)
	if gun_fov != _view_fov:
		set_view_fov(gun_fov)
	_kick = move_toward(_kick, 0.0, kick_recover * delta)
	var kick: float = w.kick if w != null else 0.0
	var pos: Vector3 = _hip_target.lerp(_ads_target, ads)
	var rot: Vector3 = (_hip_rot + _reload_tilt() * _reload_w) * (1.0 - ads)
	# Back in the hip hold as the reload ends, not after it; between single rounds it stays put.
	var loading: bool = _weapon.reloading > AWAY_TIME or (_weapon.reloading > 0.0 and _single_rounds())
	_away_w = move_toward(_away_w, 1.0 if loading else 0.0, delta / AWAY_TIME)
	pos += _away * smoothstep(0.0, 1.0, _away_w)
	rot.x -= deg_to_rad(WeaponModel.ads_pitch(_built)) * ads  # tipped nose-down about the rear sight (below)
	if WeaponModel.PUNCH.has(_built):  # slams back at once, then eases home
		var ends: Array = WeaponModel.PUNCH[_built]
		var punch: Vector3 = (ends[0] as Vector3).lerp(ends[1] as Vector3, ads) * smoothstep(0.0, 1.0, _kick)
		pos.z += punch.x
		rot += Vector3(deg_to_rad(punch.y), 0.0, deg_to_rad(punch.z) * _kick_side)
	else:
		pos.z += minf(_kick * kick * kick_back, kick_back_max) * lerpf(hip_back, 0.5, ads)
		rot.x += _kick * kick * kick_pitch * lerpf(float(WeaponModel.HIP_KICK.get(_built, hip_turn)), 0.4, ads)
	# Aimed, the kick turns the gun about its rear sight, so the muzzle climbs while the sight stays on
	# the eye line (turning about the grip, behind the eye, would swing the sight into the eye).
	pos += (_sight - Basis.from_euler(rot) * _sight) * ads
	var off: Array = _animate(delta, ads)
	var holds: Dictionary = off[2] as Dictionary
	if _left_hold != &"":
		holds = holds.duplicate()
		holds[&"L"] = [ViewHands.VIEW, (LEFT_HOLDS[_left_hold] as Array)[0], _left_hold]
	var c: float = _chest(delta)
	if WeaponModel.LOWERED.has(_built):
		var low: Array = WeaponModel.LOWERED[_built]
		pos += ((low[0] as Vector3) - _hip_target) * c
		rot += ((low[1] as Vector3) * (PI / 180.0) - _hip_rot) * c
	_jolt = move_toward(_jolt, 0.0, 6.0 * delta)
	_scoped = _model != null and WeaponModel.has_scope(_model) and ads > SCOPE_ON and _player.life.alive and not _act.jabbing()
	var sway_rot: Vector3 = _bob_and_sway(delta, ads)
	position = pos + (off[0] as Vector3) + Vector3(0.0, 0.01 * _jolt, 0.0) + _bob
	_update_shift(ads)
	rotation = rot + (off[1] as Vector3) + Vector3(0.1 * _jolt * hip_turn, 0.0, 0.0) + sway_rot
	_aside_now = _aside_now.lerp(_aside_want() if loading else Vector3.ZERO, 1.0 - exp(-ASIDE_RATE * delta))
	basis = Basis.from_euler(_aside_now) * basis
	if caught:
		_catch = Transform3D(held.basis.orthonormalized() * basis.orthonormalized().inverse(), held.origin - position)
	elif _catch != Transform3D.IDENTITY:
		_catch = _catch.interpolate_with(Transform3D.IDENTITY, 1.0 - exp(-CATCH_RATE * delta))
		if _catch.is_equal_approx(Transform3D.IDENTITY):
			_catch = Transform3D.IDENTITY
	transform = Transform3D(_catch.basis * basis, position + _catch.origin)
	# The hands after the gun has moved this frame: a hold in your view must not trail it by a frame.
	_hands.update(holds, delta)
	if _left_item != null:  # the magnet keeps its turn in your view, whatever the gun is doing
		var view: Node3D = get_parent_node_3d()
		_left_item.global_position = _hands.node(&"L").global_position + view.global_basis * MAGNET_ON_HAND
		_left_item.global_basis = get_parent_node_3d().global_basis * Basis.from_euler(MAGNET_TURN_DEG * (PI / 180.0)).scaled(Vector3.ONE * MAGNET_SCALE)
	if _model != null:
		_model.visible = not _scoped
	_since_slide = 0.0 if _player.motor.sliding else _since_slide + delta
	_fov_push = move_toward(_fov_push, 0.0, _fov_fall * delta)
	_fov_kick = SmoothDamp.step(_fov_kick, _fov_push, kick_fov_ease, delta)
	var fov: Vector2 = SmoothDamp.step(Vector2(_camera.fov, _fov_v), target_fov(), fov_ease, delta)
	_camera.fov = fov.x
	_fov_v = fov.y


## Eases the lowered carry one frame on and returns its eased share (0..1).
func _chest(delta: float) -> float:
	var m: Motor = _player.motor
	var busy: bool = _busy()
	_air_for = 0.0 if m.on_floor_now() else _air_for + delta
	var sprinting: bool = m.sprinting and not m.sliding and not m.wallrunning and _air_for < chest_air_grace
	_sprint_for = _sprint_for + delta if sprinting and not busy and not _show.active() and WeaponModel.LOWERED.has(_built) else 0.0
	var want: float = 1.0 if _sprint_for > chest_delay else 0.0
	var rate: float = chest_ease if want > _chest_w else (chest_drop if busy else chest_rise)
	_chest_w = move_toward(_chest_w, want, rate * delta)
	return chest_weight()


## Steps, landing, jumping and look: sets _bob (position) and returns the rotation to add.
func _bob_and_sway(delta: float, ads: float) -> Vector3:
	var m: Motor = _player.motor
	var v: Vector3 = _player.velocity
	var speed: float = Vector2(v.x, v.z).length()
	var on_floor: bool = m.on_floor_now()
	var want: float = clampf(speed / maxf(bob_full_speed, 0.01), 0.0, 1.0) if on_floor and not m.sliding else 0.0
	_bob_w = move_toward(_bob_w, want, bob_ease * delta)
	_sprint_w = move_toward(_sprint_w, 1.0 if m.sprinting and on_floor and not m.sliding else 0.0, bob_ease * delta)
	_bob_phase = fmod(_bob_phase + TAU * (bob_rate + bob_rate_per_speed * speed) * delta * 0.5, TAU)
	# Landing dips the gun by the fall speed; leaving the ground with an upward speed lifts it.
	if on_floor and not _was_floor:
		_spring_v -= minf(absf(minf(v.y, 0.0)) * land_per_speed, land_max) * spring_k * 0.1
	elif not on_floor and _was_floor and v.y > 1.0:
		_spring_v += jump_lift * spring_k * 0.1
	_was_floor = on_floor
	_spring_v += (-_spring * spring_k - _spring_v * spring_damp) * delta
	_spring += _spring_v * delta
	# Look sway: the gun trails how far you turned this frame and springs back.
	var look := Vector2(_player.input.yaw, _player.input.pitch)
	var turn := Vector2(wrapf(look.x - _look.x, -PI, PI), look.y - _look.y)
	_look = look
	_sway -= turn * sway_per_deg  # the gun trails the turn
	var cap: float = deg_to_rad(sway_max_deg)
	_sway = _sway.limit_length(cap)
	_sway = _sway.lerp(Vector2.ZERO, clampf(sway_return * delta, 0.0, 1.0))
	var share: float = 0.0 if _scoped else lerpf(1.0, ads_bob_share, ads)
	var bob := Vector3(sin(_bob_phase) * bob_side, sin(2.0 * _bob_phase) * bob_up, 0.0) * _bob_w
	_bob = (bob + Vector3(0.0, _spring, 0.0)) * share
	var turn_share: float = lerpf(hip_turn, 1.0, ads)
	return Vector3(_sway.y * turn_share, _sway.x * turn_share, deg_to_rad(sprint_tilt_deg) * _sprint_w) * share + _lean_and_jolt(delta, ads)


## The gun leaning further than the view and its jolt as a slide or wall run starts: adds to _bob and
## returns the rotation to add.
func _lean_and_jolt(delta: float, ads: float) -> Vector3:
	var m: Motor = _player.motor
	var lean: float = _player.head.lean()
	if (m.sliding and not _slid) or (m.wallrunning and not _wallran):
		_react_v = JOLT_PUSH * sqrt(jolt_spring_k)
		_react_side = float(m.wall_side) if m.wallrunning else (signf(lean) if lean != 0.0 else -1.0)
	_slid = m.sliding
	_wallran = m.wallrunning
	_react_v += (-_react * jolt_spring_k - _react_v * jolt_spring_damp) * delta
	_react += _react_v * delta
	var hip: float = 1.0 - ads
	# Lowered, the gun sits at the screen's bottom edge, where the same jolt would hide it.
	var jolt: float = _react * hip * lerpf(1.0, jolt_chest_share, chest_weight()) * GameSettings.camera_motion
	var carry: float = chest_weight()
	var hang: float = lean * hip * (1.0 - carry)
	_bob += Vector3(-hang * lean_hang.x, -absf(hang) * lean_hang.y - jolt_down * jolt, 0.0)
	return Vector3(-deg_to_rad(jolt_pitch_deg) * hip_turn * jolt, hang * lean_swing * hip_turn, lean * lerpf(lean_share, lean_share_chest, carry) * hip + deg_to_rad(jolt_roll_deg) * _react_side * jolt)


## Runs the weapon's animations one frame on: returns the gun's offset [position, rotation].
func _animate(delta: float, ads: float = 0.0) -> Array:
	_since_fire += delta
	var reloading: bool = _weapon.reloading > 0.0
	if reloading and not _reloading:
		_empty = _weapon.ammo == 0
		_full = _weapon.reload_full
		_act.started(_full, _empty, _weapon.reload_roll())
	var rt: float = _weapon.reload_duration() if reloading else 0.0
	var frac: float = clampf(1.0 - _weapon.reloading / rt, 0.0, 1.0) if rt > 0.0 else -1.0
	# A round went in: its reload wrapped to the next round, or ended.
	var loaded: bool = _last_frac >= 0.72 and (frac < 0.0 or frac < _last_frac - 0.5)
	if loaded and reloading:
		_act.next_round()
	elif _reloading and not reloading:
		_act.ended(_full)
	var missing: int = maxi((_weapon.stats().mag if _weapon.stats() != null else 0) - _weapon.ammo, 0)
	_act.count(missing, _weapon.shot_count, reloading)
	_reloading = reloading
	_last_frac = frac
	_hold = move_toward(_hold, 1.0 if reloading and _act.holds(_full) else 0.0, hold_speed * delta)
	var at: float = _act.round_progress(frac)
	_act.step(delta, at, _full, _show, _cycle())
	return WeaponModel.pose(_model, _built, _show.add_to(_act.add_to({
		"cycle": _cycle(),
		"reload": at,
		"secs": rt,
		"empty": _empty,
		"full": _weapon.reload_full,
		"hold": _hold,
		"narrow": narrow_share(),
		"aimed": ads,
		"drum": _act.drum_angle(_cycle(), at, _hold),
		"next": _act.drum_next(),
		"dry": _weapon.ammo <= 0,
		"missing": missing,
	})))


## Time since your last shot over the time between shots (1 or more: ready again).
func _cycle() -> float:
	var interval: float = _weapon.shot_interval() if _weapon.stats() != null else 1.0
	return _since_fire / maxf(interval, 0.01)


## The field of view the camera eases towards now (as TagRush): base_fov, widened with speed
## (speed_fov_add, unless the sprint_fov setting is off), then zoomed by the weapon's `zoom` as you aim (a true zoom: tan of the half-angle).
func target_fov() -> float:
	var fov: float = (GameSettings.vertical_fov(GameSettings.fov) if GameSettings.loaded else base_fov) + (speed_fov_add() + fov_kick() if GameSettings.sprint_fov else 0.0)
	var zf: float = _weapon.zoom_now() if _weapon != null else 1.0
	return rad_to_deg(2.0 * atan(tan(deg_to_rad(fov) * 0.5) / zf))


## PlayerEvents.slide_started on your own player: the view kicks wider for a moment.
func on_slide_started() -> void:
	if _since_slide >= kick_fov_rest:
		_kick_fov(kick_fov_slide)
	_since_slide = 0.0


## Pushes the view `deg` wider, less below a sprint and nothing at a walk.
func _kick_fov(deg: float) -> void:
	var t: MoveTuning = _player.motor.tuning
	var speed: float = Vector2(_player.velocity.x, _player.velocity.z).length()
	_fov_push = maxf(_fov_push, deg * clampf((speed - t.walk) / (t.sprint - t.walk), 0.0, 1.0))
	_fov_fall = _fov_push / kick_fov_time


## Degrees that kick adds now; none while aiming.
func fov_kick() -> float:
	if not GameSettings.sprint_fov:
		return 0.0
	return _fov_kick.x * GameSettings.camera_motion * (1.0 - (_weapon.ads_t if _weapon != null else 0.0))


## Degrees the view widens now: sprint_fov_add at a sprint (at once, so it answers the key) and in any
## slide, growing to top_speed_fov_add at the speed cap. Horizontal speed only: a fall does not count.
func speed_fov_add() -> float:
	var m: Motor = _player.motor
	var t: MoveTuning = m.tuning
	var speed: float = Vector2(_player.velocity.x, _player.velocity.z).length()
	var run: float = 1.0 if m.sprinting or m.sliding else clampf((speed - t.walk) / (t.sprint - t.walk), 0.0, 1.0)
	var past: float = clampf((speed - t.sprint) / (t.speed_cap - t.sprint), 0.0, 1.0)
	return sprint_fov_add * run + (top_speed_fov_add - sprint_fov_add) * past


func _rebuild() -> void:
	if _model != null:
		remove_child(_model)
		_model.free()
	_built = _weapon.weapon_id
	_model = WeaponModel.build(_built, true)
	var k: float = WeaponModel.view_scale(_built)
	_model.scale = Vector3.ONE * k
	add_child(_model)
	_set_layer(_model, true)
	_hands.attach(_model, k, view_material(_hand_base))
	_act.reset(_built)
	_reloading = false  # a reload the old gun was in is over: the new one has nothing to close
	_left_item = null  # it went with the old model
	_place_left_item()
	_ads_target = WeaponModel.ads_position(_model, ads_position, WeaponModel.ads_relief(_built), k)
	var rear := _model.get_node_or_null(^"SightRear") as Node3D if _model != null else null
	_sight = rear.position * k if rear != null else Vector3.ZERO
	var hip: Array = WeaponModel.HIP.get(_built, [Vector3.ZERO, Vector3.ZERO]) as Array
	_hip_rot = (hip[1] as Vector3) * (PI / 180.0)
	_hip_target = hip[0] as Vector3
	_hip_anchor = _hip_target + Basis.from_euler(_hip_rot) * (_middle(_model) * k)
	_away = WeaponModel.RELOAD_AWAY.get(_built, Vector3.ZERO) as Vector3
	_aside = (WeaponModel.RELOAD_ASIDE.get(_built, Vector3.ZERO) as Vector3) * (PI / 180.0)
	_busy_anchor = _hip_target + Basis.from_euler(_hip_rot + _reload_tilt()) * (_middle(_model) * k)


## Your hands take the color your body has (Player.apply_color).
func set_hand_color(c: Color) -> void:
	_hand_color = c
	_hand_base.albedo_color = c
	view_material(_hand_base).set_shader_parameter(&"albedo", c)


func hand_color() -> Color:
	return _hand_color


## The middle of `model`'s gun meshes, in its own frame (unscaled). Not the magazine: a long one
## lowers the middle, and _update_shift would slide the whole gun up to make room for it.
static func _middle(model: Node3D) -> Vector3:
	var box := AABB()
	var first: bool = true
	for n: Node in model.find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		if mi.mesh == null or mi.name in [&"Mag", &"Spare"] or String(mi.name).begins_with("Hand"):  # the gun, not your hands
			continue
		var b: AABB = (model.global_transform.affine_inverse() * mi.global_transform) * mi.get_aabb() if mi.is_inside_tree() else mi.transform * mi.get_aabb()
		box = b if first else box.merge(b)
		first = false
	return box.get_center()


## What the left hand holds instead of the gun (a LEFT_HOLDS key, or "" for the gun's own grip).
## AbilityVisuals sets it from the ability state; the hand reaches over in ViewHands.REACH_TIME.
## Hider: `strength` is your body's cloak strength (PlayerVisuals.cloak_strength; -1 when not
## hidden). Your gun and hands are drawn with the same cloak, as others see the gun you hold.
func set_cloak(strength: float) -> void:
	_cloak_s = strength


## The cloak your gun and hands are drawn with now, or null when they are drawn as usual.
func cloak_material() -> ShaderMaterial:
	return _cloak if _cloaked else null


func _apply_cloak() -> void:
	if _cloak_s < 0.0:
		if _cloaked:
			Cloak.uncover(self)
			_cloaked = false
		return
	if _cloak == null:
		_cloak = Cloak.material(true)
		_cloak.set_shader_parameter(&"view_fov", _view_fov)
		_cloak.set_shader_parameter(&"view_shift", _view_shift)
	_cloak.set_shader_parameter(&"cloak_strength", _cloak_s)
	Cloak.cover(self, _cloak)  # every frame while hidden: the gun can be rebuilt or the magnet come out
	_cloaked = true


func set_left_hold(id: StringName) -> void:
	if id == _left_hold:
		return
	_left_hold = id if LEFT_HOLDS.has(id) else &""
	_place_left_item()


func left_hold() -> StringName:
	return _left_hold


## The prop in the left hand now (null for none).
func left_item() -> Node3D:
	return _left_item


## Where your left hand shows on screen, as a world point (see apparent): the rope starts here.
func left_hand_point() -> Vector3:
	var h: Node3D = _hands.node(&"L")
	if h == null or not h.is_inside_tree():
		return global_position
	return apparent(h.global_position)


## Puts the current hold's prop in the left hand (and drops any other).
func _place_left_item() -> void:
	if _left_item != null and is_instance_valid(_left_item):
		_left_item.queue_free()
	_left_item = null
	var hand: Node3D = _hands.node(&"L")
	if _left_hold == &"" or hand == null:
		return
	var prop: String = (LEFT_HOLDS[_left_hold] as Array)[1]
	if prop == "":
		return
	_left_item = AbilityModel.build(prop)
	_left_item.scale = Vector3.ONE * MAGNET_SCALE
	_left_item.position = MAGNET_ON_HAND
	_left_item.rotation_degrees = MAGNET_TURN_DEG
	hand.add_child(_left_item)
	_set_layer(_left_item)


## Your gun on VIEW_LAYER only, every surface drawn with the view-model shader in its own colors.
func _set_layer(n: Node, gun: bool = false) -> void:
	if n is VisualInstance3D:
		(n as VisualInstance3D).layers = VIEW_LAYER
	if n is GeometryInstance3D:
		(n as GeometryInstance3D).extra_cull_margin = CULL_MARGIN
	var mi := n as MeshInstance3D
	if mi != null and mi.mesh != null:
		if mi.name == &"Lens":  # in place of the glass others see (WeaponModel.lens_glass)
			mi.material_override = lens_material()
		else:
			for s: int in mi.mesh.get_surface_count():
				mi.set_surface_override_material(s, view_material(mi.get_active_material(s), gun))
	for c: Node in n.get_children():
		_set_layer(c, gun)


static var _materials: Dictionary = {}
static var _lens: ShaderMaterial  ## the red dot lens, shared by every view model (lens_material)
static var _trail: ShaderMaterial  ## your bat's trail (trail_material)
static var _view_fov: float = GameSettings.vertical_fov(GameSettings.WEAPON_FOV_H_DEFAULT)  ## the gun's vertical FOV every view material draws with
static var _view_shift: Vector2 = Vector2.ZERO  ## how far the drawing slides on screen (_update_shift)


## Draws every view-model surface (and your muzzle flash) at `degrees` vertical FOV.
static func set_view_fov(degrees: float) -> void:
	_view_fov = degrees
	for m: ShaderMaterial in _all_materials():
		m.set_shader_parameter(&"view_fov", degrees)


## Slides every view-model surface on screen by `shift`, in tangent units of the gun's own view
## (x and y over the distance ahead), so its place holds whatever the Weapon FOV (_update_shift).
static func set_view_shift(shift: Vector2) -> void:
	if shift.is_equal_approx(_view_shift):
		return
	_view_shift = shift
	for m: ShaderMaterial in _all_materials():
		m.set_shader_parameter(&"view_shift", shift)


## Every material your gun can be drawn with: one per source material, the lens, the cloak and the bat's trail.
static func _all_materials() -> Array[ShaderMaterial]:
	var out: Array[ShaderMaterial] = []
	out.assign(_materials.values())
	if _lens != null:
		out.append(_lens)
	if _cloak != null:
		out.append(_cloak)
	if _trail != null:
		out.append(_trail)
	return out


static func view_shift() -> Vector2:
	return _view_shift


## Where a point of your gun shows on screen, as a world point the camera draws in the same place:
## the gun is drawn at the weapon FOV, the world at the camera's, so an off-center point shows
## further out (or in) than the gun's own transform says. Tracers and grenades start here.
func apparent(world_point: Vector3) -> Vector3:
	if _camera == null:
		return world_point
	var cam: Transform3D = _camera.global_transform
	var p: Vector3 = cam.affine_inverse() * world_point
	var k: float = tan(deg_to_rad(_camera.fov) * 0.5) / tan(deg_to_rad(_view_fov) * 0.5)
	var d: float = -p.z  # the slide (view_shift) is in tangent units: times the distance ahead
	return cam * Vector3((p.x + _view_shift.x * d) * k, (p.y + _view_shift.y * d) * k, p.z)


## Your red dot sight's lens: tinted glass and the dot where the bore points (view_lens.gdshader).
static func lens_material() -> ShaderMaterial:
	if _lens == null:
		_lens = ShaderMaterial.new()
		_lens.shader = LENS_SHADER
		_lens.set_shader_parameter(&"view_fov", _view_fov)
		_lens.set_shader_parameter(&"view_shift", _view_shift)
		_lens.set_shader_parameter(&"dot_pitch", deg_to_rad(WeaponModel.ads_pitch("ar")))
	return _lens


## Your own bat's trail (SwingTrail), drawn at the gun's FOV and place on screen.
static func trail_material() -> ShaderMaterial:
	if _trail == null:
		_trail = ShaderMaterial.new()
		_trail.shader = TRAIL_SHADER
		_trail.set_shader_parameter(&"blade", 1.0)
		_trail.set_shader_parameter(&"view_fov", _view_fov)
		_trail.set_shader_parameter(&"view_shift", _view_shift)
	return _trail


## The view-model shader material with `from`'s color, roughness, metal and glow (one per source).
## `gun`: the cartoon light of the weapons; hands and held items keep plain light.
static func view_material(from: Material, gun: bool = false) -> ShaderMaterial:
	var key: Array = [from, gun]
	if _materials.has(key):
		return _materials[key] as ShaderMaterial
	var m := ShaderMaterial.new()
	m.shader = SHADER
	m.set_shader_parameter(&"view_fov", _view_fov)
	m.set_shader_parameter(&"view_shift", _view_shift)
	m.set_shader_parameter(&"toon", 1.0 if gun else 0.0)
	m.set_shader_parameter(&"rim_share", 0.25)
	WeaponModel.copy_look(from as BaseMaterial3D, m)
	_materials[key] = m
	return m


## Aimed in with a scoped gun: the gun is hidden and the HUD draws the scope.
func scope_active() -> bool:
	return _scoped
