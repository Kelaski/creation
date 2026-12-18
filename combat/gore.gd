class_name Gore
extends Node3D
## A ragdoll's end (docs/decisions/2026-12-17-body-animations.md, sketch B): the body comes apart into
## head, torso, hips, arms and legs in the player's color, blood flying behind them, and splats where
## the blood lands. Looks only and never sent: every game throws its own from the host's dice, so it
## looks the same. Pieces and drops bounce off a short ray each, like Casings. What a kill does at once
## (DeathStyle: a head in chunks, a limb off, blood from where it was) is thrown by kill().

## piece -> its bones.
const PIECES: Dictionary[StringName, Array] = {
	&"head": [&"head", &"neck"], &"torso": [&"chest", &"spine"], &"hips": [&"hips"],
	&"arm_r": [&"upperarm_r", &"forearm_r", &"hand_r"], &"arm_l": [&"upperarm_l", &"forearm_l", &"hand_l"],
	&"leg_r": [&"thigh_r", &"shin_r", &"foot_r"], &"leg_l": [&"thigh_l", &"shin_l", &"foot_l"],
}
## The same body in smaller bits, for a shotgun up close and a grenade.
const BITS: Dictionary[StringName, Array] = {
	&"head": [&"head", &"neck"], &"chest": [&"chest"], &"belly": [&"spine"], &"hips": [&"hips"],
	&"upperarm_r": [&"upperarm_r"], &"forearm_r": [&"forearm_r", &"hand_r"], &"upperarm_l": [&"upperarm_l"], &"forearm_l": [&"forearm_l", &"hand_l"],
	&"thigh_r": [&"thigh_r"], &"shin_r": [&"shin_r", &"foot_r"], &"thigh_l": [&"thigh_l"], &"shin_l": [&"shin_l", &"foot_l"],
}
const CHUNKS: int = 6  ## a burst head flies apart in
const EYE: float = 0.036  ## m
const BURNS: Array[float] = [0.58, 0.7, 0.82]  ## how far to SCORCH, for each shade a burned piece can be
const SCORCH: Color = Color(0.07, 0.06, 0.055)
const BLOOD: Color = Color(0.55, 0.02, 0.03)
const CENSORED: Color = Color(0.94, 0.94, 0.92)  ## blood with GameSettings.censor_blood
const GRAVITY: float = 13.0
const MAX_STEP: float = 0.05  ## s: a slow frame moves nothing further than this
const DROP_SHADER: Shader = preload("res://combat/blood_drops.gdshader")
const DROP_LIFE: float = 2.5  ## s in the air at most
const DROP_STEPS: int = 8  ## ticks a drop's flight is looked ahead: a ray each time, spread over the drops
const SPLAT_KINDS: int = 3
const GROW_TIME: float = 0.12  ## s a splat spreads for
const SPLAT_PX: int = 160

@export var piece_time: float = 7.0  ## s a piece lies there
@export var stain_time: float = 10.0  ## s a splat stays...
@export var stain_fade: float = 2.0  ## ...the last of it fading
@export var max_splats: int = 150  ## over all bodies; a new one takes the oldest one's place
@export var drops_per_burst: int = 70
@export var max_drops: int = 400
@export var piece_speed: float = 6.0  ## m/s out from the middle
@export var drop_speed: float = 8.0


## A body's skeleton frozen as it was drawn, shared by all the pieces that came off it then; gone with
## the last of them.
class Frozen:
	var skeleton: Skeleton3D

	func _notification(what: int) -> void:
		if what == NOTIFICATION_PREDELETE and is_instance_valid(skeleton):
			skeleton.queue_free()


class Piece:
	var node: Node3D
	var pose: Frozen  ## null: it has no bones (an eye)
	var at: Vector3
	var velocity: Vector3
	var spin_axis: Vector3
	var spin: float
	var radius: float
	var along: Vector3 = Vector3.ZERO  ## which way it is long (its own frame); zero: it is round
	var lies_on: Vector3 = Vector3.ZERO  ## the floor it came down on (its normal): it tips over onto its side
	var age: float = 0.0
	var bleed: float = 0.0  ## s until the next drop off it
	var resting: bool = false


## The GPU flies it (blood_drops.gdshader) from how it was thrown; here it only looks one step ahead at a
## time for what it will hit.
class Drop:
	var from: Vector3  ## thrown from here...
	var thrown: Vector3  ## ...this fast...
	var since: float  ## ...then (s, on _clock)
	var size: float
	var stains: bool
	var at: Vector3  ## where it is at `until`, the end of the step last looked at
	var until: float
	var lands: bool = false  ## at `until`, on...
	var normal: Vector3


## Blood out of an open end of a body, as long as that body is there.
class Spurt:
	var body: Ragdoll
	var bone: StringName  ## what it is on...
	var at: Vector3  ## ...where, and which way out (both as on the standing body)
	var out: Vector3
	var left: float  ## s
	var rate: float  ## drops a second
	var speed: float
	var owed: float = 0.0


static var _cut: Dictionary = {}  ## body mesh -> {groups' hash: {group: ArrayMesh}}
static var _chunk_cut: Dictionary = {}  ## body mesh -> [[ArrayMesh, its middle on the standing body]]
static var _white: StandardMaterial3D
static var _black: StandardMaterial3D
static var _splat_textures: Array[ImageTexture] = []
static var _red: StandardMaterial3D

