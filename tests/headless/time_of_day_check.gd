extends Node
## Time of day (visual pass V1). For each arena: one TimeOfDay node (ArenaTimeOfDay) owning the
## arena's only WorldEnvironment and DirectionalLight3D, and a visual-only HorizonGround (no
## collision under it, no shadow casting); every preset applies (sky uniforms, sun or moon
## direction and energy, ambient, fog, glow, and each tod_* light at its own energy x the group's
## level, hidden at zero); every Light3D is in exactly one tod_* group or exempt; and every
## preset's ambient meets TimeOfDay.MIN_AMBIENT_LUMINANCE (readable night). Also: PRESETS keys
## equal TimeOfDay.NAMES, the Lobby's time-of-day setting and roll, and NetTestMap.configure
## handing settings["tod"] to the arena.
## V2: the small arena's enterable buildings each have tod_interior lights in their rooms; a shop's
## fluorescents (tod_shop) never go under TimeOfDay.SHOP_LEVEL (on by day); a dying tube
## (BlinkLight in tod_interior) is held dark when its level is off; the lit windows' warm glass
## glows with the tod_interior level.
## Day/night cycle (2026-12-08-day-night-cycle.md): DayCycle's 15-minute loop passes day, golden
## hour, dusk, a short night (about a sixth) and dawn, wraps, keeps the readable-night ambient floor
## at every second, and swaps sun and moon below the horizon; the arena follows a running clock;
## the Lobby's cycle toggle (default on), its start roll and tick; configure hands them on.
##   tests/tools/run_headless.sh time_of_day_check

const ARENAS: Array[Array] = [
	["small", "res://maps/arena_small_01.tscn"],
	["medium", "res://maps/arena_medium_01.tscn"],
	["large", "res://maps/arena_large_01.tscn"],
]
const GROUND_SHADER: String = "res://assets/materials/city/arena_ground.gdshader"
## Lights the time of day must not drive (besides the TimeOfDay node's own sun or moon), by path
## under the arena: a wreck's two hazard blinkers (BlinkLight, flashing day and night). The
## list is exact (V2 fix round 1: a script rule let any ungrouped BlinkLight through, so a
## forgotten interior blinker would have passed); a grouped BlinkLight is driven like any light.
const EXEMPT: Dictionary[String, PackedStringArray] = {
	"small": ["Props/CarWreckWestA/HazardFront", "Props/CarWreckWestA/HazardRear"],  # the pile-up on Main Street's west end
	"medium": ["Buildings/ParkingGarage/Furniture/CarWreck/HazardFront", "Buildings/ParkingGarage/Furniture/CarWreck/HazardRear"],
	"large": [],
}
## V2: the small arena's enterable buildings (Building.building_type), each with room lights.
const LIT_BUILDINGS: PackedStringArray = ["fire_station", "motel", "diner", "gas_station", "laundromat", "cinema"]
## Arenas with no park (the rebuilt small map has an overgrown square on its crossing instead).
const NO_PARK: PackedStringArray = ["small"]
const EPS: float = 0.001
## Groups an arena has no lights in, on purpose (none today). Every other arena-group pair must have lights,
## and a listed pair must stay empty, so this list is updated when those buildings get lights.
const EXPECTED_EMPTY: Dictionary[String, Array] = {}

