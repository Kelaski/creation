extends MoveTestBase
## Hider's opacity and UAV's reveals, as each game shows them. Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/visibility_check.tscn

const HIDER: String = "res://abilities/active/hider.tres"
const ORIGIN: Vector3 = Vector3(0, 0.05, 0)

var _combat: Combat
var _players: Array[Player] = []
var _next_id: int = 2


func _ready() -> void:
	await _setup()
	_combat = Combat.new()
	_combat.name = "Combat"
	add_child(_combat)
	_p.input.set_multiplayer_authority(1)
	_players.append(_p)
	_combat.register(_p)
	await _hider_opacity()
	await _uav_reveals_enemies_for_a_while()
	await _uav_in_ffa_reveals_everyone()
	await _uav_outlines_all_go_after_a_real_sequence()
	await _uav_outline_goes_when_the_player_dies()
	await _uav_no_outline_at_the_death_spot_on_respawn()
	await _uav_outlines_go_when_the_pulses_stop()
	_finish()


func _new_player(pos: Vector3, team: int) -> Player:
	var v := PLAYER_SCENE.instantiate() as Player
	v.get_node(^"PlayerInput").set_multiplayer_authority(_next_id)
	_next_id += 1
	add_child(v)
	await get_tree().physics_frame
	_players.append(v)
	_combat.register(v)
	v.global_position = pos
	v.team = team
	return v


func _hider_opacity() -> void:
	_p.slots.active = load(HIDER) as Ability
	_p.slots.reset_state()
	var h: HiderAbility = _p.slots.active as HiderAbility
	var body: GeometryInstance3D = _p.get_node(^"Visuals/Body") as GeometryInstance3D
	_check(is_equal_approx(_p.visuals.opacity(), 1.0), "not hidden: fully opaque")
	_p.slots.invis_t = 5.0
	_p.velocity = Vector3(5, 0, 0)
	_check(is_equal_approx(_p.visuals.opacity(), h.moving_opacity), "hidden and moving: moving_opacity (%.2f)" % _p.visuals.opacity())
	await get_tree().process_frame
	await get_tree().process_frame
	_check(_cloaked(body) and is_equal_approx(_p.visuals.cloak_strength(), 1.0), "...the body is drawn with the cloak, at full strength moving (%.2f)" % _p.visuals.cloak_strength())
	var gun: MeshInstance3D = _first_mesh(_p.get_node(^"Visuals/WorldModel"))
	_check(gun != null and _cloaked(gun), "...and so is the gun they hold")
	_p.velocity = Vector3(0, -3, 0)
	_check(is_equal_approx(_p.visuals.opacity(), h.moving_opacity), "falling counts as moving (%.2f)" % _p.visuals.opacity())
	_p.velocity = Vector3.ZERO
	_check(is_equal_approx(_p.visuals.opacity(), h.still_opacity), "hidden and still: still_opacity (%.2f)" % _p.visuals.opacity())
	_check(is_zero_approx(_p.visuals.cloak_strength()), "...the cloak at its faintest (%.2f)" % _p.visuals.cloak_strength())
	_p.velocity = Vector3(5, 0, 0)
	_p.motor.crouching = true
	_check(is_equal_approx(_p.visuals.opacity(), h.still_opacity), "crouching counts as still (%.2f)" % _p.visuals.opacity())
	_p.motor.crouching = false
	_p.motor.sliding = true
	_check(is_equal_approx(_p.visuals.opacity(), h.still_opacity), "sliding counts as still (%.2f)" % _p.visuals.opacity())
	_p.motor.sliding = false
	_p.slots.invis_t = 0.0
	_p.velocity = Vector3.ZERO
	await get_tree().process_frame
	await get_tree().process_frame
	_check(is_equal_approx(_p.visuals.opacity(), 1.0) and not _cloaked(body) and body.material_override is StandardMaterial3D, "visible again when it ends, in its own color (%s)" % body.material_override)
	_check(gun == null or not _cloaked(gun), "...the gun too")
	_check(body.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_ON, "...and casts its shadow again")
	# Hidden is the rewound time left alone: a game drawing this player with a stale ability (a
	# mid-match join) still hides them, at Hider's numbers.
	_p.slots.active = null
	_p.slots.invis_t = 5.0
	_check(is_equal_approx(_p.visuals.opacity(), h.still_opacity), "hidden with a stale ability drawn: still hidden (%.2f)" % _p.visuals.opacity())
	await get_tree().process_frame
	await get_tree().process_frame
	_check(body.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF, "a hidden body casts no shadow")
	_p.slots.invis_t = 0.0
	await get_tree().process_frame
	await get_tree().process_frame


func _cloaked(m: GeometryInstance3D) -> bool:
	var sm := m.material_override as ShaderMaterial
	return sm != null and sm.shader == Cloak.SHADER


func _first_mesh(root: Node) -> MeshInstance3D:
	for n: Node in root.find_children("*", "MeshInstance3D", true, false):
		return n as MeshInstance3D
	return null


