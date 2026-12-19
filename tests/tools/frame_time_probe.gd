extends Node3D
## Performance check on the small arena, or with --arena=large the large one (needs a window and a real GPU: run it on the PC, never in
## the cloud). Holds the camera at fixed spots, then flies it along the streets, and reports for
## each: average frame time and fps, 1% low fps (the average of the slowest 1% of frames), the
## slowest frame, the CPU and GPU render time (RenderingServer's viewport measure), draw calls and
## primitives. Vsync is off and the frame rate uncapped while it runs. About 45 s.
##   tests/tools/run_perf_check.sh [--save-baseline]   (see tests/tools/perf_check.md)
##   <godot> --path . res://tests/tools/frame_time_probe.tscn -- [--arena=large] [--tod=night] [--out=<dir>] [--baseline=<json>]
## Prints one "FRAMETIME" line per segment and writes <out>/perf_report.md and perf.json. With
## --baseline, each segment is compared against that earlier perf.json and anything more than
## SLOWER_FLAG slower in average frame time, or LOW_FLAG in 1% low, is flagged "SLOWER".

const SMALL_ARENA: String = "res://maps/arena_small_01.tscn"
const SETTLE: int = 60  ## frames before a spot's samples (shaders, streaming)
const SAMPLES: int = 240  ## frames measured at each fixed spot
const SLOWER_FLAG: float = 0.10  ## average frame time this much slower than the baseline: flagged
## 1% low this much slower: flagged (a few frames at each spot, so noisier; runs differ by up to ~10%)
const LOW_FLAG: float = 0.20
## [label, eye, look-at] in world space.
const VIEWS: Array = [
	["street center", Vector3(0.0, 1.7, 0.0), Vector3(10.0, 2.0, 14.0)],
	["street center (north)", Vector3(0.0, 1.7, 0.0), Vector3(-6.0, 2.0, 30.0)],
	["school roof", Vector3(7.0, 13.8, 7.8), Vector3(-10.0, 2.0, -20.0)],
	["school roof (north-east)", Vector3(7.0, 13.8, 7.8), Vector3(25.0, 2.0, 25.0)],
	["lot", Vector3(-25.0, 3.5, -12.0), Vector3(10.0, 1.0, 5.0)],
]
## The flythrough: eye points at head height, flown in order at PATH_SPEED, looking ahead.
const PATH: Array[Vector3] = [
	Vector3(-25.0, 3.5, -12.0), Vector3(-10.0, 2.0, -4.0), Vector3(0.0, 1.7, 0.0),
	Vector3(10.0, 2.0, 14.0), Vector3(-6.0, 2.0, 30.0), Vector3(-20.0, 2.0, 20.0),
	Vector3(-25.0, 3.5, -12.0),
]
const LARGE_ARENA: String = "res://maps/arena_large_01.tscn"
const LARGE_VIEWS: Array = [
	["crossing south-west", Vector3(-20.0, 1.8, -10.0), Vector3(10.0, 5.0, 6.0)],
	["crossing north", Vector3(-12.0, 1.8, 26.0), Vector3(-8.0, 5.0, -20.0)],
	["theater front", Vector3(5.0, 2.0, -8.0), Vector3(5.0, 5.0, 1.0)],
	["mall atrium", Vector3(2.0, 1.7, -35.5), Vector3(8.0, 6.0, -26.0)],
	["mall roof", Vector3(2.0, 17.7, -19.0), Vector3(-10.0, 2.0, 20.0)],
	["nightclub floor", Vector3(37.6, 1.7, -25.2), Vector3(33.0, 2.4, -17.0)],
]
const LARGE_PATH: Array[Vector3] = [  # along both roads, through the crossing
	Vector3(-12.0, 1.8, -36.0), Vector3(-12.0, 1.8, -6.0), Vector3(24.0, 1.8, -6.0),
	Vector3(-12.0, 1.8, -6.0), Vector3(-12.0, 1.8, 36.0),
]
const PATH_SPEED: float = 7.0  ## meters per second, about a running player
const WINDOW: Vector2i = Vector2i(1600, 900)

var _cam: Camera3D
var _vp: RID
var _out: String = "user://perf_check"
var _baseline: Dictionary = {}
var _large: bool = false


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a == "--arena=large":
			_large = true
		elif a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
		elif a.begins_with("--baseline="):
			var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(a.trim_prefix("--baseline=")))
			if parsed is Dictionary:
				_baseline = parsed as Dictionary
	DirAccess.make_dir_recursive_absolute(_out)
	get_window().size = WINDOW  # the same pixel count every run, whatever the launch flags
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	var arena: Node3D = (load(LARGE_ARENA if _large else SMALL_ARENA) as PackedScene).instantiate() as Node3D
	add_child(arena)
	for a: String in OS.get_cmdline_user_args():  # --tod=night: lamps and their shadows on
		if a.begins_with("--tod="):
			(arena.get_node(^"TimeOfDay") as ArenaTimeOfDay).use_preset(a.trim_prefix("--tod="))
	_cam = Camera3D.new()
	_cam.fov = 75.0
	add_child(_cam)
	_cam.current = true
	_vp = get_viewport().get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(_vp, true)
	var results: Array[Dictionary] = []
	for v: Array in (LARGE_VIEWS if _large else VIEWS):
		_cam.global_position = v[1] as Vector3
		_cam.look_at(v[2] as Vector3)
		for i: int in SETTLE:
			await get_tree().process_frame
		results.append(await _measure(v[0] as String, SAMPLES, Callable()))
	results.append(await _measure("street flythrough", -1, _fly))
	_report(results)
	get_tree().quit()


