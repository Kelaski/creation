extends MoveTestBase
## Rifle casings (Casings, docs/decisions/2026-12-08-rifle-action-casings.md): one per shot for your
## own and other players' rifles, none for other guns, thrown to the gun's right, up and
## a little back, never ahead; they land on the
## floor and stay above it, stop at walls, fade out, and never number more than the cap. Nothing
## here is a physics body. Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/casings_check.tscn

const STEP: float = 1.0 / 60.0

var _combat: Combat
var _fx: Effects


func _ready() -> void:
	await _setup(60.0)
	_combat = Combat.new()
	_combat.name = "Combat"
	add_child(_combat)
	_p.input.set_multiplayer_authority(1)
	_combat.register(_p)
	_fx = Effects.new()
	_fx.name = "Effects"
	_fx.combat = _combat
	add_child(_fx)
	await _place(Vector3(50, 0.05, 80))
	_p.events.bind(_p.motor, _p.slots, _p.weapon, _p.life)
	_fx.casings.set_process(false)  # stepped by hand below
	_one_per_shot()
	await _other_players()
	_near_your_gun()
	_never_ahead()
	_thrown_right_and_lands()
	_stops_at_walls()
	_capped()
	_no_bodies()
	_finish()


func _fire(p: Player, weapon: String) -> void:
	p.weapon.weapon_id = weapon
	if p == _p:
		p.view_model._process(0.0)  # the held gun follows the weapon
	else:
		p.world_model._process(0.0)
	p.weapon.shot_count += 1
	p.events.poll()


func _one_per_shot() -> void:
	_fx.casings.clear()
	_p.events.poll()
	_fire(_p, "ar")
	_check(_fx.casings.count() == 1, "your rifle shot throws one casing (%d)" % _fx.casings.count())
	_p.events.poll()
	_check(_fx.casings.count() == 1, "polling again with no new shot throws nothing new")
	for id: String in ["shotgun", "sniper", "gl", "bat"]:
		_fire(_p, id)
	_check(_fx.casings.count() == 1, "the other guns throw none yet (%d)" % _fx.casings.count())


func _other_players() -> void:
	_fx.casings.clear()
	var v := PLAYER_SCENE.instantiate() as Player
	v.get_node(^"PlayerInput").set_multiplayer_authority(2)
	add_child(v)
	await get_tree().physics_frame
	_combat.register(v)
	v.global_position = Vector3(54, 0.05, 80)
	v.events.poll()
	_fire(v, "ar")
	_check(_fx.casings.count() == 1, "another player's rifle shot throws one too (%d)" % _fx.casings.count())
	if _fx.casings.count() == 1:
		var d: float = _fx.casings.place(0).distance_to(v.global_position + Vector3.UP * 1.1)
		_check(d < 1.0, "from the gun they hold (%.2f m off)" % d)
	v.queue_free()


## Your own casings start at the gun you hold and land near you, whatever the world FOV and Weapon FOV.
func _near_your_gun() -> void:
	var cam: Camera3D = _p.head.camera
	var was: float = cam.fov
	_p.weapon.ads_t = 0.0
	for pair: Vector2 in [Vector2(120, GameSettings.WEAPON_FOV_MIN), Vector2(100, GameSettings.WEAPON_FOV_DEFAULT), Vector2(80, GameSettings.WEAPON_FOV_MAX)]:
		GameSettings.weapon_fov = pair.y
		_p.view_model._process(0.0)
		var far_start: float = 0.0
		var far_rest: float = 0.0
		for i: int in 20:
			_fx.casings.clear()
			_fire(_p, "ar")
			cam.fov = pair.x
			_fx.casings.clear()
			_fx._eject(_p, "ar")
			var gun: Node3D = _p.view_model.muzzle().get_parent_node_3d()
			var port: Vector3 = gun.global_transform * (WeaponModel.EJECT["ar"] as Vector3)
			far_start = maxf(far_start, _fx.casings.place(0).distance_to(port))
			for k: int in 150:
				_fx.casings.step(STEP)
			var d: Vector3 = _fx.casings.place(0) - port
			far_rest = maxf(far_rest, Vector2(d.x, d.z).length())
		_check(far_start < 0.15, "world FOV %d, Weapon FOV %d: your casing starts at the gun (at most %.2f m off)" % [int(pair.x), int(pair.y), far_start])
		_check(far_rest < 1.8, "world FOV %d, Weapon FOV %d: and lies near you (at most %.2f m away)" % [int(pair.x), int(pair.y), far_rest])
	cam.fov = was
	GameSettings.weapon_fov = GameSettings.WEAPON_FOV_DEFAULT
	_p.view_model._process(0.0)