var _pieces: Array[Piece] = []
var _drops: Array[Drop] = []
var _spurts: Array[Spurt] = []
var _splats: Array[Array] = []  ## [Decal, age, full size], oldest first
var _stain_color: Color = BLOOD  ## what the splats there are drawn in
var _query: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(Vector3.ZERO, Vector3.ZERO, Combat.MASK_WALLS)  ## one for every ray: hundreds a tick
var _hit := PhysicsIntersectRayResult3D.new()  ## what _ray met, left as it was when it met nothing
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()
var _cloud: MultiMeshInstance3D
var _drop_look: ShaderMaterial
var _clock: float = 0.0  ## s the drops fly on; starts over whenever none is left
var _turn: int = 0  ## which drop looks ahead when
var _drop_box: AABB


func _ready() -> void:
	if _red == null:
		_red = StandardMaterial3D.new()
		_red.albedo_color = BLOOD
		_red.roughness = 0.2
		_red.cull_mode = BaseMaterial3D.CULL_DISABLED
		_white = StandardMaterial3D.new()
		_white.albedo_color = Color(0.93, 0.91, 0.86)
		_white.roughness = 0.25
		_black = StandardMaterial3D.new()
		_black.albedo_color = Color(0.02, 0.02, 0.02)
	if _splat_textures.is_empty():
		var dice := RandomNumberGenerator.new()
		dice.seed = 11
		for i: int in SPLAT_KINDS:
			_splat_textures.append(_splat_texture(dice))
	var ball := SphereMesh.new()
	ball.radius = 0.5
	ball.height = 1.0
	ball.radial_segments = 14
	ball.rings = 8
	_drop_look = ShaderMaterial.new()
	_drop_look.shader = DROP_SHADER
	_drop_look.set_shader_parameter(&"gravity", GRAVITY)
	_drop_look.set_shader_parameter(&"color", _stain_color)
	ball.material = _drop_look
	_cloud = MultiMeshInstance3D.new()
	_cloud.name = "Drops"
	_cloud.multimesh = MultiMesh.new()
	_cloud.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	_cloud.multimesh.mesh = ball
	_cloud.multimesh.instance_count = max_drops
	_cloud.multimesh.visible_instance_count = 0
	MoverShadows.want(_cloud, true)
	add_child(_cloud)


## What a kill does to `body` (`top`: its other half, when cut) the moment it happens.
func kill(body: Ragdoll, top: Ragdoll, how: DeathStyle, dice: int) -> void:
	_rng.seed = dice
	var up: Vector3 = Vector3.UP
	match how.kind:
		DeathStyle.Kind.BITS:
			_burst(body, BITS, how.push * 1.1, 1.0, false)
		DeathStyle.Kind.BLAST:
			_burst(body, BITS, how.push * 0.6 + up * 3.0, 1.15, true)
		DeathStyle.Kind.HEAD_POP:
			_pop_head(body, how.push)
			_bleed(body, &"neck", up, 1.5, 85.0, 5.0)
		DeathStyle.Kind.HEAD_OFF:
			var head: Piece = _throw_piece(body, &"head", PIECES[&"head"], meshes_of(body, PIECES)[&"head"], body.center(), _freeze(body))
			head.velocity = how.push * 1.6 + up * 4.5
			head.spin = 18.0
			_spray(head.at, how.push.normalized(), 18)
			_bleed(body, &"neck", up, 1.2, 70.0, 4.0)
		DeathStyle.Kind.LIMB, DeathStyle.Kind.RIDDLED:
			var first: StringName = PIECES[how.limb][0]
			var limb: Piece = _throw_piece(body, how.limb, PIECES[how.limb], meshes_of(body, PIECES)[how.limb], body.center(), _freeze(body))
			limb.velocity = limb.velocity * 0.5 + how.push * (0.8 if how.kind == DeathStyle.Kind.LIMB else 0.4) + up * 2.0
			_spray(body.drawn(first), how.push.normalized(), 22)
			var stump: Vector3 = (body.rest_of(PIECES[how.limb][1]).origin - body.rest_of(first).origin).normalized()
			_bleed(body, first, stump, 1.0, 55.0, 3.2)
		DeathStyle.Kind.CUT:
			_spray(body.drawn(&"spine"), how.push.normalized(), 45)
			_bleed(body, &"spine", up, 1.0, 80.0, 3.6)
			if top != null:
				_bleed(top, &"spine", -up, 1.4, 60.0, 1.5, &"chest")
			_splash(body.center(), 1.5, 1.4)
	if how.kind != DeathStyle.Kind.PLAIN and how.kind != DeathStyle.Kind.HOME_RUN and not how.instant():
		Sfx.play_at("gore", body.center())


## Blows what is left of `body` up where it lies. `dice` is the host's, so every game throws the same.
## Thrown at a wall (`normal` not zero), it bursts against it: the body is drawn a moment short of it.
func blow_up(body: Ragdoll, dice: int, wall: Vector3 = Vector3.ZERO, normal: Vector3 = Vector3.ZERO) -> void:
	_rng.seed = dice
	_burst(body, PIECES, normal * -9.0, 1.0, false)
	if normal != Vector3.ZERO:
		_splash_on(wall, normal, _rng.randf_range(3.0, 3.6))
		for i: int in 7:
			var off: Vector3 = (_direction(0.0) * _rng.randf_range(0.9, 1.9)).slide(normal)
			_splash_on(wall + off, normal, _rng.randf_range(0.5, 1.1))


