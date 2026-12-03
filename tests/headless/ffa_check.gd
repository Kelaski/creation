extends Node
## Free-for-all's match rules (FfaRound): the frozen countdown, the time limit, overtime on a tied
## lead, the kill target, and the state a joiner is sent. MatchScores (both modes): kills, deaths,
## ping and the scoreboard's order. Avatars: the Steam picture cache behind the top bar's tiles.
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
	_scores()
	_avatars()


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


## MatchScores on its own (an offline game is the host): kills, deaths, ping, leavers, the rows'
## order and a joiner's copy.
func _scores() -> void:
	var sc := MatchScores.new()
	add_child(sc)
	var told: Array[int] = [0]
	var counted: Array = []
	sc.changed.connect(func() -> void: told[0] += 1)
	sc.kill_counted.connect(func(k: int, v: int) -> void: counted.append([k, v]))
	sc.add_player(1)
	sc.add_player(2)
	sc.add_player(3)
	_check(sc.kills_of(1) == 0 and sc.deaths_of(1) == 0 and told[0] == 3, "added players start at 0 / 0, and each add is told (%d)" % told[0])
	sc.note_kill(1, 2)
	_check(sc.kills_of(1) == 1 and sc.deaths_of(2) == 1 and sc.deaths_of(1) == 0, "a kill: +1 kill for the killer, +1 death for the victim")
	_check(counted == [[1, 2]], "kill_counted after the count (%s)" % [counted])
	sc.note_kill(3, 3)
	_check(sc.kills_of(3) == 0 and sc.deaths_of(3) == 1, "a self-kill: a death, no kill")
	sc.note_kill(0, 1)
	_check(sc.kills_of(0) == 0 and sc.deaths_of(1) == 1 and not 0 in sc.ids(), "no killer (0): a death only, no entry for 0")
	sc.note_kill(3, 2)
	sc.note_kill(3, 1)
	sc.set_ping(2, 87)
	sc.set_ping(3, 99999)
	_check(sc.ping_of(2) == 87 and sc.ping_of(3) == MatchScores.MAX_PING, "ping is kept per player, capped (%d)" % sc.ping_of(3))
	_check(sc.kills() == {1: 1, 2: 0, 3: 2}, "kills() by id (%s)" % [sc.kills()])
	var name_of := func(id: int) -> String: return "P%d" % id
	var team_of := func(id: int) -> int: return id
	var rows: Array[Dictionary] = sc.rows(team_of, name_of)
	var order: Array = rows.map(func(r: Dictionary) -> int: return r["id"])
	_check(order == [3, 1, 2], "rows: most kills first, then fewer deaths (%s)" % [order])
	_check(rows[0] == {"id": 3, "name": "P3", "team": 3, "kills": 2, "deaths": 1, "ping": MatchScores.MAX_PING}, "a row has id, name, team, kills, deaths, ping (%s)" % rows[0])
	var copy := MatchScores.new()
	add_child(copy)
	copy.apply_state(sc.state())
	_check(copy.state() == sc.state() and copy.kills_of(3) == 2 and copy.ping_of(2) == 87, "a joiner's copy has the same scores")
	copy.apply_state({5: ["x", -2, null]})
	_check(copy.kills_of(5) == 0 and copy.deaths_of(5) == 0 and copy.ping_of(5) == 0, "a bad state entry becomes zeros")
	sc.forget(2)
	_check(not 2 in sc.ids() and sc.kills().size() == 2, "a player who leaves drops off")
	sc.queue_free()
	copy.queue_free()


## Avatars with a stand-in for Steam: one request per id, the picture once it arrives, nothing
## for id 0 or without Steam, and the fallback tile's colour and letter.
func _avatars() -> void:
	var asked: Array[int] = []
	var av := Avatars.new(func(sid: int) -> void: asked.append(sid))
	var got: Array[int] = []
	av.loaded.connect(func(sid: int) -> void: got.append(sid))
	_check(av.texture_for(0) == null and asked.is_empty(), "no Steam id (0): no picture, nothing asked")
	_check(av.texture_for(76561) == null and asked == [76561], "first ask: no picture yet, one request")
	av.texture_for(76561)
	_check(asked == [76561], "asking again doesn't request again")
	var px := PackedByteArray()
	px.resize(2 * 2 * 4)
	px.fill(200)
	av.on_avatar_loaded(76561, 2, px)
	var tex: Texture2D = av.texture_for(76561)
	_check(tex != null and tex.get_width() == 2 and tex.get_height() == 2 and got == [76561], "the picture arrives: a 2x2 texture, loaded(id) told")
	av.on_avatar_loaded(999, 4, PackedByteArray([1, 2, 3]))
	_check(av.texture_for(999) == null and got == [76561], "a picture whose data doesn't fit its size is ignored")
	var off := Avatars.new(Callable())
	_check(off.texture_for(76561) == null, "without Steam: never a picture")
	_check(Avatars.fallback_color(3) == Avatars.fallback_color(3) and Avatars.fallback_color(3) != Avatars.fallback_color(4), "fallback colour: the same per id, different between ids")
	_check(Avatars.initial("bob") == "B" and Avatars.initial("  ") == "?", "fallback letter: the name's first letter, upper case; ? for none")


func _check(ok: bool, what: String) -> void:
	if ok:
		if OS.get_environment("CHECK_VERBOSE") == "1":
			print("PASS ", what)
	else:
		_failed += 1
		print("FAIL ", what)
