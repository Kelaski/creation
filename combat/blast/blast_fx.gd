class_name BlastFx
extends Node3D
## A grenade's blast as it looks: fire that burns out into smoke, sparks, scraps of the can, dust, a
## pressure wave, a flash of light and a scorch mark. Render-only. Everything flies in the shaders
## (combat/blast/*.gdshader) from how it was thrown, so a blast costs the script one number a frame.

enum Look { FIREBALL, SHOCKWAVE, SCRAP_BOMB }

const LIFE: float = 3.2  ## s until all but the scorch is gone
const SCORCH_LIFE: float = 9.0
const GRAVITY: float = 14.0  ## as blast_chunk.gdshader
const SMOKE_DARK: Color = Color(0.10, 0.095, 0.09)
const SMOKE_GRAY: Color = Color(0.30, 0.285, 0.27)
const DUST: Color = Color(0.46, 0.41, 0.34)
const SCRAPS: Array[Color] = [Color(0.46, 0.47, 0.48), Color(0.36, 0.37, 0.385), Color(0.5, 0.07, 0.05), Color(0.16, 0.15, 0.15)]

static var _shared: Dictionary[StringName, Resource] = {}

var look: Look = Look.FIREBALL
var up: Vector3 = Vector3.UP  ## away from the surface it went off on
var grounded: bool = false
var reach: float = 2.25
var age: float = 0.0
var _parts: Array[GeometryInstance3D] = []
var _light: OmniLight3D
var _scorch: Decal
var _rng := RandomNumberGenerator.new()
var _puffs: Array = []
var _sparks: Array = []
var _chunks: Array = []


static func create(kind: Look, size: float, normal: Vector3, on_surface: bool, roll: int) -> BlastFx:
	var b := BlastFx.new()
	b.look = kind
	b.reach = size
	b.up = normal
	b.grounded = on_surface
	b._rng.seed = roll
	return b


func _ready() -> void:
	match look:
		Look.FIREBALL:
			_fireball()
		Look.SHOCKWAVE:
			_shockwave()
		Look.SCRAP_BOMB:
			_scrap_bomb()
	_fly("Chunks", _scrap(), _material(&"chunk"), _chunks)
	_fly("Puffs", _quad(), _material(&"puff"), _puffs)
	_fly("Sparks", _quad(), _material(&"spark"), _sparks)
	_light = OmniLight3D.new()
	_light.light_color = Color(1.0, 0.62, 0.28)
	_light.omni_range = reach * 5.0
	_light.position = up * 0.6
	_light.shadow_enabled = false
	add_child(_light)
	if grounded:
		_mark()
	step(0.0)


func _process(delta: float) -> void:
	step(delta)


func step(delta: float) -> void:
	age += delta
	for g: GeometryInstance3D in _parts:
		g.set_instance_shader_parameter(&"age", age)
		g.visible = age < LIFE
	var shock := get_node_or_null(^"Shock") as MeshInstance3D
	if shock != null:
		shock.visible = age < 0.24
		shock.scale = Vector3.ONE * maxf(reach * 1.25 * (1.0 - pow(1.0 - clampf(age / 0.22, 0.0, 1.0), 2.5)), 0.05)
	var peak: float = 9.0 if look != Look.SHOCKWAVE else 6.0
	_light.light_energy = peak * (exp(-age * 14.0) + 0.22 * exp(-age * 4.0))
	_light.visible = age < 1.0
	if _scorch != null:
		_scorch.albedo_mix = clampf((SCORCH_LIFE - age) / 2.5, 0.0, 1.0)
	if age > (SCORCH_LIFE if _scorch != null else LIFE):
		queue_free()


# ---- The looks