var _failed: int = 0


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):  # PASS lines only on request: printing is slow
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _ready() -> void:
	_check(ArenaTimeOfDay.PRESETS.keys() == Array(TimeOfDay.NAMES), "PRESETS keys are TimeOfDay.NAMES in order (%s)" % [ArenaTimeOfDay.PRESETS.keys()])
	for id: String in ArenaTimeOfDay.PRESETS:
		var p: TimeOfDay = ArenaTimeOfDay.PRESETS[id]
		_check(p.id == id, "preset %s: its id matches its key (%s)" % [id, p.id])
		_check(p.ambient_luminance() >= TimeOfDay.MIN_AMBIENT_LUMINANCE,
				"preset %s: ambient luminance %.3f >= %.2f (readable in shadow)" % [id, p.ambient_luminance(), TimeOfDay.MIN_AMBIENT_LUMINANCE])
	var night: TimeOfDay = ArenaTimeOfDay.PRESETS["night"]
	var day: TimeOfDay = ArenaTimeOfDay.PRESETS["day"]
	_check(night.is_moon and night.stars > 0.0, "night: a moon and stars")
	_check(night.street_level > 0.0 and night.interior_level > 0.0 and night.neon_level > 0.0, "night: lamps, windows and signs are on")
	_check(day.street_level == 0.0 and day.interior_level > 0.0 and day.interior_level < night.interior_level, "day: street lamps are off, indoor lights on and softer than at night")
	# Look A (docs/decisions/2026-12-18-lighting-look.md): punchier by day, about half of that at dusk.
	var dusk: TimeOfDay = ArenaTimeOfDay.PRESETS["dusk"]
	_check(day.saturation > dusk.saturation and dusk.saturation > 1.0, "look A: colors are richer by day (%.2f), less so at dusk (%.2f)" % [day.saturation, dusk.saturation])
	for key: String in ["saturation", "contrast"]:
		_check(key in DayCycle.BLEND_FLOATS, "the day/night cycle blends %s" % key)
	for a: Array in ARENAS:
		await _check_arena(a[0] as String, a[1] as String)
	_check_cycle()
	_check_lobby()
	_check_configure()
	print("TEST %s" % ("PASS" if _failed == 0 else "FAIL (%d)" % _failed))
	get_tree().quit(0 if _failed == 0 else 1)