## `body` comes apart into `groups`, thrown along `push` (m/s) too, `power` times as hard.
func _burst(body: Ragdoll, groups: Dictionary[StringName, Array], push: Vector3, power: float, scorched: bool) -> void:
	var middle: Vector3 = body.center()
	var meshes: Dictionary = meshes_of(body, groups)
	var pose: Frozen = _freeze(body)
	for piece: StringName in groups:
		if piece in body.gone:
			continue
		var p: Piece = _throw_piece(body, piece, groups[piece], meshes[piece], middle, pose)
		p.velocity = p.velocity * power * _rng.randf_range(0.8, 1.2) + push * _rng.randf_range(0.6, 1.3)
		if scorched:
			_scorch(p)
	var share: float = 1.0 - body.gone.size() / float(PIECES.size())
	for i: int in roundi(drops_per_burst * share * (1.6 if groups == BITS else 1.0)):
		var d: Vector3 = _direction(0.35)
		_drip(middle + d * 0.15, d * drop_speed * power * _rng.randf_range(0.35, 1.2) + push * _rng.randf(), _rng.randf_range(0.035, 0.11), i % 4 == 0)
	if groups == BITS:  # meat
		for i: int in 16:
			_drip(middle, _direction(0.6) * drop_speed * power * _rng.randf_range(0.4, 0.9) + push * _rng.randf_range(0.5, 1.2), _rng.randf_range(0.13, 0.2), i % 2 == 0)
	_splash(middle, 1.5, _rng.randf_range(1.9, 2.4) * lerpf(0.75, 1.0, share) * minf(power, 1.25))
	Sfx.play_at("gore", middle)


## The head in chunks and both eyes, up and away.
func _pop_head(body: Ragdoll, push: Vector3) -> void:
	var sk: Skeleton3D = body.skeleton
	var bone: int = sk.find_bone(&"head")
	var put: Transform3D = sk.global_transform * sk.get_bone_global_pose(bone) * sk.get_bone_global_rest(bone).affine_inverse()
	var middle: Vector3 = put * (sk.get_bone_global_rest(bone).origin + Vector3(0.0, 0.09, -0.02))
	var pose: Frozen = _freeze(body)
	for c: Array in chunks(body.whole, body.body_mesh.skin, sk):
		var at: Vector3 = put * (c[1] as Vector3)
		var p: Piece = _throw(body, c[0] as ArrayMesh, at, "Chunk", pose)
		p.velocity = (at - middle).normalized() * _rng.randf_range(3.5, 6.5) + push * _rng.randf_range(0.3, 1.0) + Vector3.UP * _rng.randf_range(2.0, 4.5)
		p.radius = 0.05
	for side: float in [-1.0, 1.0]:
		var eye := Node3D.new()
		for part: Array in [[_white, EYE, Vector3.ZERO], [_black, EYE * 0.55, Vector3(0.0, 0.0, -EYE * 0.62)]]:
			var ball := SphereMesh.new()
			ball.radius = part[1]
			ball.height = ball.radius * 2.0
			ball.radial_segments = 24
			ball.rings = 12
			ball.material = part[0] as Material
			var mi := MeshInstance3D.new()
			mi.mesh = ball
			mi.position = part[2]
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			eye.add_child(mi)
		var p := Piece.new()
		p.velocity = put.basis * Vector3(side * 2.2, 0.0, -1.0) + push * 0.35 + Vector3.UP * _rng.randf_range(5.0, 7.0)
		p.radius = EYE
		_add(p, eye, put * (sk.get_bone_global_rest(bone).origin + Vector3(side * 0.04, 0.1, -0.09)), "Eye")
	for i: int in 45:
		var d: Vector3 = _direction(0.5)
		_drip(middle, d * _rng.randf_range(2.5, 8.0) + push * _rng.randf_range(0.2, 1.4), _rng.randf_range(0.03, 0.1), i % 3 == 0)
	_splash(middle, 2.6, _rng.randf_range(1.2, 1.7))


## `count` drops out of a wound, the way the shot went.
func _spray(at: Vector3, dir: Vector3, count: int) -> void:
	for i: int in count:
		_drip(at, (dir + _direction(0.2) * 0.45) * _rng.randf_range(3.0, 11.0), _rng.randf_range(0.03, 0.09), i % 3 == 0)


## Blood pumping out of `body` where `joint` was, `out` of it (both as on the standing body). `on`: the
## bone it is on (&"": the joint's parent).
func _bleed(body: Ragdoll, joint: StringName, out: Vector3, time: float, rate: float, speed: float, on: StringName = &"") -> void:
	var s := Spurt.new()
	s.body = body
	s.bone = on if on != &"" else StringName(body.skeleton.get_bone_name(body.skeleton.get_bone_parent(body.skeleton.find_bone(joint))))
	s.at = body.rest_of(joint).origin
	s.out = out
	s.left = time
	s.rate = rate
	s.speed = speed
	_spurts.append(s)


