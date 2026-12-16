extends MoveTestBase
## Screenshots of your first-person gun and gloves (ViewHands) at the moments its reload, cycle
## and twirl move them: one PNG per pose into --out=<dir> (default user://view_hands_shots). Needs a
## window (not --headless). --weapon-fov=<deg> draws the gun at that weapon FOV (vertical; default the setting's) and
## --fov=<deg> sets the camera's:
## --weapon=<id> shoots only that gun's poses:
##   <godot> --path . res://tests/tools/view_hands_shots.tscn -- --out=<dir> [--weapon-fov=60] [--fov=120] [--weapon=ar]

## [weapon, label, state]: state keys reload (0..1), empty, full, hold, cycle, flourish, chest (0..1), ads (0..1), swing (0..1), left (a ViewModel.LEFT_HOLDS key),
## draw / inspect (0..1 through GunShow's moves).
const POSES: Array = [
	["ar", "idle", {}],
	["ar", "empty_05", {"reload": 0.050, "empty": true}],
	["ar", "empty_12", {"reload": 0.120, "empty": true}],
	["ar", "empty_16", {"reload": 0.160, "empty": true}],
	["ar", "empty_20", {"reload": 0.200, "empty": true}],
	["ar", "empty_28", {"reload": 0.280, "empty": true}],
	["ar", "empty_35", {"reload": 0.350, "empty": true}],
	["ar", "empty_40", {"reload": 0.400, "empty": true}],
	["ar", "empty_44", {"reload": 0.440, "empty": true}],
	["ar", "empty_50", {"reload": 0.500, "empty": true}],
	["ar", "empty_56", {"reload": 0.560, "empty": true}],
	["ar", "empty_62", {"reload": 0.620, "empty": true}],
	["ar", "empty_68", {"reload": 0.680, "empty": true}],
	["ar", "empty_74", {"reload": 0.745, "empty": true}],
	["ar", "empty_77", {"reload": 0.770, "empty": true}],
	["ar", "empty_80", {"reload": 0.800, "empty": true}],
	["ar", "empty_88", {"reload": 0.880, "empty": true}],
	["ar", "tac_06", {"reload": 0.060, "empty": false}],
	["ar", "tac_14", {"reload": 0.140, "empty": false}],
	["ar", "tac_19", {"reload": 0.190, "empty": false}],
	["ar", "tac_25", {"reload": 0.250, "empty": false}],
	["ar", "tac_30", {"reload": 0.300, "empty": false}],
	["ar", "tac_34", {"reload": 0.340, "empty": false}],
	["ar", "tac_42", {"reload": 0.420, "empty": false}],
	["ar", "tac_46", {"reload": 0.460, "empty": false}],
	["ar", "tac_50", {"reload": 0.500, "empty": false}],
	["ar", "tac_56", {"reload": 0.560, "empty": false}],
	["ar", "tac_60", {"reload": 0.600, "empty": false}],
	["ar", "tac_66", {"reload": 0.660, "empty": false}],
	["ar", "tac_75", {"reload": 0.750, "empty": false}],
	["ar", "tac_83", {"reload": 0.830, "empty": false}],
	["ar", "draw_20", {"draw": 0.20}],
	["ar", "draw_40", {"draw": 0.40}],
	["ar", "draw_54", {"draw": 0.54}],
	["ar", "inspect_12", {"inspect": 0.12}],
	["ar", "inspect_36", {"inspect": 0.36}],
	["ar", "inspect_46", {"inspect": 0.46}],
	["ar", "inspect_55", {"inspect": 0.55}],
	["ar", "inspect_70", {"inspect": 0.70}],
	["ar", "inspect_78", {"inspect": 0.78}],
	["ar", "chest", {"chest": 1.0}],
	["ar", "aim", {"ads": 1.0}],
	["shotgun", "aim", {"ads": 1.0}],
	["ar", "aim_half", {"ads": 0.5}],
	["ar", "aim_kick", {"ads": 1.0, "cycle": 0.1}],
	["shotgun", "idle", {}],
	["shotgun", "shell_05", {"reload": 0.05, "hold": 1.0}],
	["shotgun", "shell_15", {"reload": 0.15, "hold": 1.0}],
	["shotgun", "shell_22", {"reload": 0.22, "hold": 1.0}],
	["shotgun", "shell_28", {"reload": 0.28, "hold": 1.0}],
	["shotgun", "shell_36", {"reload": 0.36, "hold": 1.0}],
	["shotgun", "shell_42", {"reload": 0.42, "hold": 1.0}],
	["shotgun", "shell_55", {"reload": 0.55, "hold": 1.0}],
	["shotgun", "shell_68", {"reload": 0.68, "hold": 1.0}],
	["shotgun", "shell_74", {"reload": 0.74, "hold": 1.0}],
	["shotgun", "shell_78", {"reload": 0.78, "hold": 1.0}],
	["shotgun", "shell_88", {"reload": 0.88, "hold": 1.0}],
	["shotgun", "full_02", {"reload": 0.020, "empty": true, "full": true}],
	["shotgun", "full_05", {"reload": 0.050, "empty": true, "full": true}],
	["shotgun", "full_10", {"reload": 0.100, "empty": true, "full": true}],
	["shotgun", "full_14", {"reload": 0.140, "empty": true, "full": true}],
	["shotgun", "full_20", {"reload": 0.200, "empty": true, "full": true}],
	["shotgun", "full_80", {"reload": 0.800, "empty": true, "full": true}],
	["shotgun", "full_83", {"reload": 0.830, "empty": true, "full": true}],
	["shotgun", "full_85", {"reload": 0.852, "empty": true, "full": true}],
	["shotgun", "full_88", {"reload": 0.882, "empty": true, "full": true}],
	["shotgun", "full_91", {"reload": 0.908, "empty": true, "full": true}],
	["shotgun", "full_93", {"reload": 0.933, "empty": true, "full": true}],
	["shotgun", "full_97", {"reload": 0.966, "empty": true, "full": true}],
	["shotgun", "pump_03", {"cycle": 0.03}],
	["shotgun", "pump_16", {"cycle": 0.16}],
	["shotgun", "pump_40", {"cycle": 0.40}],
	["shotgun", "pump_43", {"cycle": 0.43}],
	["shotgun", "pump_52", {"cycle": 0.52}],
	["shotgun", "pump_59", {"cycle": 0.59}],
	["shotgun", "pump_70", {"cycle": 0.70}],
	["shotgun", "draw_15", {"draw": 0.15}],
	["shotgun", "draw_30", {"draw": 0.30}],
	["shotgun", "draw_38", {"draw": 0.38}],
	["shotgun", "draw_50", {"draw": 0.50}],
	["shotgun", "draw_57", {"draw": 0.57}],
	["shotgun", "draw_66", {"draw": 0.66}],
	["shotgun", "inspect_12", {"inspect": 0.120}],
	["shotgun", "inspect_36", {"inspect": 0.360}],
	["shotgun", "inspect_47", {"inspect": 0.470}],
	["shotgun", "inspect_55", {"inspect": 0.550}],
	["shotgun", "inspect_70", {"inspect": 0.700}],
	["shotgun", "inspect_78", {"inspect": 0.775}],
	["shotgun", "chest", {"chest": 1.0}],
	["shotgun", "aim_half", {"ads": 0.5}],
	["sniper", "idle", {}],
	["sniper", "bolt", {"reload": 0.25, "empty": true}],
	["sniper", "round", {"reload": 0.45, "empty": true}],
	["sniper", "bolt_home", {"reload": 0.7, "empty": true}],
	["sniper", "cycle", {"cycle": 0.44}],
	["sniper", "chest", {"chest": 1.0}],
	["sniper", "aim_half", {"ads": 0.5}],
	["gl", "idle", {}],
	["gl", "load_10", {"reload": 0.10, "hold": 1.0}],
	["gl", "load_16", {"reload": 0.16, "hold": 1.0}],
	["gl", "load_20", {"reload": 0.20, "hold": 1.0}],
	["gl", "load_25", {"reload": 0.25, "hold": 1.0}],
	["gl", "load_31", {"reload": 0.31, "hold": 1.0}],
	["gl", "load_36", {"reload": 0.36, "hold": 1.0}],
	["gl", "load_46", {"reload": 0.46, "hold": 1.0}],
	["gl", "load_49", {"reload": 0.49, "hold": 1.0}],
	["gl", "load_52", {"reload": 0.52, "hold": 1.0}],
	["gl", "load_64", {"reload": 0.64, "hold": 1.0}],
	["gl", "load_72", {"reload": 0.72, "hold": 1.0}],
	["gl", "load_90", {"reload": 0.90, "hold": 1.0}],
	["gl", "chest", {"chest": 1.0}],
	["gl", "draw_10", {"draw": 0.10}],
	["gl", "draw_25", {"draw": 0.25}],
	["gl", "draw_40", {"draw": 0.40}],
	["gl", "draw_55", {"draw": 0.55}],
	["gl", "draw_78", {"draw": 0.78}],
	["gl", "inspect_12", {"inspect": 0.12}],
	["gl", "inspect_30", {"inspect": 0.30}],
	["gl", "inspect_38", {"inspect": 0.38}],
	["gl", "inspect_45", {"inspect": 0.45}],
	["gl", "inspect_52", {"inspect": 0.52}],
	["gl", "inspect_60", {"inspect": 0.60}],
	["gl", "inspect_74", {"inspect": 0.74}],
	["gl", "inspect_78", {"inspect": 0.78}],
	["gl", "inspect_84", {"inspect": 0.84}],
	["gl", "inspect_92", {"inspect": 0.92}],
	["gl", "kick", {"cycle": 0.02}],
	["gl", "aim_half", {"ads": 0.5}],
	["bat", "idle", {}],
	["bat", "twirl", {"flourish": 0.45}],
	["bat", "swing_half", {"swing": 0.5}],
	["bat", "swing", {"swing": 1.0}],
	["bat", "rope", {"left": &"rope"}],
	["ar", "rope", {"left": &"rope"}],
	["ar", "magnet", {"left": &"magnet"}],
]

