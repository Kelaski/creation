extends MoveTestBase
## Tag mode on an offline host: TagMatch's host loop (round starts, pickups, drops, the runner-kill
## reward, leaving, round and match ends, the joiner snapshot) and TagRules' teams, with Players
## and Combat set up as in combat_check. Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/tag_check.tscn

const ZONES: Array[Vector3] = [Vector3(-40, 0.05, 50), Vector3(40, 0.05, 50)]
const SPOTS: Array[Vector3] = [Vector3(0, 0.05, 70)]
const PARK: Vector3 = Vector3(-80, 0.05, 80)
const LEFT_AT: Vector3 = Vector3(60, 0.05, 20)  ## where the runner stands when they leave
const FORWARD: Vector2 = Vector2(0, -1)

var _combat: Combat
var _match: TagMatch
var _players: Array[Player] = []
var _ann: Array[Array] = []  ## announced: [kind, a, b]
var _changes: int = 0  ## state_changed count


func _ready() -> void:
	await _setup(170.0)
	_combat = Combat.new()
	_combat.name = "Combat"
	add_child(_combat)
	_combat.now_tick = func() -> int: return _tick + 1  # as NetworkTime.tick during netfox's rollback
	_match = TagMatch.new()
	_match.name = "TagMatch"
	_match.tuning = TagTuning.new()
	_match.combat = _combat
	add_child(_match)
	_match.now_tick = _combat.now_tick
	_match.announced.connect(func(kind: TagRound.Announce, a: int, b: int) -> void: _ann.append([kind, a, b]))
	_match.state_changed.connect(func() -> void: _changes += 1)
	_combat.rules = _match.rules
	_teams_fill_the_smaller_side()
	_p.input.set_multiplayer_authority(1)
	_join(_p, 1)
	await _put(_p, PARK)
	var a: Player = await _new_player(2)
	var b: Player = await _new_player(3)
	_check(_p.team == 0 and a.team == 1 and b.team == 0, "three joiners get teams 0, 1, 0 (%d %d %d)" % [_p.team, a.team, b.team])
	_a_map_without_zones()
	await _round_start_and_freeze()
	await _pickup_by_walking()
	_runner_kill_reward(a)
	await _runner_dies(a)
	await _team_pickup_then_pit(b)
	await _runner_leaves(a)
	var c: Player = await _new_player(4)
	_check(c.team == 1, "a joiner fills the team the leaver left empty (team %d)" % c.team)
	_check(c.frozen_from_tick == _match.state.freeze_from_tick and c.frozen_until_tick == _match.state.freeze_until_tick, "a player who spawns later gets the freeze ticks")
	await _round_end_holds_damage_and_respawns(c)
	await _overtime_then_pickup_wins(b, c)
	await _match_end_then_new_match()
	_snapshot_for_joiners()
	_finish()


# ---- helpers

func _join(p: Player, id: int) -> void:
	p.team = _match.rules.assign_team(id)
	_players.append(p)
	_combat.register(p)


func _new_player(id: int) -> Player:
	var v := PLAYER_SCENE.instantiate() as Player
	v.get_node(^"PlayerInput").set_multiplayer_authority(id)
	add_child(v)
	await get_tree().physics_frame
	_join(v, id)
	await _put(v, PARK + Vector3(4.0 * id, 0, 0))
	return v


func _id(p: Player) -> int:
	return p.input.get_multiplayer_authority()


func _put(p: Player, pos: Vector3) -> void:
	p.motor.reset_state()
	p.global_position = pos
	p.velocity = Vector3.ZERO
	p.motor.refresh_contacts()
	_neutral(p)
	await get_tree().physics_frame


func _neutral(p: Player) -> void:
	var i: PlayerInput = p.input
	i.move = Vector2.ZERO
	i.yaw = 0.0
	i.pitch = 0.0
	i.jump_pressed = false
	i.jump_held = false
	i.crouch_held = false
	i.crouch_pressed = false
	i.crouch_only_pressed = false
	i.ability_pressed = false
	i.ability_held = false
	i.fire_held = false
	i.fire_pressed = false
	i.reload_pressed = false
	i.ads_held = false


