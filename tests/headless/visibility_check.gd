extends MoveTestBase
## Hider's opacity and UAV's wall highlights, as each game shows them. Exits 0 on a pass:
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
	await _uav_reveals_enemies_while_it_runs()
	await _uav_in_ffa_reveals_everyone()
	await _uav_reveals_robots()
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
	var body: GeometryInstance3D = _p.visuals.body_mesh()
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
	_check(is_equal_approx(_p.visuals.opacity(), 1.0) and not _cloaked(body) and body.material_override == null, "visible again when it ends, in its own colors (%s)" % body.material_override)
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


## Team mode (keter, 2026-12-10): while a UAV of your team runs (yours or a teammate's), every live
## enemy shows through walls, live, wherever they go; teammates and the dead don't. It ends with
## the UAV. Render-only: the highlight is PlayerVisuals' wall highlight, nothing in rollback.
func _uav_reveals_enemies_while_it_runs() -> void:
	var scan: UavScan = _combat.scan
	scan.set_process(false)
	_p.team = 0
	_p.global_position = ORIGIN
	var mate: Player = await _new_player(ORIGIN + Vector3(10, 0, 0), 0)
	var near: Player = await _new_player(ORIGIN + Vector3(30, 0, 0), 1)
	var far: Player = await _new_player(ORIGIN + Vector3(400, 0, 0), 1)
	var dead: Player = await _new_player(ORIGIN + Vector3(0, 0, -20), 1)
	dead.life.alive = false
	scan.update()
	_check(scan.revealed_ids().is_empty() and not scan.active(), "no UAV: nobody is revealed (%s)" % [scan.revealed_ids()])
	_p.slots.uav_t = 5.0
	scan.update()
	var ids: Array[int] = scan.revealed_ids()
	ids.sort()
	var want: Array[int] = [_id(near), _id(far)]
	want.sort()
	_check(ids == want, "your UAV: every live enemy, however far, is revealed at once (%s)" % [ids])
	_check(near.visuals.highlight_alpha() > 0.0 and near.visuals.highlight_draws_over_walls(), "...drawn through walls")
	_check(mate.visuals.highlight_alpha() == 0.0 and dead.visuals.highlight_alpha() == 0.0, "...not a teammate, nor the dead")
	near.global_position += Vector3(5, 0, 0)
	scan.update()
	_check(scan.revealed_ids().has(_id(near)), "...and follows them live as they move")
	dead.life.alive = true
	scan.update()
	_check(scan.revealed_ids().has(_id(dead)), "...someone respawning mid-UAV is revealed too")
	near.life.alive = false
	scan.update()
	_check(not scan.revealed_ids().has(_id(near)) and near.visuals.highlight_alpha() == 0.0, "...an enemy who dies goes dark")
	near.life.alive = true
	_p.slots.uav_t = 0.0
	scan.update()
	_check(scan.revealed_ids().is_empty() and near.visuals.highlight_alpha() == 0.0 and far.visuals.highlight_alpha() == 0.0, "the UAV ends: every highlight goes")
	# A teammate's UAV shows them to you as well; an enemy's never does.
	mate.slots.uav_t = 5.0
	scan.update()
	_check(scan.revealed_ids().has(_id(near)), "a teammate's UAV reveals enemies on your screen too")
	mate.slots.uav_t = 0.0
	near.slots.uav_t = 5.0
	scan.update()
	_check(scan.revealed_ids().is_empty(), "an enemy's UAV reveals nothing to you")
	near.slots.uav_t = 0.0
	scan.update()
	for p: Player in [mate, near, far, dead]:
		_combat.unregister(p)
		_players.erase(p)
		p.queue_free()
	await get_tree().physics_frame


## Free-for-all: everyone is on their own team, so your UAV shows everyone else, and only to you.
func _uav_in_ffa_reveals_everyone() -> void:
	var scan: UavScan = _combat.scan
	_p.team = _id(_p)
	var a: Player = await _new_player(ORIGIN + Vector3(10, 0, 0), _next_id)
	var b: Player = await _new_player(ORIGIN + Vector3(0, 0, 20), _next_id)
	_p.slots.uav_t = 5.0
	scan.update()
	var ids: Array[int] = scan.revealed_ids()
	ids.sort()
	_check(ids == [_id(a), _id(b)], "free-for-all: everyone alive but the user is revealed (%s)" % [ids])
	_p.slots.uav_t = 0.0
	a.slots.uav_t = 5.0
	scan.update()
	_check(scan.revealed_ids().is_empty(), "free-for-all: someone else's UAV shows you nothing")
	a.slots.uav_t = 0.0
	scan.update()
	for p: Player in [a, b]:
		_combat.unregister(p)
		_players.erase(p)
		p.queue_free()
	await get_tree().physics_frame


## Scrapyard (keter, 2026-12-10): robots are enemies too, highlighted through walls while it runs.
func _uav_reveals_robots() -> void:
	var scan: UavScan = _combat.scan
	var robot: RobotView = RobotView.create(RobotSwarm.KINDS[&"standard"])
	add_child(robot)
	robot.global_position = ORIGIN + Vector3(15, 0, 0)
	scan.update()
	_check(scan.revealed_robots().is_empty() and robot.highlight_alpha() == 0.0, "no UAV: robots aren't revealed")
	_p.slots.uav_t = 5.0
	scan.update()
	_check(scan.revealed_robots() == [robot] and robot.highlight_alpha() > 0.0, "your UAV reveals a robot (%d)" % scan.revealed_robots().size())
	_check(robot.highlight_draws_over_walls(), "...drawn through walls")
	_p.slots.uav_t = 0.0
	scan.update()
	_check(scan.revealed_robots().is_empty() and robot.highlight_alpha() == 0.0, "...and dark again when it ends")
	robot.queue_free()
	await get_tree().process_frame


func _id(p: Player) -> int:
	return p.input.get_multiplayer_authority()
