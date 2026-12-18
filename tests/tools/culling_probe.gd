extends Node3D
## Occlusion culling on the small arena, still views (windowed: it needs a real renderer). From every
## eye point, eight ways round: what is drawn with culling off and on, and whether the two pictures
## match (anything that vanishes though you can see it is a bug). Pictures that differ are saved.
##   tools/run_background.sh res://tests/tools/culling_probe.tscn -- [--baked] [--out=<dir>] [--arena=small|medium|large]

const ARENAS: Dictionary[String, String] = {"small": "res://maps/arena_small_01.tscn", "medium": "res://maps/arena_medium_01.tscn", "large": "res://maps/arena_large_01.tscn"}
const STEP: float = 8.0  ## m between eye points
const HEIGHTS: Array[float] = [1.7, 6.0]
const SETTLE: int = 3
const DIFF: int = 12  ## of 255: what counts as a changed pixel
const BAD: int = 12  ## changed pixels that make a view wrong

var _out: String = ""


func _ready() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var arena_name: String = "small"
	for a: String in args:
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
		elif a.begins_with("--arena="):
			arena_name = a.trim_prefix("--arena=")
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	get_tree().root.size = Vector2i(1280, 720)
	var arena: Node3D = (load(ARENAS[arena_name]) as PackedScene).instantiate() as Node3D
	add_child(arena)
	var cam: Camera3D = Camera3D.new()
	cam.fov = 75.0
	add_child(cam)
	cam.current = true
	for i: int in 60:
		await get_tree().process_frame
	var tris: int = 0
	var usec: int = Time.get_ticks_usec()
	for b: Node in arena.get_node(^"Buildings").get_children():
		for old: Node in b.find_children("*", "OccluderInstance3D", true, false):
			tris += (old as OccluderInstance3D).occluder.get_indices().size() / 3 if not args.has("--baked") else 0
			if args.has("--baked"):
				old.free()
		if args.has("--baked") or b.find_children("*", "OccluderInstance3D", true, false).is_empty():
			var o: OccluderInstance3D = baked(b as Node3D) if args.has("--baked") else BuildingOccluders.build(b as Node3D)
			if o != null:
				b.add_child(o)
				tris += o.occluder.get_indices().size() / 3
				print("CULL   %s: %d triangles" % [b.name, o.occluder.get_indices().size() / 3])
	print("CULL occluders: %d triangles, made in %d ms" % [tris, (Time.get_ticks_usec() - usec) / 1000])
	var eyes: Array[Vector3] = []
	var space: PhysicsDirectSpaceState3D = get_world_3d().direct_space_state
	await get_tree().physics_frame
	for x: int in range(-4, 5):
		for z: int in range(-4, 5):
			for y: float in HEIGHTS:
				var p: Vector3 = Vector3(x * STEP, y, z * STEP)
				var ball: SphereShape3D = SphereShape3D.new()
				ball.radius = 0.25  # a player's eye never gets closer to a wall
				var q: PhysicsShapeQueryParameters3D = PhysicsShapeQueryParameters3D.new()
				q.shape = ball
				q.transform.origin = p
				q.collision_mask = 1 | 2 | 16
				if space.intersect_shape(q, 1).is_empty():
					eyes.append(p)
	arena.process_mode = Node.PROCESS_MODE_DISABLED  # flickering lamps (its bodies leave the physics space too)
	var sum: Array[PackedFloat64Array] = [PackedFloat64Array([0, 0, 0]), PackedFloat64Array([0, 0, 0])]
	var views: int = 0
	var bad: int = 0
	var noisy: int = 0
	for e: Vector3 in eyes:
		for k: int in 8:
			cam.global_position = e
			cam.rotation = Vector3(-0.04, TAU * k / 8.0, 0.0)
			var shots: Array[Image] = []
			for on: bool in [false, true, false]:
				get_viewport().use_occlusion_culling = on
				for i: int in SETTLE:
					await RenderingServer.frame_post_draw
				shots.append(get_viewport().get_texture().get_image())
				if shots.size() < 3:
					var s: PackedFloat64Array = sum[int(on)]
					for j: int in 3:
						s[j] += RenderingServer.get_rendering_info([RenderingServer.RENDERING_INFO_TOTAL_OBJECTS_IN_FRAME, RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME, RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME][j])
					sum[int(on)] = s
			views += 1
			if changed(shots[0], shots[2]) > 0:
				noisy += 1
			var n: int = changed(shots[0], shots[1])
			if n > BAD and changed(shots[0], shots[2]) < n / 2:
				bad += 1
				print("CULL WRONG %d px from %s yaw %d" % [n, e, k * 45])
				if _out != "" and bad <= 12:
					shots[0].save_png("%s/bad%02d_off.png" % [_out, bad])
					shots[1].save_png("%s/bad%02d_on.png" % [_out, bad])
	for i: int in 2:
		print("CULL %s: objects %.0f, triangles %.0f, draw calls %.0f (mean of %d views, shadows included)" % ["on " if i == 1 else "off", sum[i][0] / views, sum[i][1] / views, sum[i][2] / views, views])
	print("CULL DONE: %d of %d views wrong, %d not steady by themselves" % [bad, views, noisy])
	get_tree().quit()


static func changed(a: Image, b: Image) -> int:
	var m: Dictionary = a.compute_image_metrics(b, false)
	if float(m["max"]) <= DIFF:
		return 0
	var x: PackedByteArray = a.get_data()
	var y: PackedByteArray = b.get_data()
	var px: int = x.size() / (a.get_width() * a.get_height())
	var n: int = 0
	for i: int in range(0, x.size(), px * 3):  # every third pixel
		if absi(x[i] - y[i]) > DIFF or absi(x[i + 1] - y[i + 1]) > DIFF:
			n += 1
	return n


## The editor's "Bake Occluders" for one building, by the same simplifier and its default 0.1 m.
static func baked(root: Node3D) -> OccluderInstance3D:
	var verts: PackedVector3Array = PackedVector3Array()
	var idx: PackedInt32Array = PackedInt32Array()
	for n: Node in root.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = n as MeshInstance3D
		if mi.mesh == null or not mi.is_visible_in_tree():
			continue
		for s: int in mi.mesh.get_surface_count():
			var mat: BaseMaterial3D = mi.get_active_material(s) as BaseMaterial3D
			if mat != null and mat.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
				continue
			var arr: Array = mi.mesh.surface_get_arrays(s)
			var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
			var ix: PackedInt32Array = arr[Mesh.ARRAY_INDEX]
			var box: AABB = mi.mesh.get_aabb()
			var plain: SurfaceTool = SurfaceTool.new()  # positions only, as the bake has
			plain.begin(Mesh.PRIMITIVE_TRIANGLES)
			for p: Vector3 in v:
				plain.add_vertex(p)
			for i: int in ix:
				plain.add_index(i)
			var low: PackedInt32Array = plain.generate_lod(0.1 / maxf(box.get_longest_axis_size(), 0.01), 36)
			if low.is_empty():
				low = ix
			var xf: Transform3D = root.global_transform.affine_inverse() * mi.global_transform
			var at: int = verts.size()
			for p: Vector3 in v:
				verts.append(xf * p)
			for i: int in low:
				idx.append(at + i)
	var occ: ArrayOccluder3D = ArrayOccluder3D.new()
	occ.set_arrays(verts, idx)
	var o: OccluderInstance3D = OccluderInstance3D.new()
	o.occluder = occ
	return o
