extends Node
## What many deaths at once cost, in the real game at 1920x1080 with vsync off (a real GPU: run it on
## the PC). Training on the small map with nine more players in front of you; all of them are killed in
## the same frame, once with each weapon's death, and every frame is timed: just before (the baseline),
## at the kill, while the bodies fall, when they burst (Ragdolls.LIFE) and after.
##   tools/run_background.sh res://tests/tools/death_fps_probe.tscn -- [--rounds=red,red,censored]
##       [--preset=1] [--deaths=9] [--only=gl,sniper] [--off=bodies,drops,stains,step,shadows] [--tod=night] [--out=<file.json>] [--shots=<dir>]
## The first round meets every effect for the first time (shaders too, with an empty user folder: start it
## with APPDATA set to one, which also leaves your own settings alone). --off leaves a part out, to see
## what it costs: the bodies' physics, the drops, the stains, the flying pieces' shadows, or all of Gore's own step.
## Prints one "DEATHFPS" line per weapon and phase, and the slowest frames of each death.

const MAIN_SCENE: PackedScene = preload("res://ui/main/main.tscn")
const STREET: Vector3 = Vector3(0.0, 0.1, 0.0)
const AHEAD: Vector3 = Vector3(0.5812, 0.0, 0.8137)
const GUN: Dictionary = {"weapon": "ar", "active": "grapple", "passive": "blastshield"}
## name -> [weapon, a head hit]
const DEATHS: Dictionary[String, Array] = {
	"sniper_head": ["sniper", true], "sniper_body": ["sniper", false], "shotgun": ["shotgun", false],
	"gl": ["gl", false], "ar": ["ar", false], "bat": ["bat", false],
}
## [name, from (s after the kill), to]
const PHASES: Array[Array] = [["before", -2.0, 0.0], ["kill", 0.0, 0.5], ["fall", 0.5, 2.4], ["burst", 2.4, 3.2], ["after", 3.2, 6.0]]

var _opts: Dictionary[String, String] = {}
var _main: Main
var _combat: Combat
var _ids: Array[int] = []
var _rows: Array[Dictionary] = []
var _yaw: float = atan2(-AHEAD.x, -AHEAD.z)


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--") and a.contains("="):
			_opts[a.get_slice("=", 0).trim_prefix("--")] = a.get_slice("=", 1)
	get_tree().create_timer(560.0).timeout.connect(func() -> void:
		print("DEATHFPS FAIL: timed out")
		get_tree().quit(1))
	_main = MAIN_SCENE.instantiate() as Main
	get_tree().root.add_child.call_deferred(_main)
	await _main.ready
	GameSettings.reset()  # in memory only
	VideoQuality.use_preset(int(_opts.get("preset", "1")))
	GameSettings.vsync = false
	GameSettings.apply_video()
	get_tree().root.size = Vector2i(1920, 1080)
	await _wait(1.0)
	_main.host_training()
	await _wait(1.0)
	Lobby.settings["time_of_day"] = _opts.get("tod", "day")
	Lobby.req_loadout.rpc(GUN["weapon"], GUN["active"], GUN["passive"])
	await _wait(0.3)
	Lobby.start_match()
	while _main.get_node_or_null(^"Match/Players/1") == null or _main.loading_shown():
		await get_tree().process_frame
	_combat = _main.get_node(^"Match/Combat") as Combat
	await _wait(1.0)
	for d: TrainingDummy in (_main.find_children("*", "TrainingMatch", true, false)[0] as TrainingMatch).dummies():
		d.global_position.y -= 50.0  # out of the way
	var game: Node = _main.get_node(^"Match")
	for i: int in int(_opts.get("deaths", "9")):
		var data: Dictionary = game.call("_spawn_data", i + 2)
		data["weapon"] = "ar"
		data["pos"] = _spot(i)
		(game.get("_spawner") as MultiplayerSpawner).spawn(data)
		_ids.append(i + 2)
	_respawn(1, STREET + Vector3.UP * 0.1)
	await _wait(4.0)
	var off: PackedStringArray = _opts.get("off", "").split(",", false)
	var gore: Gore = _combat.ragdolls.gore
	if "drops" in off:
		gore.max_drops = 0
	if "stains" in off:
		gore.max_splats = 1
	if "step" in off:
		gore.set_physics_process(false)
	var vp: Viewport = get_viewport()
	RenderingServer.viewport_set_measure_render_time(vp.get_viewport_rid(), true)
	print("DEATHFPS %s, %s, %s, preset %s, %d deaths at once, off: %s" % [RenderingServer.get_video_adapter_name(),
			RenderingServer.get_current_rendering_driver_name(), vp.get_texture().get_image().get_size(),
			VideoQuality.PRESETS[VideoQuality.preset_of()], _ids.size(), off])
	var n: int = 0
	for how: String in _opts.get("rounds", "red,red,censored").split(","):
		n += 1
		GameSettings.censor_blood = how == "censored"
		for death: String in DEATHS:
			if not _opts.has("only") or death in _opts["only"].split(","):
				await _measure("%d %s" % [n, how], death, "bodies" in off)
	if _opts.has("out"):
		var f: FileAccess = FileAccess.open(_opts["out"], FileAccess.WRITE)
		f.store_string(JSON.stringify(_rows))
		f.close()
	print("DEATHFPS DONE")
	get_tree().quit()


