extends Node
## Free-for-all's match rules (FfaRound): the frozen countdown, the time limit, overtime on a tied
## lead, the kill target, and the state a joiner is sent.
##   tests/tools/run_headless.sh ffa_check
## Exits 0 on a pass.

const RATE: int = 128

var _failed: int = 0


func _ready() -> void:
	_run()
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(0 if _failed == 0 else 1)


func _run() -> void:
	_countdown_and_clock()
	_clock_out()
	_overtime()
	_kill_target()
	_no_limit()
	_leaver_in_overtime()
	_round_trip()


func _round(target: int = 20, minutes: float = 10.0) -> FfaRound:
	var r := FfaRound.new(RATE)
	r.kill_target = target
	r.limit_ticks = roundi(minutes * 60.0 * RATE)
	return r


func _countdown_and_clock() -> void:
	var r := _round()
	_check(r.phase == FfaRound.Phase.IDLE and not r.is_live(), "a new round is IDLE, not live")
	r.begin(1000)
	var freeze_end: int = 1000 + 3 * RATE
	_check(r.phase == FfaRound.Phase.COUNTDOWN and r.freeze_from_tick == 1000 and r.freeze_until_tick == freeze_end, "begin: a 3 s frozen COUNTDOWN (%d..%d)" % [r.freeze_from_tick, r.freeze_until_tick])
	_check(r.end_tick == freeze_end + 10 * 60 * RATE, "the clock runs out 10 min after the countdown (%d)" % r.end_tick)
	r.advance(freeze_end - 1, {}, [1, 2])
	_check(r.phase == FfaRound.Phase.COUNTDOWN and not r.is_live(), "still COUNTDOWN one tick before its end")
	r.advance(freeze_end, {}, [1, 2])
	_check(r.phase == FfaRound.Phase.LIVE and r.is_live(), "LIVE when the countdown ends")


func _clock_out() -> void:
	var r := _round()
	r.begin(0)
	r.advance(r.freeze_until_tick, {}, [1, 2, 3])
	r.advance(r.end_tick - 1, {1: 4, 2: 7, 3: 2}, [1, 2, 3])
	_check(r.phase == FfaRound.Phase.LIVE, "LIVE until the clock's last tick")
	var won: bool = r.advance(r.end_tick, {1: 4, 2: 7, 3: 2}, [1, 2, 3])
	_check(won and r.phase == FfaRound.Phase.OVER and r.winner == 2, "clock out: the most kills wins (winner %d)" % r.winner)
	_check(not r.is_live(), "OVER is not live")
	_check(not r.advance(r.end_tick + 1, {1: 4, 2: 7, 3: 2}, [1, 2, 3]), "a match is won once")


func _overtime() -> void:
	var r := _round()
	r.begin(0)
	r.advance(r.freeze_until_tick, {}, [1, 2, 3])
	var kills: Dictionary[int, int] = {1: 5, 2: 5, 3: 1}
	var won: bool = r.advance(r.end_tick, kills, [1, 2, 3])
	_check(not won and r.phase == FfaRound.Phase.OVERTIME and r.is_live(), "clock out with a tied lead: OVERTIME, still live")
	_check(Array(r.leaders) == [1, 2], "overtime leaders are the tied ids (%s)" % [r.leaders])
	_check(not r.on_kill(3, 1, {1: 5, 2: 5, 3: 2}), "overtime: a kill by someone not tied doesn't win")
	_check(not r.on_kill(1, 1, {1: 5, 2: 5, 3: 2}), "overtime: a self-kill doesn't win")
	_check(r.on_kill(2, 3, {1: 5, 2: 6, 3: 2}) and r.phase == FfaRound.Phase.OVER and r.winner == 2, "overtime: a tied leader's kill wins (winner %d)" % r.winner)
	var z := _round()
	z.begin(0)
	z.advance(z.freeze_until_tick, {}, [4, 5])
	_check(not z.advance(z.end_tick, {}, [4, 5]) and z.phase == FfaRound.Phase.OVERTIME and Array(z.leaders) == [4, 5], "0-0 with two players: OVERTIME")
	var solo := _round()
	solo.begin(0)
	solo.advance(solo.freeze_until_tick, {}, [4])
	_check(solo.advance(solo.end_tick, {}, [4]) and solo.winner == 4, "alone at clock out: the only player wins")


func _kill_target() -> void:
	var r := _round(3)
	r.begin(0)
	r.advance(r.freeze_until_tick, {}, [1, 2])
	_check(not r.on_kill(1, 2, {1: 2}), "below the target: no win")
	_check(not r.on_kill(1, 1, {1: 3}), "a self-kill never wins, even at the target")
	_check(r.on_kill(1, 2, {1: 3}) and r.phase == FfaRound.Phase.OVER and r.winner == 1, "reaching the target wins at once")
	_check(not r.on_kill(2, 1, {2: 3}), "no second winner")
	var early := _round(1)
	early.begin(0)
	_check(not early.on_kill(1, 2, {1: 1}), "no win during the COUNTDOWN")


func _no_limit() -> void:
	var r := _round(20, 0.0)
	r.begin(0)
	_check(r.end_tick == 0, "no limit: no clock (end_tick 0)")
	r.advance(r.freeze_until_tick, {}, [1, 2])
	_check(not r.advance(r.freeze_until_tick + 100 * 60 * RATE, {1: 3}, [1, 2]) and r.phase == FfaRound.Phase.LIVE, "no limit: still LIVE after 100 min")
	_check(r.on_kill(1, 2, {1: 20}) and r.winner == 1, "no limit: the target still ends it")


func _leaver_in_overtime() -> void:
	var r := _round()
	r.begin(0)
	r.advance(r.freeze_until_tick, {}, [1, 2, 3])
	r.advance(r.end_tick, {1: 5, 2: 5, 3: 0}, [1, 2, 3])
	_check(r.forget(2, {1: 5, 3: 0}, [1, 3]) and r.phase == FfaRound.Phase.OVER and r.winner == 1, "overtime: a tied leader leaving leaves the other the win")


func _round_trip() -> void:
	var r := _round()
	r.begin(500)
	r.advance(r.freeze_until_tick, {}, [1, 2])
	r.advance(r.end_tick, {1: 2, 2: 2}, [1, 2])
	var c := FfaRound.new(RATE)
	c.apply_dict(r.to_dict())
	_check(c.to_dict() == r.to_dict(), "to_dict / apply_dict round-trip")
	_check(c.phase == FfaRound.Phase.OVERTIME and Array(c.leaders) == [1, 2] and c.kill_target == 20 and c.end_tick == r.end_tick, "the copy has the phase, leaders, target and clock")


func _check(ok: bool, what: String) -> void:
	if ok:
		if OS.get_environment("CHECK_VERBOSE") == "1":
			print("PASS ", what)
	else:
		_failed += 1
		print("FAIL ", what)