func _pump(dt: float) -> void:
	for i: int in range(_spurts.size() - 1, -1, -1):
		var s: Spurt = _spurts[i]
		s.left -= dt
		if s.left <= 0.0 or not is_instance_valid(s.body):
			_spurts.remove_at(i)
			continue
		var beat: float = 0.25 + 0.75 * maxf(sin(s.left * 17.0), 0.0)  # a heart still going
		s.owed += s.rate * beat * dt
		var sk: Skeleton3D = s.body.skeleton
		var b: int = sk.find_bone(s.bone)
		var put: Transform3D = sk.global_transform * sk.get_bone_global_pose(b) * sk.get_bone_global_rest(b).affine_inverse()
		while s.owed >= 1.0:
			s.owed -= 1.0
			_drip(put * s.at, put.basis * (s.out + _direction(0.0) * 0.2) * s.speed * (0.5 + 0.6 * beat), _rng.randf_range(0.03, 0.075), _rng.randf() < 0.22)


## Burned black, the player's color just showing.
func _scorch(p: Piece) -> void:
	for n: Node in p.node.find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		var skin := mi.get_surface_override_material(0) as BaseMaterial3D
		if skin != null:
			mi.set_surface_override_material(0, burned(skin)[_rng.randi() % BURNS.size()])


## `skin` in each of BURNS, made once for each skin (Ragdolls.prepare: before its first grenade).
static func burned(skin: BaseMaterial3D) -> Array[BaseMaterial3D]:
	if not skin.has_meta(&"burned"):  # kept on the skin itself, so they go when it goes
		var made: Array[BaseMaterial3D] = []
		for i: int in BURNS.size():
			made.append(skin.duplicate() as BaseMaterial3D)
		skin.set_meta(&"burned", made)
	var shades: Array[BaseMaterial3D] = skin.get_meta(&"burned")
	for i: int in BURNS.size():
		var m: BaseMaterial3D = shades[i]
		m.albedo_color = skin.albedo_color.lerp(SCORCH, BURNS[i])  # the color can have changed since
		m.emission = skin.emission
	return shades


func piece_count() -> int:
	return _pieces.size()


func drop_count() -> int:
	return _drops.size()


func splat_count() -> int:
	return _splats.size()


func _direction(up: float) -> Vector3:
	var v := Vector3(_rng.randfn(), _rng.randfn(), _rng.randfn()).normalized()
	return (v + Vector3.UP * up).normalized()


func _throw_piece(body: Ragdoll, piece: StringName, bones: Array, mesh: ArrayMesh, middle: Vector3, pose: Frozen) -> Piece:
	var sk: Skeleton3D = body.skeleton
	var mid := Vector3.ZERO
	for b: StringName in bones:
		mid += sk.global_transform * sk.get_bone_global_pose(sk.find_bone(b)).origin
	mid /= bones.size()
	var p: Piece = _throw(body, mesh, mid, String(piece).to_pascal_case(), pose)
	var out: Vector3 = mid - middle
	out = (out.normalized() if out.length() > 0.05 else _direction(0.5)) + _direction(0.6) * 0.5 + Vector3.UP * 0.7
	p.velocity = out.normalized() * piece_speed * _rng.randf_range(0.8, 1.25)
	p.radius = 0.13 if piece in [&"head", &"torso", &"chest", &"belly", &"hips"] else 0.08
	if bones.size() > 1 and piece != &"head":
		var ends: Array[Vector3] = []
		for b: StringName in [bones[0], bones[-1]]:
			ends.append(sk.global_transform * sk.get_bone_global_pose(sk.find_bone(b)).origin)
		p.along = (ends[1] - ends[0]).normalized()  # the node starts unturned
	return p


## `body`'s pose as it is drawn now.
func _freeze(body: Ragdoll) -> Frozen:
	var sk: Skeleton3D = body.skeleton
	var f := Frozen.new()
	f.skeleton = Skeleton3D.new()
	for i: int in sk.get_bone_count():
		f.skeleton.add_bone(sk.get_bone_name(i))
		f.skeleton.set_bone_rest(i, sk.get_bone_global_rest(i))
		f.skeleton.set_bone_pose(i, sk.get_bone_global_pose(i))
	add_child(f.skeleton)
	return f


## A cut piece of `body` in `pose`, on its way from `at`; its velocity is the caller's. It casts no
## shadow: at night every lamp near would draw each of a fight's hundred pieces again.
func _throw(body: Ragdoll, mesh: ArrayMesh, at: Vector3, called: String, pose: Frozen) -> Piece:
	var node := Node3D.new()
	var p := Piece.new()
	p.pose = pose
	_add(p, node, at, called)
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.skin = body.body_mesh.skin
	mi.extra_cull_margin = 2.0
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.add_child(mi)
	mi.global_transform = body.skeleton.global_transform
	mi.skeleton = mi.get_path_to(pose.skeleton)
	mi.set_surface_override_material(0, body.body_mesh.get_surface_override_material(0))
	return p


func _add(p: Piece, node: Node3D, at: Vector3, called: String) -> void:
	node.name = called
	add_child(node, true)
	node.global_position = at
	p.node = node
	p.at = at
	p.spin_axis = _direction(0.0)
	p.spin = _rng.randf_range(6.0, 13.0)
	_pieces.append(p)


## Now: the setting can change while blood is on the ground.
func _blood_color() -> Color:
	return CENSORED if GameSettings.censor_blood else BLOOD


func _drip(at: Vector3, velocity: Vector3, size: float, stains: bool) -> void:
	if _drops.size() >= max_drops:
		return
	var d := Drop.new()
	d.from = at
	d.thrown = velocity
	d.since = _clock
	d.size = size
	d.stains = stains
	d.at = at
	d.until = _clock
	_drops.append(d)
	_drop_box = AABB(at, Vector3.ZERO) if _drops.size() == 1 else _drop_box.expand(at)
	_show_drop(_drops.size() - 1, _clock + DROP_LIFE)


