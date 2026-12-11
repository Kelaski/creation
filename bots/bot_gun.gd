class_name BotGun
extends RefCounted
## How a bot uses whatever weapon it holds (docs/decisions/2026-12-10-lobby-bots.md): the range it
## likes, where it aims (the target as it saw it a moment ago, led by its skill; a grenade's arc),
## when the trigger goes down (only once the aim is on, after its trigger delay, in bursts with the
## rifle at range, scoped with the sniper) and when it reloads. Host only.

## The range each weapon is fought at (m).
const RANGE: Dictionary[String, float] = {"ar": 15.0, "shotgun": 6.0, "sniper": 32.0, "gl": 14.0, "bat": 0.0}
## Half a body's width (m): what "on target" is measured against.
const BODY_HALF: float = 0.33
## The rifle is fired in bursts past this range (m).
const BURST_RANGE: float = 20.0
## The sniper scopes in past this range, the rifle aims down sights past this one (m).
const SCOPE_RANGE: float = 7.0
const RIFLE_ADS_RANGE: float = 22.0
## The bat swings when the target is this close (m): its reach plus the dash a swing gives.
const BAT_SWING_RANGE: float = 3.4
## ...and its hit box stays live for the swing, carried along by the dash: this much of the speed
## after the dash is added to that range (s). A bat only hurts at speed (BatStats.dmg_speed_min).
const BAT_CARRY: float = 0.38
## The shotgun isn't worth firing past this (m).
const SHOTGUN_MAX: float = 17.0

var rng: RandomNumberGenerator = RandomNumberGenerator.new()

# --- This tick's decision
var fire: bool = false
var ads: bool = false
var reload: bool = false

var _intent_for: float = 0.0  ## seconds the aim has been on target
var _off_for: float = 0.0  ## seconds it has been off
var _burst_left: int = 0
var _burst_pause_until: float = 0.0
var _shots_seen: int = 0
var _aim_head: bool = false
var _aim_pick_until: float = 0.0


func reset() -> void:
	fire = false
	ads = false
	reload = false
	_intent_for = 0.0
	_off_for = 0.0
	_burst_left = 0


## The range this weapon wants (m). True from `rushes` for the ones that close in.
static func want_range(weapon_id: String) -> float:
	return float(RANGE.get(weapon_id, 12.0))


static func rushes(weapon_id: String) -> bool:
	return weapon_id == "bat" or weapon_id == "shotgun"


## The point to aim at for target `c` (seen now): the body or head as it was `skill.aim_delay`
## ago, moved on by its speed as far as the skill leads; for the launcher, the arc that lands there.
func aim_point(me: Player, c: BotSenses.Contact, now: float, skill: BotSkill) -> Vector3:
	var weapon_id: String = me.weapon.weapon_id
	if now >= _aim_pick_until:  # head or chest, chosen for a while, not shot by shot
		_aim_head = rng.randf() < skill.head_share and weapon_id != "gl" and weapon_id != "bat"
		_aim_pick_until = now + rng.randf_range(0.8, 2.0)
	var eye: Vector3 = me.motor.eye_position()
	var seen: Vector3 = c.pos_at(now, skill.aim_delay)
	var lead_t: float = skill.aim_delay + skill.track_time
	if weapon_id == "gl":
		var d: float = Vector2(seen.x - eye.x, seen.z - eye.z).length()
		lead_t += d / maxf(_grenade_speed(me), 1.0)
	var feet: Vector3 = seen + c.last_vel * lead_t * skill.lead
	if weapon_id == "gl":
		return _arc_point(eye, feet + Vector3(0.0, 0.2, 0.0), _grenade_speed(me))
	return feet + Vector3(0.0, BotSenses.HEAD if _aim_head else BotSenses.CHEST, 0.0)