func _check_arena(size: String, path: String) -> void:
	var arena: Node3D = (load(path) as PackedScene).instantiate() as Node3D
	add_child(arena)
	await get_tree().physics_frame
	await get_tree().physics_frame
	var tod := arena.get_node_or_null(^"TimeOfDay") as ArenaTimeOfDay
	_check(tod != null, "%s: has a TimeOfDay (ArenaTimeOfDay) node" % size)
	if tod == null:
		arena.queue_free()
		return
	var envs: Array[Node] = arena.find_children("*", "WorldEnvironment", true, false)
	_check(envs.size() == 1 and tod.is_ancestor_of(envs[0]), "%s: one WorldEnvironment, the TimeOfDay's (%d)" % [size, envs.size()])
	var suns: Array[Node] = arena.find_children("*", "DirectionalLight3D", true, false)
	_check(suns.size() == 1 and tod.is_ancestor_of(suns[0]), "%s: one DirectionalLight3D, the TimeOfDay's (%d)" % [size, suns.size()])
	var sun := tod.get_node(^"Sun") as DirectionalLight3D
	_check(sun.shadow_enabled, "%s: the sun casts shadows" % size)
	var sky: Sky = (tod.get_node(^"WorldEnvironment") as WorldEnvironment).environment.sky
	_check(sky.process_mode == Sky.PROCESS_MODE_QUALITY, "%s: the sky's radiance is redrawn only on change (quality mode, %d)" % [size, sky.process_mode])
	_check(not (sky.sky_material as ShaderMaterial).shader.code.contains("LIGHT0_"), "%s: the sky shader reads no LIGHT0 built-ins" % size)
	var small: int = 0
	for node: Node in arena.find_children("*", "GeometryInstance3D", true, false):
		var gi: GeometryInstance3D = node as GeometryInstance3D
		if tod.is_ancestor_of(gi):
			continue
		var diag: float = (gi.global_transform * gi.get_aabb()).size.length()
		if diag < tod.small_caster_size and gi.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
			small += 1
	_check(small == 0, "%s: no piece under %.1f m casts a sun shadow (%d do)" % [size, tod.small_caster_size, small])
	_check(tod.preset_name == ArenaTimeOfDay.DEFAULT_PRESET, "%s: plays %s unless told otherwise (%s)" % [size, ArenaTimeOfDay.DEFAULT_PRESET, tod.preset_name])
	_check_ground(size, arena, tod)
	_check_groups(size, arena, tod)
	if size == "small":
		_check_buildings(arena)
	var env: Environment = (tod.get_node(^"WorldEnvironment") as WorldEnvironment).environment
	var sky_mat := env.sky.sky_material as ShaderMaterial
	for id: String in TimeOfDay.NAMES:
		var p: TimeOfDay = ArenaTimeOfDay.PRESETS[id]
		tod.use_preset(id)
		var bad: PackedStringArray = []
		if tod.preset_name != id:
			bad.append("preset_name %s" % tod.preset_name)
		if not (sky_mat.get_shader_parameter(&"sky_top") as Color).is_equal_approx(p.sky_top) \
				or not (sky_mat.get_shader_parameter(&"skyline_color") as Color).is_equal_approx(p.skyline_color) \
				or absf(float(sky_mat.get_shader_parameter(&"stars")) - p.stars) > EPS \
				or bool(sky_mat.get_shader_parameter(&"is_moon")) != p.is_moon:
			bad.append("sky uniforms")
		if not env.ambient_light_color.is_equal_approx(p.ambient_color) or absf(env.ambient_light_energy - p.ambient_energy) > EPS:
			bad.append("ambient")
		if not env.fog_enabled or absf(env.fog_depth_begin - p.fog_begin) > EPS or not env.fog_light_color.is_equal_approx(p.fog_color):
			bad.append("fog")
		if not env.glow_enabled or absf(env.glow_intensity - p.glow_intensity) > EPS:
			bad.append("glow")
		if absf(env.adjustment_saturation - p.saturation) > EPS or absf(env.adjustment_contrast - p.contrast) > EPS:
			bad.append("saturation / contrast")
		if absf(sun.light_energy - p.light_energy) > EPS or not sun.light_color.is_equal_approx(p.light_color):
			bad.append("sun color / energy")
		# The light shines along its -Z.
		if (-sun.global_basis.z).normalized().dot(p.light_direction()) < 0.999:
			bad.append("sun direction %s, want %s" % [-sun.global_basis.z, p.light_direction()])
		if (sky_mat.get_shader_parameter(&"light_dir") as Vector3).dot(-p.light_direction()) < 0.999:
			bad.append("sky light_dir")
		bad.append_array(_level_faults(arena, p))
		var glow: float = (load(ArenaTimeOfDay.LIT_GLASS_PATH) as StandardMaterial3D).emission_energy_multiplier
		if absf(glow - ArenaTimeOfDay.LIT_GLASS_GLOW * p.interior_level) > EPS:
			bad.append("lit window glass glow %.2f, want %.2f" % [glow, ArenaTimeOfDay.LIT_GLASS_GLOW * p.interior_level])
		var what: String = ", ".join(bad) if not bad.is_empty() else "(sky, sun, ambient, fog, glow, light levels)"
		_check(bad.is_empty(), "%s: %s applies %s" % [size, id, what])
	# Back and forth: levels never compound (each light keeps its own base energy).
	tod.use_preset("night")
	tod.use_preset("day")
	tod.use_preset("night")
	var again: PackedStringArray = _level_faults(arena, ArenaTimeOfDay.PRESETS["night"])
	if size == "small":
		_check_arena_cycle(arena, tod)
	_check(again.is_empty(), "%s: night after day after night, levels do not compound %s" % [size, again])
	arena.queue_free()
	await get_tree().process_frame


