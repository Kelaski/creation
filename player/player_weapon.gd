class_name PlayerWeapon
extends Node
## The player's gun: ammo, reloading, aiming and firing, ported from TagRush
## (scripts/player/player_weapons.gd _try_fire / _start_reload, player.gd _tick_timers) with its
## numbers unchanged. Player's _rollback_tick calls tick() after AbilitySlots.tick and before
## Motor.finish_tick. Everything in STATE_PROPS is saved and rewound by netfox, so your own game
## predicts ammo and reloads exactly as the host works them out. Hit detection is not here: each
## shot emits `shot` with its directions (the same on every replay of that tick) for Combat.
## Nothing here plays sound: PlayerEvents turns shot_count / reload_count into signals.

## A shot was fired on this tick. Emitted on every simulation of the tick, replays included
## (the directions are identical each time); Combat acts once per (player, tick).
signal shot(tick: int, dirs: PackedVector3Array)

## Weapon state netfox saves and rewinds (paths relative to this node).
const STATE_PROPS: PackedStringArray = [
	"ammo", "reloading", "fire_cd", "ads_t", "swing_t", "shot_count", "last_shot_tick", "reload_count",
]
const ADS_RATE: float = 7.0  ## ads_t per second (TagRush _local_visuals)
const SWING_RATE: float = 5.0  ## swing_t falls this much per second (TagRush _local_visuals)
const AIR_SPREAD: float = 1.6  ## AR spread multiplier while sliding or in the air
const EPS: float = 0.00001  ## a timer this close to 0 is done (2.1 s is 126 ticks, not 127)
const BAT_PROBES: Array[Vector2] = [Vector2.ZERO, Vector2(0.06, 0.0), Vector2(-0.06, 0.0), Vector2(0.0, -0.08)]

## Which weapon (an id in Weapons.ORDER). Call refill() after changing it.
@export var weapon_id: String = "ar"

# --- State (rewound by netfox)
var ammo: int = 0
var reloading: float = 0.0  ## time left on the reload (or on the current round)
var fire_cd: float = 0.0  ## time until the next shot can go
var ads_t: float = 0.0  ## 0 hip .. 1 fully aimed
var swing_t: float = 0.0  ## bat swing animation, 1 at the swing
var shot_count: int = 0  ## event counter: a shot (or swing) was fired
var last_shot_tick: int = -1
var reload_count: int = 0  ## event counter: a reload (or a round) was started

## Worked out each tick, used by shot_dirs (not state).
var _slots: AbilitySlots
var _owner_peer: int = 1  ## PlayerInput's authority: seeds the spread
var _air_spread: bool = false  ## sliding or airborne this tick


func _ready() -> void:
	refill()


func stats() -> WeaponStats:
	return Weapons.of(weapon_id)


## A full magazine with nothing running (spawning, changing weapon).
func refill() -> void:
	var w: WeaponStats = stats()
	ammo = w.mag if w != null else 0
	reloading = 0.0
	fire_cd = 0.0


## Time between shots. Passives can re-chamber the shotgun, sniper and launcher faster.
func shot_interval() -> float:
	var t: float = 1.0 / stats().rps
	if weapon_id in Weapons.RECHAMBER and _slots != null and _slots.passive != null:
		t *= _slots.passive.rechamber_mult(weapon_id)
	return t


## Time for a reload (or for one round, on weapons that load round by round).
func reload_time() -> float:
	var w: WeaponStats = stats()
	var t: float = w.reload_per_round if w.reload_per_round > 0.0 else w.reload
	if _slots != null and _slots.passive != null:
		t *= _slots.passive.reload_mult(weapon_id)
	return t


## One tick: timers, aiming, then the reload key and the trigger (TagRush's order).
func tick(input: PlayerInput, motor: Motor, slots: AbilitySlots, delta: float) -> void:
	_slots = slots
	_owner_peer = input.get_multiplayer_authority()
	_air_spread = motor.sliding or not motor.on_floor_now()
	if fire_cd > 0.0:
		fire_cd -= delta  # may go a little below 0: the next shot keeps that, so the rate is exact
	swing_t = maxf(0.0, swing_t - delta * SWING_RATE)
	if reloading > 0.0:
		reloading -= delta
		if reloading <= EPS:
			reloading = 0.0
			var w: WeaponStats = stats()
			ammo = mini(ammo + 1, w.mag) if w.reload_per_round > 0.0 else w.mag
			if ammo < w.mag:
				_start_reload()  # the next round
	ads_t = move_toward(ads_t, 1.0 if input.ads_held else 0.0, delta * ADS_RATE)
	if input.reload_pressed:
		_start_reload()
	if input.fire_held:
		_try_fire(input, slots.current_tick)
	if fire_cd < 0.0:
		fire_cd = 0.0  # a trigger left alone doesn't bank shots


## Spread directions for a shot on `tick` aimed along `aim` (forward is -z). Seeded from the
## player and the tick, so every replay of the tick, and the host, gets the same ones.
func shot_dirs(tick: int, aim: Basis) -> PackedVector3Array:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash([_owner_peer, tick])
	var w: WeaponStats = stats()
	var dirs := PackedVector3Array()
	match weapon_id:
		"ar":
			var spread: float = lerpf(w.hip, w.ads, ads_t)
			if _air_spread:
				spread *= AIR_SPREAD
			dirs.append(_spread_dir(rng, aim, spread))
		"sniper":
			dirs.append(_spread_dir(rng, aim, lerpf(w.hip, w.ads, ads_t)))
		"shotgun":
			var sg: ShotgunStats = w as ShotgunStats
			for i: int in sg.pellets:
				dirs.append(_spread_dir(rng, aim, sg.cone * 0.5))
		"bat":
			for off: Vector2 in BAT_PROBES:
				dirs.append((-aim.z + aim.x * off.x + aim.y * off.y).normalized())
		_:
			dirs.append(-aim.z)
	return dirs


func _spread_dir(rng: RandomNumberGenerator, b: Basis, deg: float) -> Vector3:
	var fwd: Vector3 = -b.z
	if deg <= 0.0:
		return fwd
	var a: float = rng.randf() * TAU
	var rr: float = sqrt(rng.randf()) * tan(deg_to_rad(deg))
	return (fwd + b.x * cos(a) * rr + b.y * sin(a) * rr).normalized()


func _start_reload() -> void:
	if weapon_id == "bat" or reloading > 0.0:
		return
	if ammo >= stats().mag:
		return
	reloading = reload_time()
	reload_count += 1


func _try_fire(input: PlayerInput, tick: int) -> void:
	if fire_cd > EPS:
		return
	var w: WeaponStats = stats()
	if reloading > 0.0:
		if w.reload_per_round <= 0.0 or ammo <= 0:
			return
		reloading = 0.0  # firing cancels a round-by-round reload
	if weapon_id != "bat" and ammo <= 0:
		_start_reload()
		return
	# TagRush sets fire_cd = shot_interval(); keeping the part of a tick it overshot by makes
	# 9.5 shots/s really 9.5 at 60 ticks/s (not one shot every 7 ticks).
	fire_cd += shot_interval()
	if weapon_id == "bat":
		swing_t = 1.0
	else:
		ammo -= 1
		if ammo <= 0:
			_start_reload()
	shot_count += 1
	last_shot_tick = tick
	var aim: Basis = Basis(Vector3.UP, input.yaw) * Basis(Vector3.RIGHT, input.pitch)
	shot.emit(tick, shot_dirs(tick, aim))
