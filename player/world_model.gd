class_name WorldModel
extends Node3D
## The gun other players see you holding (WeaponModel), under Visuals so it is hidden with the body
## for your own player. Rebuilt when the player's weapon changes. PlayerPose puts this node in front
## of the shoulders, pointing where the player aims, and the body's arms reach for its holds.
##
## It plays the same keyframed tracks as your own view of the gun (WeaponModel.pose): the reload
## that takes as long as yours, the pump and the bolt between shots, the launcher's drum; a kick on
## every shot; the bat's swing. Each hand's hold (hand_point) follows the tracks' "hands" windows,
## traveling from one hold to the next as ViewHands' do. All of it from the weapon's view state
## (reloading, ammo, shot_count, swing_t): drawn only, nothing sent.

signal beat(sound: String)  ## as ViewModel's, for whoever is near

const HANDS: Array[StringName] = [&"R", &"L"]
## The left hand's hold when the gun's own (HAND_REST) is out of the arm's reach: the front of the
## receiver, where the body's rest pose has it. PlayerPose slides between the two.
const NEAR: Dictionary[StringName, Vector3] = {&"R": Vector3(-0.015, -0.04, 0.04), &"L": Vector3(-0.02, -0.04, -0.062)}
const BAT_REST: Vector3 = Vector3(0.02, 0.04, 0.10)  ## m from the hold: the bat's grip, beside the right shoulder
## How the body's fist (one shape: it can't open or close) takes each grip of ViewHands: [tipped forward
## (degrees), moved (m, the gun's frame)]. Under a handguard it lies flat and a little below its middle.
const FIST_GRIPS: Dictionary[StringName, Array] = {
	&"grip_ar": [-38.0, Vector3.ZERO], &"grip_shotgun": [-38.0, Vector3.ZERO], &"grip_sniper": [-38.0, Vector3.ZERO], &"grip_gl": [-38.0, Vector3.ZERO],
	&"fore_ar": [-20.0, Vector3(0.0, -0.02, 0.0)], &"fore_shotgun": [-20.0, Vector3(0.0, -0.014, 0.0)], &"fore_sniper": [-20.0, Vector3(0.0, -0.02, 0.0)],
	&"under_sniper": [-20.0, Vector3(-0.02, 0.0, 0.0)],
	&"fore_gl": [-60.0, Vector3.ZERO], &"mag_ar": [-35.0, Vector3.ZERO],
}
## Holds where the fist follows its forearm, not the gun: the gun is rolled over while shells go in, and
## a hand turned with it would fold its wrist.
const STRAIGHT: Array[StringName] = [&"shell", &"shell_push", &"knob", &"knob_over", &"under_sniper", &"cartridge", &"cartridge_push"]
## The sniper is as long as its holder is wide: swung across the view as in first person, its stock would go
## through the chest. On others it tips up further instead, its muzzle a little to the left, the stock outside.
const LONG: Array[String] = ["sniper"]
const LONG_TIP: float = 1.5  ## times the view's pitch
const LONG_TURN: float = 0.3  ## times the view's turn, always to the left
const LONG_AHEAD: float = 0.11  ## m: the view holds it farther off to keep the screen clear, past the arm's reach
## The launcher is too heavy to shoulder: it hangs at the hip (m from hold_position), and is lifted clear of
## the body to be loaded.
const LOW: Dictionary[String, Vector3] = {"gl": Vector3(-0.01, -0.09, 0.1)}
## The sprint carry's timing, as ViewModel's chest_delay, chest_ease, chest_rise, chest_drop and chest_fire_hold.
const CARRY_DELAY: float = 0.2
const CARRY_EASE: float = 5.0
const CARRY_RISE: float = 8.0
const CARRY_DROP: float = 40.0
const CARRY_FIRE_HOLD: float = 0.45
const SETTLED: float = 2.0  ## times between shots since the last: every CYCLE track is over by 1

@export var hold_position: Vector3 = Vector3(0.161, 1.107, -0.258)
## A shot's kick: the gun jumps back this far (m) and tips up this much (degrees), times the root
## of the weapon's own kick (1.6 at most), then settles.
@export var kick_back: float = 0.035
@export var kick_pitch_deg: float = 7.0
@export var kick_recover: float = 9.0  ## per second
## Round-by-round reloads' held tilt blends in and out this fast (per second), as ViewModel's.
@export var hold_speed: float = 6.0