## A quick hard flash, a rolling ball of fire as wide as the blast that burns out into a dark plume.
func _fireball() -> void:
	_dust(16, 5.5, 0.8)
	for i: int in 11:  # the plume
		_puff(_way(0.5) * _r(0.2, 0.8), _way(0.35) * _r(1.5, 5.0), _r(0.5, 0.8), _r(1.1, 1.7), _r(0.03, 0.12), _r(1.1, 1.9), 0.75, SMOKE_DARK.lerp(SMOKE_GRAY, _rng.randf() * 0.6), _r(0.7, 1.2), 4.5, 0.85)
	for i: int in 18:  # the ball
		_puff(_way(1.0) * _r(0.1, 0.5), _way(1.0) * _r(5.0, 10.5), _r(0.4, 0.65), _r(0.9, 1.3), 0.0, _r(0.6, 0.95), 1.75, SMOKE_DARK, _r(0.4, 0.9), 6.0, 1.0)
	for i: int in 5:  # its white heart
		_puff(_way(1.0) * 0.2, _way(1.0) * _r(0.5, 3.0), 0.7, 1.25, 0.0, _r(0.16, 0.24), 3.0, SMOKE_DARK, 0.0, 7.0, 1.0)
	_spray(64, 9.0, 26.0, 1.0, 0.35, 1.0, 0.022)
	_scraps(12, 5.0, 13.0)
	_shell(0.8)


## Little fire: a crack of light, a hard pressure wave and a crown of dirt thrown up off the ground.
func _shockwave() -> void:
	_dust(30, 11.0, 1.15)
	for i: int in 13:  # fingers of dirt
		var way: Vector3 = _way(0.68) * _r(0.75, 1.3)
		for j: int in 6:
			var f: float = (j + 1) / 6.0
			_puff(Vector3.ZERO, way * 20.0 * f, 0.2 + 0.1 * f, 0.72 - 0.34 * f, 0.0, _r(0.6, 1.0), 0.0, DUST.darkened(_r(0.3, 0.65)), -0.8, 5.5, 1.0)
	for i: int in 8:
		_puff(_way(1.0) * 0.2, _way(1.0) * _r(3.0, 7.0), 0.4, 0.9, 0.0, _r(0.22, 0.4), 2.1, SMOKE_GRAY, 0.2, 7.0, 1.0)
	_spray(60, 16.0, 34.0, 1.0, 0.15, 0.4, 0.014)
	_scraps(24, 7.0, 16.0)
	_shell(2.2)


## The can bursts: a smaller ball, and burning scraps that arc away trailing smoke, popping as they go.
func _scrap_bomb() -> void:
	_dust(14, 5.0, 0.7)
	for i: int in 7:
		_puff(_way(0.6) * _r(0.1, 0.5), _way(0.6) * _r(1.0, 3.5), 0.45, _r(0.9, 1.3), 0.03, _r(0.8, 1.3), 0.8, SMOKE_GRAY, 0.7, 4.5, 0.8)
	for i: int in 13:
		_puff(_way(1.0) * _r(0.1, 0.4), _way(1.0) * _r(5.0, 9.0), 0.35, _r(0.7, 1.0), 0.0, _r(0.35, 0.6), 1.7, SMOKE_DARK, 0.5, 6.5, 1.0)
	for i: int in 9:  # burning scraps
		var v: Vector3 = _way(0.85) * _r(5.5, 9.5) + up * 1.5
		var land: float = _lands(v)
		var stop: float = minf(land, 0.95)
		_chunks.append([v, Vector3(_r(0.09, 0.14), land, LIFE - 0.3), _any() * _r(8.0, 20.0), Color(0.2, 0.18, 0.17, 0.9)])
		var n: int = 20
		for j: int in n:
			var t: float = stop * (j + 0.5) / n
			var at: Vector3 = v * t + Vector3.DOWN * 0.5 * GRAVITY * t * t
			var old: float = float(j) / n
			_puff(at, v * 0.06, 0.07 + 0.04 * (1.0 - old), 0.34 - 0.16 * old, t, _r(0.55, 0.85), 0.62 - 0.2 * old, SMOKE_GRAY, 0.35, 4.0, 0.9)
		if i % 2 == 0:
			var last: Vector3 = v * stop + Vector3.DOWN * 0.5 * GRAVITY * stop * stop
			for j: int in 3:
				_puff(last, _any() * 2.5, 0.15, 0.5, stop, 0.4, 0.95, SMOKE_DARK, 0.4, 7.0, 1.0)
			for j: int in 8:
				_sparks.append([_any() * _r(3.0, 8.0), Vector3(0.012, stop, _r(0.2, 0.45)), Vector3(2.0, 10.0, 0.04), last])
	_spray(34, 8.0, 20.0, 1.0, 0.4, 1.1, 0.018)
	_scraps(8, 5.0, 12.0)
	_shell(0.7)