## However the throw varies, a casing goes more to the side than back, rises first, and never goes ahead.
func _never_ahead() -> void:
	var from := Vector3(50, 1.4, 80)
	var ahead: int = 0
	var flat: int = 0
	var sideways: int = 0
	for i: int in 60:
		_fx.casings.clear()
		_fx.casings.eject(from, Basis.IDENTITY, Vector3.ZERO)
		for k: int in 4:
			_fx.casings.step(STEP)
		var d: Vector3 = _fx.casings.place(0) - from
		ahead += 1 if d.z < 0.0 else 0
		flat += 1 if d.y <= 0.0 else 0
		sideways += 1 if d.x > d.z else 0
	_check(ahead == 0, "no casing flies ahead of the gun (%d of 60 did)" % ahead)
	_check(flat == 0, "they go up a little first (%d of 60 did not)" % flat)
	_check(sideways == 60, "and more to the right than back (%d of 60)" % sideways)


func _thrown_right_and_lands() -> void:
	_fx.casings.clear()
	var from := Vector3(50, 1.4, 80)
	_fx.casings.eject(from, Basis.IDENTITY, Vector3.ZERO)
	var lowest: float = INF
	var before: int = _objects_made()
	for i: int in 12:
		_fx.casings.step(STEP)
	var made: int = _objects_made() - before - 1
	_check(made == 0, "flying creates no objects (made %d in 12 frames)" % made)
	_check(_fx.casings.place(0).x > from.x + 0.1, "it flies out to the gun's right (%.2f m)" % (_fx.casings.place(0).x - from.x))
	for i: int in 108:
		_fx.casings.step(STEP)
		lowest = minf(lowest, _fx.casings.place(0).y)
	var floor_y: float = _floor_under(from)
	_check(lowest > floor_y, "it never sinks into the floor (lowest %.3f, floor %.3f)" % [lowest, floor_y])
	_check(_fx.casings.place(0).y < floor_y + 0.05, "and lies on it after 2 s (%.3f)" % _fx.casings.place(0).y)
	_check(_fx.casings.resting(0), "at rest")
	var t: float = 2.0
	while _fx.casings.count() > 0 and t < 20.0:
		_fx.casings.step(STEP)
		t += STEP
	_check(absf(t - _fx.casings.lifetime) < 0.1, "gone after its lifetime (%.1f s)" % t)


func _floor_under(at: Vector3) -> float:
	var q := PhysicsRayQueryParameters3D.create(at, at + Vector3.DOWN * 5.0, Combat.MASK_WALLS)
	var hit: Dictionary = _p.get_world_3d().direct_space_state.intersect_ray(q)
	return (hit.position as Vector3).y if not hit.is_empty() else -INF


## Thrown hard at the floor from just over it in one long frame, it still does not get through.
func _stops_at_walls() -> void:
	_fx.casings.clear()
	var from := Vector3(50, 0.3, 80)
	var floor_y: float = _floor_under(from)
	_fx.casings.eject(from, Basis.IDENTITY, Vector3.DOWN * 60.0)
	_fx.casings.step(0.1)
	_check(_fx.casings.place(0).y > floor_y, "a fast one does not go through a surface in a slow frame (%.2f)" % _fx.casings.place(0).y)


func _capped() -> void:
	_fx.casings.clear()
	for i: int in _fx.casings.cap + 30:
		_fx.casings.eject(Vector3(50, 1.4, 80), Basis.IDENTITY, Vector3.ZERO)
	_check(_fx.casings.count() == _fx.casings.cap, "never more than the cap (%d of %d)" % [_fx.casings.count(), _fx.casings.cap])
	_fx.casings.clear()
	_check(_fx.casings.count() == 0, "cleared")


func _no_bodies() -> void:
	_check(_fx.casings.find_children("*", "CollisionObject3D", true, false).is_empty(), "casings are drawn only: no physics bodies")