## Every tod_* light at its base energy x level (FlickerLight: its steady energy), hidden at zero
## (a BlinkLight: held dark, lit false); a tod_shop light's level is never under SHOP_LEVEL.
func _level_faults(arena: Node, p: TimeOfDay) -> PackedStringArray:
	var bad: PackedStringArray = []
	for group: StringName in TimeOfDay.GROUPS:
		for n: Node in get_tree().get_nodes_in_group(group):
			if not arena.is_ancestor_of(n) or not n is Light3D:
				continue
			var lv: float = p.level(group)
			if n.is_in_group(TimeOfDay.GROUP_SHOP):
				lv = maxf(lv, TimeOfDay.SHOP_LEVEL)
			var l: Light3D = n as Light3D
			var base: float = l.get_meta(ArenaTimeOfDay.BASE_ENERGY_META, -1.0) as float
			var e: float = (l as FlickerLight).steady_energy() if l is FlickerLight else l.light_energy
			var on: bool = (l as BlinkLight).lit if l is BlinkLight else l.visible
			if base < 0.0 or absf(e - base * lv) > EPS or on != (lv >= ArenaTimeOfDay.OFF_LEVEL):
				bad.append("%s (%s: energy %.2f, base %.2f, level %.2f, visible %s)" % [arena.get_path_to(l), group, e, base, lv, l.visible])
	if bad.size() > 4:
		bad.resize(4)
	return bad


## Every Light3D in the arena is in exactly one tod_* group, or exempt; street lamps carry
## tod_street lights in every arena, and small (the detailed arena) has interior and neon ones.
func _check_groups(size: String, arena: Node3D, tod: ArenaTimeOfDay) -> void:
	var untagged: PackedStringArray = []
	var counts: Dictionary[StringName, int] = {}
	var exempt: int = 0
	var listed: PackedStringArray = EXEMPT.get(size, PackedStringArray()) as PackedStringArray
	var found: PackedStringArray = []
	for n: Node in arena.find_children("*", "Light3D", true, false):
		var l: Light3D = n as Light3D
		var gs: Array[StringName] = []
		for g: StringName in TimeOfDay.GROUPS:
			if l.is_in_group(g):
				gs.append(g)
		var path: String = String(arena.get_path_to(l))
		var is_exempt: bool = tod.is_ancestor_of(l) or path in listed
		if path in listed:
			found.append(path)
		if is_exempt:
			exempt += 1
			if not gs.is_empty():
				untagged.append("%s (exempt but in %s)" % [arena.get_path_to(l), gs])
			continue
		if gs.size() != 1:
			untagged.append("%s (%s)" % [arena.get_path_to(l), gs])
			continue
		counts[gs[0]] = counts.get(gs[0], 0) + 1
	for u: String in untagged:
		print("HIT untagged light: %s" % u)
	_check(untagged.is_empty(), "%s: every Light3D is in one tod_* group or exempt (%d off; groups %s, %d exempt)" % [size, untagged.size(), counts, exempt])
	found.sort()
	var want: PackedStringArray = listed.duplicate()
	want.sort()
	_check(found == want, "%s: exactly the %d listed hazard blinkers are exempt (%s)" % [size, want.size(), found])
	var empty: Array = EXPECTED_EMPTY.get(size, [])
	for g: StringName in TimeOfDay.GROUPS:
		var c: int = counts.get(g, 0)
		if g in empty:
			_check(c == 0, "%s: %s is expected empty (no such lights there yet): %d" % [size, g, c])
		else:
			_check(c > 0, "%s: %s has lights (%d)" % [size, g, c])


