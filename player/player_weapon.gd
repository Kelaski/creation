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
## The bat's swing is live on this tick (its first tick included), aimed along `dir` since the
## swing began on `start_tick`. Emitted on every simulation of the tick, as `shot`; Combat tests
## its hit box once per (player, tick).
signal swinging(tick: int, dir: Vector3, start_tick: int)
## The quick melee `count` (melee_count) can land on this tick, aimed along `dir`. Emitted on every
## simulation of the tick, as `shot`.
signal punching(tick: int, dir: Vector3, count: int)

## Weapon state netfox saves and rewinds (paths relative to this node).
const STATE_PROPS: PackedStringArray = [
	"ammo", "reloading", "fire_cd", "ads_t", "swing_t", "shot_count", "last_shot_tick", "reload_count",
	"fresh_click", "reload_full", "swing_dir", "melee_cd", "melee_count",
]
static var _NET: PackedState = PackedState.new(STATE_PROPS)
## What other players' games get instead (see Player.view_state): the fields anything outside this
## component reads (events, visuals, abilities, combat). The rest only drives this player's own
## simulation, which only its own game and the host run.
const VIEW_PROPS: PackedStringArray = [
	"ammo", "reloading", "ads_t", "swing_t", "shot_count", "last_shot_tick",
	"reload_count", "reload_full", "melee_count",
]
static var _VIEW: PackedState = PackedState.new(VIEW_PROPS)
var view_state: Variant:
	get:
		return _pack_view()
	set(v):
		_unpack_view(v)
## All of STATE_PROPS as one value: what netfox records and sends (see PackedState).
var net_state: Variant:
	get:
		return _pack_state()
	set(v):
		_unpack_state(v)

const AIR_SPREAD: float = 1.6  ## AR spread multiplier while sliding or in the air

## Which weapon (an id in Weapons.ORDER). Call refill() after changing it.
@export var weapon_id: String = "ar"

# --- State (rewound by netfox)
var ammo: int = 0
var reloading: float = 0.0  ## time left on the reload (or on the current round)
var fire_cd: float = 0.0  ## time until the next shot can go
var ads_t: float = 0.0  ## 0 hip .. 1 fully aimed
var swing_t: float = 0.0  ## bat swing: 1 as it starts, 0 once it is over (BatStats.swing_time later); the hit box is live above 0
var swing_dir: Vector3 = Vector3.ZERO  ## the aim the bat's swing began with (its hit box keeps it)
var shot_count: int = 0  ## event counter: a shot (or swing) was fired
var last_shot_tick: int = -1
var reload_count: int = 0  ## event counter: a reload (or a round) was started
var fresh_click: bool = false  ## Reloader refilled the gun with the trigger held: the next shot waits for a new click
var reload_full: bool = false  ## this reload refills the whole magazine at once (the shotgun from empty)
var melee_cd: float = 0.0  ## time until the next quick melee can go
var melee_count: int = 0  ## event counter: a quick melee began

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
	reload_full = false
	fire_cd = 0.0
	fresh_click = false
	swing_t = 0.0
	swing_dir = Vector3.ZERO
	melee_cd = 0.0


## Reloader: a full magazine at once, and no reload or re-chamber to wait for. Guns that fire one
## click at a time (not the AR) wait for a new click if the trigger is held, so it isn't wasted.
func refill_on_kill(fire_held: bool) -> void:
	var punch: float = melee_cd
	refill()
	melee_cd = punch  # a kill does not bring the next punch sooner
	fresh_click = weapon_id != "ar" and fire_held


## Time between shots. Passives can re-chamber the shotgun, sniper and launcher faster.
func shot_interval() -> float:
	var bat: BatStats = stats() as BatStats
	if bat != null:
		return bat.swing_interval()
	var t: float = 1.0 / stats().rps
	if weapon_id in Weapons.RECHAMBER and _slots != null and _slots.passive != null:
		t *= _slots.passive.rechamber_mult(weapon_id)
	return t