## Team mode: a pulse from the user's team grows from where the user was; each enemy it reaches is
## shown, outlined, where they stood then, until the next pulse; the last pulse's lingers last_linger.
func _uav_reveals_enemies_for_a_while() -> void:
	var scan: UavScan = _combat.scan
	scan.set_process(false)
	var u: UavAbility = UavScan.UAV
	_p.team = 0
	_p.global_position = ORIGIN
	var mate: Player = await _new_player(ORIGIN + Vector3(10, 0, 0), 0)
	var near: Player = await _new_player(ORIGIN + Vector3(30, 0, 0), 1)
	var far: Player = await _new_player(ORIGIN + Vector3(u.max_radius + 20.0, 0, 0), 1)
	scan.add_pulse(ORIGIN, false, 0)
	scan.update(24.0 / u.pulse_speed)
	_check(scan.revealed_ids().is_empty(), "the ring hasn't reached anyone at 24 m (%s)" % [scan.revealed_ids()])
	scan.update(7.0 / u.pulse_speed)
	_check(scan.revealed_ids() == [_id(near)], "it reveals the enemy at 30 m as it passes (%s)" % [scan.revealed_ids()])
	var still: Node3D = scan.still_of(_id(near))
	var outlined: bool = false
	if still != null:
		for n: Node in still.find_children("*", "MeshInstance3D", true, false):
			var m: StandardMaterial3D = (n as MeshInstance3D).material_override as StandardMaterial3D
			outlined = outlined or (m != null and m.no_depth_test and m.grow)
	_check(outlined, "...as an outline, seen through walls")
	near.global_position += Vector3(5, 0, 0)
	scan.update(0.3)
	_check(still != null and is_instance_valid(still) and still.global_position.distance_to(ORIGIN + Vector3(30, 0, 0)) < 0.01, "...where they stood when it passed")
	_check(scan.revealed_ids() == [_id(near)], "a pulse's outlines stay (until the next pulse)")
	var wrong: bool = false
	var grown: float = 0.0
	while grown < u.max_radius / u.pulse_speed:
		scan.update(0.1)
		grown += 0.1
		wrong = wrong or scan.revealed_ids().has(_id(mate)) or scan.revealed_ids().has(_id(far))
	_check(not wrong, "not a teammate, nor an enemy beyond max_radius")
	scan.add_pulse(ORIGIN, true, 0)
	_check(scan.revealed_ids().is_empty(), "the next pulse clears them")
	scan.update(36.0 / u.pulse_speed)
	_check(scan.revealed_ids() == [_id(near)], "...and reveals again (%s)" % [scan.revealed_ids()])
	scan.update(u.last_linger - 0.1)
	_check(scan.revealed_ids() == [_id(near)], "the last pulse's outline is still there after %.1f s" % (u.last_linger - 0.1))
	scan.update(0.2)
	_check(scan.revealed_ids().is_empty(), "...and gone after last_linger (%.1f s)" % u.last_linger)
	for p: Player in [mate, near, far]:
		_combat.unregister(p)
		_players.erase(p)
		p.queue_free()
	await get_tree().physics_frame


## Free-for-all: everyone is on their own team, so a pulse (sent only to its user) shows everyone else.
func _uav_in_ffa_reveals_everyone() -> void:
	var scan: UavScan = _combat.scan
	scan.update(10.0)  # the last check's pulse finishes growing
	scan.clear()
	_p.team = _id(_p)
	var a: Player = await _new_player(ORIGIN + Vector3(10, 0, 0), _next_id)
	var b: Player = await _new_player(ORIGIN + Vector3(0, 0, 20), _next_id)
	var dead: Player = await _new_player(ORIGIN + Vector3(0, 0, -20), _next_id)
	dead.life.alive = false
	scan.add_pulse(ORIGIN, false, _p.team)
	scan.update(30.0 / UavScan.UAV.pulse_speed)
	var ids: Array[int] = scan.revealed_ids()
	ids.sort()
	_check(ids == [_id(a), _id(b)], "free-for-all: everyone alive but the user is revealed (%s)" % [ids])


