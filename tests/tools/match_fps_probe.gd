extends Node
## What a whole ten-player match costs a player, as it is really played: the headless server process
## and the owner's game (Main, as the game runs), over ENet on this PC, at 1920x1080 with vsync off.
## The other nine are the lobby's bots, so the branch needs them (PR 80); without them you run alone.
## Your player runs a loop of the small map's streets, jumps, and fires bursts. Needs a real GPU.
## The toggles can also be a setting (video.ssao=0) or a part of the environment (env.fog_enabled).
##   tests/tools/run_match_fps.sh [--tod=day|night] [--preset=0|1|2] [--mode=ffa|tag] [--map=small|medium|large]
##       [--size=2560x1440] [--seconds=60] [--bots=9] [--still] [--ab=<toggle>,...] [--out=<file.json>] [--plain]
## --plain leaves out the render times: reading them makes a separate render thread wait every frame.
## The server prints what its ticks cost. LAG_MS=75 puts that much lag each way (2% loss) on your game.
## GUESTS=4 (run_match_fps.sh) joins four more players, each with that lag, in place of bots; all games
## then run headless, and only the server's numbers count.
## Prints "MATCHFPS" lines: the frame times, what netfox, the GPU and the renderer's own CPU work take
## of them, draw calls and the slowest frames. --ab turns each named part off and on again every
## AB_S seconds in the same match and reports both halves: what that part costs (see _toggle).
## --still keeps your player standing at the street's middle (for comparing two commits).

const MAIN_SCENE: PackedScene = preload("res://ui/main/main.tscn")
const LOOP: Array[Vector3] = [
	Vector3(0.0, 0.0, 0.0), Vector3(10.0, 0.0, 14.0), Vector3(-6.0, 0.0, 30.0), Vector3(-20.0, 0.0, 20.0),
	Vector3(-25.0, 0.0, -12.0), Vector3(-10.0, 0.0, -4.0),
]
const AB_S: float = 2.0
const AB_ROUNDS: int = 6  ## off and on, this many times each
const AB_SETTLE_S: float = 0.25  ## after a switch, before its frames count

var _opts: Dictionary[String, String] = {}
var _main: Main
var _server: bool = false
var _frames: Array[PackedFloat32Array] = []  ## [s, ms, netfox ms, gpu ms, render cpu ms, draw calls, ticks, physics ms]
var _recording: bool = false
var _last_us: int = 0
var _loop_us: int = 0
var _netfox_us: int = 0
var _ticks: int = 0
var _leg: int = 0
var _leg_s: float = 0.0
var _clock: float = 0.0
var _deaths: int = 0
var _first_us: int = 0
var _span_us: int = 0
var _spans: int = 0