## Hands drop `i` to the GPU: flying until `end`.
func _show_drop(i: int, end: float) -> void:
	var d: Drop = _drops[i]
	_cloud.multimesh.set_instance_transform(i, Transform3D(Basis(d.thrown, Vector3(d.size, d.since, end), Vector3.ZERO), d.from))


func _process(_delta: float) -> void:
	if not _drops.is_empty():  # between ticks too
		_drop_look.set_shader_parameter(&"now", _clock + Engine.get_physics_interpolation_fraction() / Engine.physics_ticks_per_second)


func _physics_process(delta: float) -> void:
	if _red.albedo_color != _blood_color():
		_red.albedo_color = _blood_color()
	_age_splats(delta)
	if _pieces.is_empty() and _drops.is_empty() and _spurts.is_empty():
		return
	var dt: float = minf(delta, MAX_STEP)
	_pump(dt)
	var space: PhysicsDirectSpaceState3D = get_world_3d().direct_space_state
	for p: Piece in _pieces:
		_move_piece(p, dt, space)
	for i: int in range(_pieces.size() - 1, -1, -1):
		if _pieces[i].age >= piece_time:
			_pieces[i].node.queue_free()
			_pieces.remove_at(i)
	_fly_drops(dt, space)


func _move_piece(p: Piece, dt: float, space: PhysicsDirectSpaceState3D) -> void:
	p.age += dt
	var left: float = piece_time - p.age
	if not p.resting:
		p.velocity.y -= GRAVITY * dt
		p.node.global_basis = (Basis(p.spin_axis, p.spin * dt) * p.node.global_basis).orthonormalized()
		p.bleed -= dt
		if p.bleed <= 0.0 and p.age < 1.2:
			p.bleed = 0.045
			_drip(p.at, p.velocity * 0.45 + _direction(0.0) * 0.5, _rng.randf_range(0.03, 0.065), _rng.randf() < 0.2)
		var move: Vector3 = p.velocity * dt
		if not _ray(space, p.at, p.at + move + move.normalized() * p.radius):
			p.at += move
		else:
			var n: Vector3 = _hit.normal
			p.at = _hit.position + n * p.radius
			var into: float = -p.velocity.dot(n)
			if into > 2.5:
				_splash_on(_hit.position, n, _rng.randf_range(0.5, 0.9))
			p.velocity = (p.velocity + n * into) * 0.6 + n * into * 0.28
			p.spin *= 0.5
			p.resting = n.y > 0.7 and into * 0.28 < 0.5
			p.lies_on = n if n.y > 0.7 else Vector3.ZERO
		p.node.global_position = p.at
	if p.along != Vector3.ZERO and p.lies_on != Vector3.ZERO and left >= 0.5:
		var now: Vector3 = (p.node.global_basis * p.along).normalized()
		var flat: Vector3 = now.slide(p.lies_on)
		if flat.length() > 0.05 and flat.length() < 0.999:
			var tip := Quaternion.IDENTITY.slerp(Quaternion(now, flat.normalized()), minf(10.0 * dt, 1.0))
			p.node.global_basis = Basis(tip) * p.node.global_basis
	if left < 0.5:  # shrinks away
		p.node.scale = Vector3.ONE * maxf(left / 0.5, 0.01)


## Looks ahead for the drops whose last look is used up, and splats the ones that land now.
func _fly_drops(dt: float, space: PhysicsDirectSpaceState3D) -> void:
	_clock += dt
	for i: int in range(_drops.size() - 1, -1, -1):
		var d: Drop = _drops[i]
		if d.until > _clock:
			continue
		if d.lands and d.stains:
			_splash_on(d.at, d.normal, d.size * _rng.randf_range(6.0, 10.0))
		if d.lands or _clock - d.since >= DROP_LIFE:
			var last: Drop = _drops.pop_back()
			if last != d:  # the last one takes its place
				_drops[i] = last
				_show_drop(i, last.until if last.lands else last.since + DROP_LIFE)
			continue
		_look_ahead(i, dt, space)
	_cloud.multimesh.visible_instance_count = _drops.size()
	if _drops.is_empty():
		_clock = 0.0
		return
	_turn += 1
	if _turn % DROP_STEPS == 0:  # drawn in again now and then; between, it only grows
		_drop_box = AABB(_drops[0].at, Vector3.ZERO)
		for d: Drop in _drops:
			_drop_box = _drop_box.expand(d.at)
	_cloud.custom_aabb = _drop_box.grow(1.5)  # further than a drop gets in one look


## Where drop `i` will be DROP_STEPS ticks on (its first look is shorter, so they don't all look at
## once), or where it lands before that.
func _look_ahead(i: int, dt: float, space: PhysicsDirectSpaceState3D) -> void:
	var d: Drop = _drops[i]
	var steps: int = DROP_STEPS if d.until > d.since else 1 + i % DROP_STEPS
	var began: float = d.until
	d.until = _clock + steps * dt
	var t: float = d.until - d.since
	var to: Vector3 = d.from + d.thrown * t + Vector3.DOWN * (0.5 * GRAVITY * t * t)
	if _ray(space, d.at, to):
		d.lands = true
		d.normal = _hit.normal
		d.until = lerpf(began, d.until, d.at.distance_to(_hit.position) / d.at.distance_to(to))
		to = _hit.position
		_show_drop(i, d.until)
	d.at = to
	_drop_box = _drop_box.expand(to)


