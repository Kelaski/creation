class_name Projectiles
extends Node3D
## Grenades and thrown guns in flight. Every game steps every projectile once per netfox tick
## (NetworkTime.on_tick) from the same start, speed and spawn tick, so all games draw the same
## arc; one heard late catches up to the current tick at once. Only the host decides things:
## when a grenade goes off (Combat.blast) and what a thrown gun hits (Combat.thrown_hit). Other
## games drop a grenade when the host's burst arrives (Combat._ev_grenade_burst).
## Must sit at the same node path on every game, next to Combat (its events create projectiles).

@export var combat: Combat

## The current tick (NetworkTime.tick; replaceable for tests).
var now_tick: Callable = func() -> int: return NetworkTime.tick

var _grenades: Dictionary[int, Grenade] = {}
var _thrown: Array[ThrownGun] = []


## On NetworkTime's tick only while in the tree (out of it, a Match being freed, nothing may move).
func _enter_tree() -> void:
	NetworkTime.on_tick.connect(_on_tick)


func _exit_tree() -> void:
	NetworkTime.on_tick.disconnect(_on_tick)


func _on_tick(_delta: float, tick: int) -> void:
	step_to(tick)


## A grenade launched at `spawn_tick` (-1: now) from `start` with speed `vel`.
func spawn_grenade(id: int, shooter: int, start: Vector3, vel: Vector3, spawn_tick: int = -1) -> void:
	if _grenades.has(id):
		return
	var g := Grenade.new()
	g.name = "Grenade%d" % id
	g.setup(id, shooter, start, vel, spawn_tick if spawn_tick >= 0 else int(now_tick.call()))
	_grenades[id] = g
	add_child(g)
	_step_grenade(g, int(now_tick.call()))
	var p: Player = combat.player_of(shooter) if combat != null else null
	var muzzle: Node3D = p.shot_muzzle() if p != null else null
	if muzzle != null and _grenades.has(id):
		g.draw_from(muzzle.global_position)


## A thrown gun (after a bat kill) from `start` with speed `vel`.
func spawn_thrown(shooter: int, victim: int, start: Vector3, vel: Vector3, spawn_tick: int = -1) -> void:
	var t := ThrownGun.new()
	t.setup(shooter, victim, start, vel, spawn_tick if spawn_tick >= 0 else int(now_tick.call()))
	for id: int in [shooter, victim]:
		var p: Player = combat.player_of(id) if combat != null else null
		if p != null:
			t.exclude.append(p.get_rid())
			if id == victim and p.weapon != null:
				t.weapon_id = p.weapon.weapon_id
	_thrown.append(t)
	add_child(t)
	Sfx.play_at("thrown", start, 0.0, 50.0)
	if not _step_thrown(t, int(now_tick.call())):
		_drop_thrown(t)


## The host's grenade went off: gone everywhere.
func burst(id: int) -> void:
	var g: Grenade = _grenades.get(id)
	if g != null:
		_grenades.erase(id)
		g.queue_free()


func has_grenade(id: int) -> bool:
	return _grenades.has(id)


func grenade_pos(id: int) -> Vector3:
	var g: Grenade = _grenades.get(id)
	return g.pos if g != null else Vector3.ZERO


func grenade_count() -> int:
	return _grenades.size()


func thrown_count() -> int:
	return _thrown.size()


## Steps everything up to `tick` (once per tick on NetworkTime.on_tick).
func step_to(tick: int) -> void:
	for id: int in _grenades.keys():
		var g: Grenade = _grenades.get(id)
		if g != null:
			_step_grenade(g, tick)
	for t: ThrownGun in _thrown.duplicate():
		if not _step_thrown(t, tick):
			_drop_thrown(t)


func _space() -> PhysicsDirectSpaceState3D:
	return get_world_3d().direct_space_state


## Steps a grenade to `tick`. On the host it goes off when it touches something, its fuse runs
## out, or an enemy comes within proximity_radius (TagRush).
func _step_grenade(g: Grenade, tick: int) -> void:
	var host: bool = multiplayer.is_server()
	var stats: LauncherStats = Weapons.of("gl") as LauncherStats
	while g.spawn_tick + g.steps < tick:
		var hit: bool = g.step(_space(), 1.0 / NetworkTime.tickrate)
		if host and combat != null and (hit or g.life <= 0.0 or combat.enemy_near(g.shooter, g.pos, stats.proximity_radius)):
			burst(g.gid)
			combat.blast(g.gid, g.shooter, g.pos)
			return
		if g.life <= Grenade.FORGET_AFTER:  # never heard the host's burst
			burst(g.gid)
			return


## Steps a thrown gun to `tick`; false once it's done. The host's gun hurts the enemy it hits.
func _step_thrown(t: ThrownGun, tick: int) -> bool:
	while t.spawn_tick + t.steps < tick:
		var hit: Dictionary = t.step(_space(), 1.0 / NetworkTime.tickrate)
		if not hit.is_empty():
			if multiplayer.is_server() and combat != null and hit.collider is Player:
				combat.thrown_hit(t.shooter, combat.id_of(hit.collider as Player))
			return false
		if t.life <= 0.0:
			return false
	return true


func _drop_thrown(t: ThrownGun) -> void:
	_thrown.erase(t)
	t.queue_free()
