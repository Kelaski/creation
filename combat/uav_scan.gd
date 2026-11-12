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
## The last pulse has gone out: no pulse will clear outlines any more, so every reveal from here
## on (older rings still growing reach far enemies after it) lingers last_linger, like the last's.
var _ending: bool = false


## A pulse from `origin` by a player on `team` (enemies are everyone else).
func add_pulse(origin: Vector3, last: bool, team: int) -> void:
	if not origin.is_finite():
		return
	clear()  # outlines last until the next pulse is sent
	_ending = last
	_pulses.append({"origin": origin, "r": 0.0, "last": last, "team": team, "done": {}})


func _process(delta: float) -> void:
	update(delta)


func update(delta: float) -> void:
	_now += delta
	for i: int in range(_pulses.size() - 1, -1, -1):
		var pulse: Dictionary = _pulses[i]
		pulse.r = minf(float(pulse.r) + UAV.pulse_speed * delta, UAV.max_radius)
		if combat != null:
			for id: int in combat.player_ids():
				var e: Player = combat.player_of(id)
				if e.team == int(pulse.team) or not e.life.alive or (pulse.done as Dictionary).has(id):
					continue
				var d: Vector3 = e.global_position - (pulse.origin as Vector3)
				if Vector2(d.x, d.z).length() <= float(pulse.r):
					pulse.done[id] = true
					_reveal(e, id, pulse.last)
		if float(pulse.r) >= UAV.max_radius:
			_pulses.remove_at(i)
	for id: int in _stills.keys():
		var until: float = _stills[id].until
		if until >= 0.0 and _now > until:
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


func _reveal(e: Player, id: int, last: bool) -> void:
	if _stills.has(id):
		(_stills[id].node as Node).queue_free()
	var copy: Node3D = e.visuals.scan_copy()
	add_child(copy)
	copy.global_transform = e.visuals.global_transform
	_stills[id] = {"node": copy, "until": _now + UAV.last_linger if last or _ending else -1.0}
