extends MoveTestBase
## Sketches of the first-person hands on your guns: the hand meshes in --glb=<file> (nodes
## Hand<A, B, C>_<R, L>) in place of the balls, one PNG per option and pose into --out=<dir>.
##   tools/run_background.sh res://tests/tools/look_test/hand_sketch.tscn -- --glb=<file> --out=<dir>

## [weapon, label, state, right hand, left hand]; a hand: [offset (m), which way the thumb side points,
## which way the palm sits from what it holds], in the gun's frame, and "fist" for the closed hand.
const GRIP: Array = [Vector3(0.0, 0.0, 0.0), Vector3(0.0, 0.95, -0.3), Vector3(0.5, 0.0, 0.85)]
const UNDER: Array = [Vector3(0.0, 0.015, 0.0), Vector3(0.0, 0.0, -1.0), Vector3(-0.35, -0.95, 0.0)]
const POSES: Array = [
	["gl", "idle", {}, GRIP, [Vector3.ZERO, Vector3.UP, Vector3(-0.7, 0.0, 0.7)]],
	["gl", "load", {"reload": 0.2, "hold": 1.0}, GRIP, [Vector3.ZERO, Vector3(0.0, 0.2, -1.0), Vector3(-0.8, -0.6, 0.0)]],
	["ar", "idle", {}, GRIP, UNDER],
	["ar", "charge_back", {"reload": 0.8, "empty": true}, GRIP, [Vector3(0.0, -0.02, 0.0), Vector3(0.0, 0.0, 1.0), Vector3(-0.7, 0.7, 0.0), "fist"]],
	["sniper", "cycle", {"cycle": 0.44}, [Vector3(0.0, 0.0, 0.0), Vector3(0.0, 0.2, -1.0), Vector3(1.0, 0.1, 0.2), "fist"], UNDER],
]

var _out: String = "user://hand_sketch"


func _ready() -> void:
	var glb: String = ""
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
		elif a.begins_with("--glb="):
			glb = a.trim_prefix("--glb=")
	DirAccess.make_dir_recursive_absolute(_out)
	await _setup(200.0)
	var doc := GLTFDocument.new()
	var st := GLTFState.new()
	doc.append_from_file(glb, st)
	var lib: Node = doc.generate_scene(st)
	_place(Vector3(0.0, 1.0, 0.0))
	var vm: ViewModel = _p.view_model
	vm.setup(_p, true)
	vm.set_hand_color(Color(0.2, 0.45, 0.85))
	vm.fov_ease = 0.0
	_p.ability_visuals.set_process(false)
	vm.set_process(false)
	get_tree().root.size = Vector2i(1920, 1080)
	var w: PlayerWeapon = _p.weapon
	for option: String in ["A", "B", "C"]:
		for pose: Array in POSES:
			var s: Dictionary = pose[2]
			w.weapon_id = pose[0]
			vm._process(0.0)
			var frac: float = float(s.get("reload", -1.0))
			w.ammo = 0 if bool(s.get("empty", false)) else 1
			w.reloading = w.reload_duration() * (1.0 - frac) if frac >= 0.0 else 0.0
			vm._reloading = frac >= 0.0
			vm._empty = bool(s.get("empty", true))
			vm._hold = float(s.get("hold", 0.0))
			vm._since_fire = float(s.get("cycle", 10.0)) * w.shot_interval()
			for i: int in 6:
				vm._hands.update(vm._animate(0.0)[2] as Dictionary, 0.05)
			vm._process(0.0)
			for h: StringName in ViewHands.HANDS:
				var ball := vm._hands.node(h) as MeshInstance3D
				var fit: Array = pose[3] if h == &"R" else pose[4]
				var src := lib.get_node("Hand%s_%s%s" % [option, h, "F" if fit.size() > 3 else ""]) as MeshInstance3D
				ball.mesh = src.mesh
				ball.material_override = null
				for k: int in src.mesh.get_surface_count():
					var m := src.mesh.surface_get_material(k) as BaseMaterial3D
					if m.resource_name.begins_with("Main"):
						m.albedo_color = vm.hand_color()
					ball.set_surface_override_material(k, ViewModel.view_material(m, false))
				ball.position += fit[0] as Vector3
				ball.basis = _turn(h, fit[1] as Vector3, fit[2] as Vector3).scaled_local(ball.scale)
			await RenderingServer.frame_post_draw
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("%s/%s_%s_%s.png" % [_out, option, pose[0], pose[1]])
	lib.free()
	_finish()


## The hand's turn that points its thumb side to `thumb` and has its palm on the `palm` side.
static func _turn(h: StringName, thumb: Vector3, palm: Vector3) -> Basis:
	var side: float = 1.0 if h == &"R" else -1.0
	var from := _frame(Vector3.UP, Vector3(side, 0.0, 1.0))
	return _frame(thumb, palm) * from.inverse()


static func _frame(thumb: Vector3, palm: Vector3) -> Basis:
	var y: Vector3 = thumb.normalized()
	var p: Vector3 = (palm - y * palm.dot(y)).normalized()
	return Basis(p, y, p.cross(y))
