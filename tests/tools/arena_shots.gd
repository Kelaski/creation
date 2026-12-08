extends Node
## Screenshots of an arena from fixed cameras, for showing a map pass (needs a real renderer: run
## it on a PC with a GPU, not headless).
##   godot --path . res://tests/tools/arena_shots.tscn -- arena=medium out=C:/some/folder
## only=bank keeps the shots whose name starts with that; tod=night picks a time-of-day preset.
## cycle=0,420,620 shoots each shot at those day/night cycle times (seconds into the loop from
## day), as <arena>_<shot>_t<seconds>.jpg, and prints how long each cycle update took.
## Writes <out>/<arena>_<shot>.jpg for every camera in SHOTS[arena] and quits.

const ARENAS: Dictionary = {"small": "res://maps/arena_small_01.tscn", "medium": "res://maps/arena_medium_01.tscn", "large": "res://maps/arena_large_01.tscn"}
## Per arena: shot name -> [camera position, look-at target, fov].
const SHOTS: Dictionary = {
	"small": {
		"overview_south": [Vector3(0, 42, -52), Vector3(0, 0, -4), 55.0],
		"overview_north": [Vector3(0, 42, 52), Vector3(0, 0, 4), 55.0],
		"park": [Vector3(-15.2, 2.6, -0.8), Vector3(-25, 0.8, 9), 75.0],
		"park_fountain": [Vector3(-24, 2.0, 1.6), Vector3(-24, 0.7, 9), 70.0],
		"park_gazebo": [Vector3(-22.4, 1.7, 10.0), Vector3(-17.5, 1.7, 14.6), 75.0],
		"road": [Vector3(-10, 1.8, -8), Vector3(-7, 1.0, -20), 70.0],
		"road_north": [Vector3(-6.5, 1.8, 9.5), Vector3(-11, 1.0, 17), 70.0],
		"bus_stop": [Vector3(9, 1.7, -11), Vector3(13.5, 1.3, -15.2), 70.0],
		"school_front": [Vector3(-9, 1.8, -5), Vector3(5, 4, 6), 75.0],
		"school_inside": [Vector3(10, 1.7, 14), Vector3(4, 1.5, 8), 90.0],
		"arcade_front": [Vector3(24, 1.8, -8), Vector3(28, 3.5, 0), 80.0],
		"arcade_inside": [Vector3(28, 1.7, 0.8), Vector3(28, 1.5, 10), 95.0],
		"corner_store": [Vector3(-13, 1.8, -13), Vector3(-21, 2.5, -20), 75.0],
		"library": [Vector3(-4, 1.8, -17), Vector3(6, 3.5, -26), 75.0],
		"bungalow": [Vector3(13.5, 1.8, -12), Vector3(21.5, 2, -19), 75.0],
		"house_north": [Vector3(-4, 1.8, 21), Vector3(4, 3.5, 28), 80.0],
		"round_bun": [Vector3(10.5, 3, 22), Vector3(14, 6.2, 30.5), 80.0],
		"planetarium": [Vector3(30.5, 2, 15.5), Vector3(23.5, 5, 23.5), 80.0],
		"dome_depot": [Vector3(-11, 2, 19), Vector3(-19.5, 3.5, 27.5), 75.0],
		"lot": [Vector3(-26, 2.2, -13.5), Vector3(-30, 0.3, -18), 75.0],
	},
	"medium": {
		"overview_south": [Vector3(0, 75, -95), Vector3(0, 0, -5), 55.0],
		"overview_north": [Vector3(0, 75, 95), Vector3(0, 0, 5), 55.0],
		"top": [Vector3(0, 150, 0.1), Vector3(0, 0, 0), 40.0],
		"theater": [Vector3(-2, 1.8, -9), Vector3(6, 5, 3), 75.0],
		"theater_front": [Vector3(5, 2, -8), Vector3(5, 5, 1), 80.0],
		"theater_portico": [Vector3(-4.9, 1.7, 2.1), Vector3(5, 3, 2.6), 85.0],
		"theater_east": [Vector3(17.2, 1.8, 2.5), Vector3(16, 2.6, 10), 85.0],
		"theater_west": [Vector3(-9.5, 2, 20), Vector3(-6, 4, 11), 85.0],
		"theater_back": [Vector3(6, 1.8, 21), Vector3(15, 2.6, 20.2), 85.0],
		"theater_lobby": [Vector3(5, 1.7, 3.9), Vector3(6.5, 1.7, 10), 90.0],
		"theater_booth": [Vector3(5.2, 1.7, 6.4), Vector3(8.4, 1.4, 4.7), 75.0],
		"theater_stair": [Vector3(1.5, 1.7, 8.8), Vector3(-5, 2.2, 7), 85.0],
		"theater_hall": [Vector3(5, 1.7, 9.2), Vector3(5, 3.6, 16), 90.0],
		"theater_stage": [Vector3(5, 2.9, 17.5), Vector3(5, 3.2, 11), 90.0],
		"theater_backdrop": [Vector3(1.5, 1.8, 14), Vector3(6, 3.2, 19.7), 85.0],
		"theater_balcony": [Vector3(3.5, 5.7, 6.2), Vector3(6, 4.6, 16), 90.0],
		"theater_upstairs": [Vector3(12.5, 5.7, 10), Vector3(3, 5, 4), 85.0],
		"theater_roof": [Vector3(-10, 16, -8), Vector3(5, 7, 9), 60.0],
		"mall": [Vector3(-4, 1.8, -4), Vector3(6, 7, -14), 80.0],
		"mall_front": [Vector3(7, 2, -7), Vector3(7, 6, -14), 90.0],
		"mall_corner": [Vector3(26, 2, -7), Vector3(17, 6, -16), 80.0],
		"mall_door": [Vector3(1.5, 1.7, -12), Vector3(8, 2.6, -14), 85.0],
		"mall_west": [Vector3(-13, 2, -20), Vector3(-6, 7, -31), 85.0],
		"mall_east": [Vector3(23.5, 2, -42), Vector3(20, 4.5, -34), 90.0],
		"mall_back": [Vector3(8, 1.8, -48), Vector3(13, 4, -43), 90.0],
		"mall_lobby": [Vector3(7, 1.7, -15.5), Vector3(7, 3.2, -28), 90.0],
		"mall_atrium": [Vector3(2, 1.7, -35.5), Vector3(8, 6, -26), 95.0],
		"mall_up": [Vector3(7, 1.7, -25), Vector3(7.5, 15, -29), 95.0],
		"mall_shops": [Vector3(11.8, 1.7, -33), Vector3(14.2, 2.2, -27), 95.0],
		"mall_shopa": [Vector3(14.9, 1.7, -34), Vector3(18, 1.2, -41), 85.0],
		"mall_shopb": [Vector3(15.2, 1.7, -26), Vector3(19, 1.5, -31.5), 85.0],
		"mall_shopc": [Vector3(15, 1.7, -19.2), Vector3(18, 1.4, -24.5), 85.0],
		"mall_food": [Vector3(11.8, 1.7, -35.8), Vector3(5, 2, -42.5), 90.0],
		"mall_stair": [Vector3(0, 1.7, -34), Vector3(-5, 2.5, -39), 85.0],
		"mall_two": [Vector3(-3, 5.7, -17), Vector3(12, 5, -33), 90.0],
		"mall_two_s": [Vector3(12.5, 5.7, -28), Vector3(4, 5.2, -42), 90.0],
		"mall_three": [Vector3(1, 9.7, -17), Vector3(10, 9, -35), 90.0],
		"mall_three_e": [Vector3(12, 9.7, -31), Vector3(19, 9.2, -38), 90.0],
		"mall_four": [Vector3(1, 13.7, -18), Vector3(11, 13.4, -36), 90.0],
		"mall_four_s": [Vector3(8, 13.7, -36.5), Vector3(15, 13, -41.5), 90.0],
		"mall_roof": [Vector3(-14, 24, -5), Vector3(7, 14, -28), 65.0],
		"mall_skylight": [Vector3(2, 17.7, -19), Vector3(8, 15.5, -29), 80.0],
		"nightclub_front": [Vector3(33, 2, -4.5), Vector3(34, 4.5, -12), 85.0],
		"nightclub_west": [Vector3(16.5, 2, -10), Vector3(27, 4.5, -19), 85.0],
		"nightclub_fin": [Vector3(21.2, 1.7, -35), Vector3(23, 3.8, -22), 85.0],
		"nightclub_back": [Vector3(31, 1.8, -34.5), Vector3(33, 4, -28), 90.0],
		"nightclub_east": [Vector3(41.3, 1.7, -30.5), Vector3(40.7, 3.6, -20), 85.0],
		"nightclub_door": [Vector3(31, 1.7, -9.5), Vector3(35, 2, -12), 80.0],
		"nightclub_hall": [Vector3(34.6, 1.7, -13.2), Vector3(34.3, 2.2, -25), 90.0],
		"nightclub_floor": [Vector3(37.6, 1.7, -25.2), Vector3(33, 2.4, -17), 95.0],
		"nightclub_bar": [Vector3(34.6, 1.7, -17.4), Vector3(29.5, 1.7, -21), 85.0],
		"nightclub_dj": [Vector3(34.6, 1.7, -19.5), Vector3(33, 1.8, -27), 85.0],
		"nightclub_up": [Vector3(32.6, 1.7, -23.4), Vector3(34.8, 7.2, -18.5), 95.0],
		"nightclub_booths": [Vector3(36.6, 1.7, -20.6), Vector3(40, 1.2, -25), 85.0],
		"nightclub_stairs": [Vector3(36.2, 1.7, -13.2), Vector3(39.5, 3, -18.5), 85.0],
		"nightclub_mezz": [Vector3(30, 5.7, -13.2), Vector3(35, 5, -25), 90.0],
		"nightclub_mezz_s": [Vector3(39, 5.7, -21), Vector3(33, 5.2, -27.5), 90.0],
		"nightclub_mezz_n": [Vector3(30, 5.7, -26.5), Vector3(35, 5.5, -13), 90.0],
		"nightclub_staff": [Vector3(27.6, 1.7, -26.8), Vector3(24.5, 1.5, -18.5), 90.0],
		"nightclub_top": [Vector3(18, 15, -4), Vector3(31, 5, -21), 65.0],
		"nightclub_slide": [Vector3(20, 1.8, -5), Vector3(27, 4, -22), 75.0],
		"nightclub_roof": [Vector3(30.5, 9.7, -26.5), Vector3(25, 2, -8), 80.0],
		"library": [Vector3(33.5, 1.8, 37.5), Vector3(28, 4.5, 31), 80.0],
		"library_front": [Vector3(23.2, 1.8, 36.8), Vector3(27.6, 4.8, 31.5), 90.0],
		"library_portico": [Vector3(32.8, 1.7, 30.3), Vector3(27.2, 2.6, 29.8), 85.0],
		"library_east": [Vector3(38.4, 1.8, 18.2), Vector3(36.6, 4, 25), 85.0],
		"library_west": [Vector3(18.6, 1.8, 32.5), Vector3(20.6, 4, 25), 90.0],
		"library_back": [Vector3(21.5, 1.8, 15.2), Vector3(28.6, 3.6, 18), 90.0],
		"library_hall": [Vector3(28.6, 1.7, 28.7), Vector3(28.6, 3, 22), 85.0],
		"library_stacks": [Vector3(32.6, 1.7, 18.8), Vector3(35.2, 1.4, 25), 85.0],
		"library_tables": [Vector3(28, 1.7, 19.4), Vector3(30.2, 0.9, 24), 80.0],
		"library_desk": [Vector3(27.3, 1.7, 25.8), Vector3(23.7, 1.5, 28.8), 80.0],
		"library_stair": [Vector3(24.6, 1.7, 19.1), Vector3(21.7, 2.2, 25), 85.0],
		"library_gallery": [Vector3(32.2, 5.7, 28.6), Vector3(27.7, 4.6, 21.5), 85.0],
		"library_upstairs": [Vector3(32.3, 5.7, 19.2), Vector3(35.2, 5, 26), 85.0],
		"library_roof": [Vector3(15, 15, 38), Vector3(28.6, 8, 25), 60.0],
		"bank": [Vector3(-9, 1.8, -27), Vector3(-21, 4.5, -33), 75.0],
		"bank_front": [Vector3(-12.5, 2.2, -33), Vector3(-21, 4.6, -33), 75.0],
		"bank_portico": [Vector3(-20.4, 1.7, -28.2), Vector3(-21.2, 2.6, -34.0), 85.0],
		"bank_alley": [Vector3(-31.0, 1.7, -35.2), Vector3(-29.0, 2.2, -31.0), 85.0],
		"bank_north": [Vector3(-18, 2.0, -22.5), Vector3(-25, 4.0, -27), 75.0],
		"bank_south": [Vector3(-18.5, 2.0, -43.5), Vector3(-25, 4.0, -39), 75.0],
		"bank_hall": [Vector3(-22.3, 1.7, -35.8), Vector3(-24.0, 2.6, -28.0), 85.0],
		"bank_stair": [Vector3(-22.4, 1.7, -30.2), Vector3(-25.0, 3.0, -38.0), 85.0],
		"bank_teller": [Vector3(-22.6, 1.7, -31.2), Vector3(-24.0, 1.3, -28.6), 75.0],
		"bank_vault": [Vector3(-25.7, 1.7, -33.3), Vector3(-28.0, 1.3, -28.0), 85.0],
		"bank_vault_out": [Vector3(-25.8, 1.7, -28.2), Vector3(-28.6, 1.4, -32.6), 85.0],
		"bank_corner": [Vector3(-23.8, 1.7, -36.2), Vector3(-28.0, 1.4, -34.8), 80.0],
		"bank_mezzanine": [Vector3(-25.8, 5.7, -36.0), Vector3(-27.3, 5.0, -28.5), 85.0],
		"bank_roof": [Vector3(-14, 15, -24), Vector3(-25, 7.5, -33), 60.0],
		"arcade": [Vector3(21, 1.8, -8), Vector3(26, 4.5, 2), 75.0],
		"arcade_front": [Vector3(26.1, 2, -7), Vector3(26.1, 4, 2.5), 80.0],
		"arcade_west": [Vector3(16.9, 2, -5), Vector3(20, 4, 5), 85.0],
		"arcade_east": [Vector3(37, 2, -4), Vector3(32, 4, 5), 85.0],
		"arcade_flank_w": [Vector3(17.6, 1.8, 14), Vector3(18.6, 4.2, 5), 95.0],
		"arcade_flank_e": [Vector3(37.5, 2, 12), Vector3(33.6, 4, 8), 90.0],
		"arcade_back": [Vector3(32.8, 1.7, 17.0), Vector3(24, 4, 15), 95.0],
		"arcade_door": [Vector3(26.1, 1.7, 1.0), Vector3(26.1, 3.2, 8), 90.0],
		"arcade_hall_w": [Vector3(23.4, 1.7, 3.3), Vector3(19.6, 2, 7.5), 95.0],
		"arcade_hall_e": [Vector3(28.6, 1.7, 8.2), Vector3(32, 3.4, 3.2), 95.0],
		"arcade_back_w": [Vector3(28.2, 1.7, 11.7), Vector3(19.5, 1.7, 11.2), 90.0],
		"arcade_back_e": [Vector3(22.4, 1.7, 11.7), Vector3(33, 1.6, 11.5), 90.0],
		"arcade_prizes": [Vector3(22.6, 1.7, 11.3), Vector3(19, 1.9, 11), 85.0],
		"arcade_stair": [Vector3(23.2, 1.7, 3.4), Vector3(26, 2.4, 8.6), 90.0],
		"arcade_upper": [Vector3(19.6, 5.7, 9.2), Vector3(32, 4.8, 13.5), 90.0],
		"arcade_upper_w": [Vector3(32.6, 5.7, 8.95), Vector3(22, 4.9, 13), 90.0],
		"arcade_over": [Vector3(26.1, 5.7, 9.4), Vector3(26.1, 4.0, 2.5), 100.0],
		"arcade_top": [Vector3(12, 15, -6), Vector3(27, 4, 7), 65.0],
		"garage_west": [Vector3(-15, 2, 30), Vector3(-6, 5.5, 33), 85.0],
		"garage_north": [Vector3(-13, 2, 47), Vector3(0, 6, 42), 80.0],
		"garage_south": [Vector3(20, 2, 17), Vector3(8, 6, 24), 85.0],
		"garage_east": [Vector3(24.5, 2, 38), Vector3(18, 5, 32), 90.0],
		"garage_gate": [Vector3(-9, 1.7, 29.2), Vector3(-2, 1.9, 30.6), 85.0],
		"garage_inside": [Vector3(-5.2, 1.7, 36.2), Vector3(-1.5, 1.8, 28.5), 95.0],
		"garage_core": [Vector3(-1.8, 1.7, 37.2), Vector3(-5.6, 1.7, 39.2), 90.0],
		"garage_deck1": [Vector3(16.6, 1.7, 35.8), Vector3(2, 1.3, 27), 90.0],
		"garage_deck1_w": [Vector3(0.8, 1.7, 31.5), Vector3(14, 1.4, 30), 90.0],
		"garage_ramp1": [Vector3(16.8, 1.7, 40.6), Vector3(4, 2.6, 40.4), 80.0],
		"garage_hole": [Vector3(10.6, 1.7, 30.6), Vector3(14.4, 3.4, 26.8), 85.0],
		"garage_deck2": [Vector3(16.6, 5.7, 32.8), Vector3(-3, 5, 28), 90.0],
		"garage_deck2_w": [Vector3(-2.6, 5.7, 35.6), Vector3(10, 5.2, 33), 95.0],
		"garage_deck3": [Vector3(16.4, 9.7, 40.8), Vector3(-3, 8.8, 29), 90.0],
		"garage_deck3_w": [Vector3(-1.2, 9.7, 24.6), Vector3(8, 8.8, 38), 95.0],
		"garage_top": [Vector3(-20, 19, 20), Vector3(5, 5, 33), 65.0],
		"garage": [Vector3(-13, 1.8, 26), Vector3(0, 5, 32), 75.0],
		"garage_ramp": [Vector3(15.5, 1.7, 37.5), Vector3(2, 3.5, 40.6), 80.0],
	},
}
const SETTLE_FRAMES: int = 20