# ---- What they are made of

## Dust driven out along the ground (nothing in the air).
func _dust(n: int, speed: float, size: float) -> void:
	if not grounded:
		return
	for i: int in n:
		var out: Vector3 = _any()
		out = (out - up * out.dot(up)).normalized()
		_puff(out * 0.3 + up * 0.1, out * speed * _r(0.6, 1.25) + up * _r(0.1, 0.9), 0.3, size * _r(0.7, 1.15), 0.0, _r(0.6, 1.2), 0.0, DUST.darkened(_r(0.0, 0.3)), 0.15, 3.2, 0.5)


func _puff(at: Vector3, v: Vector3, from: float, to: float, birth: float, life: float, heat: float, smoke: Color, rise: float, drag: float, thick: float) -> void:
	_puffs.append([v, Vector3(from, birth, life), Vector3(to, _r(-0.7, 0.7), rise), at, smoke, Color(_rng.randf(), heat, drag, thick)])


func _spray(n: int, slow: float, fast: float, wide: float, short: float, long: float, width: float) -> void:
	for i: int in n:
		_sparks.append([_way(wide) * _r(slow, fast), Vector3(width * _r(0.6, 1.4), 0.0, _r(short, long)), Vector3(_r(2.0, 4.0), 12.0, 0.045), Vector3.ZERO])


func _scraps(n: int, slow: float, fast: float) -> void:
	for i: int in n:
		var v: Vector3 = _way(0.9) * _r(slow, fast)
		var c: Color = SCRAPS[_rng.randi_range(0, SCRAPS.size() - 1)]
		c.a = _r(0.15, 0.5)
		_chunks.append([v, Vector3(_r(0.04, 0.10), _lands(v), _r(1.6, LIFE - 0.2)), _any() * _r(10.0, 30.0), c])


## When something thrown at `v` is back down: on the floor under the blast, near enough.
func _lands(v: Vector3) -> float:
	var floor_y: float = _floor()
	return (v.y + sqrt(maxf(v.y * v.y + 2.0 * GRAVITY * floor_y, 0.0))) / GRAVITY


## How far below the blast the floor is (m).
func _floor() -> float:
	var q := PhysicsRayQueryParameters3D.create(global_position, global_position + Vector3.DOWN * 12.0, Combat.MASK_WALLS)
	var hit: Dictionary = get_world_3d().direct_space_state.intersect_ray(q)
	return global_position.y - (hit.position as Vector3).y if not hit.is_empty() else 12.0


func _shell(strength: float) -> void:
	var s := MeshInstance3D.new()
	s.name = "Shock"
	s.mesh = _sphere()
	s.material_override = _material(&"shock")
	s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(s)
	s.set_instance_shader_parameter(&"strength", strength)
	_parts.append(s)


func _mark() -> void:
	_scorch = Decal.new()
	_scorch.texture_albedo = _scorch_texture()
	var wide: float = reach * _r(1.25, 1.5)
	_scorch.size = Vector3(wide, 0.6, wide)
	_scorch.cull_mask = 1
	_scorch.normal_fade = 0.4
	_scorch.distance_fade_enabled = true
	_scorch.distance_fade_begin = 45.0
	var side: Vector3 = up.cross(Vector3.RIGHT if absf(up.x) < 0.9 else Vector3.BACK).normalized().rotated(up, _r(0.0, TAU))
	_scorch.basis = Basis(side, up, side.cross(up))
	add_child(_scorch)


func _fly(called: String, mesh: Mesh, mat: Material, list: Array) -> void:
	if list.is_empty():
		return
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = mesh
	mm.instance_count = list.size()
	for i: int in list.size():
		var p: Array = list[i]
		var spark: bool = called == "Sparks"
		mm.set_instance_transform(i, Transform3D(Basis(p[0], p[1], p[2]), p[3] if called != "Chunks" else Vector3.ZERO))
		mm.set_instance_color(i, Color.WHITE if spark else (p[3] if called == "Chunks" else p[4]) as Color)
		mm.set_instance_custom_data(i, p[5] if called == "Puffs" else Color.BLACK)
	var mi := MultiMeshInstance3D.new()
	mi.name = called
	mi.multimesh = mm
	mi.material_override = mat
	mi.custom_aabb = AABB(Vector3.ONE * -9.0, Vector3.ONE * 18.0)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	_parts.append(mi)


