class_name Gore
extends Node3D
## A ragdoll's end (docs/decisions/2026-12-17-body-animations.md, sketch B): the body comes apart into
## head, torso, hips, arms and legs in the player's color, blood flying behind them, and splats where
## the blood lands. Looks only and never sent: every game throws its own from the host's dice, so it
## looks the same. Pieces and drops bounce off a short ray each, like Casings.

## piece -> its bones.
const PIECES: Dictionary[StringName, Array] = {
	&"head": [&"head", &"neck"], &"torso": [&"chest", &"spine"], &"hips": [&"hips"],
	&"arm_r": [&"upperarm_r", &"forearm_r", &"hand_r"], &"arm_l": [&"upperarm_l", &"forearm_l", &"hand_l"],
	&"leg_r": [&"thigh_r", &"shin_r", &"foot_r"], &"leg_l": [&"thigh_l", &"shin_l", &"foot_l"],
}
const BLOOD: Color = Color(0.55, 0.02, 0.03)
const GRAVITY: float = 13.0
const MAX_STEP: float = 0.05  ## s: a slow frame moves nothing further than this
const SPLAT_KINDS: int = 3
const SPLAT_PX: int = 160

@export var piece_time: float = 7.0  ## s a piece lies there
@export var stain_time: float = 10.0  ## s a splat stays...
@export var stain_fade: float = 2.0  ## ...the last of it fading
@export var max_splats: int = 60  ## over all bodies; a new one takes the oldest one's place
@export var drops_per_burst: int = 70
@export var max_drops: int = 400
@export var piece_speed: float = 6.0  ## m/s out from the middle
@export var drop_speed: float = 8.0


class Piece:
	var node: Node3D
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


class Drop:
	var at: Vector3
	var velocity: Vector3
	var size: float
	var age: float = 0.0
	var stains: bool


static var _cut: Dictionary = {}  ## body mesh -> {piece: ArrayMesh}
static var _splat_textures: Array[ImageTexture] = []
static var _red: StandardMaterial3D

var _pieces: Array[Piece] = []
var _drops: Array[Drop] = []
var _splats: Array[Array] = []  ## [Decal, age, full size], oldest first
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()
var _cloud: MultiMeshInstance3D


func _ready() -> void:
	if _red == null:
		_red = StandardMaterial3D.new()
		_red.albedo_color = BLOOD
		_red.roughness = 0.2
		_red.cull_mode = BaseMaterial3D.CULL_DISABLED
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
	ball.material = _red
	_cloud = MultiMeshInstance3D.new()
	_cloud.name = "Drops"
	_cloud.multimesh = MultiMesh.new()
	_cloud.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	_cloud.multimesh.mesh = ball
	_cloud.multimesh.instance_count = max_drops
	_cloud.multimesh.visible_instance_count = 0
	add_child(_cloud)


## Blows `body` up where it lies. `dice` is the host's, so every game throws the same.
func blow_up(body: Ragdoll, dice: int) -> void:
	_rng.seed = dice
	var middle: Vector3 = body.center()
	var meshes: Dictionary = pieces_of(body.body_mesh, body.skeleton)
	for piece: StringName in PIECES:
		_throw_piece(body, piece, meshes[piece], middle)
	for i: int in drops_per_burst:
		var d: Vector3 = _direction(0.35)
		_drip(middle + d * 0.15, d * drop_speed * _rng.randf_range(0.35, 1.2), _rng.randf_range(0.035, 0.11), i % 4 == 0)
	_splash(middle, 1.5, _rng.randf_range(1.9, 2.4))
	Sfx.play_at("gore", middle)


func piece_count() -> int:
	return _pieces.size()


func drop_count() -> int:
	return _drops.size()


func splat_count() -> int:
	return _splats.size()


func _direction(up: float) -> Vector3:
	var v := Vector3(_rng.randfn(), _rng.randfn(), _rng.randfn()).normalized()
	return (v + Vector3.UP * up).normalized()


