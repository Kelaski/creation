extends Node
## Lights that read as on (2026-12-10-small-map-redesign.md, Q3). Indoor lights are on at every
## hour (softer by day); street lamps come on from golden hour; a fixture's glowing part (bulb,
## tube, lens, lantern glass) follows its light: dull when off, well over the bloom threshold when
## on; a lamp post's light sits in its lantern, not beside it; a desk lamp is a cone pointing down.
##   tests/tools/run_headless.sh light_pop_check

const SMALL: String = "res://maps/arena_small_01.tscn"
const EPS: float = 0.001
## A lit fixture's glow must clear the environment's glow threshold by this factor to bloom.
const BLOOM_MARGIN: float = 2.5
## A fixture that is off glows no more than this (reads as dull glass).
const OFF_GLOW: float = 0.5
## Lamp posts: scene, and the lantern's center in the scene's frame (from street_py/props.py).
const LANTERNS: Dictionary[String, Vector3] = {
	"res://props/street/street_lamp.tscn": Vector3(0.0, 5.8, 0.0),
	"res://props/street/park_lamp.tscn": Vector3(0.0, 3.34, 0.0),
}

var _failed: int = 0


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _ready() -> void:
	get_tree().create_timer(170.0).timeout.connect(func() -> void: get_tree().quit(1))
	for id: String in TimeOfDay.NAMES:
		var p: TimeOfDay = ArenaTimeOfDay.PRESETS[id]
		_check(p.interior_level >= 0.5, "preset %s: indoor lights are on (level %.2f >= 0.5)" % [id, p.interior_level])
	var day: TimeOfDay = ArenaTimeOfDay.PRESETS["day"]
	var night: TimeOfDay = ArenaTimeOfDay.PRESETS["night"]
	_check(day.interior_level < night.interior_level, "indoor lights are softer by day (%.2f < %.2f)" % [day.interior_level, night.interior_level])
	_check(day.street_level == 0.0, "day: street lamps are off")
	_check((ArenaTimeOfDay.PRESETS["golden_hour"] as TimeOfDay).street_level > 0.0, "golden hour: street lamps are on")
	for path: String in LANTERNS:
		var lamp: Node3D = (load(path) as PackedScene).instantiate() as Node3D
		var l: Light3D = lamp.get_node_or_null(^"LampLight") as Light3D
		var d: float = l.position.distance_to(LANTERNS[path]) if l != null else INF
		_check(d <= 0.02, "%s: the light sits in the lantern (%.2f m off)" % [path.get_file(), d])
		_check(l != null and l.shadow_enabled, "%s: the lamp casts shadows" % path.get_file())
		lamp.free()
	await _check_arena()
	print("TEST %s" % ("PASS" if _failed == 0 else "FAIL (%d)" % _failed))
	get_tree().quit(0 if _failed == 0 else 1)


func _check_arena() -> void:
	var arena: Node3D = (load(SMALL) as PackedScene).instantiate() as Node3D
	add_child(arena)
	await get_tree().physics_frame
	await get_tree().physics_frame
	var tod := arena.get_node(^"TimeOfDay") as ArenaTimeOfDay
	var env: Environment = (tod.get_node(^"WorldEnvironment") as WorldEnvironment).environment
	# every fixture material in the arena, by group
	var mats: Dictionary[BaseMaterial3D, StringName] = {}
	for n: Node in arena.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = n as MeshInstance3D
		if mi.mesh == null:
			continue
		for s: int in mi.mesh.get_surface_count():
			var m: BaseMaterial3D = mi.get_active_material(s) as BaseMaterial3D
			if m == null or not m.emission_enabled:
				continue
			var g: StringName = ArenaTimeOfDay.glow_group(m)
			if g != &"":
				mats[m] = g
	var per: Dictionary[StringName, int] = {}
	for m: BaseMaterial3D in mats:
		per[mats[m]] = int(per.get(mats[m], 0)) + 1
	for g: StringName in TimeOfDay.GROUPS:
		_check(int(per.get(g, 0)) > 0, "small: has glowing fixtures in %s (%d)" % [g, int(per.get(g, 0))])
	for id: String in TimeOfDay.NAMES:
		var p: TimeOfDay = ArenaTimeOfDay.PRESETS[id]
		tod.use_preset(id)
		var bad: PackedStringArray = []
		for m: BaseMaterial3D in mats:
			var lv: float = p.level(mats[m])
			var e: float = m.emission_energy_multiplier
			var base: float = float(m.get_meta(ArenaTimeOfDay.BASE_GLOW_META, 0.0))
			var soft: bool = ArenaTimeOfDay.is_soft_glow(m)  # a display: glows softly, keeps its picture
			if base <= 0.0 or absf(e - base * ArenaTimeOfDay.glow_gain(lv, soft)) > EPS:
				bad.append("%s %.2f, want %.2f x gain(%.2f)" % [m.resource_name, e, base, lv])
			elif lv >= 0.99 and not soft and e < env.glow_hdr_threshold * BLOOM_MARGIN:
				bad.append("%s on at %.2f: under the bloom margin %.2f" % [m.resource_name, e, env.glow_hdr_threshold * BLOOM_MARGIN])
			elif lv <= 0.0 and not soft and e > OFF_GLOW:
				bad.append("%s off at %.2f: over %.2f" % [m.resource_name, e, OFF_GLOW])
		_check(bad.is_empty(), "small, %s: every fixture's glow follows its light (%d materials; wrong: %s)" % [id, mats.size(), bad])
	_check(env.glow_enabled and env.glow_bloom == 0.0, "the arena blooms only over its glow threshold (no haze on bright walls)")
	# desk lamps are cones pointing down
	var lamps: int = 0
	var wrong: PackedStringArray = []
	for n: Node in arena.find_children("Light_lamp*", "Light3D", true, false):
		lamps += 1
		var s: SpotLight3D = n as SpotLight3D
		if s == null or (-s.global_basis.z).dot(Vector3.DOWN) < 0.95:
			wrong.append(String(arena.get_path_to(n)))
	_check(lamps > 0 and wrong.is_empty(), "small: desk lamps are cones pointing down (%d lamps; wrong: %s)" % [lamps, wrong])
	arena.queue_free()