## V2: every enterable building has tod_interior lights inside its footprint (the room lights,
## not only window glows); a tod_shop light is also tod_interior; with the arena at day, every
## interior light is on at day's softer level and a shop's fluorescents at full; shadows stay few.
func _check_buildings(arena: Node3D) -> void:
	var tod := arena.get_node(^"TimeOfDay") as ArenaTimeOfDay
	tod.use_preset("day")
	var shadowed: int = 0
	var shops: int = 0
	var day_bad: PackedStringArray = []
	for n: Node in get_tree().get_nodes_in_group(TimeOfDay.GROUP_INTERIOR):
		if not arena.is_ancestor_of(n) or not n is Light3D:
			continue
		var l: Light3D = n as Light3D
		shadowed += 1 if l.shadow_enabled else 0
		var shop: bool = l.is_in_group(TimeOfDay.GROUP_SHOP)
		shops += 1 if shop else 0
		var on: bool = (l as BlinkLight).lit if l is BlinkLight else l.visible
		# On by day (softer); a dying tube (BlinkLight) blinks, so either state is right for it.
		if not on and not l is BlinkLight:
			day_bad.append(String(arena.get_path_to(l)))
		var want: float = (l.get_meta(ArenaTimeOfDay.BASE_ENERGY_META) as float) * ArenaTimeOfDay.light_level(l, ArenaTimeOfDay.PRESETS["day"].interior_level)
		if not l is FlickerLight and not l is BlinkLight and absf(l.light_energy - want) > EPS:
			day_bad.append("%s (energy %.2f, want %.2f)" % [arena.get_path_to(l), l.light_energy, want])
	for n: Node in get_tree().get_nodes_in_group(TimeOfDay.GROUP_SHOP):
		if arena.is_ancestor_of(n) and not n.is_in_group(TimeOfDay.GROUP_INTERIOR):
			day_bad.append("%s (tod_shop, not tod_interior)" % arena.get_path_to(n))
	_check(day_bad.is_empty() and shops > 0, "small: by day indoor lights are on, softer, and a shop's fluorescents at full (%d shop lights; wrong: %s)" % [shops, day_bad])
	# One key light a building at most (2026-12-10-small-map-redesign.md Q3: shadows on the key ones).
	_check(shadowed <= LIT_BUILDINGS.size(), "small: interior lights casting shadows are few (%d, at most %d)" % [shadowed, LIT_BUILDINGS.size()])
	var per: Dictionary[String, int] = {}
	for b: Node in arena.find_children("*", "Building", true, false):
		var bt: String = String((b as Building).building_type)
		if not bt in LIT_BUILDINGS:
			continue
		var c: int = 0
		for l: Node in b.find_children("Light_*", "Light3D", true, false):
			c += 1 if l.is_in_group(TimeOfDay.GROUP_INTERIOR) else 0
		per[bt] = c
	var dark: PackedStringArray = []
	for bt: String in LIT_BUILDINGS:
		if per.get(bt, 0) == 0:
			dark.append(bt)
	_check(dark.is_empty(), "small: every enterable building has room lights in fixtures %s (none: %s)" % [per, dark])
	tod.use_preset(ArenaTimeOfDay.DEFAULT_PRESET)


## GPF: the arena ground. The Floor wears the patchy-grass ShaderMaterial (arena_ground.gdshader)
## with this arena's baked wear mask covering the whole floor; the park lawn and the outer ground
## past the border wear the same material (one continuous ground); no dirt or gray grid left.
func _check_floor(size: String, arena: Node3D) -> void:
	var floor_cyl: CSGCylinder3D = arena.get_node_or_null(^"Floor") as CSGCylinder3D
	var m: ShaderMaterial = floor_cyl.material as ShaderMaterial if floor_cyl != null else null
	_check(m != null and m.shader != null and m.shader.resource_path == GROUND_SHADER, "%s: the floor is the patchy-grass ground (%s)" % [size, m.shader.resource_path if m != null and m.shader != null else "none"])
	if m == null:
		return
	var mask: Texture2D = m.get_shader_parameter(&"wear_mask") as Texture2D
	var rect: Vector4 = m.get_shader_parameter(&"wear_rect") as Vector4
	var r: float = floor_cyl.radius
	_check(mask != null and rect.x <= -r and rect.y <= -r and rect.x + rect.z >= r and rect.y + rect.w >= r, "%s: the floor's wear mask covers it (rect %s, radius %.0f)" % [size, rect, r])
	_check(mask != null and absf(rect.z / float(mask.get_width()) - 0.15) < 0.002, "%s: the wear rect matches its baked mask (tests/tools/ground_wear_bake: %.3f m a pixel)" % [size, rect.z / float(maxi(mask.get_width(), 1)) if mask != null else 0.0])
	if size in NO_PARK:
		_check(arena.get_node_or_null(^"Park") == null, "%s: has no park" % size)
	else:
		var lawn: CSGBox3D = arena.get_node_or_null(^"Park/Lawn") as CSGBox3D
		_check(lawn != null and lawn.material == m, "%s: the park lawn is the same ground" % size)
	var outer: MeshInstance3D = arena.get_node_or_null(^"Streets/Generated/OuterGround") as MeshInstance3D
	var om: Material = outer.mesh.surface_get_material(0) if outer != null and outer.mesh != null else null
	_check(outer != null and (om == m or outer.material_override == m), "%s: the outer ground past the border is the same ground" % size)