## Moves the camera along PATH for elapsed seconds `t`; false once the path is done.
func _fly(t: float) -> bool:
	var left: float = t * PATH_SPEED
	var path: Array[Vector3] = LARGE_PATH if _large else PATH
	for i: int in path.size() - 1:
		var a: Vector3 = path[i]
		var b: Vector3 = path[i + 1]
		var len: float = a.distance_to(b)
		if left <= len:
			_cam.global_position = a.lerp(b, left / len)
			_cam.look_at(b + (b - a).normalized() * 5.0)
			return true
		left -= len
	return false


## Measures frames: `count` of them, or while `step` (given the elapsed seconds) returns true.
func _measure(label: String, count: int, step: Callable) -> Dictionary:
	var times: Array[float] = []
	var cpu: float = 0.0
	var gpu: float = 0.0
	var calls: float = 0.0
	var prims: float = 0.0
	var start: int = Time.get_ticks_usec()
	var t0: int = start
	while true:
		if step.is_valid():
			if not step.call((Time.get_ticks_usec() - start) / 1000000.0):
				break
		elif times.size() >= count:
			break
		await get_tree().process_frame
		var t1: int = Time.get_ticks_usec()
		times.append((t1 - t0) / 1000.0)
		t0 = t1
		cpu += RenderingServer.viewport_get_measured_render_time_cpu(_vp) + RenderingServer.get_frame_setup_time_cpu()
		gpu += RenderingServer.viewport_get_measured_render_time_gpu(_vp)
		calls += RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)
		prims += RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)
	var n: float = float(maxi(times.size(), 1))
	var total: float = 0.0
	for t: float in times:
		total += t
	var sorted: Array[float] = times.duplicate()
	sorted.sort()
	var slow: int = maxi(1, int(ceil(sorted.size() * 0.01)))
	var slow_total: float = 0.0
	for i: int in slow:
		slow_total += sorted[sorted.size() - 1 - i]
	var r: Dictionary = {
		"label": label, "frames": times.size(),
		"avg_ms": total / n, "low1_ms": slow_total / slow, "max_ms": sorted.back() if not sorted.is_empty() else 0.0,
		"cpu_ms": cpu / n, "gpu_ms": gpu / n, "draw_calls": int(calls / n), "primitives": int(prims / n),
	}
	print("FRAMETIME %s: %.2f ms avg (%.0f fps), 1%% low %.0f fps, max %.2f ms, render cpu %.2f ms, gpu %.2f ms, %d draw calls, %d primitives" % [
		label, r["avg_ms"], 1000.0 / r["avg_ms"], 1000.0 / r["low1_ms"], r["max_ms"], r["cpu_ms"], r["gpu_ms"], r["draw_calls"], r["primitives"]])
	return r


func _report(results: Array[Dictionary]) -> void:
	var gpu_name: String = RenderingServer.get_video_adapter_name()
	var base: Dictionary = {}
	for b: Variant in _baseline.get("segments", []):
		base[(b as Dictionary)["label"]] = b
	var md: PackedStringArray = [
		"# Performance check: %s arena" % ("large" if _large else "small"),
		"",
		"%s, %s, %dx%d, vsync off. %s" % [Time.get_datetime_string_from_system(false, true), gpu_name,
			DisplayServer.window_get_size().x, DisplayServer.window_get_size().y,
			("Compared with the baseline from %s (%s)." % [_baseline.get("when", "?"), _baseline.get("gpu", "?")]) if not base.is_empty() else "No baseline."],
		"",
		"| Segment | Avg ms (fps) | 1% low fps | Max ms | CPU ms | GPU ms | Draw calls | vs baseline |",
		"|---|---|---|---|---|---|---|---|",
	]
	var flagged: int = 0
	for r: Dictionary in results:
		var cmp: String = "-"
		if base.has(r["label"]):
			var b: Dictionary = base[r["label"]]
			var d_avg: float = float(r["avg_ms"]) / float(b["avg_ms"]) - 1.0
			var d_low: float = float(r["low1_ms"]) / float(b["low1_ms"]) - 1.0
			cmp = "avg %+.0f%%, 1%% low %+.0f%%" % [d_avg * 100.0, d_low * 100.0]
			if d_avg > SLOWER_FLAG or d_low > LOW_FLAG:
				cmp = "**SLOWER** " + cmp
				flagged += 1
				print("FRAMETIME SLOWER %s: %s" % [r["label"], cmp])
		md.append("| %s | %.2f (%.0f) | %.0f | %.2f | %.2f | %.2f | %d | %s |" % [r["label"], r["avg_ms"],
			1000.0 / float(r["avg_ms"]), 1000.0 / float(r["low1_ms"]), r["max_ms"], r["cpu_ms"], r["gpu_ms"], r["draw_calls"], cmp])
	if not base.is_empty():
		md.append("")
		md.append("%d segment(s) slower than the baseline (more than %.0f%% in average frame time or %.0f%% in 1%% low)." % [flagged, SLOWER_FLAG * 100.0, LOW_FLAG * 100.0])
	var f: FileAccess = FileAccess.open(_out + "/perf_report.md", FileAccess.WRITE)
	f.store_string("\n".join(md) + "\n")
	f.close()
	var j: FileAccess = FileAccess.open(_out + "/perf.json", FileAccess.WRITE)
	j.store_string(JSON.stringify({"when": Time.get_datetime_string_from_system(false, true), "gpu": gpu_name, "segments": results}, "\t"))
	j.close()
	print("FRAMETIME done (%s): %s/perf_report.md, %d slower" % [gpu_name, _out, flagged])
