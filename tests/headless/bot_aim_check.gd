extends Node
## BotAim turns like a person (docs/decisions/2026-12-10-lobby-bots.md): flick times and speeds
## in the clips' ranges, no instant snaps, smooth speed changes, levels that differ.
##   godot --headless --path . res://tests/headless/bot_aim_check.tscn

const DT: float = 1.0 / 128.0

var _failed: int = 0


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


## Turns `deg` degrees: [seconds until within 2 degrees (or 9 if never), peak speed deg/s,
## largest speed change between ticks deg/s, largest single-tick turn in degrees].
func _turn(level: String, deg: float, rng_seed: int = 3) -> Array[float]:
	var aim := BotAim.new()
	aim.rng.seed = rng_seed
	var skill: BotSkill = Bots.skill(level)
	var want: float = deg_to_rad(deg)
	var t: float = 0.0
	var arrived: float = 9.0
	var peak: float = 0.0
	var jerk: float = 0.0
	var step_max: float = 0.0
	var last_speed: float = 0.0
	var last_yaw: float = 0.0
	while t < 3.0:
		aim.step(want, 0.0, DT, skill)
		t += DT
		var sp: float = aim.turn_speed_deg()
		peak = maxf(peak, sp)
		jerk = maxf(jerk, absf(sp - last_speed))
		step_max = maxf(step_max, absf(rad_to_deg(angle_difference(last_yaw, aim.yaw))))
		last_speed = sp
		last_yaw = aim.yaw
		if arrived > 8.0 and aim.error_deg(want, 0.0) < 2.0 + skill.wander_deg * 2.0:
			arrived = t
	return [arrived, peak, jerk, step_max]


func _ready() -> void:
	for level: String in Bots.LEVELS:
		_check(Bots.skill(level) != null, "%s has skill numbers" % level)

	# Hard is the clips: 15-45 degrees in ~0.13 s at ~380 deg/s peak, 45-90 in ~0.25 s at ~660.
	var h30: Array[float] = _turn("hard", 30.0)
	_check(h30[0] > 0.08 and h30[0] < 0.3, "hard: a 30 degree flick takes a human time (%.3f s)" % h30[0])
	_check(h30[1] > 150.0 and h30[1] < 700.0, "hard: a 30 degree flick peaks at a human speed (%.0f deg/s)" % h30[1])
	var h90: Array[float] = _turn("hard", 90.0)
	_check(h90[0] > 0.2 and h90[0] < 0.6, "hard: a 90 degree flick takes a human time (%.3f s)" % h90[0])
	_check(h90[1] > 300.0 and h90[1] <= 1000.5, "hard: a 90 degree flick stays under the turn limit (%.0f deg/s)" % h90[1])
	var h170: Array[float] = _turn("hard", 170.0)
	_check(h170[0] < 1.0, "hard: turns right around in under a second (%.3f s)" % h170[0])

	for level: String in Bots.LEVELS:
		var r: Array[float] = _turn(level, 120.0)
		var skill: BotSkill = Bots.skill(level)
		_check(r[1] <= skill.max_turn + 0.5, "%s: never faster than its turn limit (%.0f deg/s)" % [level, r[1]])
		_check(r[3] < skill.max_turn * DT + 0.01, "%s: no snap (largest tick %.2f degrees)" % [level, r[3]])
		_check(r[2] < 120.0, "%s: speed changes smoothly (largest change %.1f deg/s per tick)" % [level, r[2]])

	var e60: Array[float] = _turn("easy", 60.0)
	var m60: Array[float] = _turn("medium", 60.0)
	var h60: Array[float] = _turn("hard", 60.0)
	_check(e60[0] > m60[0] and m60[0] > h60[0], "easy is slower than medium is slower than hard (%.2f, %.2f, %.2f s)" % [e60[0], m60[0], h60[0]])

	# Holding on a still target: the aim drifts, more on easy, and is not frozen.
	var spread: Dictionary[String, float] = {}
	for level: String in Bots.LEVELS:
		var aim := BotAim.new()
		aim.rng.seed = 11
		var skill: BotSkill = Bots.skill(level)
		var sum: float = 0.0
		var moved: float = 0.0
		var last: float = 0.0
		for i: int in 128 * 20:
			aim.step(0.0, 0.0, DT, skill)
			sum += aim.error_deg(0.0, 0.0)
			moved += absf(aim.yaw - last)
			last = aim.yaw
		spread[level] = sum / (128.0 * 20.0)
		_check(moved > 0.01, "%s: the aim is never frozen on a still target" % level)
	_check(spread["easy"] > spread["medium"] and spread["medium"] > spread["hard"], "aim is steadier with skill (%.2f, %.2f, %.2f degrees off)" % [spread["easy"], spread["medium"], spread["hard"]])
	_check(spread["hard"] < 1.5 and spread["easy"] < 6.0, "the drift stays near the target")

	# Tracking a target crossing at 60 deg/s: hard stays close, lagging a little, never ahead by magic.
	var aim := BotAim.new()
	aim.rng.seed = 5
	var hard: BotSkill = Bots.skill("hard")
	var off: float = 0.0
	for i: int in 128 * 6:
		var want: float = deg_to_rad(60.0) * DT * float(i)
		aim.step(want, 0.0, DT, hard, 60.0)
		if i > 128:
			off += aim.error_deg(want, 0.0)
	off /= 128.0 * 5.0
	_check(off < 6.0, "hard tracks a crossing target closely (%.2f degrees off)" % off)
	_check(off > 0.2, "...but not perfectly (%.2f degrees off)" % off)

	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)
