@tool
extends EditorScenePostImport
## Street props: the importer-generated StaticBody3D (from the -col / -convcol meshes) goes on
## Motor.L_WALL ("walls and furniture") and collides with nothing (mask 0). A prop whose collision
## is under WALLRUN_MIN_HEIGHT tall or WALLRUN_MIN_WIDTH wide (fountain, planter, cars, bus stop,
## lamp posts, benches...) is flagged no-wallrun: wall runs never start off it.

## Motor's layer, copied rather than preloaded: player/motor/motor.gd does not compile in --script /
## headless import mode (no NetworkTime autoload), and a failed preload once left an import cache
## without the no_wallrun meta. tests/headless/interior_props_check.gd asserts it still matches Motor.
const L_WALL: int = 2  ## Motor.L_WALL
const NO_WALLRUN_META: StringName = &"no_wallrun"  ## MotorProbe.NO_WALLRUN_META
const WALLRUN_MIN_HEIGHT: float = 3.0
const WALLRUN_MIN_WIDTH: float = 2.0


func _post_import(scene: Node) -> Object:
	_fix(scene)
	return scene


func _fix(n: Node) -> void:
	if n is StaticBody3D:
		var body: StaticBody3D = n as StaticBody3D
		body.collision_layer = L_WALL
		body.collision_mask = 0
		body.name = "Collision"
		var box: AABB = _shape_aabb(body)
		if box.size.y < WALLRUN_MIN_HEIGHT or maxf(box.size.x, box.size.z) < WALLRUN_MIN_WIDTH:
			body.set_meta(NO_WALLRUN_META, true)
	for c: Node in n.get_children():
		_fix(c)


## The body's collision shapes' bounds, in the body's parent space.
func _shape_aabb(body: StaticBody3D) -> AABB:
	var out: AABB = AABB()
	var first: bool = true
	for c: Node in body.get_children():
		var cs: CollisionShape3D = c as CollisionShape3D
		if cs == null or cs.shape == null:
			continue
		var bb: AABB = body.transform * cs.transform * cs.shape.get_debug_mesh().get_aabb()
		out = bb if first else out.merge(bb)
		first = false
	return out