func _process(_delta: float) -> void:
	var p: Player = _combat.player_of(1) if _combat != null else null
	if p != null:
		p.input.yaw = _yaw
		p.input.pitch = -0.06


## In two rows, 4.5 and 6.5 m ahead.
func _spot(i: int) -> Vector3:
	var side: Vector3 = AHEAD.cross(Vector3.UP)
	return STREET + AHEAD * (4.5 + 2.0 * (i % 2)) + side * (i - (_ids.size() if _ids.size() > 8 else 8) * 0.5) * 0.9


func _respawn(id: int, at: Vector3) -> void:
	_combat._dead.erase(id)
	_combat._hp[id] = 100.0
	_combat._ev_respawned(id, at, NetworkTime.tick + 4, 100.0, "fps%d" % randi(), true, GUN)


func _measure(round_: String, death: String, no_bodies: bool) -> void:
	var gore: Gore = _combat.ragdolls.gore
	for p: Gore.Piece in gore._pieces:
		p.node.queue_free()
	gore._pieces.clear()
	gore._drops.clear()
	for s: Array in gore._splats:
		(s[0] as Decal).queue_free()
	gore._splats.clear()
	for i: int in _ids.size():
		_respawn(_ids[i], _spot(i))
		_combat.player_of(_ids[i]).visible = true
	await _wait(1.2)
	var vp: RID = get_viewport().get_viewport_rid()
	var frames: Array[Array] = []  # [s after the kill, ms, gpu ms, render cpu ms, draw calls, pipelines]
	var start: int = Time.get_ticks_usec()
	var t0: int = start
	var killed: bool = false
	var kill_ms: float = 0.0
	var peak: Array[int] = [0, 0, 0]
	var shots: Array[float] = [-0.5, 0.15, 1.5, 2.6, 4.0]
	while true:
		await get_tree().process_frame
		var t1: int = Time.get_ticks_usec()
		var t: float = (t1 - start) / 1000000.0 - 2.0
		frames.append([t, (t1 - t0) / 1000.0, RenderingServer.viewport_get_measured_render_time_gpu(vp),
				RenderingServer.viewport_get_measured_render_time_cpu(vp) + RenderingServer.get_frame_setup_time_cpu(),
				RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), _pipelines()])
		t0 = t1
		if _opts.get("off", "").contains("shadows"):
			for p: Gore.Piece in gore._pieces:
				for m: Node in p.node.find_children("*", "MeshInstance3D", true, false):
					(m as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		peak = [maxi(peak[0], gore.piece_count()), maxi(peak[1], gore.drop_count()), maxi(peak[2], gore.splat_count())]
		if t >= 0.0 and not killed:
			killed = true
			var k0: int = Time.get_ticks_usec()
			_combat.ragdolls.blast_at = STREET + AHEAD * 5.5
			for id: int in _ids:
				_combat._kill(id, 1, DEATHS[death][0], DEATHS[death][1])
				_combat._dead[id]["respawn_tick"] = NetworkTime.tick + 100000
				_combat.player_of(id).visible = false  # nobody plays them, so no input of theirs brings their death
			kill_ms = (Time.get_ticks_usec() - k0) / 1000.0
			if no_bodies:
				for b: Ragdoll in _combat.ragdolls._all.values():
					for part: RigidBody3D in b.bodies.values():
						part.freeze = true
		if _opts.has("shots") and not shots.is_empty() and t >= shots[0]:  # to see what is measured; spoils the times
			get_viewport().get_texture().get_image().save_jpg("%s/%s_%s_%.1f.jpg" % [_opts["shots"], round_.replace(" ", "_"), death, shots.pop_front()])
		if t >= float(PHASES[-1][2]):
			break
	print("DEATHFPS %s %s: the kills themselves took %.1f ms; at most %d pieces, %d drops, %d stains" % [round_, death, kill_ms, peak[0], peak[1], peak[2]])
	for phase: Array in PHASES:
		var part: Array = frames.filter(func(f: Array) -> bool: return f[0] > phase[1] and f[0] <= phase[2])
		if not part.is_empty():
			_row(round_, death, phase[0], part)
	var slow: Array[Array] = frames.duplicate()
	slow.sort_custom(func(a: Array, b: Array) -> bool: return a[1] > b[1])
	var text: PackedStringArray = []
	for f: Array in slow.slice(0, 5):
		text.append("%.1f ms at %.2f s (gpu %.1f)" % [f[1], f[0], f[2]])
	print("DEATHFPS   slowest: ", ", ".join(text))


func _row(round_: String, death: String, phase: String, part: Array) -> void:
	var ms: Array = part.map(func(f: Array) -> float: return f[1])
	var sum: Array[float] = [0.0, 0.0, 0.0, 0.0]
	for f: Array in part:
		for k: int in 4:
			sum[k] += float(f[k + 1]) / part.size()
	ms.sort()
	ms.reverse()
	var slow: int = maxi(1, ceili(ms.size() * 0.01))
	var low: float = 0.0
	for i: int in slow:
		low += float(ms[i]) / slow
	_rows.append({"round": round_, "death": death, "phase": phase, "frames": part.size(), "avg_ms": sum[0], "low1_ms": low,
			"max_ms": ms[0], "gpu_ms": sum[1], "cpu_ms": sum[2], "calls": sum[3], "pipelines": part[-1][5] - part[0][5],
			"over_8ms": ms.filter(func(v: float) -> bool: return v > 8.33).size()})
	print("DEATHFPS   %-6s %.2f ms avg (%.0f fps), 1%% low %.0f fps, max %.1f ms, gpu %.2f, render cpu %.2f, %d calls, %d pipelines compiled, %d of %d frames over 8.3 ms" % [
			phase, sum[0], 1000.0 / sum[0], 1000.0 / low, ms[0], sum[1], sum[2], sum[3], part[-1][5] - part[0][5], _rows[-1]["over_8ms"], part.size()])


func _pipelines() -> int:
	var n: float = 0.0
	for m: Performance.Monitor in [Performance.PIPELINE_COMPILATIONS_MESH, Performance.PIPELINE_COMPILATIONS_SURFACE,
			Performance.PIPELINE_COMPILATIONS_DRAW, Performance.PIPELINE_COMPILATIONS_SPECIALIZATION]:
		n += Performance.get_monitor(m)
	return int(n)


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout
