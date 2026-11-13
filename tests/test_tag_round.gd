@tool
extends McpTestSuite
## Tag mode's round rules (TagRound): phases, the clock as an end tick, pickup bonuses,
## overtime, first to 3. Tickrate 60, numbers from tag_tuning.tres.

const TICKRATE: int = 60
const POS: Vector3 = Vector3(1.0, 2.0, 3.0)

var _log: Array[Vector3i] = []


func suite_name() -> String:
	return "tag_round"


func _new_round() -> TagRound:
	var tuning: TagTuning = load("res://modes/tag/tag_tuning.tres") as TagTuning
	var r: TagRound = TagRound.new(tuning, TICKRATE)
	_log = []
	r.announced.connect(_on_announced)
	return r


func _on_announced(kind: TagRound.Announce, a: int, b: int) -> void:
	_log.append(Vector3i(kind, a, b))


func _count(kind: TagRound.Announce) -> int:
	var n: int = 0
	for e: Vector3i in _log:
		if e.x == kind:
			n += 1
	return n


## A round in RUSH: begin_round(100), preround over at 280.
func _rush() -> TagRound:
	var r: TagRound = _new_round()
	r.begin_round(100, 0, POS)
	r.advance(280)
	return r


## HELD by player 7 of `team`, picked up at tick 300 (end_tick 7500).
func _held(team: int = 0) -> TagRound:
	var r: TagRound = _rush()
	r.pickup(7, team, 300)
	return r


## Plays one whole round won by `team` on time, starting at `start`. Returns the tick it ended.
func _win_round(r: TagRound, team: int, start: int) -> int:
	r.begin_round(start, 0, POS)
	r.advance(start + 180)
	r.pickup(7, team, start + 200)
	r.advance(r.end_tick)
	return r.end_tick


func test_tuning_values() -> void:
	var t: TagTuning = load("res://modes/tag/tag_tuning.tres") as TagTuning
	assert_true(t != null, "tag_tuning.tres is a TagTuning")
	assert_eq(t.round_time, 120.0)
	assert_eq(t.rounds_to_win, 3)
	assert_eq(t.respawn_time, 6.0)
	assert_eq(t.holder_respawn_penalty, 1.0)
	assert_eq(t.preround_time, 3.0)
	assert_eq(t.round_end_time, 6.0)
	assert_eq(t.match_end_time, 10.0)
	assert_eq(t.pickup_radius, 1.7)
	assert_eq(t.pickup_height, 2.2)
	assert_eq(t.enemy_pickup_bonus, 10.0)
	assert_eq(t.team_pickup_bonus, 15.0)
	assert_eq(t.runner_kill_reward, 5.0)
	assert_eq(t.even_distance_tolerance, 10.0)
	assert_eq(t.spawn_tries, 300)


func test_preround_then_rush() -> void:
	var r: TagRound = _new_round()
	assert_eq(r.phase, TagRound.Phase.IDLE)
	r.begin_round(100, 0, POS)
	assert_eq(r.phase, TagRound.Phase.PREROUND)
	assert_eq(r.round_num, 1)
	assert_eq(r.holder, 0)
	assert_eq(r.holding_team, -1)
	assert_eq(r.spot, 0)
	assert_eq(r.tag_pos, POS)
	r.advance(279)
	assert_eq(r.phase, TagRound.Phase.PREROUND)
	r.advance(280)
	assert_eq(r.phase, TagRound.Phase.RUSH)
	assert_eq(r.freeze_from_tick, 100)
	assert_eq(r.freeze_until_tick, 280)
	assert_eq(r.phase_end_tick, 280)
	assert_eq(r.time_left_ticks(500), 7200)
	assert_true(not r.is_overtime(500), "RUSH is never overtime")


func test_first_pickup_starts_clock() -> void:
	var r: TagRound = _rush()
	r.pickup(7, 1, 300)
	assert_eq(r.phase, TagRound.Phase.HELD)
	assert_eq(r.end_tick, 7500)
	assert_eq(r.holder, 7)
	assert_eq(r.holding_team, 1)
	assert_eq(_log, [Vector3i(TagRound.Announce.PICKUP, 7, 1)] as Array[Vector3i])
	assert_eq(r.time_left_ticks(300), 7200)
	assert_eq(r.time_left_ticks(1300), 6200)


func test_drop_keeps_clock() -> void:
	var r: TagRound = _held()
	var where: Vector3 = Vector3(4.0, 0.0, -2.0)
	r.drop(where, 1000)
	assert_eq(r.phase, TagRound.Phase.DROPPED)
	assert_eq(r.end_tick, 7500)
	assert_eq(r.holder, 0)
	assert_eq(r.holding_team, 0)
	assert_eq(r.tag_pos, where)
	assert_eq(_log[-1], Vector3i(TagRound.Announce.DROP, 7, 0))
	assert_eq(r.time_left_ticks(1500), 6000)