var _weapon: PlayerWeapon
var _built: String = ""
var _model: Node3D
var _life: Life
var _aim: Callable
var _glint: ScopeGlint
var step: float = 0.0  ## seconds between updates (0: every frame); PlayerAnimator.set_step
var _due: float = 0.0
var _shots: int = 0
var _punches: int = 0
var _since_fire: float = 10.0
var _kick: float = 0.0
var _reloading: bool = false
var _empty: bool = true
var _hold: float = 0.0
var _lifted: float = 0.0  ## 0 hanging (LOW) .. 1 held out to be loaded
var _last_frac: float = -1.0
var _motor: Motor
var _act: GunAct = GunAct.new()  ## as ViewModel's
var _full: bool = false
var _show: GunShow = GunShow.new()  ## the draw and the inspect, as ViewModel's
var _respawns: int = 0
var _carry: float = 0.0  ## 0..1: lowered for a sprint
var _sprint_for: float = 0.0
var _posed_as: Dictionary = {}  ## what WeaponModel.pose last got...
var _posed: Array = []  ## ...and gave
var _now: Dictionary[StringName, Array] = {}  ## hand -> its hold [part, offset]
var _was: Dictionary[StringName, Array] = {}
var _blend: Dictionary[StringName, float] = {}
var _points: Dictionary[StringName, Vector3] = {}  ## hand -> its hold now, in the gun's frame
var _tips: Dictionary[StringName, float] = {}  ## hand -> how far its fist is tipped (degrees)
var _straight: Dictionary[StringName, float] = {}  ## hand -> how much it follows its forearm (0..1)


func _ready() -> void:
	_act.beat.connect(func(sound: String, _bump: Vector2) -> void:
		if sound != "":
			beat.emit(sound))


## `life` and `aim` (() -> Vector3, where the player looks) drive a scoped gun's ScopeGlint; `motor`
## says when the player sprints.
func setup(weapon: PlayerWeapon, life: Life = null, aim: Callable = Callable(), motor: Motor = null) -> void:
	_weapon = weapon
	_life = life
	_motor = motor
	_respawns = life.respawn_count if life != null else 0
	_aim = aim
	_shots = weapon.shot_count
	_punches = weapon.melee_count
	_rebuild()


## Plays the inspect (InspectRelay: the player pressed the key), or the bat's `twirl`.
func inspect(twirl: bool = false) -> void:
	if not _busy():
		_show.play(GunShow.TWIRL if twirl else GunShow.INSPECT, _built)


func _busy() -> bool:
	return _weapon.ads_t > 0.01 or _weapon.reloading > 0.0 or _since_fire < CARRY_FIRE_HOLD or _act.jabbing()


## Eases the sprint carry one frame on, as ViewModel's, and returns its share.
func _carried(delta: float) -> float:
	var busy: bool = _busy()
	var run: bool = _motor != null and _motor.sprinting and not _motor.sliding and not _motor.wallrunning and not busy and not _show.active()
	_sprint_for = _sprint_for + delta if run and WeaponModel.LOWERED.has(_built) else 0.0
	var want: float = 1.0 if _sprint_for > CARRY_DELAY else 0.0
	_carry = move_toward(_carry, want, (CARRY_EASE if want > _carry else (CARRY_DROP if busy else CARRY_RISE)) * delta)
	return smoothstep(0.0, 1.0, _carry)


## The held gun's scope glint (null unless the gun has a scope).
func glint() -> ScopeGlint:
	return _glint


## The barrel tip of the held gun (null if there is none).
func muzzle() -> Node3D:
	if _model == null:
		return null
	return _model.get_node_or_null(^"Muzzle") as Node3D


## The held gun's model (null if there is none).
func gun() -> Node3D:
	return _model


## Seconds since the last bat swing began (INF with any other gun).
func swing_age() -> float:
	return _since_fire if _built == "bat" else INF


## The gun model's transform in this node's parent's space (the body's skeleton space).
func gun_transform() -> Transform3D:
	return transform * _model.transform if _model != null else transform


## Where hand `h` (&"R" / &"L") holds the gun now, in the gun's own frame.
func hand_point(h: StringName) -> Vector3:
	return _points.get(h, NEAR[h])


## How hand `h`'s fist is turned on what it holds, in the gun's frame.
func hand_turn(h: StringName) -> Basis:
	return Basis(Vector3.RIGHT, deg_to_rad(_tips.get(h, 0.0)))


## How much hand `h` lies along its forearm instead of being turned with the gun (0..1).
func hand_straight(h: StringName) -> float:
	return _straight.get(h, 0.0)


## The hold the arm falls back toward when hand_point is out of reach.
func near_point(h: StringName) -> Vector3:
	return hand_point(h) if _built == "bat" or _moved(h) else NEAR[h]


## The weapon in hand ("" before the first).
func held() -> String:
	return _built