class Last extends Node:
	var run: Callable

	func _process(_delta: float) -> void:
		run.call()


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--"):
			_opts[a.get_slice("=", 0).trim_prefix("--")] = a.substr(a.find("=") + 1) if a.contains("=") else "1"
	_server = _opts.has("server")
	process_priority = -1000000  # first, and Last last: the scripts' _process between them
	var last := Last.new()
	last.process_priority = 1000000
	last.run = func() -> void:
		if _recording:
			_span_us += Time.get_ticks_usec() - _first_us
			_spans += 1
	add_child(last)
	var seconds: float = float(_opts.get("seconds", "60"))
	var toggles: PackedStringArray = _opts.get("ab", "").split(",", false)
	get_tree().create_timer(90.0 + maxf(seconds, 0.0) + toggles.size() * AB_S * AB_ROUNDS * 2.0).timeout.connect(_quit.bind("timed out"))
	_main = MAIN_SCENE.instantiate() as Main
	get_tree().root.add_child.call_deferred(_main)
	await _main.ready
	if _server:
		await _serve(seconds)
		return
	GameSettings.reset()  # in memory only
	VideoQuality.use_preset(int(_opts.get("preset", "1")))
	GameSettings.vsync = false
	GameSettings.max_fps = int(_opts.get("fps", "0"))
	GameSettings.apply_video()
	var size: PackedStringArray = _opts.get("size", "1920x1080").split("x")
	get_tree().root.size = Vector2i(int(size[0]), int(size[1]))
	if _opts.has("guest"):  # one more player: runs the same loop until the server is gone
		_leg = int(_opts["guest"]) % LOOP.size()
		_clock = float(_opts["guest"]) * 0.7
		NetworkTime.before_tick.connect(_before_tick)
		await _until(func() -> bool: return _me() != null, 90.0)
		await _until(func() -> bool: return _me() == null, 300.0)
		return _quit("")
	if not await _until(func() -> bool: return Lobby.owner_id > 1 and Lobby.has_controls(), 30.0):
		return _quit("never became the lobby's owner")
	Lobby.set_mode(_opts.get("mode", "ffa"))
	Lobby.set_map(_opts.get("map", "small"))
	Lobby.set_time_of_day(_opts.get("tod", "day"))
	Lobby.set_tod_cycle(false)
	Lobby.set_kill_target(Lobby.KILL_TARGET_MAX)  # it must not end before the last measurement
	Lobby.set_time_limit(0)
	var guests: int = int(_opts.get("guests", "0"))
	if not await _until(func() -> bool: return Lobby.roster.size() >= guests + 1, 40.0):
		return _quit("only %d of %d players came" % [Lobby.roster.size(), guests + 1])
	var bots: int = int(_opts.get("bots", "9"))
	if Lobby.has_method(&"set_bot_fill"):
		Lobby.call(&"set_bot_fill", bots + 1 if bots > 0 else 0)
		await _until(func() -> bool: return Lobby.roster.size() == bots + 1, 5.0)
	await _wait(0.5)
	Lobby.start_match()
	if not await _until(func() -> bool: return _me() != null and not _main.loading_shown(), 60.0):
		return _quit("the match never started (phase %d, map %s, my player %s, loading %s)" % [
				Lobby.phase, _main.get_node_or_null(^"Match") != null, _me() != null, _main.loading_shown()])
	var vp: Viewport = get_viewport()
	RenderingServer.viewport_set_measure_render_time(vp.get_viewport_rid(), not _opts.has("plain"))
	NetworkTime.before_tick_loop.connect(func() -> void: _loop_us = Time.get_ticks_usec())
	NetworkTime.after_tick_loop.connect(func() -> void: _netfox_us += Time.get_ticks_usec() - _loop_us)
	NetworkTime.before_tick.connect(_before_tick)
	var combat: Combat = _main.get_node(^"Match/Combat") as Combat
	combat.died.connect(func(_info: Dictionary) -> void: _deaths += 1)
	await _wait(8.0)  # the countdown, and the first effects' shaders
	print("MATCHFPS %s, %s, preset %s, %s on %s, %s, %d players" % [RenderingServer.get_video_adapter_name(),
			get_tree().root.size, VideoQuality.PRESETS[VideoQuality.preset_of()],
			_opts.get("mode", "ffa"), _opts.get("map", "small"), Lobby.settings.get("tod"), Lobby.roster.size()])
	print("MATCHFPS triangles %d k, of them shadows %d k" % [
			RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000,
			vp.get_render_info(Viewport.RENDER_INFO_TYPE_SHADOW, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME) / 1000])
	if seconds > 0.0:
		_tell_profiler("start")
		await _record(seconds)
		_tell_profiler("stop")
		_report("match", _frames)
		if _opts.has("out"):
			var f: FileAccess = FileAccess.open(_opts["out"], FileAccess.WRITE)
			f.store_string(JSON.stringify(_frames.map(func(r: PackedFloat32Array) -> Array: return Array(r))))
			f.close()
	for t: String in toggles:
		if t.begins_with("switch="):  # switch=0: to that preset in the middle of the match, as a player does
			await _record(2.0)
			_report("before the switch", _frames)
			_recording = true
			_frames = []
			VideoQuality.use_preset(int(t.get_slice("=", 1)))
			GameSettings.apply_video()
			await _wait(6.0)
			_recording = false
			_report("switched to " + VideoQuality.PRESETS[int(t.get_slice("=", 1))], _frames)
			continue
		if t.begins_with("set-"):  # set-<toggle>: off from here on
			_toggle(t.trim_prefix("set-"), false)
		else:
			await _compare(t)
	_quit("")