## The first wall or floor between two points, into _hit. False when there is none.
func _ray(space: PhysicsDirectSpaceState3D, from: Vector3, to: Vector3) -> bool:
	if from.is_equal_approx(to):
		return false
	_query.from = from
	_query.to = to
	return space.intersect_ray_into(_query, _hit) and not _hit.normal.is_zero_approx()  # no normal: it began inside something


# ---- Splats

## The big ones straight from the burst: the floor below and the nearest wall within `reach`.
func _splash(from: Vector3, reach: float, size: float) -> void:
	var space: PhysicsDirectSpaceState3D = get_world_3d().direct_space_state
	var start: Vector3 = from + Vector3.UP * 0.2
	if _ray(space, start, start + Vector3.DOWN * reach):
		_splash_on(_hit.position, _hit.normal, size)
	var wall: Vector3 = Vector3.INF
	var wall_normal: Vector3 = Vector3.ZERO
	for i: int in 8:
		if _ray(space, start, start + Vector3.FORWARD.rotated(Vector3.UP, TAU * i / 8.0) * reach) \
				and start.distance_to(_hit.position) < start.distance_to(wall):
			wall = _hit.position
			wall_normal = _hit.normal
	if wall != Vector3.INF:
		_splash_on(wall, wall_normal, size * 1.15)


func _splash_on(at: Vector3, normal: Vector3, size: float) -> void:
	while _splats.size() >= max_splats:
		(_splats.pop_front()[0] as Decal).queue_free()
	var s := Decal.new()
	s.texture_albedo = _splat_textures[_rng.randi() % _splat_textures.size()]
	s.size = Vector3(size * 0.3, 0.25, size * 0.3)
	s.modulate = _blood_color()
	s.normal_fade = 0.4  # not down the side of a curb
	s.upper_fade = 0.1
	s.lower_fade = 0.1
	s.distance_fade_enabled = true
	s.distance_fade_begin = 45.0
	s.distance_fade_length = 10.0
	add_child(s)
	s.global_transform = Transform3D(Basis(Quaternion(Vector3.UP, normal)) * Basis(Vector3.UP, _rng.randf() * TAU), at)
	_splats.append([s, 0.0, size])


func _age_splats(delta: float) -> void:
	var color: Color = _blood_color()
	var recolor: bool = color != _stain_color
	if recolor:
		_stain_color = color
		_drop_look.set_shader_parameter(&"color", color)
	for s: Array in _splats:
		var age: float = s[1]
		s[1] = age + delta
		if age < GROW_TIME:
			var grown: float = float(s[2]) * lerpf(0.3, 1.0, 1.0 - pow(1.0 - minf((age + delta) / GROW_TIME, 1.0), 2.0))
			(s[0] as Decal).size = Vector3(grown, 0.25, grown)
		if recolor or age + delta > stain_time - stain_fade:  # most of its life nothing about it changes
			(s[0] as Decal).modulate = Color(color, clampf((stain_time - age - delta) / stain_fade, 0.0, 1.0))
	while not _splats.is_empty() and float(_splats[0][1]) >= stain_time:
		(_splats.pop_front()[0] as Decal).queue_free()


## A round blot with thick arms ending in drops: overlapping soft balls, cut at a level.
static func _splat_texture(dice: RandomNumberGenerator) -> ImageTexture:
	var field := PackedFloat32Array()
	field.resize(SPLAT_PX * SPLAT_PX)
	var balls: Array[Vector3] = [Vector3(0.0, 0.0, 0.40)]  # x, y, reach; the picture is -1..1
	var arms: int = dice.randi_range(9, 13)
	for i: int in arms:
		var a: float = TAU * (i + dice.randf() * 0.7) / arms
		var far: float = dice.randf_range(0.42, 0.78)
		var dir := Vector2(cos(a), sin(a))
		for k: int in 6:
			var t: float = (k + 1) / 6.0
			balls.append(Vector3(dir.x * far * t, dir.y * far * t, lerpf(0.20, 0.075, t)))
		balls.append(Vector3(dir.x * far, dir.y * far, dice.randf_range(0.10, 0.14)))
		if dice.randf() < 0.7:
			var out: float = minf(far + 0.16, 0.9)
			balls.append(Vector3(dir.x * out, dir.y * out, dice.randf_range(0.05, 0.08)))
	var half: float = SPLAT_PX * 0.5
	for b: Vector3 in balls:
		var x0: int = maxi(floori((b.x - b.z) * half + half), 0)
		var x1: int = mini(ceili((b.x + b.z) * half + half), SPLAT_PX - 1)
		var y0: int = maxi(floori((b.y - b.z) * half + half), 0)
		var y1: int = mini(ceili((b.y + b.z) * half + half), SPLAT_PX - 1)
		for y: int in range(y0, y1 + 1):
			for x: int in range(x0, x1 + 1):
				var d: float = Vector2((x + 0.5) / half - 1.0 - b.x, (y + 0.5) / half - 1.0 - b.y).length() / b.z
				if d < 1.0:
					field[y * SPLAT_PX + x] += (1.0 - d * d) * (1.0 - d * d)
	var px := PackedByteArray()
	px.resize(field.size() * 4)
	for i: int in field.size():
		var v: float = field[i]
		var deep: float = lerpf(1.0, 0.72, clampf((v - 0.3) * 0.8, 0.0, 1.0))  # darker where it is thick
		for k: int in 3:  # white: the decal's modulate gives it the blood's color
			px[i * 4 + k] = int(deep * 255.0)
		px[i * 4 + 3] = int(clampf((v - 0.25) / 0.10, 0.0, 1.0) * 255.0)
	var img: Image = Image.create_from_data(SPLAT_PX, SPLAT_PX, false, Image.FORMAT_RGBA8, px)
	img.generate_mipmaps()
	return ImageTexture.create_from_image(img)