func test_team_and_enemy_bonus() -> void:
	# 3000 ticks left at 4500 (end_tick 7500)
	var r: TagRound = _held(0)
	r.drop(POS, 1000)
	r.pickup(8, 0, 4500)
	assert_eq(r.phase, TagRound.Phase.HELD)
	assert_eq(r.end_tick, 4500 + 3900)
	assert_eq(r.holder, 8)

	r = _held(0)
	r.drop(POS, 1000)
	r.pickup(9, 1, 4500)
	assert_eq(r.end_tick, 4500 + 3600)
	assert_eq(r.holding_team, 1)

	# 7000 left at 500: capped at the round time
	r = _held(0)
	r.drop(POS, 400)
	r.pickup(8, 0, 500)
	assert_eq(r.end_tick, 500 + 7200)
	r = _held(0)
	r.drop(POS, 400)
	r.pickup(9, 1, 500)
	assert_eq(r.end_tick, 500 + 7200)


func test_runner_kill() -> void:
	var r: TagRound = _held()
	r.runner_kill(1000)
	assert_eq(r.end_tick, 7200)
	assert_eq(_log[-1], Vector3i(TagRound.Announce.RUNNER_KILL, 7, 0))
	r.drop(POS, 1100)
	var told: int = _log.size()
	r.runner_kill(1200)
	assert_eq(r.end_tick, 7200)
	assert_eq(_log.size(), told)
	# never below the current tick (TagRush clamps the timer at 0)
	r = _held()
	r.runner_kill(7400)
	assert_eq(r.end_tick, 7400)


func test_win_on_zero() -> void:
	var r: TagRound = _held(1)
	r.advance(7499)
	assert_eq(r.phase, TagRound.Phase.HELD)
	r.advance(7500)
	assert_eq(r.phase, TagRound.Phase.ROUND_END)
	assert_eq(r.scores, [0, 1] as Array[int])
	assert_eq(r.holder, 0)
	assert_eq(r.phase_end_tick, 7500 + 360)
	assert_eq(_log[-1], Vector3i(TagRound.Announce.ROUND_WON, 1, 0))
	assert_eq(r.time_left_ticks(7600), 0)
	assert_true(not r.wants_new_round(7859), "round end still showing")
	assert_true(r.wants_new_round(7860), "round end over")
	assert_eq(r.scores, [0, 1] as Array[int])
	assert_eq(r.round_num, 1)


func test_overtime() -> void:
	var r: TagRound = _held(0)
	r.drop(POS, 1000)
	r.advance(7499)
	assert_true(not r.is_overtime(7499), "one tick left")
	assert_eq(_count(TagRound.Announce.OVERTIME), 0)
	r.advance(7500)
	r.advance(7501)
	assert_eq(r.phase, TagRound.Phase.DROPPED)
	assert_eq(_count(TagRound.Announce.OVERTIME), 1)
	assert_true(r.overtime_told, "overtime_told")
	assert_true(r.is_overtime(7501), "is_overtime")
	assert_eq(r.time_left_ticks(7600), 0)
	r.pickup(9, 1, 7600)
	assert_eq(r.phase, TagRound.Phase.ROUND_END)
	assert_eq(r.scores, [0, 1] as Array[int])
	assert_eq(r.holder, 0)
	assert_eq(r.phase_end_tick, 7600 + 360)
	assert_eq(_log[-2], Vector3i(TagRound.Announce.PICKUP, 9, 1))
	assert_eq(_log[-1], Vector3i(TagRound.Announce.ROUND_WON, 1, 0))


func test_overtime_pickup_before_advance_wins() -> void:
	# overtime is decided by ticks, not by whether advance() has announced it yet
	var r: TagRound = _held(0)
	r.drop(POS, 1000)
	r.pickup(9, 1, 7500)
	assert_eq(r.phase, TagRound.Phase.ROUND_END)
	assert_eq(r.scores, [0, 1] as Array[int])


func test_death_at_zero_is_overtime() -> void:
	var r: TagRound = _held(0)
	r.drop(POS, 7500)
	r.advance(7500)
	assert_eq(r.phase, TagRound.Phase.DROPPED)
	assert_eq(r.scores, [0, 0] as Array[int])
	assert_eq(_count(TagRound.Announce.OVERTIME), 1)
	assert_eq(_count(TagRound.Announce.ROUND_WON), 0)


