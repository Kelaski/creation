class_name HorizonGround
extends MeshInstance3D
## Ground from the arena's outer ground out to the horizon: a flat apron under the outer ground's
## edge, then low rolling hills and fields that fade into the environment's depth fog. Built once
## at _ready as one mesh (one draw call, no shadow casting, no collision: visual only).

const GROUND_SHADER: Shader = preload("res://world/time_of_day/horizon_ground.gdshader")
## V3: the near ground's textures (the outer ground's earth where the floor is earth, then the lawn).
const GRASS_TEX: Texture2D = preload("res://assets/textures/city/grass.png")
const DIRT_TEX: Texture2D = preload("res://assets/textures/city/dirt.png")
const STREETS_OUTER_MARGIN: float = 10.0  ## CityStreets.OUTER_GROUND_MARGIN: its outer ground's overshoot

## Where the ground starts (m from the arena centre); 0 = just inside the arena's outer ground
## (read from the sibling Streets' spec: border_radius + outer_length + its margin).
@export var inner_radius: float = 0.0
## How far under the outer ground's edge the ring starts (m), so there is never a gap.
@export var underlap: float = 6.0
@export var outer_radius: float = 3200.0
## Just under the outer ground (CityStreets.OUTER_GROUND_Y = -0.02) so the two never z-fight.
@export var base_y: float = -0.1
## Hills rise from flat over this distance past inner_radius (m).
@export var hill_start: float = 60.0
@export var hill_ramp: float = 260.0
@export var hill_height: float = 16.0
@export var sides: int = 128
@export var rings: int = 40
@export var hill_seed: int = 7


func _ready() -> void:
	var r_in: float = _inner() - underlap
	mesh = build_mesh(r_in, r_in + underlap)
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var mat: ShaderMaterial = ShaderMaterial.new()
	mat.shader = GROUND_SHADER
	mat.set_shader_parameter(&"apron_radius", r_in + underlap + hill_start * 0.5)
	mat.set_shader_parameter(&"ground_edge", r_in + underlap)
	mat.set_shader_parameter(&"grass_tex", GRASS_TEX)
	mat.set_shader_parameter(&"dirt_tex", DIRT_TEX)
	mat.set_shader_parameter(&"earth_edge", 1.0 if _earth_floor() else 0.0)
	material_override = mat


## True when the arena's Floor (whose material CityStreets also lays on the outer ground) is packed
## earth (dirt.png): the apron then starts with an earth band that continues it. Any other floor
## blends straight to the lawn -- since GPF every arena's floor is the patchy-grass ground
## (arena_ground.gdshader, whose first lawn is grass.png's own recipe), so the apron's lawn runs on
## from the outer ground.
func _earth_floor() -> bool:
	var arena: Node = get_parent().get_parent() if get_parent() != null else null
	var floor_csg: CSGShape3D = arena.get_node_or_null(^"Floor") as CSGShape3D if arena != null else null
	var m: BaseMaterial3D = floor_csg.get(&"material") as BaseMaterial3D if floor_csg != null else null
	return m != null and m.albedo_texture == DIRT_TEX


## The arena's outer ground radius from the sibling Streets (CityStreets) spec, or inner_radius.
func _inner() -> float:
	if inner_radius > 0.0:
		return inner_radius
	var arena: Node = get_parent().get_parent() if get_parent() != null else null
	var streets: Node = arena.get_node_or_null(^"Streets") if arena != null else null
	if streets is CityStreets and (streets as CityStreets).spec != null:
		var spec: CityStreetSpec = (streets as CityStreets).spec
		if spec.border_radius > 0.0:
			return spec.border_radius + spec.outer_length + STREETS_OUTER_MARGIN
	return 120.0


## Height of the ground at (x, z), r = its distance from the centre (r0 = the ring's start).
func height_at(x: float, z: float, r0: float) -> float:
	var r: float = Vector2(x, z).length()
	var ramp: float = smoothstep(r0 + hill_start, r0 + hill_start + hill_ramp, r)
	if ramp <= 0.0:
		return base_y
	var a: float = atan2(z, x)
	var s: float = float(hill_seed)
	var h: float = 0.5 + 0.25 * sin(a * 3.0 + s) + 0.15 * sin(a * 7.0 + s * 1.7 + r * 0.004) \
			+ 0.1 * sin(x * 0.011 + s) * cos(z * 0.013 - s)
	# Far ridges stand a little taller, so the skyline sits on hills.
	var ridge: float = 1.0 + 0.6 * smoothstep(900.0, 2200.0, r)
	return base_y + ramp * hill_height * ridge * maxf(h, 0.0)


func build_mesh(r_in: float, r_flat: float) -> ArrayMesh:
	var radii: PackedFloat32Array = []
	# Dense near the arena, stretching out (geometric) to the horizon.
	var k: float = pow(outer_radius / r_in, 1.0 / float(rings))
	for i: int in rings + 1:
		radii.append(r_in * pow(k, float(i)))
	radii[1] = maxf(radii[1], r_flat)
	var verts: PackedVector3Array = []
	var normals: PackedVector3Array = []
	var indices: PackedInt32Array = []
	for ri: int in radii.size():
		for si: int in sides:
			var a: float = TAU * float(si) / float(sides)
			var x: float = cos(a) * radii[ri]
			var z: float = sin(a) * radii[ri]
			verts.append(Vector3(x, height_at(x, z, r_in), z))
			# Normal from the height field's slope.
			var e: float = maxf(radii[ri] * 0.01, 0.5)
			var hx: float = height_at(x + e, z, r_in) - height_at(x - e, z, r_in)
			var hz: float = height_at(x, z + e, r_in) - height_at(x, z - e, r_in)
			normals.append(Vector3(-hx, 2.0 * e, -hz).normalized())
	for ri: int in radii.size() - 1:
		for si: int in sides:
			var a0: int = ri * sides + si
			var a1: int = ri * sides + (si + 1) % sides
			var b0: int = a0 + sides
			var b1: int = a1 + sides
			# Clockwise seen from above (Godot's front faces), so the ground faces up.
			indices.append_array([a0, b0, a1, a1, b0, b1])
	var arrays: Array = []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_INDEX] = indices
	var m: ArrayMesh = ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return m