func _ready() -> void:
	var which: String = "medium"
	var out: String = "user://arena_shots"
	var only: String = ""
	var tod: String = ""
	var times: PackedFloat32Array = []
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("arena="):
			which = a.trim_prefix("arena=")
		elif a.begins_with("out="):
			out = a.trim_prefix("out=")
		elif a.begins_with("only="):
			only = a.trim_prefix("only=")
		elif a.begins_with("tod="):
			tod = a.trim_prefix("tod=")
		elif a.begins_with("cycle="):
			for part: String in a.trim_prefix("cycle=").split(","):
				times.append(float(part))
	DirAccess.make_dir_recursive_absolute(out)
	get_window().size = Vector2i(1920, 1080)
	var arena: Node3D = (load(String(ARENAS[which])) as PackedScene).instantiate() as Node3D
	add_child(arena)
	var clock: ArenaTimeOfDay = arena.get_node_or_null(^"TimeOfDay") as ArenaTimeOfDay
	if tod != "" and clock != null:
		clock.use_preset(tod)
	var cam: Camera3D = Camera3D.new()
	cam.far = 600.0
	add_child(cam)
	cam.make_current()
	var shots: Dictionary = SHOTS.get(which, {}) as Dictionary
	var now: Array[float] = [0.0]
	if not times.is_empty() and clock != null:
		clock.use_cycle("day", 0)
		clock.cycle_clock = func() -> float: return now[0]
		clock.set_process(false)  # only the shots' times
	var stamps: Array = [-1.0] if times.is_empty() else Array(times)
	for shot: String in shots:
		if not shot.begins_with(only):
			continue
		var spec: Array = shots[shot] as Array
		cam.fov = float(spec[2])
		cam.look_at_from_position(spec[0] as Vector3, spec[1] as Vector3, Vector3.UP)
		for stamp: float in stamps:
			var suffix: String = ""
			if stamp >= 0.0:
				now[0] = stamp
				var t0: int = Time.get_ticks_usec()
				clock.update_cycle()
				print("cycle update at %.0f s (%s): %d us" % [stamp, clock.preset_name, Time.get_ticks_usec() - t0])
				suffix = "_t%d" % int(stamp)
			for i: int in SETTLE_FRAMES:
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			var img: Image = get_viewport().get_texture().get_image()
			var path: String = "%s/%s_%s%s.jpg" % [out, which, shot, suffix]
			img.save_jpg(path, 0.88)
			print("wrote ", path)
	get_tree().quit()