func _throw_piece(body: Ragdoll, piece: StringName, mesh: ArrayMesh, middle: Vector3) -> void:
	var sk: Skeleton3D = body.skeleton
	var bones: Array = PIECES[piece]
	var mid := Vector3.ZERO
	for b: StringName in bones:
		mid += sk.global_transform * sk.get_bone_global_pose(sk.find_bone(b)).origin
	mid /= bones.size()
	var node := Node3D.new()
	node.name = String(piece).to_pascal_case()
	add_child(node, true)
	node.global_position = mid
	var posed := Skeleton3D.new()  # frozen in the pose it was drawn in
	for i: int in sk.get_bone_count():
		posed.add_bone(sk.get_bone_name(i))
		posed.set_bone_rest(i, sk.get_bone_global_rest(i))
		posed.set_bone_pose(i, sk.get_bone_global_pose(i))
	node.add_child(posed)
	posed.global_transform = sk.global_transform
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.skin = body.body_mesh.skin
	mi.extra_cull_margin = 2.0
	posed.add_child(mi)
	mi.skeleton = ^".."
	mi.set_surface_override_material(0, body.body_mesh.get_surface_override_material(0))
	var p := Piece.new()
	p.node = node
	p.at = mid
	var out: Vector3 = mid - middle
	out = (out.normalized() if out.length() > 0.05 else _direction(0.5)) + _direction(0.6) * 0.5 + Vector3.UP * 0.7
	p.velocity = out.normalized() * piece_speed * _rng.randf_range(0.8, 1.25)
	p.spin_axis = _direction(0.0)
	p.spin = _rng.randf_range(6.0, 13.0)
	p.radius = 0.13 if piece in [&"head", &"torso", &"hips"] else 0.08
	if bones.size() > 1 and piece != &"head":
		var ends: Array[Vector3] = []
		for b: StringName in [bones[0], bones[-1]]:
			ends.append(sk.global_transform * sk.get_bone_global_pose(sk.find_bone(b)).origin)
		p.along = (ends[1] - ends[0]).normalized()  # the node starts unturned
	_pieces.append(p)


func _drip(at: Vector3, velocity: Vector3, size: float, stains: bool) -> void:
	if _drops.size() >= max_drops:
		return
	var d := Drop.new()
	d.at = at
	d.velocity = velocity
	d.size = size
	d.stains = stains
	_drops.append(d)


func _physics_process(delta: float) -> void:
	_age_splats(delta)
	if _pieces.is_empty() and _drops.is_empty():
		return
	var dt: float = minf(delta, MAX_STEP)
	var space: PhysicsDirectSpaceState3D = get_world_3d().direct_space_state
	for p: Piece in _pieces:
		_move_piece(p, dt, space)
	for i: int in range(_pieces.size() - 1, -1, -1):
		if _pieces[i].age >= piece_time:
			_pieces[i].node.queue_free()
			_pieces.remove_at(i)
	for i: int in range(_drops.size() - 1, -1, -1):
		if not _move_drop(_drops[i], dt, space):
			_drops.remove_at(i)
	_draw_drops()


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
		var hit: Dictionary = _ray(space, p.at, p.at + move + move.normalized() * p.radius)
		if hit.is_empty():
			p.at += move
		else:
			var n: Vector3 = hit.normal
			p.at = (hit.position as Vector3) + n * p.radius
			var into: float = -p.velocity.dot(n)
			if into > 2.5:
				_splash_on(hit.position, n, _rng.randf_range(0.5, 0.9))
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


## False once it has landed or been in the air too long.
func _move_drop(d: Drop, dt: float, space: PhysicsDirectSpaceState3D) -> bool:
	d.age += dt
	d.velocity.y -= GRAVITY * dt
	var to: Vector3 = d.at + d.velocity * dt
	var hit: Dictionary = _ray(space, d.at, to)
	d.at = to
	if hit.is_empty():
		return d.age < 2.5
	if d.stains:
		_splash_on(hit.position, hit.normal, d.size * _rng.randf_range(6.0, 10.0))
	return false


func _ray(space: PhysicsDirectSpaceState3D, from: Vector3, to: Vector3) -> Dictionary:
	if from.is_equal_approx(to):
		return {}
	var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(from, to, Combat.MASK_WALLS))
	return {} if hit.is_empty() or (hit.normal as Vector3).is_zero_approx() else hit  # no normal: it began inside something


