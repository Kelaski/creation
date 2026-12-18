class_name SmoothDamp
## Eases a value to a target without a sudden start or stop, the same at any frame or tick rate (a
## critically damped spring, solved exactly).


## `state` is (value, speed); returns both `delta` seconds on. `rate`: 95% there after 4.7 / rate seconds.
static func step(state: Vector2, to: float, rate: float, delta: float) -> Vector2:
	var off: float = state.x - to
	var c: float = state.y + rate * off
	var e: float = exp(-rate * delta)
	return Vector2(to + (off + c * delta) * e, (state.y - rate * c * delta) * e)
