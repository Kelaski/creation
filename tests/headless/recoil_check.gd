extends Node
## The AR's recoil pattern (docs/decisions/2026-12-09-recoil-pattern.md): the same path every spray,
## mostly vertical with a slight sideways drift, restarting after a pause, with a very slight
## return once you stop. Aimed in, it is smaller than at the hip.
##   godot --headless --path . res://tests/headless/recoil_check.tscn

var _failed: int = 0
var _ar: RifleStats


func _ready() -> void:
	_ar = Weapons.of("ar") as RifleStats
	_shape()
	_same_every_spray()
	_restarts_after_pause()
	_slight_return()
	_aim_smaller()
	_glides()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed > 0 else 0)


func _check(ok: bool, what: String) -> void:
	if not ok:
		_failed += 1
		print("FAIL ", what)


## One magazine at the AR's fire rate from t = 0: each shot's kick (degrees: x sideways, y up).
func _spray(state: RecoilState, scale: float, t0: float) -> Array[Vector2]:
	var out: Array[Vector2] = []
	for i: int in _ar.mag:
		out.append(state.shot(_ar, scale, t0 + float(i) / _ar.rps))
	return out


func _shape() -> void:
	var s: Array[Vector2] = _spray(RecoilState.new(), _ar.kick, 0.0)
	var up: float = 0.0
	var side: float = 0.0
	var max_side: float = 0.0
	for k: Vector2 in s:
		up += k.y
		side += absf(k.x)
		max_side = maxf(max_side, absf(k.x))
		_check(k.y > 0.0, "every shot lifts the aim (%f)" % k.y)
	_check(side < up * 0.25, "mostly vertical: sideways %f vs climb %f" % [side, up])
	_check(max_side > 0.0, "there is some sideways drift")
	_check(s[0].y > s[s.size() - 1].y, "the climb is strongest at the start")


func _same_every_spray() -> void:
	var a: Array[Vector2] = _spray(RecoilState.new(), _ar.kick, 0.0)
	var b: Array[Vector2] = _spray(RecoilState.new(), _ar.kick, 100.0)
	_check(a == b, "two sprays follow the same path")


func _restarts_after_pause() -> void:
	var st: RecoilState = RecoilState.new()
	var first: Vector2 = st.shot(_ar, _ar.kick, 0.0)
	st.shot(_ar, _ar.kick, 0.1)
	st.shot(_ar, _ar.kick, 0.2)
	var again: Vector2 = st.shot(_ar, _ar.kick, 0.2 + _ar.pattern_reset + 0.05)
	_check(again == first, "after a pause the pattern restarts")
	var quick: RecoilState = RecoilState.new()
	quick.shot(_ar, _ar.kick, 0.0)
	var second: Vector2 = quick.shot(_ar, _ar.kick, 0.1)
	_check(second == _ar.pattern[1] * _ar.kick * 0.35, "within the pause the next point follows")


func _slight_return() -> void:
	var st: RecoilState = RecoilState.new()
	var climbed: Vector2 = Vector2.ZERO
	for i: int in 10:
		climbed += st.shot(_ar, _ar.kick, float(i) * 0.105)
	var last: float = 9.0 * 0.105
	_check(st.settle(_ar, last + 0.1, 0.1) == Vector2.ZERO, "no return while still firing")
	var back: Vector2 = Vector2.ZERO
	var t: float = last + _ar.pattern_reset + 0.01
	for i: int in 60:
		back += st.settle(_ar, t, 1.0 / 60.0)
		t += 1.0 / 60.0
	_check(back.y < 0.0 and absf(back.y) < climbed.y * 0.25, "after stopping the view returns a little (%f of %f)" % [back.y, climbed.y])
	_check(absf(back.y) > climbed.y * 0.02, "and it is noticeable")
	_check(st.settle(_ar, t + 5.0, 1.0) == Vector2.ZERO, "the return happens once")


## The camera takes each kick over a few frames instead of jumping, and has all of it before the
## next shot, so shots land where they did.
func _glides() -> void:
	for hz: float in [60.0, 144.0, 240.0]:
		var st: RecoilState = RecoilState.new()
		var kick: Vector2 = st.shot(_ar, _ar.kick, 0.0)
		var first: Vector2 = st.glide(1.0 / hz)
		_check(first.y > 0.0 and first.y < kick.y * 0.35, "the first frame moves only part of the kick (%f of %f, %d Hz)" % [first.y, kick.y, int(hz)])
		var got: Vector2 = first
		var t: float = 1.0 / hz
		while t < 7.0 / 60.0:  # a shot every 7 ticks
			got += st.glide(1.0 / hz)
			t += 1.0 / hz
		_check(got.is_equal_approx(kick), "all of it has landed before the next shot (%s of %s, %d Hz)" % [got, kick, int(hz)])
		_check(st.glide(1.0) == Vector2.ZERO, "and no more after")
	var slow: RecoilState = RecoilState.new()
	var both: Vector2 = slow.shot(_ar, _ar.kick, 0.0)
	var part: Vector2 = slow.glide(0.02)
	both += slow.shot(_ar, _ar.kick, 0.03)
	part += slow.glide(1.0)
	_check(part.is_equal_approx(both), "a shot before the last kick finished loses none of it (%s of %s)" % [part, both])


func _aim_smaller() -> void:
	var hip: float = _ar.kick
	var aimed: float = _ar.kick + _ar.ads_kick
	var h: Vector2 = RecoilState.new().shot(_ar, hip, 0.0)
	var a: Vector2 = RecoilState.new().shot(_ar, aimed, 0.0)
	_check(a.y > 0.0 and a.y < h.y, "aimed in the pattern is smaller than at the hip")
