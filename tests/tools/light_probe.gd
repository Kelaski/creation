extends Node
## Lists an arena's tod_* lights with their type, group, energy, shadow and the nearest glowing
## (emissive) surface, and every emissive material with its strength. For the lights pass: is each
## light at its fixture, and does the fixture glow?
##   godot --headless --path . res://tests/tools/light_probe.tscn -- --arena=small

const ARENAS: Dictionary[String, String] = {
	"small": "res://maps/arena_small_01.tscn",
	"medium": "res://maps/arena_medium_01.tscn",
	"large": "res://maps/arena_large_01.tscn",
}


func _ready() -> void:
	get_tree().create_timer(300.0).timeout.connect(func() -> void: get_tree().quit(1))
	var which: String = "small"
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--arena="):
			which = a.trim_prefix("--arena=")
	var arena: Node3D = (load(ARENAS[which]) as PackedScene).instantiate() as Node3D
	add_child(arena)
	await get_tree().process_frame
	# every emissive surface: its world box centre and material
	var glows: Array[Array] = []
	var mats: Dictionary[String, Array] = {}
	for n: Node in arena.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = n as MeshInstance3D
		if mi.mesh == null:
			continue
		for s: int in mi.mesh.get_surface_count():
			var m: BaseMaterial3D = mi.get_active_material(s) as BaseMaterial3D
			if m == null or not m.emission_enabled:
				continue
			var key: String = "%s|%s" % [m.resource_name, m.resource_path.get_file()]
			if not mats.has(key):
				mats[key] = [m.emission_energy_multiplier, 0]
			mats[key][1] = int(mats[key][1]) + 1
			var box: AABB = mi.global_transform * mi.get_aabb()
			glows.append([box, key, mi.mesh.get_surface_count()])
	print("EMISSIVE MATERIALS (name|file: strength, surfaces)")
	for k: String in mats:
		print("  %s: %.2f, %d" % [k, mats[k][0], mats[k][1]])
	var by_kind: Dictionary[String, int] = {}
	var far: int = 0
	for n: Node in arena.find_children("*", "Light3D", true, false):
		var l: Light3D = n as Light3D
		if l is DirectionalLight3D:
			continue
		var group: String = ""
		for g: StringName in TimeOfDay.GROUPS:
			if l.is_in_group(g):
				group = String(g)
		var best: float = INF
		var best_key: String = "-"
		for g: Array in glows:
			var box: AABB = g[0]
			var p: Vector3 = l.global_position
			var q: Vector3 = p.clamp(box.position, box.end)
			var d: float = p.distance_to(q)
			if d < best:
				best = d
				best_key = g[1]
		var kind: String = "%s %s shadow=%s" % [l.get_class(), group, l.shadow_enabled]
		by_kind[kind] = int(by_kind.get(kind, 0)) + 1
		if best > 0.3:
			far += 1
			print("FAR %.2f m  %s  e=%.2f  %s  nearest=%s" % [best, arena.get_path_to(l), l.light_energy, kind, best_key])
	print("LIGHTS BY KIND")
	for k: String in by_kind:
		print("  %s: %d" % [k, by_kind[k]])
	print("lights farther than 0.3 m from any glowing surface: %d" % far)
	get_tree().quit(0)