## The server's side: what its ticks cost, from the same match. It ends when the game leaves.
func _serve(seconds: float) -> void:
	if not await _until(func() -> bool: return _main.get_node_or_null(^"Match") != null, 60.0):
		return
	var loops: PackedFloat32Array = []
	NetworkTime.before_tick_loop.connect(func() -> void: _loop_us = Time.get_ticks_usec())
	NetworkTime.after_tick_loop.connect(func() -> void:
		if _recording:
			loops.append((Time.get_ticks_usec() - _loop_us) / 1000.0))
	var played: Array[int] = [0]  # ticks simulated, the ones played again for late input too
	NetworkRollback.on_process_tick.connect(func(_tick: int) -> void: played[0] += int(_recording))
	await _wait(10.0)
	var from: int = NetworkTime.tick
	var from_us: int = Time.get_ticks_usec()
	_span_us = 0
	_spans = 0
	_recording = true
	_tell_profiler("start")
	await _wait(maxf(seconds - 4.0, 5.0))
	_tell_profiler("stop")
	_recording = false
	var ticks: int = maxi(NetworkTime.tick - from, 1)
	var wall: float = (Time.get_ticks_usec() - from_us) / 1000000.0
	print("MATCHFPS server kept up: %.1f of %d ticks a second, in %.0f updates a second, %d players and %d bots" % [
			ticks / wall, NetworkTime.tickrate, _spans / wall, multiplayer.get_peers().size(), Lobby.roster.size() - multiplayer.get_peers().size()])
	var sum: float = 0.0
	for ms: float in loops:
		sum += ms
	loops.sort()
	print("MATCHFPS server: %.2f ms a tick (%.2f allowed), tick loops median %.2f, 99%% %.2f, max %.1f | scripts %.2f ms a frame, %.2f ms a tick, %d frames, each tick played %.1f times" % [
			sum / ticks, 1000.0 / NetworkTime.tickrate, loops[loops.size() / 2], loops[int(loops.size() * 0.99)], loops[-1],
			_span_us / 1000.0 / maxi(_spans, 1), _span_us / 1000.0 / ticks, _spans, played[0] / float(ticks)])


## tests/tools/profile_listener.gd, when the run has one.
func _tell_profiler(what: String) -> void:
	if EngineDebugger.is_active():
		EngineDebugger.send_message("matchfps:" + what, [])


func _quit(problem: String) -> void:
	if not _server:
		print("MATCHFPS DONE" if problem == "" else "MATCHFPS FAIL: " + problem)
	get_tree().quit(0 if problem == "" else 1)


func _me() -> Player:
	var m: NetTestMap = _main.get_node_or_null(^"Match") as NetTestMap
	return m.local_player() if m != null and m.is_inside_tree() else null


## On the render thread, once a frame is really drawn.
func _on_drawn() -> void:
	if _recording:
		_drawn += 1


# ---- Your player

func _process(delta: float) -> void:
	var now: int = Time.get_ticks_usec()
	_first_us = now
	if _recording and not _server:
		var vp: RID = get_viewport().get_viewport_rid()
		_frames.append(PackedFloat32Array([now / 1000000.0, (now - _last_us) / 1000.0, _netfox_us / 1000.0,
				0.0 if _opts.has("plain") else RenderingServer.viewport_get_measured_render_time_gpu(vp),
				0.0 if _opts.has("plain") else RenderingServer.viewport_get_measured_render_time_cpu(vp) + RenderingServer.get_frame_setup_time_cpu(),
				0 if _opts.has("plain") else RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), _ticks]))
	_last_us = now
	RenderingServer.request_frame_drawn_callback(_on_drawn)
	_netfox_us = 0
	_ticks = 0
	if _server:
		return
	var p: Player = _me()
	if p == null:
		return
	_clock += delta
	_leg_s += delta
	var to: Vector3 = LOOP[_leg] - p.global_position
	to.y = 0.0
	if to.length() < 2.0 or _leg_s > 6.0:  # there, or stuck
		_leg = (_leg + 1) % LOOP.size()
		_leg_s = 0.0
	var want: float = atan2(-to.x, -to.z)
	p.input.yaw = lerp_angle(p.input.yaw, want, 1.0 - exp(-6.0 * delta))
	p.input.pitch = -0.04


func _before_tick(_delta: float, _tick: int) -> void:
	_ticks += 1
	var p: Player = _me()
	if p == null:
		return
	var i: PlayerInput = p.input  # after its own gather (it connected first)
	i.move = Vector2.ZERO if _opts.has("still") else Vector2(0.0, -1.0)
	i.fire_held = fmod(_clock, 3.0) < 0.8
	i.fire_pressed = i.fire_held
	i.jump_pressed = fmod(_clock, 2.2) < 0.01 and not _opts.has("still")
	i.reload_pressed = fmod(_clock, 9.0) < 0.01


# ---- Measuring

func _record(seconds: float) -> void:
	_frames = []
	_drawn = 0
	_recording = true
	await _wait(seconds)
	_recording = false


