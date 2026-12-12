class_name BotModeTag
extends BotMode
## Tag for bots (docs/decisions/2026-11-12-tag-mode.md): go for the tag while it lies free, run
## with it and stay away from the hunters once it is theirs, stick near a teammate who carries it,
## and hunt an enemy runner (whom the mode marks through walls for everyone). Host only.

## The runner picks a new place to run to this often (s), from this many candidates.
const FLEE_EVERY: float = 3.0
const FLEE_TRIES: int = 8
## Teammates of the runner stay within this of them (m).
const ESCORT_RANGE: float = 9.0
## A free tag this close is grabbed even with an enemy in view (m).
const GRAB_RANGE: float = 14.0
## An enemy this close to the runner is trouble (Magnet pulls the runner out).
const TROUBLE_RANGE: float = 12.0

var tag: TagMatch

var _flee_to: Dictionary[int, Vector3] = {}
var _flee_at: Dictionary[int, float] = {}


func _init(tag_match: TagMatch) -> void:
	tag = tag_match


func _live() -> bool:
	return tag != null and tag.active and tag.state != null


func objective(brain: BotBrain, now: float) -> Vector3:
	if not _live():
		return Vector3.INF
	var st: TagRound = tag.state
	if st.can_pick_up():
		return st.tag_pos
	if st.phase != TagRound.Phase.HELD:
		return Vector3.INF
	if st.holder == brain.id():
		return _flee_point(brain, now)
	var runner: Player = tag.combat.player_of(st.holder)
	if runner == null:
		return Vector3.INF
	if st.holding_team == brain.team():
		var far: bool = brain.player.global_position.distance_to(runner.global_position) > ESCORT_RANGE
		return runner.global_position if far else Vector3.INF
	return runner.global_position


func objective_first(brain: BotBrain) -> bool:
	if not _live():
		return false
	var st: TagRound = tag.state
	return st.can_pick_up() or (st.phase == TagRound.Phase.HELD and (st.holder == brain.id() or st.holding_team != brain.team()))


func keep_moving(brain: BotBrain) -> bool:
	if not _live():
		return false
	var st: TagRound = tag.state
	if st.phase == TagRound.Phase.HELD and st.holder == brain.id():
		return true  # the runner runs; it shoots back on the move
	return st.can_pick_up() and brain.player.global_position.distance_to(st.tag_pos) < GRAB_RANGE


func reveal(brain: BotBrain, now: float) -> void:
	var runner: Player = _enemy_runner(brain)
	if runner != null:
		brain.senses.reveal(runner, now)


func priority_enemy(brain: BotBrain) -> int:
	return tag.state.holder if _enemy_runner(brain) != null else 0


func mate_in_trouble(brain: BotBrain) -> Player:
	if not _live() or tag.state.phase != TagRound.Phase.HELD or tag.state.holding_team != brain.team() or tag.state.holder == brain.id():
		return null
	var runner: Player = tag.combat.player_of(tag.state.holder)
	if runner == null:
		return null
	for c: BotSenses.Contact in brain.senses.contacts.values():
		if brain._now - c.last_time < 2.0 and c.last_pos.distance_to(runner.global_position) < TROUBLE_RANGE:
			return runner
	return null


func _enemy_runner(brain: BotBrain) -> Player:
	if not _live() or tag.state.phase != TagRound.Phase.HELD or tag.state.holding_team == brain.team():
		return null
	var p: Player = tag.combat.player_of(tag.state.holder)
	return p if p != null and tag.combat.is_alive(p) else null


## Where the runner runs: of a few random places, the one furthest from every hunter it knows of.
func _flee_point(brain: BotBrain, now: float) -> Vector3:
	var me: int = brain.id()
	var pos: Vector3 = brain.player.global_position
	if _flee_to.has(me) and now - float(_flee_at.get(me, -1.0e9)) < FLEE_EVERY and pos.distance_to(_flee_to[me]) > 3.0:
		return _flee_to[me]
	if brain.nav == null or not brain.nav.is_ready():
		return Vector3.INF
	var hunters: Array[Vector3] = []
	for c: BotSenses.Contact in brain.senses.contacts.values():
		if now - c.last_time < brain.skill.memory:
			hunters.append(c.last_pos)
	var best: Vector3 = pos
	var best_score: float = -INF
	for i: int in FLEE_TRIES:
		var at: Vector3 = brain.nav.random_mainland_point()
		var score: float = minf(at.distance_to(pos), 30.0) * 0.3
		var nearest: float = 60.0
		for h: Vector3 in hunters:
			nearest = minf(nearest, at.distance_to(h))
			if (at - pos).normalized().dot((h - pos).normalized()) > 0.5:
				score -= 15.0  # never run at a hunter
		score += nearest
		if score > best_score:
			best_score = score
			best = at
	_flee_to[me] = best
	_flee_at[me] = now
	return best