## Decides the trigger, sights and reload for this tick. `off_deg` is how far the look is from
## the aim point; `dist` to the target; `clear` whether the line to it is open; `hold` stops the
## trigger (a Bubble, spawn protection, an ambush).
func decide(me: Player, has_target: bool, off_deg: float, dist: float, clear: bool, hold: bool,
		flicking: bool, now: float, dt: float, skill: BotSkill) -> void:
	var w: PlayerWeapon = me.weapon
	var id: String = w.weapon_id
	reload = false
	ads = has_target and ((id == "sniper" and dist > SCOPE_RANGE) or (id == "ar" and dist > RIFLE_ADS_RANGE))
	if not has_target:
		fire = false
		_intent_for = 0.0
		_off_for = 0.0
		var mag: int = w.stats().mag
		reload = id != "bat" and w.reloading <= 0.0 and mag > 0 and w.ammo * 2 <= mag
		return
	var window: float = maxf(rad_to_deg(atan2(BODY_HALF, maxf(dist, 0.5))) * skill.fire_window, 0.5)
	var on: bool = clear and not hold
	match id:
		"shotgun":
			on = on and dist < SHOTGUN_MAX and off_deg < window + (w.stats() as ShotgunStats).cone * 0.3
		"gl":
			on = on and off_deg < 3.0
		"bat":
			var bat: BatStats = w.stats() as BatStats
			var flat: float = Vector2(me.velocity.x, me.velocity.z).length()
			var after: float = minf(flat + bat.boost, maxf(bat.boost_cap, flat)) if bat != null else flat
			# ...or from far off, as the dash that closes the gap (it is ready again on arrival).
			on = on and off_deg < 20.0 and (dist < BAT_SWING_RANGE + after * BAT_CARRY or dist > after * bat.swing_interval() * 0.8)
		"sniper":
			on = on and off_deg < window and (not ads or w.ads_t > 0.85) and not flicking
		_:
			on = on and off_deg < window * 1.5
	if on:
		_intent_for += dt
		_off_for = 0.0
	else:
		_off_for += dt
		_intent_for = 0.0
	if not fire and _intent_for >= skill.trigger_delay:
		fire = true
		_burst_left = rng.randi_range(4, 9)
	elif fire and _off_for >= skill.trigger_delay * (1.0 if id == "ar" else 0.3):
		fire = false
	# The rifle at range: short bursts, so the spray never climbs away (people tap at range).
	if id == "ar":
		if w.shot_count != _shots_seen:
			_burst_left -= w.shot_count - _shots_seen
			_shots_seen = w.shot_count
		if fire and dist > BURST_RANGE and _burst_left <= 0 and now >= _burst_pause_until:
			_burst_pause_until = now + rng.randf_range(0.12, 0.3) * skill.flick_scale
			_burst_left = rng.randi_range(4, 9)
		if now < _burst_pause_until:
			fire = false
	else:
		_shots_seen = w.shot_count


## Yaw and pitch that look from `eye` at `point`.
static func angles_to(eye: Vector3, point: Vector3) -> Vector2:
	var d: Vector3 = point - eye
	var flat: float = Vector2(d.x, d.z).length()
	return Vector2(atan2(-d.x, -d.z), atan2(d.y, maxf(flat, 0.0001)))


static func _grenade_speed(me: Player) -> float:
	return Weapons.grenade_speed(me.velocity.length())  # as CombatHazards.launch_grenade


## A point to aim at so a grenade leaving `eye` at `speed` lands on `target` (the low arc; the
## target itself when it is out of reach).
static func _arc_point(eye: Vector3, target: Vector3, speed: float) -> Vector3:
	var g: float = (Weapons.of("gl") as LauncherStats).grenade_gravity
	var d: float = Vector2(target.x - eye.x, target.z - eye.z).length()
	var dy: float = target.y - eye.y
	var v2: float = speed * speed
	var disc: float = v2 * v2 - g * (g * d * d + 2.0 * dy * v2)
	if disc < 0.0 or d < 0.5 or g <= 0.0:
		return target
	var angle: float = atan2(v2 - sqrt(disc), g * d)
	return Vector3(target.x, eye.y + tan(angle) * d, target.z)
