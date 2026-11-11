@tool
class_name MoveMath
## TagRush's movement formulas as pure functions: no node or physics access, so they test in isolation.


## Air movement. Below your run speed you speed up and steer freely; above it, it works like
## Titanfall / Source air strafing: strafing while you turn adds a little speed (up to
## air_speed_limit), pushing straight on adds nothing. `side` is the A / D part of your input:
## when it's held, only it counts, so holding W while strafing doesn't get in the way.
static func air_strafe(hvel: Vector3, wish: Vector3, side: Vector3, base: float, speed_mult: float, accel_mult: float, strafe_mult: float, t: MoveTuning, delta: float) -> Vector3:
	if wish == Vector3.ZERO:
		return hvel
	var speed: float = hvel.length()
	if speed < base:
		var slow: Vector3 = hvel + wish * t.air_accel * accel_mult * delta
		if slow.length() > base:
			slow = slow.normalized() * base
		return slow
	var wd: Vector3 = (side if side.length() > 0.1 else wish).normalized()
	var add: float = t.air_wish_cap - hvel.dot(wd)
	if add <= 0.0:
		return hvel
	var out: Vector3 = hvel + wd * minf(t.air_strafe_accel * strafe_mult * delta, add)
	var limit: float = maxf(speed, t.air_speed_limit * speed_mult)
	if out.length() > limit:
		out = out.normalized() * limit
	return out


## Extra slide speed from landing hard: a share of the fall speed beyond land_slide_min_fall.
static func landing_bonus(fall: float, t: MoveTuning) -> float:
	return maxf(0.0, fall - t.land_slide_min_fall) * t.land_slide_gain


## 1.0 for your free wall jumps, then 0.75, 0.56, 0.42... for each extra one until you touch the floor.
static func wall_fatigue(wall_jumps: int, free: int, t: MoveTuning) -> float:
	return pow(t.walljump_fatigue, maxi(0, wall_jumps - free))


## Gravity multiplier from wall-jump fatigue: 1.0 for your free wall jumps, then +50% per extra one, up to 6x.
static func fatigue_gravity(wall_jumps: int, free: int, t: MoveTuning) -> float:
	return minf(1.0 + t.fatigue_gravity_step * maxi(0, wall_jumps - free), t.fatigue_gravity_max)


## Slide boost: tops out at max_slide_speed, but never takes speed away from a faster entry.
static func slide_boosted_speed(speed: float, speed_mult: float, fall_bonus: float, t: MoveTuning) -> float:
	return maxf(speed, minf(speed + t.slide_boost * speed_mult + fall_bonus, t.max_slide_speed * speed_mult))
