extends MoveTestBase
## LagCompensation: the host tests shot rays against where players were at the shooter's view tick.
##   godot --headless --path . res://tests/headless/lagcomp_check.tscn

const ORIGIN: Vector3 = Vector3(0, 0.05, 60)


func _ready() -> void:
	await _setup()
	var lc := LagCompensation.new()
	add_child(lc)
	var a: Player = _p  # the target, moving at 10 m/s along +x
	var b: Player = PLAYER_SCENE.instantiate() as Player  # stands behind a, in a line
	add_child(b)
	await get_tree().physics_frame
	b.global_position = ORIGIN + Vector3(0, 0, -20)
	var players: Array[Player] = [a, b]
	var now: int = 100
	for i: int in 20:
		a.global_position = ORIGIN + Vector3(10.0 * float(i) / 60.0, 0, 0)
		lc.record(now - 19 + i, players)
	now = 100
	var none: Callable = func(_pl: Player) -> bool: return false
	# aimed at where a was 6 ticks ago, from the side, at chest height
	var past: Vector3 = ORIGIN + Vector3(10.0 * 13.0 / 60.0, 1.0, 0)
	var from: Vector3 = past + Vector3(0, 0, 10)
	var dir := Vector3(0, 0, -1)
	var past_hit: Array[Dictionary] = lc.ray_players(from, dir, 30.0, now - 6, none, false)
	_check(past_hit.size() == 1 and past_hit[0].player == a, "hits a at now-6")
	var hit_now: Array[Dictionary] = lc.ray_players(from, dir, 30.0, now, none, false)
	var hit_a: bool = false
	for h: Dictionary in hit_now:
		hit_a = hit_a or h.player == a
	_check(not hit_a, "misses a at now")
	# the cap is measured from the shot's own tick S, not from the host's tick when it resolves
	# (a shot fired at S is resolved at S+7 on the host; view_tick S-10 must not be clamped)
	var shot: int = now - 7
	_check(lc.rewind_tick(shot, shot - 10) == shot - 10, "rewind_tick passes view S-10 (resolved at S+7)")
	var cap: int = LagCompensation.max_rewind_ticks()
	_check(lc.rewind_tick(shot, shot - cap - 3) == shot - cap, "rewind_tick caps %d back from S (200 ms)" % cap)
	_check(lc.rewind_tick(shot, shot + 5) == shot, "rewind_tick caps at S")
	_check(lc.rewind_tick(shot, shot - 3) == shot - 3, "rewind_tick passes in-range")
	# late-shot ceiling (user decision 2026-11-12): a shot never rewinds more than 300 ms behind the
	# host's current tick; past that it misses (is not clamped forward)
	var late: int = LagCompensation.max_late_ticks()
	_check(late == roundi(0.3 * NetworkTime.tickrate), "late ceiling is 300 ms (%d ticks)" % late)
	var s2: int = 1000
	var back: int = mini(10, cap)
	_check(not lc.is_too_late(lc.rewind_tick(s2, s2 - back), s2 + late - back - 3), "3 ticks inside the ceiling: rewinds")
	_check(not lc.is_too_late(lc.rewind_tick(s2, s2 - back), s2 + late - back), "exactly at the ceiling: rewinds")
	_check(lc.is_too_late(lc.rewind_tick(s2, s2 - back), s2 + late - back + 1), "one tick past it: misses")
	_check(LagCompensation.history_ticks() >= cap + roundi(0.6 * NetworkTime.tickrate), "history covers S-200 ms for a shot resolved 0.6 s late")
	# pierce: both a and b (b at z=-20 on the same line) when the ray runs along z through x of a at now
	var ax: float = ORIGIN.x + 10.0 * 19.0 / 60.0
	b.global_position = Vector3(ax, 0.05, 60 - 20)
	lc.record(now + 1, players)
	var line_from := Vector3(ax, 1.0, 70)
	var pierce: Array[Dictionary] = lc.ray_players(line_from, dir, 40.0, now + 1, none, true)
	_check(pierce.size() == 2, "pierce returns two (got %d)" % pierce.size())
	if pierce.size() == 2:
		_check(pierce[0].player == a and pierce[1].player == b and pierce[0].dist < pierce[1].dist, "pierce sorted by distance")
	var single: Array[Dictionary] = lc.ray_players(line_from, dir, 40.0, now + 1, none, false)
	_check(single.size() == 1 and single[0].player == a, "no pierce returns nearest")
	var skip_a: Callable = func(pl: Player) -> bool: return pl == a
	var skipped: Array[Dictionary] = lc.ray_players(line_from, dir, 40.0, now + 1, skip_a, false)
	_check(skipped.size() == 1 and skipped[0].player == b, "skip excludes a")
	# head / low flags, standing
	var f: Vector3 = Vector3(ax, 0, 70)
	var feet: float = 0.05
	var up: Dictionary = _shot_at(lc, a, Vector3(ax, feet + 1.4, 70), now + 1)
	_check(up.head and not up.low, "standing 1.4 m is head")
	var mid: Dictionary = _shot_at(lc, a, Vector3(ax, feet + 0.9, 70), now + 1)
	_check(not mid.head and not mid.low, "standing 0.9 m is body")
	var thigh: Array[Vector3] = PlayerHitboxes.segment(PlayerHitboxes.part_named("thigh_r"), 0.0)
	var tmid: Vector3 = (thigh[0] + thigh[1]) * 0.5  # the right thigh's middle, off the body's center line
	var lo: Dictionary = _shot_at(lc, a, Vector3(ax + tmid.x, feet + tmid.y, 70), now + 1)
	_check(not lo.has("miss") and not lo.head and lo.low, "standing %.2f m on a leg is low (leg)" % tmid.y)
	_check(lo.get("part", "") == "thigh_r", "...the right thigh (+x; shot from behind) (%s)" % lo.get("part", ""))
	# real hitboxes: gaps inside the old capsule miss (decision 2026-12-07-player-model-hitboxes)
	_check(_shot_at(lc, a, Vector3(ax, feet + 0.3, 70), now + 1).has("miss"), "standing: a shot between the legs misses")
	_check(_shot_at(lc, a, Vector3(ax + 0.28, feet + 1.48, 70), now + 1).has("miss"), "standing: a shot past the side of the head misses")
	_check(_shot_at(lc, a, Vector3(ax, feet + 0.9, 70), now + 1).get("part", "") == "pelvis", "standing 0.9 m is the pelvis (torso)")
	# turned side on: the legs line up one behind the other, so the middle line hits a leg
	a.rotation.y = PI * 0.5
	lc.record(now + 1, players)
	var side: Dictionary = _shot_at(lc, a, Vector3(ax, feet + 0.3, 70), now + 1)
	_check(not side.has("miss") and side.low, "side on: the middle line at 0.3 m hits a leg (%s)" % side.get("part", "miss"))
	a.rotation.y = 0.0
	lc.record(now + 1, players)
	# crouched
	a.motor.crouching = true
	lc.record(now + 2, players)
	# crouched: aim at the middles of the crouch-posed hitboxes, shot from behind
	var ch: Vector3 = _mid("head") + Vector3(0, 0.07, 0)  # the head's upper half: the leaned back hides its lower half from behind
	var cu: Dictionary = _shot_at(lc, a, Vector3(ax + ch.x, feet + ch.y, 70), now + 2)
	_check(cu.get("head", false), "crouched %.2f m is head (%s)" % [ch.y, cu.get("part", "miss")])
	var cc: Vector3 = _mid("pelvis")
	var cm: Dictionary = _shot_at(lc, a, Vector3(ax + cc.x, feet + cc.y, 70), now + 2)
	_check(not cm.has("miss") and not cm.head and not cm.low, "crouched %.2f m is body (%s)" % [cc.y, cm.get("part", "miss")])
	var shin: Array[Vector3] = PlayerHitboxes.segment(PlayerHitboxes.part_named("shin_r"), 1.0)
	var cs: Vector3 = shin[0].lerp(shin[1], 0.85)  # near the ankle: from behind, the lowered hips cover the rest
	var cl: Dictionary = _shot_at(lc, a, Vector3(ax + cs.x, feet + cs.y, 70), now + 2)
	_check(not cl.has("miss") and cl.low, "crouched %.2f m on a leg is low (%s)" % [cs.y, cl.get("part", "miss")])
	# body_point_near: nearest point on the capsule axis-hull to a blast point
	var bp: Vector3 = lc.body_point_near(a, now + 2, Vector3(ax + 5, feet + 0.5, 60))
	_check(absf(bp.x - (ax + a.motor.tuning.radius)) < 0.01, "body_point_near lands on the capsule surface")
	# a tick with no record uses the nearest earlier one (now+2: crouched, so a 1.5 m ray misses)
	var hi := Vector3(ax, feet + 1.5, 70)
	_check(not _shot_at(lc, a, hi, now + 1).has("miss"), "standing record: 1.5 m hits at now+1")
	_check(_shot_at(lc, a, hi, now + 50).has("miss"), "now+50 uses the crouched now+2 record")
	_check(not _shot_at(lc, a, Vector3(ax, feet + 0.6, 70), now + 50).has("miss"), "now+50 still hits at 0.6 m")
	# older than every record: the oldest record (tick 81, a at x=0) is used
	_check(_shot_at(lc, a, Vector3(0, 1.0, 70), now - 500).get("player") == a, "too old: oldest record puts a at x=0")
	_check(_shot_at(lc, a, Vector3(ax, 1.0, 70), now - 500).has("miss"), "too old: not at the latest position")
	# no records at all: live positions
	var lc2 := LagCompensation.new()
	add_child(lc2)
	_check(_shot_at(lc2, a, Vector3(ax, 0.6, 70), now).get("player") == a, "no records: live position hit (crouched)")
	_check(_shot_at(lc2, a, Vector3(0, 1.0, 70), now).has("miss"), "no records: not the old position")
	# a player who left (freed) while still in the history: a shot through where they stood hits the
	# one behind, without a script error (a typed read of the freed instance aborted the whole shot)
	var gone: Player = PLAYER_SCENE.instantiate() as Player
	add_child(gone)
	await get_tree().physics_frame
	gone.global_position = b.global_position + Vector3(0, 0, 10)  # between the shooter and b
	var lc3 := LagCompensation.new()
	add_child(lc3)
	lc3.record(now, [gone, b] as Array[Player])
	gone.free()
	var through: Array[Dictionary] = lc3.ray_players(b.global_position + Vector3(0, 1.0, 20), Vector3(0, 0, -1), 40.0, now, none, false)
	_check(through.size() == 1 and through[0].player == b, "a player who left is skipped; the shot goes on to the one behind")
	# the history keeps the last second, whatever order the ticks come in
	var lc4 := LagCompensation.new()
	add_child(lc4)
	var keep: int = LagCompensation.history_ticks()
	for t: int in range(500, 500 + keep * 2):
		lc4.record(t, players)
		if t % 10 == 0:
			for back_t: int in range(t - 6, t + 1):  # a joiner's late input: replayed
				lc4.record(back_t, players)
	var last: int = 499 + keep * 2
	_check(lc4._history.size() == keep and lc4._history.has(last) and lc4._history.has(last - keep + 1), "it keeps %d ticks (%d)" % [keep, lc4._history.size()])
	lc4.record(last + 5000, players)  # the clock was put right after a stall
	_check(lc4._history.size() == 1, "a jump ahead drops what is too old (%d left)" % lc4._history.size())
	lc4.record(last + 4990, players)
	lc4.record(last + 5000 + keep - 5, players)
	_check(not lc4._history.has(last + 4990) and lc4._history.has(last + 5000), "a tick recorded late still goes when its time is up")
	_finish()


func _shot_at(lc: LagCompensation, target: Player, from: Vector3, tick: int) -> Dictionary:
	var only: Callable = func(pl: Player) -> bool: return pl != target
	var r: Array[Dictionary] = lc.ray_players(from, Vector3(0, 0, -1), 40.0, tick, only, false)
	if r.is_empty():
		return {"head": false, "low": false, "miss": true}
	return r[0]


## The middle of a part's crouch-posed hitbox, in the player's local frame.
func _mid(part: String) -> Vector3:
	var seg: Array[Vector3] = PlayerHitboxes.segment(PlayerHitboxes.part_named(part), 1.0)
	return (seg[0] + seg[1]) * 0.5
