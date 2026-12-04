class_name UavScan
extends Node
## UAV pulses as one game shows them (TagRush world.gd uav_pulse / _update_uav / _uav_reveal):
## a ring grows from where the user was at pulse_speed, up to max_radius; each enemy of the
## pulse's team it passes is shown as an outlined copy where they stood then (PlayerVisuals
## scan_copy), until the next pulse, or for last_linger after the last one. The host only sends a
## pulse to the user's team (CombatTeam), so whatever arrives here is for this game's player.
## Runs on the game's own clock: what it shows is cosmetic.

const UAV: UavAbility = preload("res://abilities/active/uav.tres")

var combat: Combat

var _now: float = 0.0
var _pulses: Array[Dictionary] = []  ## {origin, r, last, team, done: {id: true}}: still growing
var _stills: Dictionary[int, Dictionary] = {}  ## id -> {node, until} (until < 0: until the next pulse)
## The last pulse has gone out (or the next is overdue: the user died mid-UAV): no pulse will clear
## outlines any more, so every reveal from here on (older rings still growing reach far enemies
## after it) lingers last_linger, like the last's.
var _ending: bool = true
var _last_pulse_at: float = 0.0
var _respawns: Dictionary[int, int] = {}  ## id -> respawn_count last seen
var _settle_until: Dictionary[int, float] = {}  ## id -> no reveals before (just respawned)

## How late a pulse may be (network) before the UAV counts as over.
const OVERDUE_MARGIN: float = 0.5


## A pulse from `origin` by a player on `team` (enemies are everyone else).
func add_pulse(origin: Vector3, last: bool, team: int) -> void:
	if not origin.is_finite():
		return
	clear()  # outlines last until the next pulse is sent
	Sfx.play("uav_ping", -6.0)  # your team's pulse (placeholder)
	_ending = last
	_last_pulse_at = _now
	_pulses.append({"origin": origin, "r": 0.0, "last": last, "team": team, "done": {}})


func _process(delta: float) -> void:
	update(delta)


func update(delta: float) -> void:
	_now += delta
	_watch_respawns()
	for i: int in range(_pulses.size() - 1, -1, -1):
		var pulse: Dictionary = _pulses[i]
		pulse.r = minf(float(pulse.r) + UAV.pulse_speed * delta, UAV.max_radius)
		if combat != null:
			for id: int in combat.player_ids():
				var e: Player = combat.player_of(id)
				if e.team == int(pulse.team) or not e.life.alive or (pulse.done as Dictionary).has(id) \
						or _now < float(_settle_until.get(id, -1.0)):
					continue
				var d: Vector3 = e.global_position - (pulse.origin as Vector3)
				if Vector2(d.x, d.z).length() <= float(pulse.r):
					pulse.done[id] = true
					_reveal(e, id, pulse.last)
		if float(pulse.r) >= UAV.max_radius:
			_pulses.remove_at(i)
	if not _ending and _now - _last_pulse_at > UAV.pulse_interval + OVERDUE_MARGIN:
		_ending = true  # the user died mid-UAV: no last pulse is coming
		for s: Dictionary in _stills.values():
			if float(s.until) < 0.0:
				s.until = _now + UAV.last_linger
	for id: int in _stills.keys():
		var until: float = _stills[id].until
		var e: Player = combat.player_of(id) if combat != null else null
		var dead: bool = combat != null and (e == null or not e.life.alive)  # it showed a live player
		if dead or (until >= 0.0 and _now > until):
			(_stills[id].node as Node).queue_free()
			_stills.erase(id)


## Players shown right now.
func revealed_ids() -> Array[int]:
	var out: Array[int] = []
	out.assign(_stills.keys())
	return out


## The outlined copy showing player `id`, or null.
func still_of(id: int) -> Node3D:
	return _stills[id].node if _stills.has(id) else null


## Takes every outline away.
func clear() -> void:
	for s: Dictionary in _stills.values():
		(s.node as Node).queue_free()
	_stills.clear()


## For a respawn's first tick the shown position still slides from where the player died to the
## spawn (TickInterpolator), while they already count as alive: no reveals until it has settled.
func _watch_respawns() -> void:
	if combat == null:
		return
	for id: int in combat.player_ids():
		var n: int = combat.player_of(id).life.respawn_count
		if _respawns.get(id, n) != n:
			_settle_until[id] = _now + 2.0 * NetworkTime.ticktime
		_respawns[id] = n


func _reveal(e: Player, id: int, last: bool) -> void:
	if _stills.has(id):
		(_stills[id].node as Node).queue_free()
	var copy: Node3D = e.visuals.scan_copy()
	add_child(copy)
	copy.global_transform = e.visuals.global_transform
	_stills[id] = {"node": copy, "until": _now + UAV.last_linger if last or _ending else -1.0}