## The horizon ground: under the TimeOfDay node, out to the horizon, casting no shadow, with no
## collision anywhere along it (rays down from above, past the outer ground, hit nothing).
func _check_ground(size: String, arena: Node3D, tod: ArenaTimeOfDay) -> void:
	var g := tod.get_node_or_null(^"HorizonGround") as HorizonGround
	_check(g != null and g.mesh != null, "%s: a built HorizonGround" % size)
	if g == null or g.mesh == null:
		return
	var aabb: AABB = g.global_transform * g.get_aabb()
	_check(aabb.size.x > 5000.0, "%s: the ground reaches the horizon (%.0f m across)" % [size, aabb.size.x])
	_check(g.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF, "%s: the horizon ground casts no shadow" % size)
	_check(g.find_children("*", "CollisionObject3D", true, false).is_empty(), "%s: the horizon ground has no collision body" % size)
	# GPF: every arena's floor is the patchy-grass ground now, so the horizon apron runs on from it
	# as lawn (its earth band, for an earth floor, is off everywhere).
	var gm: ShaderMaterial = g.material_override as ShaderMaterial
	_check(gm != null and is_equal_approx(float(gm.get_shader_parameter(&"earth_edge")), 0.0), "%s: horizon earth band off (the floor is grass: straight to lawn)" % size)
	_check_floor(size, arena)
	var space: PhysicsDirectSpaceState3D = arena.get_world_3d().direct_space_state
	var hits: int = 0
	for i: int in 16:
		var a: float = TAU * i / 16.0
		for r: float in [g._inner() + 20.0, 400.0, 1500.0]:
			var p: Vector3 = Vector3(cos(a) * r, 200.0, sin(a) * r)
			if not space.intersect_ray(PhysicsRayQueryParameters3D.create(p, p + Vector3.DOWN * 400.0)).is_empty():
				hits += 1
	_check(hits == 0, "%s: nothing to stand on past the outer ground (%d rays hit)" % [size, hits])


func _check_lobby() -> void:
	_check(Lobby.settings.get("time_of_day") == Lobby.TOD_RANDOM, "Lobby: time of day defaults to Random")
	var seen: Dictionary[String, bool] = {}
	for i: int in 200:
		seen[Lobby.roll_time_of_day(Lobby.TOD_RANDOM)] = true
	var only: bool = seen.keys().all(func(k: String) -> bool: return k in TimeOfDay.NAMES)
	_check(seen.size() == TimeOfDay.NAMES.size() and only, "Lobby: Random rolls every preset and only presets (%s)" % [seen.keys()])
	_check(Lobby.roll_time_of_day("dusk") == "dusk", "Lobby: a picked preset is the round's preset")
	_check(Lobby.settings.get("tod_cycle") == true, "Lobby: the day/night cycle defaults to on")
	seen.clear()
	for i: int in 200:
		seen[Lobby.roll_time_of_day(Lobby.TOD_RANDOM, true)] = true
	only = seen.keys().all(func(k: String) -> bool: return k in TimeOfDay.CYCLE_NAMES)
	_check(seen.size() == TimeOfDay.CYCLE_NAMES.size() and only, "Lobby: Random with the cycle rolls only cycle starts (%s)" % [seen.keys()])
	_check(Lobby.roll_time_of_day("overcast", true) == "overcast", "Lobby: Overcast with the cycle still plays overcast")


