extends MoveTestBase
## Screenshots of your first-person gun and ball hands (ViewHands) at the moments its reload, cycle
## and twirl move them: one PNG per pose into --out=<dir> (default user://view_hands_shots). Needs a
## window (not --headless). --weapon-fov=<deg> draws the gun at that weapon FOV (default 100) and
## --fov=<deg> sets the camera's:
## --weapon=<id> shoots only that gun's poses:
##   <godot> --path . res://tests/tools/view_hands_shots.tscn -- --out=<dir> [--weapon-fov=60] [--fov=120] [--weapon=ar]

## [weapon, label, state]: state keys reload (0..1), empty, full, hold, cycle, flourish, chest (0..1), ads (0..1).
const POSES: Array = [
	["ar", "idle", {}],
	["ar", "mag_out", {"reload": 0.25, "empty": true}],
	["ar", "mag_in", {"reload": 0.5, "empty": true}],
	["ar", "charge", {"reload": 0.8, "empty": true}],
	["ar", "chest", {"chest": 1.0}],
	["ar", "aim", {"ads": 1.0}],
	["shotgun", "aim", {"ads": 1.0}],
	["ar", "aim_kick", {"ads": 1.0, "cycle": 0.1}],
	["shotgun", "idle", {}],
	["shotgun", "shell", {"reload": 0.2, "hold": 1.0}],
	["shotgun", "pump", {"cycle": 0.52}],
	["shotgun", "chest", {"chest": 1.0}],
	["sniper", "idle", {}],
	["sniper", "bolt", {"reload": 0.25, "empty": true}],
	["sniper", "round", {"reload": 0.45, "empty": true}],
	["sniper", "chest", {"chest": 1.0}],
	["gl", "idle", {}],
	["gl", "load", {"reload": 0.25, "hold": 1.0}],
	["gl", "chest", {"chest": 1.0}],
	["bat", "idle", {}],
	["bat", "twirl", {"flourish": 0.45}],
]

var _out: String = "user://view_hands_shots"


func _ready() -> void:
	var fov: float = 0.0
	var only: String = ""
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
		elif a.begins_with("--weapon-fov="):
			GameSettings.weapon_fov = float(a.trim_prefix("--weapon-fov="))
		elif a.begins_with("--weapon="):
			only = a.trim_prefix("--weapon=")
		elif a.begins_with("--fov="):
			fov = float(a.trim_prefix("--fov="))
	DirAccess.make_dir_recursive_absolute(_out)
	await _setup(120.0)
	_place(Vector3(0.0, 1.0, 0.0))
	var vm: ViewModel = _p.view_model
	if fov > 0.0:
		vm.base_fov = fov
	vm.setup(_p, true)
	vm.fov_ease = 0.0
	vm.set_process(false)  # posed by hand below: its own frames would ease the pose away
	get_tree().root.size = Vector2i(1920, 1080)
	var w: PlayerWeapon = _p.weapon
	for pose: Array in POSES:
		var id: String = pose[0]
		if only != "" and id != only:
			continue
		var s: Dictionary = pose[2]
		w.weapon_id = id
		w.ads_t = float(s.get("ads", 0.0))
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
		vm._chest_w = float(s.get("chest", 0.0))  # held: a 0 delta does not ease it
		for i: int in 6:  # settle the hands' reach (0 delta keeps the pose where it was set)
			vm._hands.update(vm._animate(0.0)[2] as Dictionary, 0.05)
		vm._process(0.0)
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		var path: String = "%s/%s_%s.png" % [_out, id, pose[1]]
		get_viewport().get_texture().get_image().save_png(path)
		print("shot ", path)
	_finish()
