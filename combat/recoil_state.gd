class_name RecoilState
extends RefCounted
## One shooter's place in a gun's recoil pattern (RifleStats.pattern), kept by the shooter's own
## game: shot n of a spray always kicks the same way, the spray restarts after a pause, and a
## very slight part of the climb comes back once the gun stops. Only the local player's look is
## moved, as the straight kick always was.

var shots: int = 0
var _last_time: float = -1.0e9
var _climbed: Vector2 = Vector2.ZERO  ## degrees since the spray began (x sideways, y up)
var _returning: Vector2 = Vector2.ZERO  ## degrees of return still to give
var _return_rate: Vector2 = Vector2.ZERO  ## degrees per second the return is given at
var _gliding: Vector2 = Vector2.ZERO  ## degrees of kick the look has still to move
var _glide_rate: Vector2 = Vector2.ZERO  ## degrees per second it moves at


## The aim's kick for the next shot at `now` (s), in degrees: x sideways (+ right), y up. `scale`
## is the gun's kick, which sets how big the pattern is (smaller aimed in). The look doesn't move
## yet: `glide` hands the kick out over the next frames.
func shot(stats: RifleStats, scale: float, now: float) -> Vector2:
	if now - _last_time > stats.pattern_reset:
		shots = 0
		_climbed = Vector2.ZERO
	_returning = Vector2.ZERO
	_return_rate = Vector2.ZERO
	var n: int = stats.pattern.size()
	var step: Vector2 = Vector2.ZERO
	if n > 0:
		step = stats.pattern[mini(shots, n - 1)] * scale * PER_UNIT
	shots += 1
	_last_time = now
	_climbed += step
	_gliding += step  # with whatever the last shot had left
	_glide_rate = _gliding / maxf(stats.pattern_smooth, 0.001)
	return step


## The degrees (same axes as `shot`) to move the look this frame, `dt` s long: the kick, at an even
## speed over `pattern_smooth`.
func glide(dt: float) -> Vector2:
	if _gliding == Vector2.ZERO:
		return Vector2.ZERO
	var part: Vector2 = _glide_rate * dt
	if part.length() >= _gliding.length() - 0.00001:
		part = _gliding
		_gliding = Vector2.ZERO
	else:
		_gliding -= part
	return part


## The degrees (same axes as `shot`) to move the look back this frame, `dt` s long: after the
## pause the climb returns `pattern_return` of itself over RETURN_TIME, once. Else zero.
func settle(stats: RifleStats, now: float, dt: float) -> Vector2:
	if shots > 0 and now - _last_time > stats.pattern_reset:
		_returning = -_climbed * stats.pattern_return
		_return_rate = _returning / RETURN_TIME
		_climbed = Vector2.ZERO
		shots = 0
	if _returning == Vector2.ZERO:
		return Vector2.ZERO
	var part: Vector2 = _return_rate * dt
	if part.length() >= _returning.length():
		part = _returning
		_returning = Vector2.ZERO
	else:
		_returning -= part
	return part


const RETURN_TIME: float = 0.3  ## s a return takes
## Degrees of kick per point of a weapon's `kick` (TagRush: every shot lifted the look by kick * 0.35).
const PER_UNIT: float = 0.35
