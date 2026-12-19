extends MoveTestBase
## Screenshots of the body's animations (docs/decisions/2026-12-08-player-animations.md): two rows of
## players, each held in one state (idle, runs, crouch, slide, jump, fall, wall runs, mantle, aiming
## up and down, a reload), from the front, the side and an angle, at a few moments of their cycles.
## One PNG per shot into --out=<dir> (default user://player_anim_shots). Needs a window:
##   <godot> --path . res://tests/tools/player_anim_shots.tscn -- --out=<dir> [--only=<label>,...] [--hold=<frames>]
## --close: each one's hands on the gun instead, from both sides, the front, below and over the shoulder.

const SPOT: Vector3 = Vector3(50, 0.05, 80)
const GAP: float = 1.7
## label, weapon, velocity in the body's frame (x right, y up, z back), then motor fields
const SETUPS: Array[Dictionary] = [
	{"label": "idle", "weapon": "ar"},
	{"label": "stand_shotgun", "weapon": "shotgun"},
	{"label": "stand_sniper", "weapon": "sniper"},
	{"label": "stand_gl", "weapon": "gl"},
	{"label": "run_f", "weapon": "ar", "vel": Vector3(0, 0, -7.4)},
	{"label": "run_r", "weapon": "shotgun", "vel": Vector3(5, 0, 0)},
	{"label": "run_bl", "weapon": "gl", "vel": Vector3(-3.5, 0, 3.5)},
	{"label": "crouch", "weapon": "sniper", "crouching": true},
	{"label": "crouch_f", "weapon": "ar", "crouching": true, "vel": Vector3(0, 0, -2.8)},
	{"label": "slide", "weapon": "shotgun", "sliding": true, "crouching": true, "vel": Vector3(0, 0, -9)},
	{"label": "jump", "weapon": "ar", "jump": true, "vel": Vector3(0, 5, -5)},
	{"label": "fall", "weapon": "sniper", "vel": Vector3(0, -8, -4)},
	{"label": "wallrun_r", "weapon": "ar", "wallrunning": true, "wall_side": 1, "vel": Vector3(0, 0, -8)},
	{"label": "wallrun_l", "weapon": "shotgun", "wallrunning": true, "wall_side": -1, "vel": Vector3(0, 0, -8)},
	{"label": "mantle", "weapon": "ar", "mantle_t": 0.3},
	{"label": "aim_up", "weapon": "gl", "pitch": 0.9},
	{"label": "aim_down", "weapon": "sniper", "pitch": -0.9},
	{"label": "bat", "weapon": "bat"},
	{"label": "reload", "weapon": "ar", "reload": true},
	{"label": "grapple", "weapon": "ar", "grapple": Vector3(-2.0, 6.0, -5.0), "vel": Vector3(0, 3, -8)},
	{"label": "magnet", "weapon": "shotgun", "cast": "magnet"},
	{"label": "phantom", "weapon": "ar", "phasing": 5.0, "vel": Vector3(0, 0, -5)},
	{"label": "hider", "weapon": "sniper", "phasing": 0.0, "hunch_only": true},
	{"label": "doublejump", "weapon": "ar", "jump": Motor.JumpKind.DOUBLE, "vel": Vector3(0, 5, -5)},
	{"label": "rocketjump", "weapon": "gl", "jump": Motor.JumpKind.ROCKET, "vel": Vector3(0, 9, -3)},
	{"label": "dash", "weapon": "ar", "cast": "warp"},
	{"label": "punch_ar", "weapon": "ar", "punch": true},
	{"label": "punch_shotgun", "weapon": "shotgun", "punch": true},
	{"label": "punch_sniper", "weapon": "sniper", "punch": true},
	{"label": "punch_gl", "weapon": "gl", "punch": true},
	{"label": "punch_bat", "weapon": "bat", "punch": true},
]