var _out: String = "user://view_hands_shots"


func _ready() -> void:
	var fov: float = 0.0
	var only: String = ""
	var poses: PackedStringArray = []  # --pose=a,b: just these
	var moments: Array = []  # --at= (after --weapon=)
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
		elif a.begins_with("--weapon-fov="):
			GameSettings.weapon_fov = float(a.trim_prefix("--weapon-fov="))
		elif a.begins_with("--weapon="):
			only = a.trim_prefix("--weapon=")
		elif a.begins_with("--pose="):
			poses = a.trim_prefix("--pose=").split(",")
		elif a.begins_with("--at="):  # any moments: 0.3 (the reload from empty), or draw:0.3, inspect:0.5, cycle:0.4
			for m: String in a.trim_prefix("--at=").split(","):
				var kind: String = m.get_slice(":", 0) if ":" in m else "reload"
				var t: String = m.get_slice(":", m.count(":"))
				moments.append([only, "%s_%s" % [kind, t.replace(".", "")], {kind: float(t), "empty": true}])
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
	_p.ability_visuals.set_process(false)  # it would take the rope or magnet away again
	vm.set_process(false)  # posed by hand below: its own frames would ease the pose away
	get_tree().root.size = Vector2i(1920, 1080)
	var w: PlayerWeapon = _p.weapon
	for pose: Array in (POSES if moments.is_empty() else moments):
		var id: String = pose[0]
		if (only != "" and id != only) or (not poses.is_empty() and not pose[1] in poses):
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
		vm._full = w.reload_full
		vm._hold = float(s.get("hold", 0.0))
		vm._since_fire = float(s.get("cycle", 10.0)) * w.shot_interval()
		for kind: StringName in [GunShow.DRAW, GunShow.INSPECT]:
			if s.has(String(kind)):
				vm._show.play(kind, id)
				vm._show._t = s[String(kind)]
		vm._flourish = float(s.get("flourish", -1.0))
		w.swing_t = float(s.get("swing", 0.0))
		vm.set_left_hold(s.get("left", &""))
		vm._chest_w = float(s.get("chest", 0.0))  # held: a 0 delta does not ease it
		for i: int in 6:  # settle the hands' reach (0 delta keeps the pose where it was set)
			var holds: Dictionary = (vm._animate(0.0)[2] as Dictionary).duplicate()
			if vm.left_hold() != &"":
				holds[&"L"] = [ViewHands.VIEW, (ViewModel.LEFT_HOLDS[vm.left_hold()] as Array)[0], vm.left_hold()]
			vm._hands.update(holds, 0.05)
		vm._process(0.0)
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		var path: String = "%s/%s_%s.png" % [_out, id, pose[1]]
		get_viewport().get_texture().get_image().save_png(path)
		print("shot ", path)
		vm._show.stop(true)
	_finish()
