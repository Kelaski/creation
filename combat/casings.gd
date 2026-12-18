class_name Casings
extends MultiMeshInstance3D
## Spent casings thrown by guns (docs/decisions/2026-12-08-rifle-action-casings.md): they fly out,
## bounce, lie on the floor and fade. Drawn only: no physics bodies, nothing sent, nothing rolled
## back, and every game rolls its own. One MultiMesh draws them all; a short ray finds what a flying
## casing hits, and one at rest costs none. Effects calls eject() for each shot.

const RADIUS: float = 0.0085  ## m: the widest of PROFILE (how far a lying casing's middle is off the floor)
## The casing from its rim to its open mouth: (z, radius) in m. A little bigger than a real one, to read.
const PROFILE: Array[Vector2] = [
	Vector2(0.026, 0.0085), Vector2(0.023, 0.0085), Vector2(0.021, 0.0068), Vector2(0.019, 0.0083),
	Vector2(-0.01, 0.0078), Vector2(-0.016, 0.0056), Vector2(-0.026, 0.0056),
]
## A fired shotgun shell, its crimped mouth blown open: brass up to SHELL_HEAD, then the red hull.
const SHELL_PROFILE: Array[Vector2] = [
	Vector2(0.032, 0.0105), Vector2(0.0305, 0.0122), Vector2(0.0285, 0.0122), Vector2(0.027, 0.0112), Vector2(0.012, 0.0112),
	Vector2(0.0119, 0.0106), Vector2(-0.032, 0.0106), Vector2(-0.0335, 0.0098),
]
const SHELL_HEAD: float = 0.01195  ## z where the brass ends
const HULL: Color = Color(0.62, 0.065, 0.04)  ## shotgun.py's "sg_shell"
const BRASS: Color = Color(0.80, 0.62, 0.26)  ## weapons.py's "brass"
const MAX_STEP: float = 0.05  ## s: a slow frame moves a casing no further than this

@export var cap: int = 96  ## most at once; a new one takes the oldest one's place
@export var lifetime: float = 4.0  ## s
@export var fade_time: float = 0.8  ## s, the last of `lifetime`
@export var draw_distance: float = 40.0  ## m from the camera past which none are thrown
## How a casing leaves the gun, in the gun's frame (x right, y up, z back), m/s, and how much of it
## varies: out to the right, up a little and slightly back, then it falls. Never ahead.
@export var throw_velocity: Vector3 = Vector3(1.2, 1.5, 0.35)
@export var throw_spread: float = 0.25
@export var spin: float = 22.0  ## rad/s
@export var gravity: float = 11.0
@export var bounce: float = 0.38  ## share of the speed into a surface that comes back
@export var slide: float = 0.65  ## share of the speed along it that is kept
@export var rest_speed: float = 0.5  ## m/s: a bounce off a floor slower than this is the last


class Casing:
	var at: Vector3
	var velocity: Vector3
	var turn: Basis
	var spin_axis: Vector3
	var spin: float
	var age: float = 0.0
	var resting: bool = false


var profile: Array[Vector2] = PROFILE  ## set before it enters the tree
var sides: int = 8
var head: float = -INF  ## the part ahead of this z (toward the mouth) is HULL, not brass
var radius: float = RADIUS
var _all: Array[Casing] = []  ## oldest first
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()


## The same for shotgun shells: bigger, red, a little slower to tumble.
static func shells() -> Casings:
	var c := Casings.new()
	c.name = &"Shells"
	c.profile = SHELL_PROFILE
	c.sides = 16
	c.head = SHELL_HEAD
	c.radius = 0.0122
	c.cap = 48
	c.spin = 15.0
	c.throw_velocity = Vector3(1.35, 1.6, 0.3)
	return c

var _query: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(Vector3.ZERO, Vector3.ZERO, Combat.MASK_WALLS)  ## one for every ray
var _hit := PhysicsIntersectRayResult3D.new()  ## what it met, left as it was on a miss


func _ready() -> void:
	top_level = true  # casings are placed in the world
	global_transform = Transform3D.IDENTITY
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_colors = true
	multimesh.mesh = _mesh()
	multimesh.instance_count = cap
	multimesh.visible_instance_count = 0


func _process(delta: float) -> void:
	if not _all.is_empty():
		step(delta)