func _r(a: float, b: float) -> float:
	return _rng.randf_range(a, b)


func _any() -> Vector3:
	return Vector3(_rng.randfn(), _rng.randfn(), _rng.randfn()).normalized()


## A direction away from the surface, `wide` (0..1) of the half ball round it; any way at all in the air.
func _way(wide: float) -> Vector3:
	var d: Vector3 = _any()
	if not grounded:
		return d
	if d.dot(up) < 0.0:
		d = d.bounce(up)
	return (d * wide + up * (1.0 - wide)).normalized()


# ---- Made once, shared by every blast

static func _material(kind: StringName) -> ShaderMaterial:
	if not _shared.has(kind):
		var m := ShaderMaterial.new()
		m.shader = load("res://combat/blast/blast_%s.gdshader" % kind) as Shader
		if kind == &"puff":
			m.set_shader_parameter(&"noise", _noise())
		_shared[kind] = m
	return _shared[kind] as ShaderMaterial


static func _noise() -> ImageTexture:
	var n := FastNoiseLite.new()
	n.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	n.frequency = 0.016
	n.fractal_octaves = 5
	n.seed = 4
	var img: Image = n.get_seamless_image(256, 256)
	img.generate_mipmaps()
	return ImageTexture.create_from_image(img)


static func _scorch_texture() -> ImageTexture:
	if not _shared.has(&"scorch"):
		var n := FastNoiseLite.new()
		n.frequency = 0.9
		n.fractal_octaves = 4
		var img := Image.create(256, 256, false, Image.FORMAT_RGBA8)
		for y: int in 256:
			for x: int in 256:
				var p := Vector2(x - 127.5, y - 127.5) / 127.5
				var r: float = p.length()
				var d: Vector2 = p / maxf(r, 0.001)
				var ray: float = n.get_noise_3d(d.x * 4.0, d.y * 4.0, r * 0.7)
				var grit: float = n.get_noise_2d(p.x * 9.0, p.y * 9.0)
				var a: float = smoothstep(1.0, 0.25, r * (1.0 - ray * 0.9) + grit * 0.12) * smoothstep(1.0, 0.85, r)
				img.set_pixel(x, y, Color(0.035, 0.03, 0.028, a * 0.88))
		img.generate_mipmaps()
		_shared[&"scorch"] = ImageTexture.create_from_image(img)
	return _shared[&"scorch"] as ImageTexture


static func _quad() -> QuadMesh:
	if not _shared.has(&"quad"):
		_shared[&"quad"] = QuadMesh.new()
	return _shared[&"quad"] as QuadMesh


static func _sphere() -> SphereMesh:
	if not _shared.has(&"sphere"):
		var m := SphereMesh.new()
		m.radius = 1.0
		m.height = 2.0
		_shared[&"sphere"] = m
	return _shared[&"sphere"] as SphereMesh


## A torn, bent bit of tin.
static func _scrap() -> ArrayMesh:
	if not _shared.has(&"scrap"):
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var rim: Array[Vector3] = [Vector3(-0.9, 0.3, -0.5), Vector3(-0.2, 0.0, -0.75), Vector3(0.8, 0.25, -0.35), Vector3(1.0, 0.4, 0.3), Vector3(0.1, 0.05, 0.7), Vector3(-0.7, 0.2, 0.45)]
		var mid := Vector3(0.0, -0.15, 0.0)
		for i: int in rim.size():
			var a: Vector3 = rim[i]
			var b: Vector3 = rim[(i + 1) % rim.size()]
			for tri: Array in [[mid, a, b], [mid + Vector3.DOWN * 0.12, b + Vector3.DOWN * 0.12, a + Vector3.DOWN * 0.12], [a, a + Vector3.DOWN * 0.12, b], [b, a + Vector3.DOWN * 0.12, b + Vector3.DOWN * 0.12]]:
				for v: Vector3 in tri:
					st.add_vertex(v)
		st.generate_normals()
		_shared[&"scrap"] = st.commit()
	return _shared[&"scrap"] as ArrayMesh