func _compare(what: String) -> void:
	var off: Array[PackedFloat32Array] = []
	var on: Array[PackedFloat32Array] = []
	for i: int in AB_ROUNDS:
		for state: bool in [false, true]:
			_toggle(what, state)
			await _wait(AB_SETTLE_S)
			await _record(AB_S - AB_SETTLE_S)
			(on if state else off).append_array(_frames)
	_toggle(what, false)
	await _wait(0.3)
	print("MATCHFPS   triangles with it off: %d k" % (RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000))
	_toggle(what, true)
	_report("%s on " % what, on)
	_report("%s off" % what, off)
	print("MATCHFPS   => %s costs %.2f ms a frame" % [what, _mean(on, 1) - _mean(off, 1)])


## One part of the game, off or on: "<node pattern>:hide" hides every node of that class or name,
## "<pattern>:stop" stops its scripts (both without the colon part), "shadows" the lamps' shadows.
func _toggle(what: String, on: bool) -> void:
	var m: Node = _main.get_node(^"Match")
	if what == "shadows" or what == "lamps" or what == "sun_shadow":
		for l: Node in m.find_children("*", "Light3D", true, false):
			if (l is DirectionalLight3D) != (what == "sun_shadow"):
				continue
			if not l.has_meta(&"had"):
				l.set_meta(&"had", [(l as Light3D).shadow_enabled, (l as Light3D).visible])
			if what == "lamps":
				(l as Light3D).visible = on and l.get_meta(&"had")[1]
			else:
				(l as Light3D).shadow_enabled = on and l.get_meta(&"had")[0]
		return
	if what.begins_with("video."):  # video.ssao=0: that setting, against the preset's
		var key: StringName = what.get_slice(".", 1).get_slice("=", 0)
		if not has_meta(key):
			set_meta(key, GameSettings.value(key))
		GameSettings.set_value(key, get_meta(key) if on else type_convert(what.get_slice("=", 1), typeof(get_meta(key))))
		GameSettings.apply_video()
		return
	if what.begins_with("shader."):  # shader.city_wall: that shader, against its plain texture or color
		_plain_shader(what.get_slice(".", 1), on)
		return
	if what.begins_with("lod="):  # lod=4: simpler far models from this many pixels of error (the game: 1)
		get_tree().root.mesh_lod_threshold = 1.0 if on else float(what.get_slice("=", 1))
		return
	if what.begins_with("shadow_lod="):  # still models cast from a simpler copy (that lod_bias), against themselves
		_shadow_copies(float(what.get_slice("=", 1)), on)
		return
	if what == "savings":  # shadow_lod=0.02 and ssao_full together
		_toggle("shadow_lod=0.02", on)
		_toggle("ssao_full", on)
		return
	if what == "ssao_full":  # ambient occlusion worked out at the full size, against half the size
		RenderingServer.environment_set_ssao_quality(RenderingServer.ENV_SSAO_QUALITY_HIGH, not on, 0.5, 2, 50.0, 300.0)
		return
	if what.begins_with("env."):  # env.fog_enabled: that part of the environment
		var prop: StringName = what.get_slice(".", 1)
		for w: Node in _main.find_children("*", "WorldEnvironment", true, false):
			var e: Environment = (w as WorldEnvironment).environment
			if e != null and not w.has_meta(prop):
				w.set_meta(prop, e.get(prop))
			if e != null:
				e.set(prop, w.get_meta(prop) if on else type_convert(0, typeof(w.get_meta(prop))))
		return
	if what.begins_with("atlas"):  # atlas3333: the lamps' shadow texture cut up this way, against the game's own
		for q: int in 4:
			if not has_meta("q%d" % q):
				set_meta("q%d" % q, get_tree().root.get_positional_shadow_atlas_quadrant_subdiv(q))
			get_tree().root.set_positional_shadow_atlas_quadrant_subdiv(q, (get_meta("q%d" % q) as int if on else int(what[5 + q])) as Viewport.PositionalShadowAtlasQuadrantSubdiv)
		return
	if what.begins_with("sun_splits="):  # the sun's shadow in fewer steps (4, 2 or 1)
		var modes: Dictionary[String, int] = {"1": 0, "2": 1, "4": 2}
		for l: Node in m.find_children("*", "DirectionalLight3D", true, false):
			if not l.has_meta(&"splits"):
				l.set_meta(&"splits", (l as DirectionalLight3D).directional_shadow_mode)
			(l as DirectionalLight3D).directional_shadow_mode = (l.get_meta(&"splits") if on else modes[what.get_slice("=", 1)]) as DirectionalLight3D.ShadowMode
		return
	var pattern: String = what.get_slice(":", 0)
	var how: String = what.get_slice(":", 1) if what.contains(":") else "both"
	var found: Array[Node] = []
	for n: Node in _main.find_children("*", "", true, false):
		var s: Script = n.get_script() as Script
		if n.name.match(pattern) or (s != null and s.get_global_name() == StringName(pattern)) or n.is_class(pattern):
			found.append(n)
	for n: Node in found:
		if how != "hide":
			n.process_mode = Node.PROCESS_MODE_INHERIT if on else Node.PROCESS_MODE_DISABLED
		if how != "stop" and &"visible" in n:
			n.set(&"visible", on)
	if found.is_empty():
		print("MATCHFPS   nothing is called ", pattern)


