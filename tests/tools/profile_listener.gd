extends SceneTree
## Stands in for the editor's profilers, for tests/tools/run_match_fps.sh (PROFILE=1): the game
## connects to it (--remote-debug), and between the probe's "matchfps:start" and "matchfps:stop" it
## adds up what each script function and each of the renderer's steps cost. The profiler slows the
## game's scripts by about half, so use it to rank, and the probe's own numbers to compare.
##   <godot> --headless --path . --script res://tests/tools/profile_listener.gd -- --port=6010 [--native] [--top=45]

var _tcp := TCPServer.new()
var _peer: PacketPeerStream
var _main_thread: int = 0
var _on: bool = false
var _native: bool = false
var _top: int = 45
var _names: Dictionary[int, String] = {}
var _funcs: Dictionary[int, PackedFloat64Array] = {}  ## id -> [calls, self s, total s, worst frame's self s]
var _frames: int = 0
var _sums: PackedFloat64Array = [0.0, 0.0, 0.0, 0.0, 0.0]  ## frame, process, physics, physics frame, script
var _servers: Dictionary[String, float] = {}
var _areas: Dictionary[String, Vector2] = {}  ## renderer step -> CPU and GPU ms, added up
var _visual_frames: int = 0
var _slow: Array[Array] = []


func _initialize() -> void:
	var port: int = 6010
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--port="):
			port = a.substr(7).to_int()
		elif a == "--native":
			_native = true
		elif a.begins_with("--top="):
			_top = a.substr(6).to_int()
	if _tcp.listen(port, "127.0.0.1") != OK:
		print("PROFILE FAIL: port %d is taken" % port)
		quit(1)


func _process(_delta: float) -> bool:
	if _peer == null:
		if _tcp.is_connection_available():
			_peer = PacketPeerStream.new()
			_peer.input_buffer_max_size = 1 << 25
			_peer.stream_peer = _tcp.take_connection()
		return false
	var tcp := _peer.stream_peer as StreamPeerTCP
	tcp.poll()
	while _peer.get_available_packet_count() > 0:
		var m: Variant = _peer.get_var()
		if m is Array and (m as Array).size() == 3:
			_take(str(m[0]), int(m[1]), m[2] as Array)
	if tcp.get_status() != StreamPeerTCP.STATUS_CONNECTED:
		_report()
		return true
	return false


func _send(what: String, data: Array) -> void:
	_peer.put_var([what, _main_thread, data])


func _take(what: String, thread: int, data: Array) -> void:
	match what:
		"set_pid":
			_main_thread = thread
		"debug_enter":
			print("PROFILE the game stopped: ", data)
			_peer.put_var(["continue", thread, []])
		"matchfps:start":
			_on = true
			_send("profiler:servers", [true, [512, _native]])
			_send("profiler:visual", [true])
		"matchfps:stop":
			_on = false
			_send("profiler:servers", [false])
			_send("profiler:visual", [false])
		"servers:function_signature":
			_names[int(data[1])] = str(data[0])
		"servers:profile_frame":
			if _on:
				_add_frame(data)
		"visual:profile_frame":
			if _on:
				_add_visual(data)


func _add_frame(d: Array) -> void:
	_frames += 1
	for i: int in 5:
		_sums[i] += float(d[1 + i])
	var at: int = 6
	var servers: int = int(d[at])
	at += 1
	for s: int in servers:
		var server: String = str(d[at])
		var n: int = int(d[at + 1])
		at += 2
		for i: int in range(0, n, 2):
			var key: String = "%s/%s" % [server, d[at + i]]
			_servers[key] = _servers.get(key, 0.0) + float(d[at + i + 1])
		at += n
	var count: int = int(d[at])
	at += 1
	var tops: Array[Array] = []
	for i: int in range(at, at + count, 5):
		var id: int = int(d[i])
		var f: PackedFloat64Array = _funcs.get(id, PackedFloat64Array([0.0, 0.0, 0.0, 0.0]))
		f[0] += float(d[i + 1])
		f[1] += float(d[i + 2])
		f[2] += float(d[i + 3])
		f[3] = maxf(f[3], float(d[i + 2]))
		_funcs[id] = f
		tops.append([float(d[i + 2]), id])
	tops.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
	_slow.append([float(d[2]) + float(d[3]), float(d[5]), tops.slice(0, 6)])
	_slow.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
	_slow.resize(mini(_slow.size(), 12))


func _add_visual(d: Array) -> void:
	_visual_frames += 1
	var names: Array[String] = []
	var cpu: PackedFloat64Array = []
	var gpu: PackedFloat64Array = []
	for i: int in range(2, d.size() - 2, 3):  # [frame, count, name, cpu ms since the start, gpu ms, ...]
		names.append(str(d[i]))
		cpu.append(float(d[i + 1]))
		gpu.append(float(d[i + 2]))
	for i: int in names.size() - 1:
		var key: String = names[i]
		_areas[key] = _areas.get(key, Vector2.ZERO) + Vector2(cpu[i + 1] - cpu[i], gpu[i + 1] - gpu[i])


func _short(id: int) -> String:
	return _names.get(id, str(id)).replace("res://", "")


func _report() -> void:
	if _frames == 0:
		print("PROFILE nothing was recorded")
		return
	print("PROFILE %d frames; ms a frame: frame %.2f, process %.2f, physics %.2f, scripts %.2f" % [_frames,
			_sums[0] * 1000.0 / _frames, _sums[1] * 1000.0 / _frames, _sums[2] * 1000.0 / _frames, _sums[4] * 1000.0 / _frames])
	for by: int in [1, 2]:
		print("PROFILE functions by %s time: ms a frame self | total | calls a frame | worst self" % ["", "self", "total"][by])
		var ids: Array = _funcs.keys()
		ids.sort_custom(func(a: int, b: int) -> bool: return _funcs[a][by] > _funcs[b][by])
		for id: int in ids.slice(0, _top):
			var f: PackedFloat64Array = _funcs[id]
			print("  %7.3f | %7.3f | %7.1f | %6.2f  %s" % [f[1] * 1000.0 / _frames, f[2] * 1000.0 / _frames, f[0] / _frames, f[3] * 1000.0, _short(id)])
	print("PROFILE servers, ms a frame")
	for key: String in _servers:
		if _servers[key] * 1000.0 / _frames > 0.01:
			print("  %7.3f  %s" % [_servers[key] * 1000.0 / _frames, key])
	print("PROFILE renderer steps: CPU ms | GPU ms a frame")
	var areas: Array = _areas.keys()
	areas.sort_custom(func(a: String, b: String) -> bool: return _areas[a].x + _areas[a].y > _areas[b].x + _areas[b].y)
	for key: String in areas.slice(0, 24):
		print("  %6.3f | %6.3f  %s" % [_areas[key].x / _visual_frames, _areas[key].y / _visual_frames, key])
	print("PROFILE slowest frames (process + physics)")
	for s: Array in _slow:
		var text: PackedStringArray = []
		for t: Array in s[2]:
			text.append("%s %.1f" % [_short(t[1]).get_slice("::", 2), t[0] * 1000.0])
		print("  %.1f ms, scripts %.1f: %s" % [s[0] * 1000.0, s[1] * 1000.0, ", ".join(text)])