## How far round a bat swing has thrown the body: 0 coiled, 1 all the way through (on CYCLE's times).
func swung() -> float:
	if _built != "bat":
		return 0.0
	var c: float = _cycle()
	return smoothstep(0.02, 0.12, c) * (1.0 - smoothstep(0.28, 0.6, c))


## Whether the gun is held out in front with the left hand far along it (all but the bat).
func two_handed() -> bool:
	return _built != "" and _built != "bat"


## Whether a quick melee is throwing the gun out: PlayerPose keeps it within the arms' reach.
func punching() -> bool:
	return _act.jabbing()


## How far into a reload the gun is (0..1), or -1.
func reload_progress() -> float:
	return _last_frac


func _process(delta: float) -> void:
	if step > 0.0:
		_due += delta
		if _due < step:
			return
		delta = _due
		_due = 0.0
	if _weapon == null:
		return
	if _weapon.weapon_id != _built:
		_rebuild()
	_animate(delta)


func _animate(delta: float) -> void:
	_since_fire += delta
	if _weapon.shot_count != _shots:
		_shots = _weapon.shot_count
		_since_fire = 0.0
		_kick = 1.0
		if _weapon.reloading <= 0.0:  # whatever was left of a reload is over: the barrel is up
			_reloading = false
			_last_frac = -1.0
			_hold = 0.0
		_act.shot(_weapon.ammo <= 0)
	if _weapon.melee_count != _punches:
		_punches = _weapon.melee_count
		if _weapon.reloading <= 0.0:
			_reloading = false
			_last_frac = -1.0
			_hold = 0.0
		_act.punched(_weapon.stats().melee_interval)
	_kick = move_toward(_kick, 0.0, kick_recover * delta)
	var stats: WeaponStats = _weapon.stats()
	var reloading: bool = _weapon.reloading > 0.0
	if reloading and not _reloading:
		_empty = _weapon.ammo == 0
		_full = _weapon.reload_full
		_act.started(_full, _empty, _weapon.reload_roll())
	var rt: float = _weapon.reload_duration() if reloading and stats != null else 0.0
	var frac: float = clampf(1.0 - _weapon.reloading / rt, 0.0, 1.0) if rt > 0.0 else -1.0
	var loaded: bool = _last_frac >= 0.72 and (frac < 0.0 or frac < _last_frac - 0.5)
	if loaded and reloading:
		_act.next_round()
	elif _reloading and not reloading:
		_act.ended(_full)
	var missing: int = maxi((_weapon.stats().mag if _weapon.stats() != null else 0) - _weapon.ammo, 0)
	_act.count(missing, _weapon.shot_count, reloading)
	_reloading = reloading
	_last_frac = frac
	_lifted = move_toward(_lifted, 1.0 if reloading else 0.0, hold_speed * delta)
	_hold = move_toward(_hold, 1.0 if reloading and _act.holds(_full) else 0.0, hold_speed * delta)
	if _life != null and _life.respawn_count != _respawns:
		_respawns = _life.respawn_count
		_act.reset(_built)
		_show.play(GunShow.DRAW, _built)
	if _busy():
		_show.stop(_since_fire == 0.0)
	_show.step(delta)
	var at: float = _act.round_progress(frac)
	_act.step(delta, at, _full, _show, _cycle())
	var now: Dictionary = _show.add_to(_act.add_to({
		"cycle": minf(_cycle(), SETTLED),
		"reload": at,
		"secs": rt,
		"empty": _empty,
		"full": _weapon.reload_full,
		"hold": _hold,
		"drum": _act.drum_angle(_cycle(), at, _hold),
		"next": _act.drum_next(),
		"dry": _weapon.ammo <= 0,
		"far": true,
		"missing": missing,
	}))
	var still: bool = now == _posed_as  # a gun nobody is working stays as it is
	if not still:
		_posed = WeaponModel.pose(_model, _built, now)
		_posed_as = now
	var off: Array = _posed
	var pos: Vector3 = off[0] as Vector3
	var rot: Vector3 = off[1] as Vector3
	if _built in LONG:
		# A punch keeps its own slant: pushed out, the stock is clear of the chest.
		var jab: Array = WeaponModel.jab_at(_built, float(now["jab"])) if now.has("jab") else [Vector3.ZERO, Vector3.ZERO]
		pos -= jab[0] as Vector3
		rot -= jab[1] as Vector3
		pos = Vector3(maxf(pos.x, 0.0), pos.y, maxf(pos.z, -LONG_AHEAD)) + (jab[0] as Vector3)
		rot = Vector3(rot.x * LONG_TIP, absf(rot.y) * LONG_TURN, rot.z) + (jab[1] as Vector3)
	var k: float = (0.0 if _built == "bat" else _kick) * minf(sqrt(stats.kick if stats != null else 1.0), 1.6)
	pos.z += k * kick_back
	rot.x += deg_to_rad(k * kick_pitch_deg)
	var low: float = _carried(delta)
	if low > 0.0:
		var hip: Array = WeaponModel.HIP[_built]
		var down: Array = WeaponModel.LOWERED[_built]
		pos += ((down[0] as Vector3) - (hip[0] as Vector3)) * low
		rot += ((down[1] as Vector3) - (hip[1] as Vector3)) * (PI / 180.0) * low
	if _built == "bat":
		pos += BAT_REST
		rot += (WeaponModel.HIP["bat"][1] as Vector3) * (PI / 180.0)
	_model.position = hold_position + _low() + pos
	_model.rotation = rot
	if not still or not _settled():
		_travel(off[2] as Dictionary, delta)