## NetTestMap.configure puts settings["tod"] on the arena's TimeOfDay; an unknown one plays day.
func _check_configure() -> void:
	for want: Array in [["night", "night"], ["golden_hour", "golden_hour"], ["bogus", ArenaTimeOfDay.DEFAULT_PRESET]]:
		var m: NetTestMap = (load("res://maps/net_test.tscn") as PackedScene).instantiate() as NetTestMap
		var roster: Dictionary[int, Dictionary] = {}
		m.configure({"mode": "ffa", "kill_target": 5, "map": "medium", "tod": want[0]}, roster)
		var tod := m.get_node(^"Arena/TimeOfDay") as ArenaTimeOfDay
		_check(tod.preset_name == want[1], "configure: settings tod '%s' -> the arena plays %s (%s)" % [want[0], want[1], tod.preset_name])
		m.free()
	for want: Array in [[true, "dusk", true], [true, "overcast", false], [false, "dusk", false]]:
		var m: NetTestMap = (load("res://maps/net_test.tscn") as PackedScene).instantiate() as NetTestMap
		var roster: Dictionary[int, Dictionary] = {}
		m.configure({"mode": "ffa", "kill_target": 5, "map": "medium", "tod": want[1], "tod_cycle": want[0], "tod_tick": 640}, roster)
		var tod := m.get_node(^"Arena/TimeOfDay") as ArenaTimeOfDay
		var ok: bool = tod.cycling == want[2] and tod.preset_name == want[1] and (not want[2] or tod.cycle_origin_tick == 640)
		_check(ok, "configure: cycle %s, tod %s -> cycling %s from tick 640 (%s, %s, %d)" % [want[0], want[1], want[2], tod.cycling, tod.preset_name, tod.cycle_origin_tick])
		m.free()