## Time for a reload (or for one round, on weapons that load round by round).
func reload_time() -> float:
	var w: WeaponStats = stats()
	var t: float = w.reload_per_round if w.reload_per_round > 0.0 else w.reload
	if _slots != null and _slots.passive != null:
		t *= _slots.passive.reload_mult(_slots, weapon_id)
	return t


## How long the reload now running takes in all: reload_time(), or for a full reload from empty on
## a round-by-round weapon, empty_reload_rounds rounds' worth.
func reload_duration() -> float:
	return reload_time() * stats().empty_reload_rounds if reload_full else reload_time()


## Whether aiming is held back now: the bat never aims; the sniper drops its scope while its bolt
## cycles after a shot, while it reloads (as Counter-Strike's AWP) and while it punches, and goes back to
## it if aim is still held.
func ads_blocked() -> bool:
	return weapon_id == "bat" or (weapon_id == "sniper" and (fire_cd > 0.0 or reloading > 0.0 or melee_cd > 0.0))


## One tick: timers, aiming, then the reload key and the trigger (TagRush's order).
func tick(input: PlayerInput, motor: Motor, slots: AbilitySlots, delta: float) -> void:
	_slots = slots
	_owner_peer = input.player_id()
	_air_spread = motor.sliding or not motor.on_floor_now()
	fire_cd = maxf(0.0, fire_cd - delta)
	if swing_t > 0.0:
		var bat: BatStats = stats() as BatStats
		swing_t = maxf(0.0, swing_t - delta / bat.swing_time) if bat != null and bat.swing_time > 0.0 else 0.0
	if reloading > 0.0:
		reloading -= delta
		if reloading <= 0.0:
			reloading = 0.0
			var w: WeaponStats = stats()
			ammo = mini(ammo + 1, w.mag) if w.reload_per_round > 0.0 and not reload_full else w.mag
			reload_full = false
			if ammo < w.mag:
				_start_reload()  # the next round
	_tick_melee(input, slots, delta)
	ads_t = move_toward(ads_t, 1.0 if input.ads_held and not ads_blocked() else 0.0, delta / maxf(stats().aim_time, 0.01))
	if input.reload_pressed:
		_start_reload()
	if fresh_click and not input.fire_held:
		fresh_click = false
	if input.fire_held and not fresh_click:
		_try_fire(input, motor, slots.current_tick)
	if swing_t > 0.0 and weapon_id == "bat":
		swinging.emit(slots.current_tick, swing_dir, last_shot_tick)


## How much the view is magnified now: 1 at the hip, the weapon's `zoom` fully aimed, blended by
## ads_t. The camera narrows by it and the mouse turns slower by it.
func zoom_now() -> float:
	var w: WeaponStats = stats()
	return lerpf(1.0, maxf(w.zoom if w != null else 1.0, 0.01), ads_t)


## The spread (degrees) a shot has right now: hip to ADS by ads_t, the AR wider in the air or
## sliding, the shotgun's pellet cone. Shots and the crosshair both read it.
func spread_deg() -> float:
	var w: WeaponStats = stats()
	match weapon_id:
		"ar":
			var spread: float = lerpf(w.hip, w.ads, ads_t)
			return spread * AIR_SPREAD if _air_spread else spread
		"sniper":
			return lerpf(w.hip, w.ads, ads_t)
		"shotgun":
			return (w as ShotgunStats).cone * 0.5
	return 0.0


## A number for what the reload being done brings with it (GunAct.pick), the same in everyone's game
## without sending it: the player's name there is their peer id.
func reload_roll() -> int:
	return hash([String(get_parent().name), reload_count])


## Spread directions for a shot on `tick` aimed along `aim` (forward is -z). Seeded from the
## player and the tick, so every replay of the tick, and the host, gets the same ones.
func shot_dirs(tick: int, aim: Basis) -> PackedVector3Array:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash([_owner_peer, tick])
	var w: WeaponStats = stats()
	var dirs := PackedVector3Array()
	match weapon_id:
		"ar", "sniper":
			dirs.append(_spread_dir(rng, aim, spread_deg()))
		"shotgun":
			var sg: ShotgunStats = w as ShotgunStats
			for i: int in sg.pellets:
				dirs.append(_spread_dir(rng, aim, spread_deg()))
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