## Whether both hands have arrived on holds that stay put in the gun's frame.
func _settled() -> bool:
	for h: StringName in HANDS:
		if not _now.has(h) or _blend[h] < 1.0 or String(_now[h][0]) == String(ViewHands.VIEW):
			return false
	return true


func _low() -> Vector3:
	return (LOW.get(_built, Vector3.ZERO) as Vector3) * (1.0 - smoothstep(0.0, 1.0, _lifted))


## Time since the last shot over the time between shots (1 or more: ready again).
func _cycle() -> float:
	var interval: float = _weapon.shot_interval() if _weapon.stats() != null else 1.0
	return _since_fire / maxf(interval, 0.01)


## Moves each hand's hold to the tracks' current one, traveling over ViewHands.REACH_TIME on a change.
func _travel(holds: Dictionary, delta: float) -> void:
	for h: StringName in HANDS:
		var b: Array = holds.get(h, ["", NEAR[h]]) as Array
		if not _now.has(h):
			_now[h] = b
			_was[h] = b
			_blend[h] = 1.0
		elif not ViewHands._same(_now[h], b):
			_was[h] = _now[h]
			_now[h] = b
			_blend[h] = 0.0
		_blend[h] = minf(1.0, _blend[h] + delta / ViewHands.REACH_TIME)
		var w: float = smoothstep(0.0, 1.0, _blend[h])
		_points[h] = _at(_was[h]).lerp(_at(_now[h]), w)
		_tips[h] = lerpf(_fist(_was[h])[0], _fist(_now[h])[0], w)
		_straight[h] = lerpf(_free(_was[h]), _free(_now[h]), w)


## Whether hand `h` is off its rest hold (working the gun in a reload or between shots).
func _moved(h: StringName) -> bool:
	if not _now.has(h):
		return false
	var rest: Array = (WeaponModel.HAND_REST.get(_built, {}) as Dictionary).get(h, ["", NEAR[h]]) as Array
	return not ViewHands._same(_now[h], rest) or _blend[h] < 1.0


static func _fist(b: Array) -> Array:
	return FIST_GRIPS.get(StringName(b[2]), [0.0, Vector3.ZERO]) if b.size() > 2 else [0.0, Vector3.ZERO]


static func _free(b: Array) -> float:
	return 1.0 if b.size() > 2 and StringName(b[2]) in STRAIGHT else 0.0


## A hold's point in the gun's frame, following its part's current pose (as ViewHands._at).
func _at(b: Array) -> Vector3:
	var part := String(b[0])
	var off: Vector3 = (b[1] as Vector3) + (_fist(b)[1] as Vector3)
	if part == "" or _model == null:
		return off
	if part == String(ViewHands.VIEW):  # off the gun: as far from the gun's rest as in their own view
		var rest: Vector3 = hold_position + _low() + (BAT_REST if _built == "bat" else Vector3.ZERO)
		return _model.transform.affine_inverse() * (rest + off - (WeaponModel.HIP[_built][0] as Vector3))
	var p := _model.get_node_or_null(NodePath(part)) as Node3D
	return p.transform * off if p != null else off


func _rebuild() -> void:
	if _model != null:
		remove_child(_model)
		_model.free()
	_built = _weapon.weapon_id
	_act.reset(_built)
	_reloading = false
	_model = WeaponModel.build(_built)
	_model.position = hold_position
	add_child(_model)
	_now.clear()
	_points.clear()
	_posed_as = {}
	_hold = 0.0
	_last_frac = -1.0
	_glint = null
	if WeaponModel.has_scope(_model):
		_glint = ScopeGlint.new()
		var front: Node3D = _model.get_node_or_null(^"SightFront") as Node3D
		_glint.position = (front.position if front != null else Vector3(0, 0.08, -0.3)) + Vector3(0, 0, -0.03)
		_glint.setup(_weapon, _life, _aim)
		_model.add_child(_glint)