func test_match_end_and_reset() -> void:
	var r: TagRound = _new_round()
	var t: int = _win_round(r, 1, 100)
	assert_true(r.wants_new_round(r.phase_end_tick), "round 1 over")
	t = _win_round(r, 0, r.phase_end_tick)
	t = _win_round(r, 1, r.phase_end_tick)
	assert_eq(r.phase, TagRound.Phase.ROUND_END)
	assert_eq(r.round_num, 3)
	t = _win_round(r, 1, r.phase_end_tick)
	assert_eq(r.phase, TagRound.Phase.MATCH_END)
	assert_eq(r.scores, [1, 3] as Array[int])
	assert_eq(r.phase_end_tick, t + 600)
	assert_eq(r.holder, 0)
	assert_eq(_log[-1], Vector3i(TagRound.Announce.MATCH_WON, 1, 0))
	assert_eq(_count(TagRound.Announce.ROUND_WON), 3)
	assert_eq(_count(TagRound.Announce.MATCH_WON), 1)
	assert_true(not r.wants_new_round(r.phase_end_tick - 1), "match end still showing")
	assert_eq(r.scores, [1, 3] as Array[int])
	assert_true(r.wants_new_round(r.phase_end_tick), "match end over")
	assert_eq(r.scores, [0, 0] as Array[int])
	assert_eq(r.round_num, 0)
	r.begin_round(r.phase_end_tick, 2, POS)
	assert_eq(r.round_num, 1)
	assert_eq(r.phase, TagRound.Phase.PREROUND)


func test_respawn_time() -> void:
	var r: TagRound = _rush()
	assert_eq(r.respawn_time(0), 6.0)
	assert_eq(r.respawn_time(1), 6.0)
	r.pickup(7, 0, 300)
	assert_eq(r.respawn_time(0), 7.0)
	assert_eq(r.respawn_time(1), 6.0)
	# dropped: nobody holds it, so no penalty
	r.drop(POS, 400)
	assert_eq(r.respawn_time(0), 6.0)


func _assert_same(a: TagRound, b: TagRound) -> void:
	assert_eq(b.phase, a.phase)
	assert_eq(b.phase_end_tick, a.phase_end_tick)
	assert_eq(b.end_tick, a.end_tick)
	assert_eq(b.paused_left, a.paused_left)
	assert_eq(b.freeze_from_tick, a.freeze_from_tick)
	assert_eq(b.freeze_until_tick, a.freeze_until_tick)
	assert_eq(b.round_num, a.round_num)
	assert_eq(b.scores, a.scores)
	assert_eq(b.holder, a.holder)
	assert_eq(b.holding_team, a.holding_team)
	assert_eq(b.spot, a.spot)
	assert_eq(b.tag_pos, a.tag_pos)
	assert_eq(b.overtime_told, a.overtime_told)
	assert_eq(b.to_dict(), a.to_dict())


func test_snapshot_round_trip() -> void:
	# mid-HELD in round 2, with a score
	var a: TagRound = _new_round()
	_win_round(a, 1, 100)
	a.begin_round(a.phase_end_tick, 4, Vector3(9.0, 1.0, -5.0))
	a.advance(a.phase_end_tick)
	a.pickup(12, 0, a.phase_end_tick + 50)
	var d: Dictionary = a.to_dict()
	assert_eq(d.size(), 14)
	assert_true(d.has("match_winner"))
	var b: TagRound = _new_round()
	b.apply_dict(d)
	_assert_same(a, b)
	assert_eq(b.phase, TagRound.Phase.HELD)
	assert_eq(b.holder, 12)
	assert_eq(b.scores, [0, 1] as Array[int])
	assert_eq(b.spot, 4)
	# the snapshot is a copy: changing the source afterwards doesn't reach it
	a.scores[0] = 9
	assert_eq(b.scores, [0, 1] as Array[int])
	assert_eq(d["scores"], [0, 1] as Array[int])

	# dropped in overtime
	a = _held(1)
	a.drop(Vector3(3.0, 0.5, 3.0), 2000)
	a.advance(7500)
	b = _new_round()
	b.apply_dict(a.to_dict())
	_assert_same(a, b)
	assert_true(b.overtime_told, "overtime_told carried")
	assert_true(b.is_overtime(7500), "still overtime")


func test_live_and_pickup_gates() -> void:
	var r: TagRound = _new_round()
	assert_true(not r.is_live() and not r.can_pick_up(), "IDLE")
	r.begin_round(100, 0, POS)
	assert_true(not r.is_live() and not r.can_pick_up(), "PREROUND")
	r.pickup(7, 0, 150)
	assert_eq(r.phase, TagRound.Phase.PREROUND)
	r.advance(280)
	assert_true(r.is_live() and r.can_pick_up(), "RUSH")
	r.pickup(7, 0, 300)
	assert_true(r.is_live() and not r.can_pick_up(), "HELD")
	r.pickup(8, 1, 310)
	assert_eq(r.holder, 7)
	r.drop(POS, 400)
	assert_true(r.is_live() and r.can_pick_up(), "DROPPED")
	r.drop(Vector3.ZERO, 410)
	assert_eq(r.tag_pos, POS)
	r.pickup(7, 0, 500)
	r.advance(r.end_tick)
	assert_true(not r.is_live() and not r.can_pick_up(), "ROUND_END")
	r = _new_round()
	_win_round(r, 0, 100)
	_win_round(r, 0, r.phase_end_tick)
	_win_round(r, 0, r.phase_end_tick)
	assert_eq(r.phase, TagRound.Phase.MATCH_END)
	assert_true(not r.is_live() and not r.can_pick_up(), "MATCH_END")