var _out: String = "user://player_anim_shots"
var _only: PackedStringArray = []
var _close: bool = false
var _hold: int = 7  ## frames each view is held before its shot (long with --write-movie, for a capture)
var _cam: Camera3D
var _players: Array[Player] = []
var _casts: Dictionary[Player, String] = {}  ## the ability each uses just before every shot


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
		elif a.begins_with("--hold="):
			_hold = maxi(int(a.trim_prefix("--hold=")), 1)
		elif a == "--close":
			_close = true
		elif a.begins_with("--only="):
			_only = a.trim_prefix("--only=").split(",")
	DirAccess.make_dir_recursive_absolute(_out)
	await _setup(160.0)
	get_tree().root.size = Vector2i(1920, 1080)
	_p.global_position = SPOT + Vector3(0, 0, 40)  # the test base's player, out of the way
	var per_row: int = 8
	var n: int = 0
	for s: Dictionary in SETUPS:
		if not _only.is_empty() and not String(s.label) in _only:
			continue
		var p: Player = PLAYER_SCENE.instantiate() as Player
		add_child(p)
		await get_tree().physics_frame
		p.set_physics_process(false)
		p.input.set_multiplayer_authority(2)
		p.refresh_owner()
		var cols: int = mini(per_row, SETUPS.size() if _only.is_empty() else _only.size())
		p.global_position = SPOT + Vector3((float(n % per_row) - float(cols - 1) * 0.5) * GAP, 0, float(n / per_row) * 3.0)
		p.weapon.weapon_id = String(s.weapon)
		p.visuals.set_color(PlayerColors.PALETTE[n % PlayerColors.PALETTE.size()])
		for k: String in ["crouching", "sliding", "wallrunning", "wall_side", "mantle_t", "pitch"]:
			if s.has(k):
				p.motor.set(k, s[k])
		p.velocity = p.global_basis * (s.get("vel", Vector3.ZERO) as Vector3)
		if s.has("jump"):
			if s.jump is int:
				p.motor.last_jump_kind = int(s.jump)
			p.motor.jump_count += 1
		if s.has("grapple"):
			p.slots.grapple_state = AbilitySlots.GrappleState.ATTACHED
			p.slots.grapple_point = p.global_position + p.global_basis * (s.grapple as Vector3)
		if s.has("phasing"):
			p.slots.phasing = float(s.phasing)
		if s.has("hunch_only"):
			p.visuals.animator().hider_hunch = 0.65
			p.slots.active = null
			p.visuals.animator().set_meta(&"huddle", true)
		if s.has("punch"):  # held where it lands
			for i: int in 3:  # its gun is built by then
				await get_tree().process_frame
			p.world_model._act.punched(1.0e6)
			p.world_model._act._jab = 0.17
		if s.has("cast"):
			_casts[p] = String(s.cast)
		if s.has("reload"):
			p.weapon.ammo = 0
			p.weapon.reloading = true
			p.weapon.reload_count += 1
		var tag := Label3D.new()
		tag.text = String(s.label)
		tag.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		tag.pixel_size = 0.004
		tag.position = Vector3(0, 2.05, 0)
		tag.no_depth_test = true
		p.add_child(tag)
		_players.append(p)
		n += 1
	_cam = Camera3D.new()
	add_child(_cam)
	_cam.current = true
	_cam.fov = 50.0
	if _close:
		_cam.near = 0.01
		_cam.fov = 35.0
		for i: int in 20:
			await get_tree().process_frame
		for p: Player in _players:
			var name_tag: String = (p.get_child(-1) as Label3D).text
			(p.get_child(-1) as Label3D).visible = false
			for q: Player in _players:
				q.visible = q == p
			var gun: Transform3D = (p.world_model._model as Node3D).global_transform
			var at: Vector3 = gun * ((p.world_model.hand_point(&"R") + p.world_model.hand_point(&"L")) * 0.5)
			var views: Array[Vector3] = [Vector3(-1.1, 0.1, 0), Vector3(1.1, 0.1, 0), Vector3(-0.5, 0.2, -1.0), Vector3(-0.4, -1.0, 0.1), Vector3(0.6, 0.6, 0.7)]
			for v: int in views.size():
				_look(at + p.global_basis * views[v], at)
				await _shot("close_%s_%d" % [name_tag, v])
		_finish()
		return
	var rows: int = (n + per_row - 1) / per_row
	var mid: Vector3 = SPOT + Vector3(0, 0.9, float(rows - 1) * 1.5)
	var back: float = 2.0 + float(mini(n, per_row)) * 0.8
	for t: int in 3:
		_look(mid + Vector3(0, 2.6 if rows > 1 else 0.3, -back), mid)
		await _shot("front_%d" % t)
		_look(mid + Vector3(back * 0.95, 0.5, -back * 0.3), mid)
		await _shot("angle_%d" % t)
		_look(mid + Vector3(-back * 0.6, 0.9, back * 0.75), mid)
		await _shot("behind_%d" % t)
	_finish()


func _look(from: Vector3, to: Vector3) -> void:
	_cam.global_position = from
	_cam.look_at(to)


func _shot(label: String) -> void:
	for p: Player in _casts:
		p.slots.active = load("res://abilities/active/%s.tres" % _casts[p]) as Ability
		p.slots.active_use_count += 1
	for p: Player in _players:
		if p.visuals.animator().has_meta(&"huddle"):
			p.visuals.animator().pose().tuck = 1.0
			p.visuals.animator().phantom_hunch = 0.65
			p.slots.phasing = 5.0  # drawn hunched and tucked like Hider, without its cloak
		if p.motor.last_jump_kind != Motor.JumpKind.GROUND:
			p.motor.jump_count += 1
	for i: int in _hold:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var path: String = "%s/%s.png" % [_out, label]
	get_viewport().get_texture().get_image().save_png(path)
	print("shot ", path)