## Throws one from `from` (world), out of a gun turned `gun` whose holder moves at `carried` (m/s).
func eject(from: Vector3, gun: Basis, carried: Vector3) -> void:
	var cam: Camera3D = get_viewport().get_camera_3d()
	if cam != null and cam.global_position.distance_to(from) > draw_distance:
		return
	while _all.size() >= cap:
		_all.pop_front()
	var c := Casing.new()
	c.at = from
	var vary := Vector3(_rng.randf_range(-1.0, 1.0), _rng.randf_range(-1.0, 1.0), _rng.randf_range(-1.0, 1.0)) * throw_spread
	c.velocity = carried + gun * (throw_velocity + vary)
	c.turn = gun
	c.spin_axis = (gun * Vector3(_rng.randf_range(-0.4, 0.4), 1.0, _rng.randf_range(-0.4, 0.4))).normalized()
	c.spin = spin * _rng.randf_range(0.6, 1.2)
	_all.append(c)
	_draw_all()


## Moves every casing `delta` seconds on.
func step(delta: float) -> void:
	var space: PhysicsDirectSpaceState3D = get_world_3d().direct_space_state
	for c: Casing in _all:
		c.age += delta
		if not c.resting:
			_fly(c, minf(delta, MAX_STEP), space)
	while not _all.is_empty() and _all[0].age >= lifetime:  # all live as long: the oldest goes first
		_all.pop_front()
	_draw_all()


func clear() -> void:
	_all.clear()
	_draw_all()


func count() -> int:
	return _all.size()


## Where casing `i` is (0: the oldest), in the world.
func place(i: int) -> Vector3:
	return _all[i].at


func resting(i: int) -> bool:
	return _all[i].resting


func _fly(c: Casing, dt: float, space: PhysicsDirectSpaceState3D) -> void:
	c.velocity.y -= gravity * dt
	c.turn = (Basis(c.spin_axis, c.spin * dt) * c.turn).orthonormalized()
	var move: Vector3 = c.velocity * dt
	if move.length_squared() < 1e-10:
		return
	var reach: Vector3 = move + move.normalized() * radius
	_query.from = c.at
	_query.to = c.at + reach
	if not space.intersect_ray_into(_query, _hit) or _hit.normal.is_zero_approx():  # no normal: it started inside something
		c.at += move
		return
	var n: Vector3 = _hit.normal
	c.at = _hit.position + n * radius
	var into: float = -c.velocity.dot(n)
	c.velocity = (c.velocity + n * into) * slide + n * into * bounce
	c.spin *= slide
	if n.y > 0.7 and into * bounce < rest_speed:
		c.resting = true
		_lay(c, n)


## Lies casing `c` along the surface with normal `n`, keeping the way it points.
func _lay(c: Casing, n: Vector3) -> void:
	var along: Vector3 = c.turn.z.slide(n)
	if along.length_squared() < 0.0001:
		along = c.turn.x.slide(n)
	along = along.normalized()
	c.turn = Basis(n.cross(along), n, along)


func _draw_all() -> void:
	multimesh.visible_instance_count = _all.size()
	if _all.is_empty():
		return
	var box := AABB(_all[0].at, Vector3.ZERO)
	for i: int in _all.size():
		var c: Casing = _all[i]
		multimesh.set_instance_transform(i, Transform3D(c.turn, c.at))
		multimesh.set_instance_color(i, Color(1.0, 1.0, 1.0, clampf((lifetime - c.age) / maxf(fade_time, 0.01), 0.0, 1.0)))
		box = box.expand(c.at)
	custom_aabb = box.grow(0.1)


## The casing turned about z from `profile`, closed at its rim, open at its mouth.
func _mesh() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k: int in sides:
		var a: float = TAU * k / sides
		var b: float = TAU * (k + 1) / sides
		for i: int in range(1, profile.size()):
			var p: Vector2 = profile[i - 1]
			var q: Vector2 = profile[i]
			for v: Vector3 in [_at(p, a), _at(q, a), _at(q, b), _at(p, a), _at(q, b), _at(p, b)]:
				st.set_color(_paint((p.x + q.x) * 0.5))
				st.add_vertex(v)
		st.set_color(_paint(profile[0].x))
		for v: Vector3 in [_at(profile[0], a), _at(profile[0], b), Vector3(0.0, 0.0, profile[0].x)]:
			st.add_vertex(v)
	st.generate_normals()
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true  # its paint times the instance color, whose alpha fades it
	mat.metallic = 0.3
	mat.roughness = 0.4
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED  # you can see in at the mouth
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_ALWAYS
	st.set_material(mat)
	return st.commit()


func _paint(z: float) -> Color:
	return HULL if z < head else BRASS


static func _at(p: Vector2, angle: float) -> Vector3:
	return Vector3(cos(angle) * p.y, sin(angle) * p.y, p.x)