func _draw_drops() -> void:
	var mm: MultiMesh = _cloud.multimesh
	mm.visible_instance_count = _drops.size()
	if _drops.is_empty():
		return
	var box := AABB(_drops[0].at, Vector3.ZERO)
	for i: int in _drops.size():
		var d: Drop = _drops[i]
		var speed: float = d.velocity.length()
		var along := Basis(Quaternion(Vector3.UP, d.velocity / speed)) if speed > 0.01 else Basis.IDENTITY
		var stretch: float = 1.0 + minf(speed * 0.22, 2.2)
		mm.set_instance_transform(i, Transform3D(along * Basis.from_scale(Vector3(d.size, d.size * stretch, d.size)), d.at))
		box = box.expand(d.at)
	_cloud.custom_aabb = box.grow(0.5)


# ---- Splats

## The big ones straight from the burst: the floor below and any wall within `reach`.
func _splash(from: Vector3, reach: float, size: float) -> void:
	var space: PhysicsDirectSpaceState3D = get_world_3d().direct_space_state
	var start: Vector3 = from + Vector3.UP * 0.2
	for d: Vector3 in [Vector3.DOWN, Vector3.LEFT, Vector3.RIGHT, Vector3.FORWARD, Vector3.BACK]:
		var hit: Dictionary = _ray(space, start, start + d * reach)
		if not hit.is_empty():
			_splash_on(hit.position, hit.normal, size * (1.0 if d == Vector3.DOWN else 0.7))


func _splash_on(at: Vector3, normal: Vector3, size: float) -> void:
	while _splats.size() >= max_splats:
		(_splats.pop_front()[0] as Decal).queue_free()
	var s := Decal.new()
	s.texture_albedo = _splat_textures[_rng.randi() % _splat_textures.size()]
	s.size = Vector3(size * 0.3, 0.25, size * 0.3)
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
	for s: Array in _splats:
		s[1] = float(s[1]) + delta
		var d := s[0] as Decal
		var grown: float = lerpf(0.3, 1.0, 1.0 - pow(1.0 - minf(float(s[1]) / 0.12, 1.0), 2.0))
		d.size = Vector3(float(s[2]) * grown, 0.25, float(s[2]) * grown)
		d.modulate.a = clampf((stain_time - float(s[1])) / stain_fade, 0.0, 1.0)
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
	var c: Color = BLOOD
	for i: int in field.size():
		var v: float = field[i]
		var deep: float = lerpf(1.0, 0.72, clampf((v - 0.3) * 0.8, 0.0, 1.0))  # darker where it is thick
		px[i * 4] = int(c.r * deep * 255.0)
		px[i * 4 + 1] = int(c.g * deep * 255.0)
		px[i * 4 + 2] = int(c.b * deep * 255.0)
		px[i * 4 + 3] = int(clampf((v - 0.25) / 0.10, 0.0, 1.0) * 255.0)
	var img: Image = Image.create_from_data(SPLAT_PX, SPLAT_PX, false, Image.FORMAT_RGBA8, px)
	img.generate_mipmaps()
	return ImageTexture.create_from_image(img)


# ---- Cutting the body

## The body's mesh cut into PIECES, each closed with blood where it was cut. Made once per mesh.
static func pieces_of(source: MeshInstance3D, sk: Skeleton3D) -> Dictionary:
	if _cut.has(source.mesh):
		return _cut[source.mesh]
	var arrays: Array = source.mesh.surface_get_arrays(0)
	var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var bones: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
	var weights: PackedFloat32Array = arrays[Mesh.ARRAY_WEIGHTS]
	var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	@warning_ignore("integer_division")
	var per: int = bones.size() / verts.size()
	var names: Array[StringName] = PIECES.keys()
	var of_bind: Dictionary[int, int] = {}  # the mesh's bone numbers are the skin's binds
	for i: int in source.skin.get_bind_count():
		var bone: StringName = source.skin.get_bind_name(i)
		if bone == &"":
			bone = sk.get_bone_name(source.skin.get_bind_bone(i))
		for n: int in names.size():
			if bone in PIECES[names[n]]:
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
	_cut[source.mesh] = out
	return out


static func _piece_mesh(arrays: Array, index: PackedInt32Array, per: int) -> ArrayMesh:
	var mesh := ArrayMesh.new()
	var flags: int = Mesh.ARRAY_FLAG_USE_8_BONE_WEIGHTS if per == 8 else 0
	var skin: Array = []
	skin.resize(Mesh.ARRAY_MAX)
	for kind: int in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_BONES, Mesh.ARRAY_WEIGHTS]:
		skin[kind] = arrays[kind]
	skin[Mesh.ARRAY_INDEX] = index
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
