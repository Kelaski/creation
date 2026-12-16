extends Node3D
## Close-ups of how your hands hold each gun, from six sides, in a plain studio: one PNG per hold into
## --out=<dir>. The gun and gloves are the ones ViewModel draws, at the size it draws them. Needs a window
## (tools/run_background.sh). --weapon=<id> and --hold=a,b pick some:
##   tools/run_background.sh res://tests/tools/hand_hold_shots.tscn -- --out=<dir> [--weapon=ar] [--hold=front]

const SIDES: Array[Vector3] = [Vector3(-1, 0.1, 0.0), Vector3(1, 0.1, 0.0), Vector3(0, 0.15, -1), Vector3(0.0, 0.3, 1), Vector3(0.0, -1, 0.15), Vector3(-0.6, 0.6, 0.75)]
const NAMES: Array[String] = ["left", "right", "front", "back", "below", "player"]
const TILE: Vector2i = Vector2i(620, 520)

## [weapon, label, hand, the state WeaponModel.pose gets]
const HOLDS: Array = [
	["ar", "grip", &"R", {}], ["ar", "front", &"L", {}], ["ar", "mag", &"L", {"reload": 0.14, "empty": false}], ["ar", "mag_new", &"L", {"reload": 0.5, "empty": false}],
	["ar", "base", &"L", {"reload": 0.67, "empty": false}], ["ar", "rack", &"R", {"reload": 0.72, "empty": true}],
	["shotgun", "grip", &"R", {}], ["shotgun", "pump", &"L", {}], ["shotgun", "shell", &"L", {"reload": 0.28, "hold": 1.0}], ["shotgun", "push", &"L", {"reload": 0.6, "hold": 1.0}], ["shotgun", "push_in", &"L", {"reload": 0.77, "hold": 1.0}],
	["sniper", "grip", &"R", {}], ["sniper", "front", &"L", {}], ["sniper", "bolt", &"R", {"reload": 0.1, "empty": true}], ["sniper", "bolt_up", &"R", {"reload": 0.17, "empty": true}], ["sniper", "bolt_shot", &"R", {"cycle": 0.5}], ["sniper", "under", &"L", {"reload": 0.45, "empty": true}], ["sniper", "round", &"R", {"reload": 0.42, "empty": true}], ["sniper", "push", &"R", {"reload": 0.552, "empty": true}],
	["gl", "grip", &"R", {}], ["gl", "front", &"L", {}],
	["gl", "can", &"L", {"reload": 0.36, "hold": 1.0}], ["gl", "push", &"L", {"reload": 0.5, "hold": 1.0}],
	["bat", "right", &"R", {}], ["bat", "left", &"L", {}],
]

var _out: String = "user://hand_hold_shots"


func _ready() -> void:
	var only: String = ""
	var names: PackedStringArray = []
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
		elif a.begins_with("--weapon="):
			only = a.trim_prefix("--weapon=")
		elif a.begins_with("--hold="):
			names = a.trim_prefix("--hold=").split(",")
	DirAccess.make_dir_recursive_absolute(_out)
	get_tree().root.size = TILE
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.30, 0.33, 0.37)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color.WHITE
	env.environment.ambient_light_energy = 0.55
	add_child(env)
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.near = 0.01
	add_child(cam)
	var sun := DirectionalLight3D.new()
	sun.light_energy = 0.9
	cam.add_child(sun)
	sun.rotation_degrees = Vector3(-35.0, 25.0, 0.0)
	for h: Array in HOLDS:
		if (only != "" and h[0] != only) or (not names.is_empty() and not h[1] in names):
			continue
		await _shoot(h, cam)
	get_tree().quit()


func _shoot(hold: Array, cam: Camera3D) -> void:
	var id: String = hold[0]
	var model: Node3D = WeaponModel.build(id, true)
	add_child(model)
	var size: float = WeaponModel.view_scale(id)
	model.scale = Vector3.ONE * size
	var hands := ViewHands.new()
	var skin: StandardMaterial3D = ViewHands.base_material()
	skin.albedo_color = Color(0.25, 0.55, 0.9)
	hands.attach(model, size, skin)
	for n: StringName in ViewHands.HANDS:
		var mi := hands.node(n) as MeshInstance3D
		mi.layers = 1
		for s: int in mi.mesh.get_surface_count():
			if mi.get_surface_override_material(s) != skin:
				mi.set_surface_override_material(s, ViewHands.leather_material())
	for i: int in 8:
		hands.update(WeaponModel.pose(model, id, hold[3])[2] as Dictionary, 0.05)
	model.transform = Transform3D(Basis.from_scale(Vector3.ONE * size), Vector3.ZERO)
	var glove := hands.node(hold[2]) as MeshInstance3D
	var mid: Vector3 = glove.global_transform * Vector3.ZERO
	for i: int in SIDES.size():
		cam.size = 0.17
		cam.look_at_from_position(mid + SIDES[i].normalized(), mid, Vector3.UP if absf(SIDES[i].normalized().y) < 0.9 else Vector3.FORWARD)
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s_%s_%d.png" % [_out, id, hold[1], i])
	model.queue_free()
	await get_tree().process_frame