## The quick melee: it holds shooting for melee_fire_delay, waits for a bat swing to end, and breaks off a
## reload (what is loaded stays in). With the gun empty the reload starts over once the punch is done.
func _tick_melee(input: PlayerInput, slots: AbilitySlots, delta: float) -> void:
	var w: WeaponStats = stats()
	if melee_cd > 0.0:
		melee_cd = maxf(0.0, melee_cd - delta)
		if melee_cd <= 0.0 and ammo <= 0 and not input.melee_held:
			_start_reload()
	if input.melee_held and melee_cd <= 0.0 and swing_t <= 0.0:
		melee_cd = w.melee_interval
		melee_count += 1
		reloading = 0.0
		reload_full = false
		slots.end_invis()
	if melee_cd > 0.0 and w.melee_interval - melee_cd < w.melee_time:
		var aim: Basis = Basis(Vector3.UP, input.yaw) * Basis(Vector3.RIGHT, input.pitch)
		punching.emit(slots.current_tick, -aim.z, melee_count)


func _start_reload() -> void:
	if weapon_id == "bat" or reloading > 0.0:
		return
	if ammo >= stats().mag:
		return
	# From empty, a round-by-round weapon with empty_reload_rounds set loads the lot in one go,
	# quicker than round by round, and cannot be canceled (there is nothing to fire till it ends).
	reload_full = ammo <= 0 and stats().reload_per_round > 0.0 and stats().empty_reload_rounds > 0.0
	reloading = reload_duration()
	reload_count += 1


func _try_fire(input: PlayerInput, motor: Motor, tick: int) -> void:
	var w: WeaponStats = stats()
	if fire_cd > 0.0 or (melee_cd > 0.0 and w.melee_interval - melee_cd < w.melee_fire_delay):
		return
	if reloading > 0.0:
		if ammo <= 0:
			return
		reloading = 0.0  # firing cancels a reload with rounds left (the magazine stays as it was)
	if weapon_id != "bat" and ammo <= 0:
		_start_reload()
		return
	fire_cd = shot_interval()  # as TagRush: at 60 ticks/s the AR fires every 7 ticks
	var aim: Basis = Basis(Vector3.UP, input.yaw) * Basis(Vector3.RIGHT, input.pitch)
	if weapon_id == "bat":
		# The swing: a dash where you aim (once), and a hit box that keeps that aim while it lasts.
		var bat: BatStats = w as BatStats
		swing_t = 1.0
		swing_dir = -aim.z
		motor.redirect(swing_dir, bat.boost, bat.boost_cap)
	else:
		ammo -= 1
		if ammo <= 0:
			_start_reload()
	shot_count += 1
	last_shot_tick = tick
	if _slots != null:
		_slots.end_invis()  # firing breaks Hider invisibility (TagRush _try_fire)
	shot.emit(tick, shot_dirs(tick, aim))


#region generated: packed state (tests/headless/packed_codegen_check -- --write). Do not edit.
# The same bytes as PackedState gives for STATE_PROPS and VIEW_PROPS, reading the fields directly.

