extends MoveTestBase
## The view never snaps (docs/decisions/2026-12-14-fov-horizontal.md, "Selling the speed"): eye height,
## landing dip and the field of view kick all ease in and out, your shots start where you see from while
## it eases, and a slide sits lower than a crouch.
##   tests/tools/run_headless.sh camera_smooth_check

var _head: PlayerCamera
var _vm: ViewModel
var _rows: Array[Vector3] = []  ## each frame: eased eye height, the whole view height, field of view


func _ready() -> void:
	await _setup(60.0)
	_head = _p.head
	_head.setup(_p, true)
	_vm = _p.view_model
	_vm.setup(_p, true)
	for n: Node in [_head, _vm, _p.events]:
		n.set_process(false)  # only _frame runs them, once a tick
	var t: MoveTuning = _p.motor.tuning

	# A slide from a sprint, then a jump out of it.
	await _place(Vector3(0.0, 0.05, 0.0), Vector3(0.0, 0.0, -7.4))
	for i: int in 30:
		await _run(false, false, i)
	_near(_p.motor.eye_position().y - _p.global_position.y, t.eye_stand, "standing: the standing eye height")
	var before: float = _head.camera.fov
	_rows = [_rows[-1]]  # from the frame before
	var off: float = 0.0
	for i: int in 40:
		await _run(true, i == 0, i)
		off = maxf(off, absf(_shot_gap()))
	_check(_p.motor.sliding, "(sliding)")
	_near(_p.motor.eye_position().y - _p.global_position.y, t.eye_slide, "in a slide: the slide eye height")
	_check(t.eye_slide < t.eye_crouch - 0.2, "a slide sits lower than a crouch")
	_check(off < 0.05, "shots start where you see from all through the ease (%.3f m off at most)" % off)
	_smooth(0, 0.12, 0.035, "eye height into a slide")
	_smooth(2, 1.8, 0.8, "field of view into a slide")
	_check(_most(2) > before + 5.0, "a slide start kicks the view wider (%.1f from %.1f)" % [_most(2), before])
	_rows = [_rows[-1]]  # from the frame before
	for i: int in 40:
		await _run(false, false, i, i == 0)
	_smooth(0, 0.12, 0.035, "eye height out of a slide")
	_smooth(2, 1.8, 0.8, "field of view in a slide jump")

	# Hopping at speed: nothing pumps the view in and out or presses it down hop after hop.
	for sliding: bool in [false, true]:
		await _hops(sliding)

	# A hard landing.
	await _place(Vector3(0.0, 0.05, 0.0))
	for i: int in 60:
		await _run(false, false, 99)
	_rows = [_rows[-1]]  # from the frame before
	_head.on_landed(15.0)
	for i: int in 60:
		_frame()
	_smooth(1, 0.07, 0.035, "landing dip")
	_check(_rows[0].y - _least(1) > 0.12, "a hard landing still dips the view (%.2f m)" % (_rows[0].y - _least(1)))

	# The kick: gone with either setting, or aiming, and not for a jump on the spot.
	_p.velocity = Vector3(0.0, 0.0, -t.sprint)
	var full: float = _kick_of(1.0)
	_check(full > 4.0 and full < 9.0, "a fast slide start kicks %.1f degrees" % full)
	GameSettings.camera_motion = 0.5
	_near(_kick_of(1.0), full * 0.5, "Camera motion 50%: half the kick", 0.1)
	GameSettings.camera_motion = 0.0
	_near(_kick_of(1.0), 0.0, "Camera motion 0%: no kick")
	GameSettings.camera_motion = 1.0
	GameSettings.sprint_fov = false
	_near(_kick_of(1.0), 0.0, "view widening off: no kick")
	GameSettings.sprint_fov = true
	_p.weapon.ads_t = 1.0
	_near(_kick_of(1.0), 0.0, "aiming: no kick")
	_p.weapon.ads_t = 0.0
	_p.velocity = Vector3.ZERO
	_near(_kick_of(1.0), 0.0, "standing still: no kick")
	GameSettings.reset()
	_finish()