## One netfox tick on the host: after_tick (Combat, then TagMatch), then the simulation.
func _frame() -> void:
	await get_tree().physics_frame
	_tick += 1
	_combat.host_tick(DT, _tick)
	_match.host_tick(_tick)
	for p: Player in _players:
		p.input.view_tick = _tick
		p._rollback_tick(DT, _tick, true)


func _frames(n: int) -> void:
	for i: int in n:
		await _frame()


## Steps until the round is in `phase` (at most `limit` ticks). True if it got there.
func _until_phase(phase: TagRound.Phase, limit: int) -> bool:
	for i: int in limit:
		if _match.state.phase == phase:
			return true
		await _frame()
	return _match.state.phase == phase


func _until_alive(p: Player, limit: int) -> bool:
	for i: int in limit:
		if p.life.alive and _combat.is_alive(p):
			return true
		await _frame()
	return p.life.alive and _combat.is_alive(p)


func _flat(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()


func _hp(p: Player) -> float:
	return _combat.hp_of(_id(p))


func _last_ann() -> Array:
	return _ann[-1] if not _ann.is_empty() else []


## Puts `p` on the tag and steps one tick: `p` picks it up.
func _take(p: Player) -> void:
	await _put(p, _match.state.tag_pos)
	await _frame()


## The zone (index into ZONES) nearest to `p`.
func _zone_of(p: Player) -> int:
	return 0 if _flat(p.global_position, ZONES[0]) < _flat(p.global_position, ZONES[1]) else 1


## Everyone stands in their team's zone, the teams in different zones, nobody on top of another.
func _at_team_zones() -> bool:
	var zone_by_team: Dictionary[int, int] = {}
	for p: Player in _players:
		var z: int = _zone_of(p)
		if _flat(p.global_position, ZONES[z]) > 4.0:
			return false
		if zone_by_team.get(p.team, z) != z:
			return false
		zone_by_team[p.team] = z
		for o: Player in _players:
			if o != p and _flat(o.global_position, p.global_position) < 1.0:
				return false
	return zone_by_team.size() < 2 or zone_by_team[0] != zone_by_team[1]


# ---- checks

func _teams_fill_the_smaller_side() -> void:
	var r: TagRules = TagRules.new(_match)
	var got: Array[int] = [r.assign_team(11), r.assign_team(12), r.assign_team(13)]
	_check(got == [0, 1, 0], "assign_team: the smaller team, a tie goes to team 0 (%s)" % [got])
	_check(r.team_of(12) == 1 and r.team_of(99) == 0, "team_of: as assigned; unknown players count as team 0")
	_check(r.assign_team(12) == 1, "asking again doesn't move a player")
	r.forget(12)
	_check(r.assign_team(14) == 1, "after forget, the next joiner fills the gap (team %d)" % r.team_of(14))
	r.forget(11)
	r.forget(13)
	_check(r.assign_team(15) == 0, "...on either side (team %d)" % r.team_of(15))
	r.note_team(20, 1)
	_check(r.team_of(20) == 1 and r.assign_team(21) == 0, "note_team stores a team and it counts (%d, %d)" % [r.team_of(20), r.team_of(21)])


## One zone is no tag map: start() reports it and the match stays off (no crash, FFA spawns).
func _a_map_without_zones() -> void:
	_check(_match.rules.spawn_point(1) == null, "before the match starts the rules pick no spawn point")
	_match.spot_points = SPOTS.duplicate()
	_match.zone_points = [ZONES[0]]
	_match.start()
	_check(not _match.active and _match.state.phase == TagRound.Phase.IDLE, "a map with one zone: the match doesn't start (phase %d)" % _match.state.phase)
	_check(_match.rules.spawn_point(1) == null, "...and the rules still pick no spawn point")


func _round_start_and_freeze() -> void:
	var respawns: Dictionary[Player, int] = {}
	for p: Player in _players:
		respawns[p] = p.life.respawn_count
	_match.zone_points = ZONES.duplicate()
	var called_at: int = _combat.now_tick.call()
	_match.start()
	var s: TagRound = _match.state
	_check(_match.active and s.phase == TagRound.Phase.PREROUND and s.round_num == 1, "start(): active, round 1's countdown (phase %d, round %d)" % [s.phase, s.round_num])
	_check(s.freeze_from_tick == called_at + Combat.RESPAWN_LEAD and s.freeze_until_tick == s.freeze_from_tick + 180, "the round starts 12 ticks on and RUSH 180 after (%d, %d; now %d)" % [s.freeze_from_tick, s.freeze_until_tick, called_at])
	_check(s.spot == 0 and s.tag_pos.is_equal_approx(SPOTS[0]) and _match.spot_pos.is_equal_approx(SPOTS[0]), "the tag is on its spot (%s)" % s.tag_pos)
	_check(_changes == 1, "one state event (%d)" % _changes)
	var frozen: bool = true
	for p: Player in _players:
		frozen = frozen and p.frozen_from_tick == s.freeze_from_tick and p.frozen_until_tick == s.freeze_until_tick
	_check(frozen, "every player got the freeze ticks")
	_check(_match.rules.spawn_point(1) is Vector3, "an active match picks respawn points")
	_check(not _match.rules.combat_live(), "the countdown isn't live")
	while _tick < s.freeze_from_tick:
		await _frame()
	var once: bool = true
	for p: Player in _players:
		once = once and p.life.respawn_count == respawns[p] + 1 and p.life.life_key == "round@%d" % s.freeze_from_tick
	_check(once, "on the start tick everyone was respawned once, by the round's request")
	await _frames(20)  # settle on the floor
	_check(_at_team_zones(), "each team in its own zone, on separate points (%s)" % [_players.map(func(p: Player) -> Vector3: return p.global_position)])
	_combat.hurt(2, 1, 50.0, false, "ar")
	_check(is_equal_approx(_combat.hp_of(2), 100.0), "no damage during the countdown (hp %.1f)" % _combat.hp_of(2))
	var from: Vector3 = _p.global_position
	_p.input.move = FORWARD
	while _tick < s.freeze_until_tick - 1:
		await _frame()
	_check(s.phase == TagRound.Phase.PREROUND and _flat(_p.global_position, from) < 0.01, "frozen: forward input doesn't move a player (%.3f m)" % _flat(_p.global_position, from))
	await _frame()
	_check(s.phase == TagRound.Phase.RUSH and _tick == s.freeze_until_tick, "RUSH after 12 + 180 ticks (phase %d, tick %d of %d)" % [s.phase, _tick, s.freeze_until_tick])
	_check(_match.rules.combat_live(), "RUSH is live")
	_check(_ann.is_empty(), "no announcement for RUSH (%s)" % [_ann])
	_check(_changes == 2, "...but a state event (%d)" % _changes)
	await _frames(60)
	_check(_flat(_p.global_position, from) > 1.0, "after the countdown the same input moves them (%.2f m)" % _flat(_p.global_position, from))
	_neutral(_p)
	once = true
	for p: Player in _players:
		once = once and p.life.respawn_count == respawns[p] + 1
	_check(once and s.phase == TagRound.Phase.RUSH and _changes == 2, "nothing else happens until someone reaches the tag")


func _pickup_by_walking() -> void:
	var s: TagRound = _match.state
	await _put(_p, SPOTS[0] + Vector3(0, 0, 4.0))  # yaw 0 looks along -z: at the tag
	await _frames(3)
	_check(s.phase == TagRound.Phase.RUSH, "4 m from the tag: no pickup")
	_p.input.move = FORWARD
	var got: bool = await _until_phase(TagRound.Phase.HELD, 180)
	var at: int = _tick
	_check(got and s.holder == 1 and s.holding_team == 0, "walking onto the tag picks it up (holder %d, team %d)" % [s.holder, s.holding_team])
	_check(_flat(_p.global_position, SPOTS[0]) <= 1.7 + 0.01 and _flat(_p.global_position, SPOTS[0]) > 1.0, "...at the pickup radius (%.2f m)" % _flat(_p.global_position, SPOTS[0]))
	_check(_last_ann() == [TagRound.Announce.PICKUP, 1, 0], "announced(PICKUP, 1, team 0) (%s)" % [_ann])
	_check(s.end_tick == at + 7200, "the first pickup starts the 120 s clock (%d ticks)" % (s.end_tick - at))
	_check(is_equal_approx(_match.rules.respawn_time(1), 7.0) and is_equal_approx(_match.rules.respawn_time(2), 6.0), "respawn: 7 s for the runner's team, 6 s for the hunters")
	var changes: int = _changes
	await _frames(20)
	_neutral(_p)
	_check(_changes == changes, "carrying the tag sends no state events (%d)" % (_changes - changes))
	_check(_match.state.tag_pos.distance_to(_p.global_position) < 0.5, "the host tracks the runner (%s)" % _match.state.tag_pos)


func _runner_kill_reward(enemy: Player) -> void:
	var s: TagRound = _match.state
	var end: int = s.end_tick
	_combat.hurt(_id(enemy), 1, 500.0, false, "ar")
	_check(not _combat.is_alive(enemy) and s.end_tick == end - 300, "a kill by the runner takes 5 s off (%d ticks)" % (s.end_tick - end))
	_check(_last_ann() == [TagRound.Announce.RUNNER_KILL, 1, 0] and s.phase == TagRound.Phase.HELD, "announced(RUNNER_KILL) (%s)" % [_last_ann()])


func _runner_dies(enemy: Player) -> void:
	var s: TagRound = _match.state
	var end: int = s.end_tick
	var at: Vector3 = _p.global_position
	var changes: int = _changes
	_combat.hurt(1, _id(enemy), 500.0, false, "ar")
	_check(s.phase == TagRound.Phase.DROPPED and s.holder == 0 and s.holding_team == 0, "killing the runner drops the tag (phase %d)" % s.phase)
	_check(_flat(s.tag_pos, at) < 0.01 and absf(s.tag_pos.y) < 0.02, "...on the floor where they died (%s, died at %s)" % [s.tag_pos, at])
	_check(_last_ann() == [TagRound.Announce.DROP, 1, 0] and _changes == changes + 1, "announced(DROP, 1, team 0), with a state event at once")
	_check(s.end_tick == end, "the clock keeps running")
	await _frames(5)
	_check(s.phase == TagRound.Phase.DROPPED, "the dead runner doesn't pick it back up")


func _team_pickup_then_pit(mate: Player) -> void:
	var s: TagRound = _match.state
	var end: int = s.end_tick
	await _take(mate)
	_check(s.phase == TagRound.Phase.HELD and s.holder == _id(mate), "a teammate picks the dropped tag up (holder %d)" % s.holder)
	_check(s.end_tick == _tick + mini(7200, end - _tick + 900), "...for 15 s more, capped at 120 s (%d left)" % (s.end_tick - _tick))
	mate.global_position = Vector3(mate.global_position.x, -100.0, mate.global_position.z)
	_combat.hurt(_id(mate), 2, 500.0, false, "ar")
	_check(s.phase == TagRound.Phase.DROPPED and s.tag_pos.is_equal_approx(SPOTS[0]), "a runner killed over a pit: the tag goes back to its spot (%s)" % s.tag_pos)
	await _frames(2)


func _runner_leaves(enemy: Player) -> void:
	var s: TagRound = _match.state
	var up: bool = await _until_alive(enemy, 450)
	_check(up and s.phase == TagRound.Phase.DROPPED, "the hunter respawned; nobody respawned onto the tag (phase %d)" % s.phase)
	var end: int = s.end_tick
	await _take(enemy)
	_check(s.phase == TagRound.Phase.HELD and s.holder == 2 and s.holding_team == 1, "the other team picks it up (holder %d)" % s.holder)
	_check(s.end_tick == _tick + mini(7200, end - _tick + 600), "...for 10 s more (%d left)" % (s.end_tick - _tick))
	await _put(enemy, LEFT_AT)
	await _frames(2)
	_match._on_peer_disconnected(2)
	_check(s.phase == TagRound.Phase.DROPPED and s.holder == 0, "the runner leaves: the tag drops (phase %d)" % s.phase)
	_check(_flat(s.tag_pos, LEFT_AT) < 0.2 and absf(s.tag_pos.y) < 0.02, "...where they last stood (%s)" % s.tag_pos)
	_check(_last_ann() == [TagRound.Announce.DROP, 2, 1], "announced(DROP, 2, team 1) (%s)" % [_last_ann()])
	# their Player is still there (the map frees it at the end of the frame) when a tick runs
	var end_after: int = s.end_tick
	var said: int = _ann.size()
	await _frame()
	_check(s.phase == TagRound.Phase.DROPPED and s.end_tick == end_after and _ann.size() == said, "the leaver, still standing on it, doesn't take the tag back (phase %d, %s)" % [s.phase, _ann.slice(said)])
	_players.erase(enemy)
	enemy.queue_free()  # as the map does
	await _frames(5)
	_check(_match.active and s.phase == TagRound.Phase.DROPPED and _combat.player_of(2) == null, "the match goes on with one team empty")
	_match._on_peer_disconnected(77)  # someone who never held anything
	_check(_match.active and s.phase == TagRound.Phase.DROPPED, "a hunter leaving changes nothing")


func _round_end_holds_damage_and_respawns(enemy: Player) -> void:
	var s: TagRound = _match.state
	var up: bool = await _until_alive(_p, 450)
	await _take(_p)
	_check(up and s.phase == TagRound.Phase.HELD and s.holder == 1, "the host's player has the tag again (holder %d)" % s.holder)
	_combat.hurt(_id(enemy), 1, 500.0, false, "ar")
	await _frames(300)  # its 6 s respawn is now 60 ticks away, not yet announced
	_check(not enemy.life.alive, "the hunter is dead, waiting to respawn")
	s.end_tick = _tick + 2
	await _frames(2)
	_check(s.phase == TagRound.Phase.ROUND_END and s.scores == [1, 0] and s.holder == 0, "the clock runs out while held: the round is won (phase %d, scores %s)" % [s.phase, s.scores])
	_check(_last_ann() == [TagRound.Announce.ROUND_WON, 0, 0], "announced(ROUND_WON, team 0) (%s)" % [_last_ann()])
	_check(s.phase_end_tick == _tick + 360 and not _match.rules.combat_live(), "6 s until the next round, not live")
	var hp: float = _hp(_p)
	_combat.hurt(1, _id(enemy), 50.0, false, "ar")
	_check(is_equal_approx(_hp(_p), hp), "no damage after the round is won (hp %.1f)" % _hp(_p))
	var respawns: int = enemy.life.respawn_count
	var early: bool = false
	while s.phase == TagRound.Phase.ROUND_END and _tick < s.phase_end_tick + 5:
		await _frame()
		early = early or enemy.life.alive
	_check(s.phase == TagRound.Phase.PREROUND and s.round_num == 2 and _tick == s.freeze_from_tick - Combat.RESPAWN_LEAD, "after 6 s round 2's countdown is announced (phase %d, round %d)" % [s.phase, s.round_num])
	while _tick < s.freeze_from_tick - 1:
		await _frame()
		early = early or enemy.life.alive
	_check(not early, "a dead player's respawn doesn't land between rounds")
	await _frame()
	_check(enemy.life.alive and _combat.is_alive(enemy) and enemy.life.respawn_count == respawns + 1 and enemy.life.life_key == "round@%d" % s.freeze_from_tick, "...they come back with the round's reset (%s)" % enemy.life.life_key)
	await _frames(20)
	_check(_at_team_zones(), "everyone in their team's zone again")
	_check(is_equal_approx(_hp(_p), 100.0) and is_equal_approx(_hp(enemy), 100.0), "at full health")
	_check(enemy.frozen_until_tick == s.freeze_until_tick and s.tag_pos.is_equal_approx(SPOTS[0]) and s.holding_team == -1, "frozen for the new countdown, the tag back on its spot")


## The runner dies on the tick the clock runs out: the drop comes first, so it's overtime and the
## next pickup wins the round.
func _overtime_then_pickup_wins(mate: Player, enemy: Player) -> void:
	var s: TagRound = _match.state
	var rush: bool = await _until_phase(TagRound.Phase.RUSH, 200)
	await _take(_p)
	_check(rush and s.phase == TagRound.Phase.HELD, "round 2: held (phase %d)" % s.phase)
	s.end_tick = _tick + 1
	_combat.hurt(1, _id(enemy), 500.0, false, "ar")  # in the rollback before that tick's after_tick
	await _frame()
	_check(s.phase == TagRound.Phase.DROPPED and s.is_overtime(_tick), "a death on the clock's last tick is a drop, not a win (phase %d)" % s.phase)
	_check(_last_ann() == [TagRound.Announce.OVERTIME, 0, 0] and s.scores == [1, 0], "announced(OVERTIME) (%s)" % [_last_ann()])
	await _frames(3)
	_check(_ann.count([TagRound.Announce.OVERTIME, 0, 0]) == 1, "...once")
	await _take(mate)
	_check(s.phase == TagRound.Phase.ROUND_END and s.scores == [2, 0], "the overtime pickup wins the round (phase %d, scores %s)" % [s.phase, s.scores])
	_check(_ann.size() >= 2 and _ann[-2] == [TagRound.Announce.PICKUP, _id(mate), 0] and _last_ann() == [TagRound.Announce.ROUND_WON, 0, 0], "announced(PICKUP) then (ROUND_WON)")


func _match_end_then_new_match() -> void:
	var s: TagRound = _match.state
	var rush: bool = await _until_phase(TagRound.Phase.RUSH, 600)
	_check(rush and s.round_num == 3, "round 3 (phase %d, round %d)" % [s.phase, s.round_num])
	await _take(_p)
	s.end_tick = _tick + 1
	await _frame()
	_check(s.phase == TagRound.Phase.MATCH_END and s.scores == [3, 0], "three round wins end the match (phase %d, scores %s)" % [s.phase, s.scores])
	_check(_last_ann() == [TagRound.Announce.MATCH_WON, 0, 0] and s.phase_end_tick == _tick + 600, "announced(MATCH_WON, team 0); 10 s of end screen")
	var respawns: int = _p.life.respawn_count
	await _frames(599)
	_check(s.phase == TagRound.Phase.MATCH_END and s.scores == [3, 0], "the scores stay up for the 10 s")
	await _frame()
	_check(s.phase == TagRound.Phase.PREROUND and s.round_num == 1 and s.scores == [0, 0], "then a new match: round 1, scores 0 : 0 (phase %d, round %d, %s)" % [s.phase, s.round_num, s.scores])
	while _tick < s.freeze_from_tick:
		await _frame()
	await _frames(20)
	_check(_p.life.respawn_count == respawns + 1 and _at_team_zones(), "...with everyone back in their zones")


func _snapshot_for_joiners() -> void:
	var d: Dictionary = _match.snapshot()
	var copy: TagRound = TagRound.new(TagTuning.new(), 60)
	copy.apply_dict(d)
	_check(copy.to_dict() == _match.state.to_dict() and copy.phase == TagRound.Phase.PREROUND and copy.round_num == 1, "the snapshot gives a joiner the same state")
	# another game's TagMatch gets it as a state event
	var other: TagMatch = TagMatch.new()
	other.tuning = TagTuning.new()
	other.combat = _combat
	add_child(other)
	var heard: Array[int] = [0]
	other.state_changed.connect(func() -> void: heard[0] += 1)
	_p.frozen_until_tick = -1
	other._ev_state(d)
	_check(other.state.to_dict() == d and heard[0] == 1, "a state event fills that game's copy and emits state_changed")
	_check(_p.frozen_until_tick == _match.state.freeze_until_tick, "...and freezes its players")
	_check(not other.active, "only the host's match is active")
	other.queue_free()