func _pack_state() -> PackedByteArray:
	var b := StreamPeerBuffer.new()
	b.resize(2)
	b.seek(2)
	var m0: int = 0
	var m1: int = 0
	if ammo != 0:
		b.put_32(ammo)
		m0 |= 1
	if reloading != 0.0:
		b.put_float(reloading)
		m0 |= 2
	if fire_cd != 0.0:
		b.put_float(fire_cd)
		m0 |= 4
	if ads_t != 0.0:
		b.put_float(ads_t)
		m0 |= 8
	if swing_t != 0.0:
		b.put_float(swing_t)
		m0 |= 16
	if shot_count != 0:
		b.put_32(shot_count)
		m0 |= 32
	if last_shot_tick != 0:
		b.put_32(last_shot_tick)
		m0 |= 64
	if reload_count != 0:
		b.put_32(reload_count)
		m0 |= 128
	if fresh_click:
		m1 |= 1
	if reload_full:
		m1 |= 2
	if swing_dir != Vector3.ZERO:
		b.put_float(swing_dir.x)
		b.put_float(swing_dir.y)
		b.put_float(swing_dir.z)
		m1 |= 4
	if melee_cd != 0.0:
		b.put_float(melee_cd)
		m1 |= 8
	if melee_count != 0:
		b.put_32(melee_count)
		m1 |= 16
	var out: PackedByteArray = b.data_array
	out[0] = m0
	out[1] = m1
	return out


func _unpack_state(data: Variant) -> bool:
	if not data is PackedByteArray or (data as PackedByteArray).size() < 2:
		return false
	var d: PackedByteArray = data
	var b := StreamPeerBuffer.new()
	b.data_array = d
	b.seek(2)
	var m0: int = d[0]
	var m1: int = d[1]
	ammo = b.get_32() if m0 & 1 else 0
	reloading = b.get_float() if m0 & 2 else 0.0
	fire_cd = b.get_float() if m0 & 4 else 0.0
	ads_t = b.get_float() if m0 & 8 else 0.0
	swing_t = b.get_float() if m0 & 16 else 0.0
	shot_count = b.get_32() if m0 & 32 else 0
	last_shot_tick = b.get_32() if m0 & 64 else 0
	reload_count = b.get_32() if m0 & 128 else 0
	fresh_click = m1 & 1 != 0
	reload_full = m1 & 2 != 0
	swing_dir = Vector3(b.get_float(), b.get_float(), b.get_float()) if m1 & 4 else Vector3.ZERO
	melee_cd = b.get_float() if m1 & 8 else 0.0
	melee_count = b.get_32() if m1 & 16 else 0
	return true


func _pack_view() -> PackedByteArray:
	var b := StreamPeerBuffer.new()
	b.resize(2)
	b.seek(2)
	var m0: int = 0
	var m1: int = 0
	if ammo != 0:
		b.put_32(ammo)
		m0 |= 1
	if reloading != 0.0:
		b.put_float(reloading)
		m0 |= 2
	if ads_t != 0.0:
		b.put_float(ads_t)
		m0 |= 4
	if swing_t != 0.0:
		b.put_float(swing_t)
		m0 |= 8
	if shot_count != 0:
		b.put_32(shot_count)
		m0 |= 16
	if last_shot_tick != 0:
		b.put_32(last_shot_tick)
		m0 |= 32
	if reload_count != 0:
		b.put_32(reload_count)
		m0 |= 64
	if reload_full:
		m0 |= 128
	if melee_count != 0:
		b.put_32(melee_count)
		m1 |= 1
	var out: PackedByteArray = b.data_array
	out[0] = m0
	out[1] = m1
	return out


func _unpack_view(data: Variant) -> bool:
	if not data is PackedByteArray or (data as PackedByteArray).size() < 2:
		return false
	var d: PackedByteArray = data
	var b := StreamPeerBuffer.new()
	b.data_array = d
	b.seek(2)
	var m0: int = d[0]
	var m1: int = d[1]
	ammo = b.get_32() if m0 & 1 else 0
	reloading = b.get_float() if m0 & 2 else 0.0
	ads_t = b.get_float() if m0 & 4 else 0.0
	swing_t = b.get_float() if m0 & 8 else 0.0
	shot_count = b.get_32() if m0 & 16 else 0
	last_shot_tick = b.get_32() if m0 & 32 else 0
	reload_count = b.get_32() if m0 & 64 else 0
	reload_full = m0 & 128 != 0
	melee_count = b.get_32() if m1 & 1 else 0
	return true

#endregion