## DayCycle on its own: the loop's shape, its readability and its sun/moon swap.
func _check_cycle() -> void:
	var c: DayCycle = DayCycle.new()
	_check(is_equal_approx(c.loop_seconds, 900.0), "cycle: one full day takes 15 minutes (%.0f s)" % c.loop_seconds)
	_check(Array(TimeOfDay.CYCLE_NAMES) == ["day", "golden_hour", "dusk", "night"], "cycle: starts are day, golden hour, dusk, night (%s)" % [TimeOfDay.CYCLE_NAMES])
	var p: TimeOfDay = TimeOfDay.new()
	var order: PackedStringArray = []
	var night_s: int = 0
	var low: Array[String] = []
	var jumps: Array[String] = []
	var prev_dir: Vector3 = Vector3.ZERO
	var prev_moon: bool = false
	var darkest_key: float = INF
	for id: String in TimeOfDay.CYCLE_NAMES:
		darkest_key = minf(darkest_key, DayCycle.brightness(ArenaTimeOfDay.PRESETS[id]))
	var dark: Array[String] = []
	for s: int in int(c.loop_seconds):
		c.sample(float(s), p)
		if order.is_empty() or order[-1] != p.id:
			order.append(p.id)
		if c.is_hold(float(s)) and p.id == "night":
			night_s += 1
		if p.ambient_luminance() < TimeOfDay.MIN_AMBIENT_LUMINANCE - EPS:
			low.append("%d s: %.3f" % [s, p.ambient_luminance()])
		if DayCycle.brightness(p) < darkest_key - EPS:
			dark.append("%d s: %.3f" % [s, DayCycle.brightness(p)])
		var dir: Vector3 = p.light_direction()
		if s > 0 and p.is_moon == prev_moon and dir.dot(prev_dir) < cos(deg_to_rad(5.0)):
			jumps.append("%d s" % s)
		if s > 0 and p.is_moon != prev_moon and dir.y <= 0.0:  # dir points down while the light is above the horizon
			jumps.append("%d s: swapped above the horizon" % s)
		prev_dir = dir
		prev_moon = p.is_moon
	_check(order == PackedStringArray(["day", "golden_hour", "dusk", "night", "dusk", "golden_hour", "day"]),
			"cycle: day, golden hour, dusk, night, dawn, back to day (%s)" % [order])
	_check(night_s >= 120 and night_s <= 180, "cycle: full night lasts about a sixth of the loop (%d s)" % night_s)
	_check(dark.is_empty(), "cycle: never darker than its darkest preset, %.3f (%s)" % [darkest_key, dark.slice(0, 5)])
	_check(low.is_empty(), "cycle: ambient never under the readable-night floor (%s)" % [low.slice(0, 5)])
	_check(jumps.is_empty(), "cycle: the light never jumps more than 5 deg a second; sun and moon swap below the horizon (%s)" % [jumps.slice(0, 5)])
	c.sample(c.loop_seconds + 10.0, p)
	var q: TimeOfDay = TimeOfDay.new()
	c.sample(10.0, q)
	_check(p.sky_top.is_equal_approx(q.sky_top) and is_equal_approx(p.light_elevation, q.light_elevation), "cycle: wraps after a full loop")
	c.sample(-5.0, p)
	c.sample(c.loop_seconds - 5.0, q)
	_check(p.sky_top.is_equal_approx(q.sky_top), "cycle: a time before the start (an unsynced clock) wraps too")
	for id: String in TimeOfDay.CYCLE_NAMES:
		c.sample(c.start_seconds(id), p)
		_check(p.id == id and p.sky_top.is_equal_approx((ArenaTimeOfDay.PRESETS[id] as TimeOfDay).sky_top),
				"cycle: starting at %s plays %s at once (%s)" % [id, id, p.id])
	var dawn: TimeOfDay = TimeOfDay.new()
	c.sample(c.start_seconds("dusk"), p)
	var dawn_s: float = -1.0
	for s: int in int(c.loop_seconds):
		c.sample(float(s), dawn)
		if float(s) > c.start_seconds("night") and dawn.id == "dusk" and c.is_hold(float(s)) == false and absf(dawn.light_elevation - p.light_elevation) < 0.5:
			dawn_s = s
			break
	_check(dawn_s > 0.0 and absf(angle_difference(deg_to_rad(dawn.light_azimuth), deg_to_rad(p.light_azimuth))) > deg_to_rad(90.0),
			"cycle: dawn's sun is on the other side from dusk's (dusk %.0f, dawn %.0f deg)" % [p.light_azimuth, dawn.light_azimuth])


## The arena on a running clock: it follows the cycle, and holds still between updates.
func _check_arena_cycle(arena: Node3D, tod: ArenaTimeOfDay) -> void:
	var t: Array[float] = [0.0]
	tod.use_cycle("day", 0)
	tod.cycle_clock = func() -> float: return t[0]
	_check(tod.cycling, "arena cycle: use_cycle starts the clock")
	tod.update_cycle()
	_check(tod.preset_name == "day", "arena cycle: day at the start (%s)" % tod.preset_name)
	var c: DayCycle = tod.cycle
	t[0] = (c.start_seconds("night") + c.start_seconds("night") + 60.0) * 0.5
	tod.update_cycle()
	var faults: PackedStringArray = _level_faults(arena, ArenaTimeOfDay.PRESETS["night"])
	_check(tod.preset_name == "night" and faults.is_empty(), "arena cycle: at night the arena plays night with night's lights (%s %s)" % [tod.preset_name, faults])
	var sun := tod.get_node(^"Sun") as DirectionalLight3D
	var before: float = sun.light_energy
	t[0] = c.start_seconds("golden_hour") - 20.0
	tod.update_cycle()
	_check(not is_equal_approx(sun.light_energy, before), "arena cycle: the sun changes as the clock moves")
	tod.use_preset("day")
	_check(not tod.cycling and tod.preset_name == "day", "arena cycle: use_preset stops the cycle")
