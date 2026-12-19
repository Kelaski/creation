extends RefCounted
## Draws a freshly loaded map once before anyone plays in it. The map has no camera of its own, so
## nothing of it was drawn until our player spawned and its camera came on: that first draw (every
## material, light and shadow getting ready on the GPU) stalled the game 1-2 s at the first match of
## a session, and netfox took it for a pause. Under the Loading cover, a camera looks around from a
## few spawn points with every gun in front of it (held, and first-person with the view-model
## shader) and a player body, then everything is freed. The server waits for our ready meanwhile.

const DIRECTIONS: int = 4  ## looks per spot, around the compass
const MAX_SPOTS: int = 3  ## spawn points looked from (spread over the list)
const EYE: float = 1.4  ## meters above a spawn point
const FOV: float = 100.0  ## the game's default (vertical)
const PLAYER_SCENE: PackedScene = preload("res://player/player.tscn")


## Looks around `map` from `spots` (none: from above its middle). Returns once every view is drawn.
## `trace` prints each view's frame time and the pipelines Godot compiled for it (Main --warmup-probe).
static func run(map: Node3D, spots: Array[Vector3], trace: bool = false) -> void:
	var tree: SceneTree = map.get_tree()
	var rig := Node3D.new()
	rig.name = "Warmup"
	map.add_child(rig)
	var cam := Camera3D.new()
	cam.fov = FOV
	cam.cull_mask = 0xFFFFF  # every layer: the first-person gun's too
	rig.add_child(cam)
	var props := Node3D.new()
	cam.add_child(props)
	_add_guns(props)
	_add_body(props)
	_add_trails(rig)
	var blast: BlastFx = BlastFx.create(2.25, Vector3.UP, true, 1)
	blast.set_process(false)
	rig.add_child(blast)
	blast.step(0.08)  # every part of it showing
	var was: Camera3D = map.get_viewport().get_camera_3d()
	cam.make_current()
	var from: Array[Vector3] = _spread(spots)
	if from.is_empty():
		from = [Vector3(0.0, 25.0, 0.0)]
	var step: int = 0
	var t: int = Time.get_ticks_usec()
	var pipes: PackedInt32Array = _pipelines()
	for p: Vector3 in from:
		for k: int in DIRECTIONS:
			rig.global_transform = Transform3D(Basis(Vector3.UP, TAU * k / DIRECTIONS), p + Vector3.UP * EYE)
			_lay_trails(rig)
			blast.global_position = rig.global_transform * Vector3(0.0, 0.0, -5.0)
			await tree.process_frame
			if not is_instance_valid(rig):
				return  # the map went (we left)
			if trace:
				var now_pipes: PackedInt32Array = _pipelines()
				print("Warmup view %d: %d ms, pipelines compiled: mesh +%d surface +%d draw +%d specialization +%d" % [
						step, (Time.get_ticks_usec() - t) / 1000, now_pipes[0] - pipes[0], now_pipes[1] - pipes[1],
						now_pipes[2] - pipes[2], now_pipes[3] - pipes[3]])
				pipes = now_pipes
				t = Time.get_ticks_usec()
			step += 1
	await tree.process_frame
	if not is_instance_valid(rig):
		return
	if was != null and is_instance_valid(was):
		was.make_current()
	map.remove_child(rig)
	rig.free()


## Godot's running counts of pipelines compiled (mesh, surface, draw, specialization).
static func _pipelines() -> PackedInt32Array:
	return PackedInt32Array([
		int(Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_MESH)),
		int(Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_SURFACE)),
		int(Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_DRAW)),
		int(Performance.get_monitor(Performance.PIPELINE_COMPILATIONS_SPECIALIZATION))])


## Up to MAX_SPOTS of `spots`, spread evenly over the list.
static func _spread(spots: Array[Vector3]) -> Array[Vector3]:
	var out: Array[Vector3] = []
	var n: int = mini(MAX_SPOTS, spots.size())
	for i: int in n:
		out.append(spots[floori(float(i * spots.size()) / n)])
	return out


## Every gun twice in front of the camera: as others hold it, and as your own first-person gun.
static func _add_guns(parent: Node3D) -> void:
	var ids: Array[String] = Loadout.weapons()
	ids.append("grenade")
	for i: int in ids.size():
		var held: Node3D = WeaponModel.build(ids[i])
		held.position = Vector3(-1.2 + 0.5 * i, -0.4, -2.5)
		parent.add_child(held)
		var own: Node3D = WeaponModel.build(ids[i], true)
		own.position = Vector3(-1.2 + 0.5 * i, 0.3, -2.5)
		parent.add_child(own)
		_view_model_look(own)


## The two kinds of motion trail: in the world and in your own view (SwingTrail).
static func _add_trails(rig: Node3D) -> void:
	rig.add_child(MotionTrail.create(0.2, 1.0, Color.WHITE))
	rig.add_child(MotionTrail.create(0.2, 1.0, Color.WHITE, true))
	var own: MotionTrail = MotionTrail.create(0.2, 1.0, Color.WHITE, true, ViewModel.trail_material())
	own.layers = ViewModel.VIEW_LAYER
	own.extra_cull_margin = 16384.0
	rig.add_child(own)


## Lays them in front of the camera (they hold places in the world, so they don't turn with the rig).
static func _lay_trails(rig: Node3D) -> void:
	for n: Node in rig.get_children():
		var t := n as MotionTrail
		if t != null:
			var eye: Transform3D = Transform3D.IDENTITY if t.layers == ViewModel.VIEW_LAYER else rig.global_transform
			t.lay_line(eye * Vector3(-0.5, 0.0, -2.0), eye * Vector3(0.5, 0.0, -2.0))


## The first-person gun's layer and shader (as ViewModel draws your own).
static func _view_model_look(n: Node) -> void:
	if n is VisualInstance3D:
		(n as VisualInstance3D).layers = ViewModel.VIEW_LAYER
	var mi := n as MeshInstance3D
	if mi != null and mi.mesh != null:
		for s: int in mi.mesh.get_surface_count():
			mi.set_surface_override_material(s, ViewModel.view_material(mi.get_active_material(s), true))
	for c: Node in n.get_children():
		_view_model_look(c)


## A player's body, taken from the player scene (instanced out of the tree: nothing of it runs).
static func _add_body(parent: Node3D) -> void:
	var p: Node = PLAYER_SCENE.instantiate()
	var body := p.get_node_or_null(^"Visuals/Body") as Node3D
	if body != null:
		var copy := body.duplicate() as Node3D
		copy.position = Vector3(0.0, -1.0, -4.0)
		parent.add_child(copy)
	p.free()
