class_name Grenade
extends Node3D
## One grenade in flight, ported from TagRush (world.gd _update_grenades) with its numbers. Every
## game steps it the same way once per netfox tick from the same start, speed and spawn tick, so
## every game draws the same arc. It stops on the first thing it touches (no bounce in TagRush);
## only the host decides when it goes off (Projectiles).

## What a grenade hits: the world and bounce pads (TagRush MASK_WORLD | L_BOUNCE).
const MASK: int = Combat.MASK_WALLS | Motor.L_BOUNCE
## s the model takes to ease from the shooter's muzzle onto the grenade's true path, which starts on
## the aim line ahead of the eye (Hazards.launch_grenade). Visual only: `pos` is the grenade.
const FROM_MUZZLE_TIME: float = 0.15
const FORGET_AFTER: float = -2.0  ## a game that never hears the host's burst drops it this long after its fuse

var gid: int = 0
var shooter: int = 0
var spawn_tick: int = 0
var steps: int = 0  ## ticks stepped since spawn_tick
var pos: Vector3 = Vector3.ZERO
var vel: Vector3 = Vector3.ZERO
var life: float = 0.0  ## fuse left (s)

var _model: Node3D
var _trail: MotionTrail = MotionTrail.create(0.16, 0.28, Color(1.0, 0.55, 0.15))
var _offset: Vector3 = Vector3.ZERO  ## where the model was drawn from, relative to `pos` at draw_from
var _offset_left: float = 0.0  ## s of FROM_MUZZLE_TIME still to go


func setup(id: int, from_shooter: int, start: Vector3, start_vel: Vector3, tick: int) -> void:
	gid = id
	shooter = from_shooter
	pos = start
	vel = start_vel
	spawn_tick = tick
	life = (Weapons.of("gl") as LauncherStats).max_life


func _ready() -> void:
	_model = WeaponModel.build("grenade")
	_model.top_level = true  # placed by _place_model, off the true path while it leaves the muzzle
	add_child(_model)
	add_child(_trail)
	global_position = pos
	_face(vel)
	_place_model()


## Draws the grenade leaving `muzzle` (the shooter's barrel tip), easing onto its true path.
func draw_from(muzzle: Vector3) -> void:
	_offset = muzzle - pos
	_offset_left = FROM_MUZZLE_TIME
	_place_model()


## The trail behind it.
func trail() -> MotionTrail:
	return _trail


## Where the grenade's model is drawn.
func model_position() -> Vector3:
	return _model.global_position if _model != null else pos


func _process(delta: float) -> void:
	if _offset_left > 0.0:
		_offset_left = maxf(0.0, _offset_left - delta)
	_place_model()
	_trail.feed(Transform3D(Basis.IDENTITY, _model.global_position), delta)


func _place_model() -> void:
	if _model == null or not is_inside_tree():
		return
	var k: float = _offset_left / FROM_MUZZLE_TIME
	_model.global_transform = Transform3D(global_basis, global_position + _offset * k * k)  # eases in


## One tick: gravity, then a ray along the move. True if it touched something (it stops just off
## the surface, so the wall it hit doesn't block its own blast).
func step(space: PhysicsDirectSpaceState3D, delta: float) -> bool:
	var stats: LauncherStats = Weapons.of("gl") as LauncherStats
	steps += 1
	life -= delta
	vel += Vector3.DOWN * stats.grenade_gravity * delta
	var nxt: Vector3 = pos + vel * delta
	var ray := PhysicsRayQueryParameters3D.create(pos, nxt, MASK)
	ray.hit_from_inside = true  # inside something counts as a hit too
	var hit: Dictionary = space.intersect_ray(ray)
	if not hit.is_empty():
		nxt = (hit.position as Vector3) + (hit.normal as Vector3) * 0.1
		vel = Vector3.ZERO
	pos = nxt
	if is_inside_tree():
		global_position = nxt
		_face(vel)
	return not hit.is_empty()


## Nose (-z) along the flight.
func _face(dir: Vector3) -> void:
	if dir.length_squared() < 0.0001:
		return
	var up: Vector3 = Vector3.UP if absf(dir.normalized().y) < 0.99 else Vector3.RIGHT
	look_at(global_position + dir, up)