# ---- Cutting the body

static func meshes_of(body: Ragdoll, groups: Dictionary[StringName, Array]) -> Dictionary:
	return cut(body.whole, body.body_mesh.skin, body.skeleton, groups)


## The body's mesh without `gone` (PIECES), closed where they were.
static func mesh_without(mesh: Mesh, skin: Skin, sk: Skeleton3D, gone: Array[StringName]) -> ArrayMesh:
	var groups: Dictionary[StringName, Array] = {&"gone": [], &"left": []}
	for piece: StringName in PIECES:
		groups[&"gone" if piece in gone else &"left"].append_array(PIECES[piece])
	return cut(mesh, skin, sk, groups)[&"left"]


## The head in CHUNKS shells, each closed with blood: [mesh, its middle on the standing body].
static func chunks(mesh: Mesh, skin: Skin, sk: Skeleton3D) -> Array:
	if _chunk_cut.has(mesh):
		return _chunk_cut[mesh]
	var head: ArrayMesh = cut(mesh, skin, sk, PIECES)[&"head"]
	var arrays: Array = head.surface_get_arrays(0)
	var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var bones: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
	var middle: Vector3 = sk.get_bone_global_rest(sk.find_bone(&"head")).origin + Vector3(0.0, 0.07, -0.01)
	var ways: Array[Vector3] = [Vector3(-0.5, 0.8, -0.3), Vector3(0.6, 0.7, 0.3), Vector3(-0.8, -0.1, 0.5), Vector3(0.9, -0.1, -0.2), Vector3(-0.2, -0.3, -1.0), Vector3(0.1, -0.5, 0.9)]
	var tris: Array[PackedInt32Array] = []
	for i: int in CHUNKS:
		tris.append(PackedInt32Array())
	for t: int in range(0, index.size(), 3):
		var d: Vector3 = ((verts[index[t]] + verts[index[t + 1]] + verts[index[t + 2]]) / 3.0 - middle).normalized()
		var best: int = 0
		for i: int in CHUNKS:
			if d.dot(ways[i].normalized()) > d.dot(ways[best].normalized()):
				best = i
		tris[best].append_array(index.slice(t, t + 3))
	var out: Array = []
	@warning_ignore("integer_division")
	var per: int = bones.size() / verts.size()
	for i: int in CHUNKS:
		if tris[i].is_empty():
			continue
		var c := Vector3.ZERO
		for v: int in tris[i]:
			c += verts[v] / tris[i].size()
		out.append([_piece_mesh(arrays, tris[i], per), c])
	_chunk_cut[mesh] = out
	return out


## `mesh` cut into `groups` (name -> bones), each closed with blood where it was cut. Made once for each.
static func cut(mesh: Mesh, skin: Skin, sk: Skeleton3D, groups: Dictionary[StringName, Array]) -> Dictionary:
	if not _cut.has(mesh):
		_cut[mesh] = {}
	var key: int = groups.hash()
	if _cut[mesh].has(key):
		return _cut[mesh][key]
	var arrays: Array = mesh.surface_get_arrays(0)
	var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var bones: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
	var weights: PackedFloat32Array = arrays[Mesh.ARRAY_WEIGHTS]
	var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	@warning_ignore("integer_division")
	var per: int = bones.size() / verts.size()
	var names: Array[StringName] = groups.keys()
	var of_bind: Dictionary[int, int] = {}  # the mesh's bone numbers are the skin's binds
	for i: int in skin.get_bind_count():
		var bone: StringName = skin.get_bind_name(i)
		if bone == &"":
			bone = sk.get_bone_name(skin.get_bind_bone(i))
		for n: int in names.size():
			if bone in groups[names[n]]:
				of_bind[i] = n
	var owner_of := PackedInt32Array()
	owner_of.resize(verts.size())
	for v: int in verts.size():
		var best: int = 0
		for k: int in per:
			if weights[v * per + k] > weights[v * per + best]:
				best = k
		owner_of[v] = of_bind.get(bones[v * per + best], 0)
	var tris: Array[PackedInt32Array] = []
	for n: int in names.size():
		tris.append(PackedInt32Array())
	for t: int in range(0, index.size(), 3):
		var a: int = owner_of[index[t]]
		var b: int = owner_of[index[t + 1]]
		var c: int = owner_of[index[t + 2]]
		tris[b if b == c else a].append_array(PackedInt32Array([index[t], index[t + 1], index[t + 2]]))
	var out: Dictionary = {}
	for n: int in names.size():
		out[names[n]] = _piece_mesh(arrays, tris[n], per)
	_cut[mesh][key] = out
	return out


