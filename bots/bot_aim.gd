class_name BotAim
extends RefCounted
## A bot's look, turned the way a person turns a mouse (docs/decisions/2026-12-10-lobby-bots.md):
## big corrections are flicks whose time grows with their size and whose speed rises and falls
## like a bell (the clips: 0.05 s for a few degrees, 0.13 s for 15-45, 0.25 s for 45-90, 0.4 s
## past that; tools/bots/clip_stats.json), small ones are smooth tracking, a flick lands a little
## off and corrects, and the aim drifts slowly around the target instead of sitting on it.
## Host only, never rollback state: the yaw and pitch it produces are the tick's recorded input.

## Flick time (s) = FLICK_BASE + FLICK_PER_DEG * degrees, times the skill's flick_scale.
const FLICK_BASE: float = 0.05
const FLICK_PER_DEG: float = 0.0037
## An error this big (degrees) starts a flick; smaller ones are tracked.
const FLICK_MIN_DEG: float = 6.0
## A smooth-damped turn is within a few percent of its target after about this many smooth times.
const SETTLE_SMOOTH_TIMES: float = 2.4
## Seconds the wander takes to drift somewhere new, and a flick's landing error takes to correct.
const WANDER_TIME: float = 0.35
const CORRECT_TIME: float = 0.14
const PITCH_LIMIT: float = deg_to_rad(PlayerInput.PITCH_LIMIT_DEG)

var yaw: float = 0.0
var pitch: float = 0.0
var rng: RandomNumberGenerator = RandomNumberGenerator.new()

var _yaw_v: float = 0.0  ## radians per second
var _pitch_v: float = 0.0
var _flick_left: float = 0.0
var _flick_time: float = 0.0
var _flick_bias: Vector2 = Vector2.ZERO  ## radians (yaw, pitch) the running flick will land off by
var _wander: Vector2 = Vector2.ZERO  ## radians (yaw, pitch)


## Looks straight there (spawning, respawning): no turn to make.
func snap(to_yaw: float, to_pitch: float) -> void:
	yaw = to_yaw
	pitch = clampf(to_pitch, -PITCH_LIMIT, PITCH_LIMIT)
	_yaw_v = 0.0
	_pitch_v = 0.0
	_flick_left = 0.0
	_flick_bias = Vector2.ZERO


## True while a flick is under way (the trigger waits for it to land).
func flicking() -> bool:
	return _flick_left > 0.0


## How fast the view is turning, degrees per second.
func turn_speed_deg() -> float:
	return rad_to_deg(Vector2(_yaw_v * cos(pitch), _pitch_v).length())


## How far the look is from (`to_yaw`, `to_pitch`), in degrees on screen.
func error_deg(to_yaw: float, to_pitch: float) -> float:
	return rad_to_deg(Vector2(angle_difference(yaw, to_yaw) * cos(pitch), to_pitch - pitch).length())


## One step of `dt` seconds toward (`want_yaw`, `want_pitch`). `target_speed_deg` is how fast the
## target crosses the view (degrees per second): faster targets are held less steadily.
## `steady` scales the wander (1 in a fight, less when just looking around).
func step(want_yaw: float, want_pitch: float, dt: float, skill: BotSkill,
		target_speed_deg: float = 0.0, steady: float = 1.0) -> void:
	if dt <= 0.0:
		return
	_drift(dt, skill, target_speed_deg, steady)
	var goal_yaw: float = want_yaw + _wander.x + _flick_bias.x
	var goal_pitch: float = clampf(want_pitch + _wander.y + _flick_bias.y, -PITCH_LIMIT, PITCH_LIMIT)
	var err: float = error_deg(goal_yaw, goal_pitch)
	if _flick_left <= 0.0:
		_flick_bias = _flick_bias.lerp(Vector2.ZERO, 1.0 - exp(-dt / CORRECT_TIME))  # the correction
		if err > FLICK_MIN_DEG:
			_flick_time = (FLICK_BASE + FLICK_PER_DEG * err) * skill.flick_scale
			_flick_left = _flick_time
			var off: float = deg_to_rad(err) * skill.flick_error
			_flick_bias = Vector2(rng.randfn(0.0, off), rng.randfn(0.0, off * 0.6))
	var smooth: float = _flick_time / SETTLE_SMOOTH_TIMES if _flick_left > 0.0 else skill.track_time
	var max_v: float = deg_to_rad(skill.max_turn)
	var y: Array[float] = _damp(yaw, yaw + angle_difference(yaw, goal_yaw), _yaw_v, smooth, max_v, dt)
	yaw = wrapf(y[0], -PI, PI)
	_yaw_v = y[1]
	var p: Array[float] = _damp(pitch, goal_pitch, _pitch_v, smooth, max_v, dt)
	pitch = clampf(p[0], -PITCH_LIMIT, PITCH_LIMIT)
	_pitch_v = p[1]
	_flick_left = maxf(0.0, _flick_left - dt)


## The slow drift of the aim around its target (an Ornstein-Uhlenbeck walk): smooth, never jitter.
func _drift(dt: float, skill: BotSkill, target_speed_deg: float, steady: float) -> void:
	var sd: float = deg_to_rad(skill.wander_deg + skill.wander_per_speed * target_speed_deg / 100.0) * steady
	var k: float = sqrt(2.0 * dt / WANDER_TIME)
	_wander.x += -_wander.x * dt / WANDER_TIME + rng.randfn(0.0, sd) * k
	_wander.y += -_wander.y * dt / WANDER_TIME + rng.randfn(0.0, sd * 0.6) * k


## A critically damped spring toward `target` (Game Programming Gems 4, 1.10): returns the new
## value and speed. The speed rises and falls smoothly, as a hand's does.
static func _damp(current: float, target: float, vel: float, smooth: float, max_speed: float, dt: float) -> Array[float]:
	smooth = maxf(smooth, 0.0001)
	var omega: float = 2.0 / smooth
	var x: float = omega * dt
	var e: float = 1.0 / (1.0 + x + 0.48 * x * x + 0.235 * x * x * x)
	var change: float = clampf(current - target, -max_speed * smooth, max_speed * smooth)
	var temp: float = (vel + omega * change) * dt
	var new_vel: float = (vel - omega * temp) * e
	var out: float = (current - change) + (change + temp) * e
	if (target - current > 0.0) == (out > target):  # never past the target in one step
		out = target
		new_vel = 0.0
	return [out, new_vel]