## A real UAV: `pulses` pulses `pulse_interval` apart, rings still growing when the next is sent.
## A ring reaches a far enemy after later pulses (even the last) went out, and an enemy can die
## mid-sequence: whatever happens, every outline is gone last_linger after the last ring has grown.
func _uav_outlines_all_go_after_a_real_sequence() -> void:
	var scan: UavScan = _combat.scan
	scan.update(10.0)
	scan.clear()
	var u: UavAbility = UavScan.UAV
	var far: Player = await _new_player(ORIGIN + Vector3(60, 0, 0), _next_id)
	var victim: Player = await _new_player(ORIGIN + Vector3(30, 0, 0), _next_id)
	const STEP: float = 1.0 / 60.0
	# The second-to-last ring reaches 30 m after the last pulse went out; the victim dies before
	# the last ring gets there (killed during the UAV, where it stood).
	var last_sent: float = (u.pulses - 1) * u.pulse_interval
	var kill_at: float = last_sent + 30.0 / u.pulse_speed - 0.3
	var end: float = last_sent + u.max_radius / u.pulse_speed + u.last_linger + 0.5
	var sent: int = 0
	var t: float = 0.0
	while t < end:
		if sent < u.pulses and t >= sent * u.pulse_interval - 0.0001:
			scan.add_pulse(ORIGIN, sent == u.pulses - 1, _p.team)
			sent += 1
		if victim.life.alive and t >= kill_at:
			_check(scan.revealed_ids().has(_id(victim)), "the victim is outlined when killed")
			victim.life.alive = false
		scan.update(STEP)
		t += STEP
	_check(scan.revealed_ids().is_empty(), "every outline is gone after the sequence ends (left: %s)" % [scan.revealed_ids()])
	_check(scan.get_child_count() == 0 or scan.get_children().all(func(n: Node) -> bool: return n.is_queued_for_deletion()), "...and no outlined copy is left in the scene (%d)" % scan.get_child_count())


## Clears whatever earlier checks left: their rings finish growing, their outlines go.
func _uav_fresh() -> UavScan:
	var scan: UavScan = _combat.scan
	scan.update(20.0)
	scan.clear()
	return scan


## A revealed player who dies loses their outline then (it showed a live player).
func _uav_outline_goes_when_the_player_dies() -> void:
	var scan: UavScan = _uav_fresh()
	var v: Player = await _new_player(ORIGIN + Vector3(10, 0, 0), _next_id)
	scan.add_pulse(ORIGIN, false, _p.team)
	scan.update(12.0 / UavScan.UAV.pulse_speed)
	_check(scan.revealed_ids().has(_id(v)), "a pulse reveals the enemy at 10 m")
	v.life.alive = false
	scan.update(1.0 / 60.0)
	_check(not scan.revealed_ids().has(_id(v)), "...and their outline goes when they die (%s)" % [scan.revealed_ids()])


## A ring that passed a dead player doesn't outline them where they died when they respawn: for
## the respawn's first tick the shown position still slides from the death spot to the spawn.
func _uav_no_outline_at_the_death_spot_on_respawn() -> void:
	var scan: UavScan = _uav_fresh()
	var death: Vector3 = ORIGIN + Vector3(10, 0, 0)
	var spawn: Vector3 = ORIGIN + Vector3(-20, 0, 0)
	var v: Player = await _new_player(death, _next_id)
	v.life.alive = false
	scan.add_pulse(ORIGIN, false, _p.team)
	scan.update(12.0 / UavScan.UAV.pulse_speed)
	_check(not scan.revealed_ids().has(_id(v)), "the ring passes the dead player without an outline")
	v.life.alive = true
	v.life.respawn_count += 1
	var shown: Array[Vector3] = [death, death.lerp(spawn, 0.3), death.lerp(spawn, 0.7)]
	for at: Vector3 in shown:  # one tick, a few frames
		v.global_position = at
		scan.update(1.0 / 180.0)
	_check(not scan.revealed_ids().has(_id(v)), "no outline while the respawn slides from where they died (%s)" % [scan.revealed_ids()])
	v.global_position = spawn
	scan.update(0.1)
	scan.update(0.8)  # the ring reaches the spawn, 20 m out
	var still: Node3D = scan.still_of(_id(v))
	_check(still != null and still.global_position.distance_to(spawn) < 0.01, "...then the ring outlines them at the spawn")


## The user dies mid-UAV: the pulses stop with no last one. Outlines don't wait forever for the
## next pulse: once it's overdue, they go last_linger later, as after a last pulse.
func _uav_outlines_go_when_the_pulses_stop() -> void:
	var scan: UavScan = _uav_fresh()
	var u: UavAbility = UavScan.UAV
	var v: Player = await _new_player(ORIGIN + Vector3(10, 0, 0), _next_id)
	const STEP: float = 1.0 / 60.0
	for i: int in 2:
		scan.add_pulse(ORIGIN, false, _p.team)
		var t: float = 0.0
		while t < u.pulse_interval:
			scan.update(STEP)
			t += STEP
	_check(scan.revealed_ids().has(_id(v)), "two pulses, the enemy is outlined")
	var waited: float = 0.0
	while waited < u.max_radius / u.pulse_speed + u.pulse_interval + u.last_linger + 1.0:
		scan.update(STEP)
		waited += STEP
	_check(scan.revealed_ids().is_empty(), "no more pulses come: the outlines go (%s)" % [scan.revealed_ids()])
	scan.add_pulse(ORIGIN, false, _p.team)
	scan.update(12.0 / u.pulse_speed)
	_check(scan.revealed_ids().has(_id(v)), "...and a new UAV reveals again")


func _id(p: Player) -> int:
	return p.input.get_multiplayer_authority()