## `index` (triangles) of `arrays` as a mesh of its own, with only the points it uses.
static func _piece_mesh(arrays: Array, index: PackedInt32Array, per: int) -> ArrayMesh:
	var mesh := ArrayMesh.new()
	var flags: int = Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS if per == 8 else 0
	var skin: Array = []
	skin.resize(Mesh.ARRAY_MAX)
	var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	var uvs: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var bones: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
	var weights: PackedFloat32Array = arrays[Mesh.ARRAY_WEIGHTS]
	var now_at := PackedInt32Array()  # the body's point -> this mesh's
	now_at.resize(verts.size())
	now_at.fill(-1)
	var v_out := PackedVector3Array()
	var n_out := PackedVector3Array()
	var u_out := PackedVector2Array()
	var b_out := PackedInt32Array()
	var w_out := PackedFloat32Array()
	var i_out := PackedInt32Array()
	i_out.resize(index.size())
	for i: int in index.size():
		var v: int = index[i]
		if now_at[v] < 0:
			now_at[v] = v_out.size()
			v_out.append(verts[v])
			n_out.append(normals[v])
			u_out.append(uvs[v])
			for k: int in per:
				b_out.append(bones[v * per + k])
				w_out.append(weights[v * per + k])
		i_out[i] = now_at[v]
	skin[Mesh.ARRAY_VERTEX] = v_out
	skin[Mesh.ARRAY_NORMAL] = n_out
	skin[Mesh.ARRAY_TEX_UV] = u_out
	skin[Mesh.ARRAY_BONES] = b_out
	skin[Mesh.ARRAY_WEIGHTS] = w_out
	skin[Mesh.ARRAY_INDEX] = i_out
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, skin, [], {}, flags)
	var cap: Array = _caps(arrays, index, per)
	if not cap.is_empty():
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, cap, [], {}, flags)
		mesh.surface_set_material(1, _red)
	return mesh


## A bulging red lid over every open edge the cut left.
static func _caps(arrays: Array, index: PackedInt32Array, per: int) -> Array:
	var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var bones: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
	var weights: PackedFloat32Array = arrays[Mesh.ARRAY_WEIGHTS]
	var key_of: Dictionary[Vector3i, int] = {}  # the same spot can be several vertices (seams)
	var same := PackedInt32Array()
	same.resize(verts.size())
	var middle := Vector3.ZERO
	for v: int in index:
		var k := Vector3i((verts[v] * 20000.0).round())
		if not key_of.has(k):
			key_of[k] = v
		same[v] = key_of[k]
		middle += verts[v] / index.size()
	var once: Dictionary[Vector2i, bool] = {}
	for t: int in range(0, index.size(), 3):
		for e: int in 3:
			var a: int = same[index[t + e]]
			var b: int = same[index[t + (e + 1) % 3]]
			if not once.erase(Vector2i(b, a)):
				once[Vector2i(a, b)] = true
	var next: Dictionary[int, int] = {}
	for e: Vector2i in once:
		next[e.x] = e.y
	var v_out := PackedVector3Array()
	var n_out := PackedVector3Array()
	var b_out := PackedInt32Array()
	var w_out := PackedFloat32Array()
	var i_out := PackedInt32Array()
	while not next.is_empty():
		var rim: Array[int] = [next.keys()[0]]
		while next.has(rim[-1]):
			var from: int = rim[-1]
			var to: int = next[from]
			next.erase(from)
			if to == rim[0]:
				break
			rim.append(to)
		if rim.size() < 6:
			continue  # a pinhole the model came with, not a cut
		var c := Vector3.ZERO
		for v: int in rim:
			c += verts[v] / rim.size()
		var wide: float = 0.0
		for v: int in rim:
			wide += verts[v].distance_to(c) / rim.size()
		var n := Vector3.ZERO
		for k: int in rim.size():
			n += (verts[rim[k]] - c).cross(verts[rim[(k + 1) % rim.size()]] - c)
		n = n.normalized()
		if n.dot(c - middle) < 0.0:
			n = -n
		else:  # the rim runs counterclockwise seen from outside: front faces run clockwise
			rim.reverse()
		var first: int = v_out.size()
		for ring: int in 4:  # the rim, two rings, the top
			var angle: float = ring / 3.0 * PI * 0.5
			for v: int in (rim if ring < 3 else [rim[0]]):
				var flat: Vector3 = (verts[v] - c) * cos(angle)
				v_out.append(c + flat + n * sin(angle) * wide * 0.45)
				n_out.append((flat.normalized() * cos(angle) + n * maxf(sin(angle), 0.1)).normalized() if ring < 3 else n)
				b_out.append_array(bones.slice(v * per, (v + 1) * per))
				w_out.append_array(weights.slice(v * per, (v + 1) * per))
		var m: int = rim.size()
		for ring: int in 3:
			for k: int in m:
				var a: int = first + ring * m + k
				var b: int = first + ring * m + (k + 1) % m
				if ring == 2:
					i_out.append_array(PackedInt32Array([a, b, first + 3 * m]))
				else:
					i_out.append_array(PackedInt32Array([a, b, a + m, b, b + m, a + m]))
	if i_out.is_empty():
		return []
	var out: Array = []
	out.resize(Mesh.ARRAY_MAX)
	out[Mesh.ARRAY_VERTEX] = v_out
	out[Mesh.ARRAY_NORMAL] = n_out
	var uv := PackedVector2Array()  # unused, but a mesh's skinned surfaces must all have the same arrays
	uv.resize(v_out.size())
	out[Mesh.ARRAY_TEX_UV] = uv
	out[Mesh.ARRAY_BONES] = b_out
	out[Mesh.ARRAY_WEIGHTS] = w_out
	out[Mesh.ARRAY_INDEX] = i_out
	return out
