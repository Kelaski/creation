extends MoveTestBase
## Screenshots of your first-person gun and ball hands (ViewHands) at the moments its reload, cycle
## and twirl move them: one PNG per pose into --out=<dir> (default user://view_hands_shots). Needs a
## window (not --headless):
##   <godot> --path . res://tests/tools/view_hands_shots.tscn -- --out=<dir>

## [weapon, label, state]: state keys reload (0..1), empty, full, hold, cycle, flourish.
const POSES: Array = [
	["ar", "idle", {}],
	["ar", "mag_out", {"reload": 0.25, "empty": true}],
	["ar", "mag_in", {"reload": 0.5, "empty": true}],
	["ar", "charge", {"reload": 0.8, "empty": true}],
	["shotgun", "idle", {}],
	["shotgun", "shell", {"reload": 0.2, "hold": 1.0}],
	["shotgun", "pump", {"cycle": 0.52}],
	["sniper", "idle", {}],
	["sniper", "bolt", {"reload": 0.25, "empty": true}],
	["sniper", "round", {"reload": 0.45, "empty": true}],
	["gl", "idle", {}],
	["gl", "load", {"reload": 0.25, "hold": 1.0}],
	["bat", "idle", {}],
	["bat", "twirl", {"flourish": 0.45}],
]

var _out: String = "user://view_hands_shots"


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
	DirAccess.make_dir_recursive_absolute(_out)
	await _setup(120.0)
	_place(Vector3(0.0, 1.0, 0.0))
	var vm: ViewModel = _p.view_model
	vm.setup(_p, true)
	vm.fov_ease = 0.0
	get_tree().root.size = Vector2i(1600, 900)
	var w: PlayerWeapon = _p.weapon
	for pose: Array in POSES:
		var id: String = pose[0]
		var s: Dictionary = pose[2]
		w.weapon_id = id
		w.ads_t = 0.0
		vm._process(0.0)  # rebuilds for the weapon
		var rt: float = w.reload_duration()
		var frac: float = float(s.get("reload", -1.0))
		w.ammo = 0 if bool(s.get("empty", false)) else 1
		w.reload_full = bool(s.get("full", false))
		w.reloading = rt * (1.0 - frac) if frac >= 0.0 else 0.0
		vm._reloading = frac >= 0.0
		vm._empty = bool(s.get("empty", true))
		vm._hold = float(s.get("hold", 0.0))
		vm._since_fire = float(s.get("cycle", 10.0)) * w.shot_interval()
		vm._flourish = float(s.get("flourish", -1.0))
		for i: int in 6:  # settle the hands' reach (0 delta keeps the pose where it was set)
			vm._hands.update(vm._animate(0.0)[2] as Dictionary, 0.05)
		vm._process(0.0)
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		var path: String = "%s/%s_%s.png" % [_out, id, pose[1]]
		get_viewport().get_texture().get_image().save_png(path)
		print("shot ", path)
	_finish()
