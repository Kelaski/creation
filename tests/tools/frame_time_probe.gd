extends Node3D
## Frame-time probe (run in a window, from the editor: it needs a real renderer): the small arena
## from the street centre, the school roof and the lot, reporting per view the measured CPU and GPU
## render time of the frame (RenderingServer's viewport measure, vsync-independent), the frame's
## wall time, draw calls and primitives, averaged over SAMPLES frames after SETTLE frames.
##   godot --path . res://tests/tools/frame_time_probe.tscn
## Prints one "FRAMETIME" line per view, then quits.

const SMALL_ARENA: String = "res://maps/arena_small_01.tscn"
const SETTLE: int = 60
const SAMPLES: int = 240
## [label, eye, look-at] in world space.
const VIEWS: Array = [
	["street centre", Vector3(0.0, 1.7, 0.0), Vector3(10.0, 2.0, 14.0)],
	["street centre (north)", Vector3(0.0, 1.7, 0.0), Vector3(-6.0, 2.0, 30.0)],
	["school roof", Vector3(7.0, 13.8, 7.8), Vector3(-10.0, 2.0, -20.0)],
	["school roof (north-east)", Vector3(7.0, 13.8, 7.8), Vector3(25.0, 2.0, 25.0)],
	["lot", Vector3(-25.0, 3.5, -12.0), Vector3(10.0, 1.0, 5.0)],
]

var _cam: Camera3D


func _ready() -> void:
	var arena: Node3D = (load(SMALL_ARENA) as PackedScene).instantiate() as Node3D
	add_child(arena)
	_cam = Camera3D.new()
	_cam.fov = 75.0
	add_child(_cam)
	_cam.current = true
	var vp: RID = get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(vp, true)
	for v: Array in VIEWS:
		_cam.global_position = v[1] as Vector3
		_cam.look_at(v[2] as Vector3)
		for i: int in SETTLE:
			await get_tree().process_frame
		var cpu: float = 0.0
		var gpu: float = 0.0
		var wall: float = 0.0
		var worst: float = 0.0
		var calls: float = 0.0
		var prims: float = 0.0
		var t0: int = Time.get_ticks_usec()
		for i: int in SAMPLES:
			await get_tree().process_frame
			var t1: int = Time.get_ticks_usec()
			var dt: float = (t1 - t0) / 1000.0
			t0 = t1
			wall += dt
			worst = maxf(worst, dt)
			cpu += RenderingServer.viewport_get_measured_render_time_cpu(vp) + RenderingServer.get_frame_setup_time_cpu()
			gpu += RenderingServer.viewport_get_measured_render_time_gpu(vp)
			calls += RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
			prims += RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)
		var n: float = float(SAMPLES)
		print("FRAMETIME %s: render cpu %.2f ms, gpu %.2f ms, frame %.2f ms (worst %.2f), %d draw calls, %d primitives" % [v[0], cpu / n, gpu / n, wall / n, worst, int(calls / n), int(prims / n)])
	print("FRAMETIME done (%s, vsync %s)" % [RenderingServer.get_video_adapter_name(), DisplayServer.window_get_vsync_mode()])
	get_tree().quit()
