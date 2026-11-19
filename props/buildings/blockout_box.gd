@tool
class_name BlockoutBox
extends Node3D
## Placeholder furniture for a building blockout: a plain box of `size` standing on its origin
## (bottom centre). A solid piece gets a StaticBody3D on Motor.L_WALL with mask 0, flagged
## no_wallrun when under WALLRUN_MIN_HEIGHT tall or WALLRUN_MIN_WIDTH wide (the street props'
## rule, assets/models/street/street_post_import.gd); clutter has no collision. The mesh and body
## are built at load and never saved. The real interior kit replaces these.

## Motor's layer, copied rather than preloaded: this @tool script builds its body whenever a
## building scene loads in the editor (headless and --script included), where
## player/motor/motor.gd does not compile (no NetworkTime autoload); a failed preload would drop the
## body and its no_wallrun meta. tests/headless/interior_props_check.gd asserts it matches.
const L_WALL: int = 2  ## Motor.L_WALL
const NO_WALLRUN_META: StringName = &"no_wallrun"  ## MotorProbe.NO_WALLRUN_META
const WALLRUN_MIN_HEIGHT: float = 3.0
const WALLRUN_MIN_WIDTH: float = 2.0

@export var size: Vector3 = Vector3.ONE:
	set(v):
		size = v
		_rebuild()
@export var solid: bool = true:
	set(v):
		solid = v
		_rebuild()
@export var color: Color = Color(0.55, 0.45, 0.35):
	set(v):
		color = v
		_rebuild()


func _ready() -> void:
	_rebuild()


## The collision body, or null for clutter.
func body() -> StaticBody3D:
	return get_node_or_null(^"Collision") as StaticBody3D


func _rebuild() -> void:
	if not is_node_ready():
		return
	for c: Node in get_children():
		if c.owner == null:
			remove_child(c)
			c.free()
	var mi: MeshInstance3D = MeshInstance3D.new()
	mi.name = "Mesh"
	var bm: BoxMesh = BoxMesh.new()
	bm.size = size
	var m: StandardMaterial3D = StandardMaterial3D.new()
	m.albedo_color = color
	bm.material = m
	mi.mesh = bm
	mi.position = Vector3(0.0, size.y * 0.5, 0.0)
	add_child(mi)
	if not solid:
		return
	var sb: StaticBody3D = StaticBody3D.new()
	sb.name = "Collision"
	sb.collision_layer = L_WALL
	sb.collision_mask = 0
	sb.position = Vector3(0.0, size.y * 0.5, 0.0)
	if size.y < WALLRUN_MIN_HEIGHT or maxf(size.x, size.z) < WALLRUN_MIN_WIDTH:
		sb.set_meta(NO_WALLRUN_META, true)
	var cs: CollisionShape3D = CollisionShape3D.new()
	var shape: BoxShape3D = BoxShape3D.new()
	shape.size = size
	cs.shape = shape
	sb.add_child(cs)
	add_child(sb)