## Five hops at 12 m/s, jumping again on each landing, with Crouch / Slide held or not.
func _hops(sliding: bool) -> void:
	var what: String = "slide hopping" if sliding else "hopping"
	await _place(Vector3(0.0, 0.05, 30.0), Vector3(0.0, 0.0, -12.0))
	for i: int in 60:
		_vm._process(DT)
	_rows = [_rows[-1]]
	var ground: int = 0
	var swing: float = 0.0
	var speed_fov: float = 0.0
	var kicks: int = 0
	var rising: bool = false
	for i: int in 240:
		var floor_now: bool = _p.motor.on_floor_now()
		ground = ground + 1 if floor_now else 0
		var jump: bool = ground >= (12 if sliding else 1)
		await _run(sliding and floor_now and not jump, sliding and ground == 1, i, jump)
		var up: bool = _vm.fov_kick() > 0.5
		if up and not rising:
			kicks += 1
		rising = up
		swing = maxf(swing, _rows[-1].x - _rows[-1].y)
		speed_fov = maxf(speed_fov, _vm.fov_kick())
	print("PASS info %s: dip %.3f m, kick %.1f deg, %d kicks, eye %.2f to %.2f, speed %.1f" % [what, swing, speed_fov, kicks, _least(0), _most(0), _hspeed()])
	_check(swing <= 0.045, "%s: landings hardly press the view down (%.3f m)" % [what, swing])
	_check(kicks <= (1 if sliding else 0), "%s: the view is not kicked hop after hop (%d times)" % [what, kicks])


## One tick and the frame that draws it, the way the game orders them.
func _run(crouch: bool, tap: bool, _i: int, jump: bool = false) -> void:
	_set_input(Vector2.ZERO if _i == 99 else Vector2(0, -1), 0.0, jump, jump, crouch, tap)
	await _step()
	_p.events.poll()
	_frame()


func _frame() -> void:
	_head._process(DT)
	_vm._process(DT)
	_rows.append(Vector3(_head.position.y + _head.dip(), _head.position.y, _head.camera.fov))


## Meters between where your shots start and where you see from, the landing dip aside.
func _shot_gap() -> float:
	return _p.motor.eye_position().y - _p.global_position.y - _rows[-1].x


## The most the kick of a slide start adds to the field of view.
func _kick_of(seconds: float) -> float:
	for n: int in 120:
		_vm._process(DT)
	_vm.on_slide_started()
	var most: float = 0.0
	for n: int in roundi(seconds / DT):
		_vm._process(DT)
		most = maxf(most, _vm.fov_kick())
	return most


## No frame moves column `c` by more than `step`, and no frame's move differs from the last one's by
## more than `jerk`: it eases in and out.
func _smooth(c: int, step: float, jerk: float, what: String) -> void:
	var last: float = 0.0
	var worst: float = 0.0
	var worst_j: float = 0.0
	for i: int in range(1, _rows.size()):
		var d: float = _rows[i][c] - _rows[i - 1][c]
		worst = maxf(worst, absf(d))
		worst_j = maxf(worst_j, absf(d - last))
		last = d
	_check(worst > 0.0 and worst <= step and worst_j <= jerk, "%s: at most %.3f a frame (<= %.3f), changing by %.3f (<= %.3f)" % [what, worst, step, worst_j, jerk])


func _most(c: int) -> float:
	var v: float = -INF
	for r: Vector3 in _rows:
		v = maxf(v, r[c])
	return v


func _least(c: int) -> float:
	var v: float = INF
	for r: Vector3 in _rows:
		v = minf(v, r[c])
	return v


func _near(got: float, want: float, what: String, within: float = 0.002) -> void:
	_check(absf(got - want) <= within, "%s (%.3f, want %.3f)" % [what, got, want])