var _casters: Array[MeshInstance3D] = []
var _copies: Array[MeshInstance3D] = []


func _shadow_copies(bias: float, on: bool) -> void:
	if _casters.is_empty():
		for n: Node in _main.get_node(^"Match").find_children("*", "MeshInstance3D", true, false):
			var mi := n as MeshInstance3D
			if mi.skin != null or mi.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_ON or mi.find_parent("Players") != null:
				continue
			var c := MeshInstance3D.new()
			c.mesh = mi.mesh
			c.layers = mi.layers
			c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			mi.add_child(c)
			_casters.append(mi)
			_copies.append(c)
		print("MATCHFPS   shadow copies: %d" % _copies.size())
	for i: int in _casters.size():
		_casters[i].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if on else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_copies[i].visible = not on
		_copies[i].lod_bias = bias


var _swapped: Dictionary[ShaderMaterial, Shader] = {}


## Every material of the map that uses the shader of this file name.
func _plain_shader(file: String, on: bool) -> void:
	var first: bool = not has_meta("shader_" + file)
	if first:
		set_meta("shader_" + file, true)
		var plain := Shader.new()
		plain.code = "shader_type spatial; uniform sampler2D texture_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_enable; varying vec3 w; void vertex() { w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; } void fragment() { ALBEDO = texture(texture_albedo, w.xz * 0.5 + w.yy * 0.5).rgb * 0.5; ROUGHNESS = 0.95; }"
		set_meta("plain_" + file, plain)
		for n: Node in _main.find_children("*", "MeshInstance3D", true, false):
			var mi := n as MeshInstance3D
			for i: int in mi.get_surface_override_material_count():
				var sm := mi.get_active_material(i) as ShaderMaterial
				if sm != null and sm.shader != null and sm.shader.resource_path.get_file().get_basename() == file:
					_swapped[sm] = sm.shader
		print("MATCHFPS   %s: %d materials" % [file, _swapped.size()])
	for sm: ShaderMaterial in _swapped:
		if _swapped[sm].resource_path.get_file().get_basename() == file:
			sm.shader = _swapped[sm] if on else get_meta("plain_" + file) as Shader


var _drawn: int = 0  ## frames the renderer finished since recording began


func _report(title: String, rows: Array[PackedFloat32Array]) -> void:
	if rows.is_empty():
		return
	if title == "match":
		print("MATCHFPS drawn: the renderer finished %d of the game's %d frames" % [_drawn, rows.size()])
	var ms: PackedFloat32Array = []
	for r: PackedFloat32Array in rows:
		ms.append(r[1])
	ms.sort()
	var n: int = ms.size()
	var slow: int = maxi(1, n / 100)
	var low: float = 0.0
	for i: int in slow:
		low += ms[n - 1 - i] / slow
	print("MATCHFPS %s: %.2f ms avg (%.0f fps), median %.2f, 1%% low %.0f fps, max %.1f | netfox %.2f, gpu %.2f, render cpu %.2f, %d calls, %.2f ticks | %.1f%% over 8.3 ms, %d of %d over 16.7 | %d deaths" % [
			title, _mean(rows, 1), 1000.0 / _mean(rows, 1), ms[n / 2], 1000.0 / low, ms[n - 1], _mean(rows, 2), _mean(rows, 3),
			_mean(rows, 4), _mean(rows, 5), _mean(rows, 6), 100.0 * _over(ms, 8.33) / n, _over(ms, 16.67), n, _deaths])


func _over(ms: PackedFloat32Array, limit: float) -> int:
	return ms.size() - ms.bsearch(limit)


func _mean(rows: Array[PackedFloat32Array], k: int) -> float:
	var sum: float = 0.0
	for r: PackedFloat32Array in rows:
		sum += r[k]
	return sum / maxi(rows.size(), 1)


func _until(ok: Callable, seconds: float) -> bool:
	var end: int = Time.get_ticks_msec() + int(seconds * 1000.0)
	while not ok.call():
		if Time.get_ticks_msec() > end:
			return false
		await get_tree().process_frame
	return true


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout
