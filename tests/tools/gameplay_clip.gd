extends Node
## Records a short clip of the real game: Training on the small map, a scripted player firing the
## launcher at the dummies in your own view with the HUD, then a camera that rides along with one
## grenade. Every drawn frame goes to <out>/<part>/NNNNN.jpg with its time in <out>/<part>.txt
## (ffmpeg concat list), the game's sound to <out>/play.wav (your speakers stay silent).
##   tools/run_background.sh res://tests/tools/gameplay_clip.tscn -- --out=<dir> [--show | --reloads] [--weapon=ar]
## --show records the launcher's animations instead, twice over: "mine" in your own view and "others"
## from a camera beside you (spawn draw, two hip shots, inspect, sprint, an aimed shot, a reload one at a time, then one from
## empty; the shotgun the same, pumped after each shot; another weapon shoots bursts and reloads once with rounds left); --reloads records just the two reloads, and a third broken off by a shot;
## --junk records the launcher inspected after each of three whole reloads (the finds in its spare chambers);
## --rounds records it reloaded one at a time after one, two and three shots;
## --deaths records ragdoll deaths: one through your own eyes, then every DeathStyle from the side;
##   with --censored, as they look with the blood censored; --only=LEG,RUN picks some (LEG, SHOULDER and RUN are
##   plain falls: hit there, or while running), --muscle=1.0, --muscle-time=0.45 and --fold=1 try other Ragdoll muscles;
## --moves records the body in the air and on walls: a slide, jumps with a double jump, a wall run and its jump;
## --abilities records what each ability does to the body: grapple, rocket jump, Warp, Phantom, a ledge, UAV, Magnet;
## --hits records the launcher and bat held, the bat swung and the launcher shot, then the body hit from each side;
## --body records how the body moves, from the side and then from the front: standing, runs every way, crouching.
## Then: ffmpeg -f concat -i play.txt -i play.wav -vf fps=60 -pix_fmt yuv420p clip.mp4

const MAIN_SCENE: PackedScene = preload("res://ui/main/main.tscn")
const STREET: Vector3 = Vector3(0.0, 0.1, 0.0)
const STREET_LOOK: Vector3 = Vector3(10.0, 0.1, 14.0)
const DUMMIES: Array[Vector2] = [Vector2(-0.5, 7.5), Vector2(4.0, 9.0), Vector2(-3.5, 9.5)]  ## right, ahead (m)
const FALL: float = 9.8  ## launcher.tres grenade_gravity
const SPEED: float = 25.0  ## launcher.tres launch_speed

const RELAY: String = "Match/InspectRelay"
const BESIDE: Vector3 = Vector3(-1.5, 0.1, -1.7)  ## the camera beside you, from your chest (your heading's frame)

var _gun: Dictionary = {"weapon": "gl", "active": "grapple", "passive": "blastshield"}
var _show: bool = false
var _reloads: bool = false
var _junk: bool = false
var _rounds: bool = false
var _body: bool = false
var _air: bool = false  ## --moves
var _abilities: bool = false
var _hits: bool = false
var _deaths: bool = false
var _only: PackedStringArray = []
var _watch_at: Vector3 = Vector3.INF  ## --deaths: what the standing camera looks at
var _body_from: Vector3 = Vector3.ZERO  ## --body: the camera from your chest (your heading's frame)
var _beside: bool = false  ## the chase camera follows you
var _out: String = "user://gameplay_clip"
var _main: Main
var _p: Player
var _combat: Combat
var _goal: Vector2 = Vector2.ZERO  ## yaw, pitch the view eases to
var _part: String = ""
var _list: PackedStringArray = []
var _frames: int = 0
var _last_us: int = 0
var _jobs: Array[int] = []
var _record: AudioEffectRecord
var _chase: Camera3D


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
		if a.begins_with("--only="):
			_only = a.trim_prefix("--only=").split(",")
		if a.begins_with("--fold="):
			Ragdoll.fold = float(a.trim_prefix("--fold="))
		if a.begins_with("--muscle="):
			Ragdoll.muscle = float(a.trim_prefix("--muscle="))
		if a.begins_with("--muscle-time="):
			Ragdoll.muscle_time = float(a.trim_prefix("--muscle-time="))
		if a.begins_with("--weapon="):
			_gun["weapon"] = a.trim_prefix("--weapon=")
		_reloads = _reloads or a == "--reloads"
		_junk = _junk or a == "--junk"
		_rounds = _rounds or a == "--rounds"
		_show = _show or _reloads or _junk or _rounds or a == "--show"
		_body = _body or a == "--body"
		_deaths = _deaths or a == "--deaths"
		_air = _air or a == "--moves"
		_abilities = _abilities or a == "--abilities"
		_hits = _hits or a == "--hits"
		if a == "--moves":
			_gun["passive"] = "double_jump"
	get_tree().create_timer(200.0).timeout.connect(func() -> void:
		print("CLIP FAIL: timed out")
		get_tree().quit(1))
	_main = MAIN_SCENE.instantiate() as Main
	get_tree().root.add_child.call_deferred(_main)
	await _main.ready
	get_tree().root.size = Vector2i(1920, 1080)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	_hear()
	await _wait(1.0)
	_main.host_training()
	await _wait(1.0)
	Lobby.settings["time_of_day"] = "day"
	Lobby.req_loadout.rpc(_gun["weapon"], _gun["active"], _gun["passive"])
	await _wait(0.3)
	Lobby.start_match()
	while _main.get_node_or_null(^"Match/Players/1") == null or _main.loading_shown():
		await get_tree().process_frame
	_p = _main.get_node(^"Match/Players/1") as Player
	_combat = _main.get_node(^"Match/Combat") as Combat
	await _wait(1.0)
	var spot: Array = _spot()
	var at: Vector3 = spot[0]
	var targets: Array = spot[1]
	print("CLIP spot %s, dummies %s" % [at, targets])
	_combat._ev_respawned(1, at + Vector3.UP * 0.1, NetworkTime.tick + 8, _p.health.max_hp, "clip", true, _gun)
	await _wait(1.0)
	Engine.max_fps = 60
	_look_at(targets[0])
	await _wait(2.5)  # spawn protection and the weapon settle
	if _deaths:
		for d: TrainingDummy in (_main.find_children("*", "TrainingMatch", true, false)[0] as TrainingMatch).dummies():
			d.global_position.y -= 50.0  # out of the way
		if _only.is_empty():
			await _die_first_person(at)
		_watch_body()
		_goal.x = _open_way(at) + PI
		GameSettings.censor_blood = "--censored" in OS.get_cmdline_user_args()
		for how: String in ["HEAD_POP", "CUT", "BITS", "LIMB", "BLAST", "RIDDLED", "HOME_RUN", "HEAD_OFF"] if _only.is_empty() else Array(_only):
			await _die(how, at)
	elif _air or _abilities or _hits:
		for d: TrainingDummy in (_main.find_children("*", "TrainingMatch", true, false)[0] as TrainingMatch).dummies():
			d.global_position.y -= 50.0  # out of the way
		_watch_body()
		_body = true  # the camera rides along
		_goal.x = _open_way(at)
		if _abilities:
			for id: String in ["grapple", "rocket_jump", "warp", "phantom", "mantle", "uav", "magnet"]:
				await _use(id, at)
		elif _hits:
			for part: String in ["gl", "bat", "hits"]:
				await _hit(part, at)
		else:
			for move: String in ["slide", "jump", "wall"]:
				await _move_about(move, at)
	elif _body:
		for d: TrainingDummy in (_main.find_children("*", "TrainingMatch", true, false)[0] as TrainingMatch).dummies():
			d.global_position.y -= 50.0  # out of the way
		_watch_body()
		for view: String in ["side", "front"]:
			_body_from = Vector3(-3.1, 0.1, -1.0) if view == "side" else Vector3(1.0, 0.25, -3.4)
			await _moves_body(view, at)
	elif _show:
		print("CLIP relay ", _main.get_node_or_null(RELAY) != null)
		await _moves("mine", at, targets)
		_watch_body()
		await _wait(1.0)
		await _moves("others", at, targets)
	else:
		await _play(targets)
		await _ride(targets)
	for j: int in _jobs:
		WorkerThreadPool.wait_for_task_completion(j)
	print("CLIP DONE")
	get_tree().quit()


func _play(targets: Array) -> void:
	_start("play")
	_record.set_recording_active(true)
	await _wait(0.6)
	await _tap(&"fire")
	await _wait(1.1)
	_look_at(targets[1 % targets.size()])
	Input.action_press(&"move_right")
	await _wait(0.6)
	await _tap(&"fire")
	await _wait(0.75)
	Input.action_release(&"move_right")
	_look_at(targets[2 % targets.size()])
	Input.action_press(&"ads")
	await _wait(0.7)
	await _tap(&"fire")
	await _wait(0.9)
	Input.action_release(&"ads")
	_goal.y = deg_to_rad(32.0)  # a high lob
	await _wait(0.5)
	await _tap(&"fire")
	await _wait(1.6)
	_goal.y = 0.0
	Input.action_press(&"reload")
	await _wait(0.1)
	Input.action_release(&"reload")
	await _wait(4.0)
	var wav: AudioStreamWAV = _record.get_recording()
	_record.set_recording_active(false)
	if wav != null:
		wav.save_to_wav(_out + "/play.wav")
	_stop()


## Every animation of the gun once, recorded as `part`.
func _moves(part: String, at: Vector3, targets: Array) -> void:
	_look_at(targets[0])
	await _wait(0.8)
	if _gun["weapon"] == "shotgun":
		await _moves_shells(part, at)
		return
	if _gun["weapon"] == "sniper":
		await _moves_bolt(part, at)
		return
	if _gun["weapon"] == "bat":
		await _moves_bat(part, at)
		return
	if _gun["weapon"] != "gl":
		await _moves_magazine(part, at)
		return
	_start(part)
	_record.set_recording_active(true)
	await _wait(0.2)
	_combat._ev_respawned(1, at + Vector3.UP * 0.1, NetworkTime.tick + 8, _p.health.max_hp, part, true, _gun)
	await _wait(1.6)
	if _rounds:
		for shots: int in [1, 2, 3]:
			for i: int in shots:
				await _tap(&"fire")
				await _wait(0.66)
			await _tap(&"reload")
			await _wait(1.6 + 1.2 * shots)
		_finish_part(part)
		return
	if _junk:
		for i: int in 3:
			for shot: int in 4:
				await _tap(&"fire")
				await _wait(0.66)
			await _tap(&"reload")
			await _wait(3.6)
			if _beside:
				(_main.get_node(RELAY) as InspectRelay).req_inspect()
			else:
				_p.view_model.inspect()
			await _wait(3.0)
		_finish_part(part)
		return
	await _tap(&"fire")
	await _wait(0.9)
	await _tap(&"fire")
	await _wait(1.2)
	if not _reloads:
		var ev := InputEventAction.new()
		ev.action = PlayerInput.INSPECT_ACTION
		ev.pressed = true
		if _beside:  # your own gun is off, so the key would do nothing
			(_main.get_node(RELAY) as InspectRelay).req_inspect()
		else:
			Input.parse_input_event(ev)
		await _wait(3.2)
		_goal.x += PI
		await _wait(0.5)
		Input.action_press(&"move_forward")
		await _wait(1.7)
		Input.action_release(&"move_forward")
		_goal.x += PI
		await _wait(0.6)
		Input.action_press(&"ads")
		await _wait(0.6)
		await _tap(&"fire")
		await _wait(0.7)
		Input.action_release(&"ads")
		await _wait(0.3)
	if _reloads:  # two shots gone: the inspect shows the same two fired cans the reload then drops
		if _beside:
			(_main.get_node(RELAY) as InspectRelay).req_inspect()
		else:
			_p.view_model.inspect()
		await _wait(3.2)
	await _tap(&"reload")
	await _wait(3.4 if _reloads else 4.6)
	for i: int in 4:
		await _tap(&"fire")
		await _wait(0.66)
	await _tap(&"reload")
	await _wait(4.2)
	if _reloads:  # broken off by a shot, halfway into the second grenade
		for i: int in 3:
			await _tap(&"fire")
			await _wait(0.7)
		await _tap(&"reload")
		await _wait(1.7)
		await _tap(&"fire")
		await _wait(1.2)
	_finish_part(part)


## Your own body drawn as others see it, with a camera that stays beside it.
func _watch_body() -> void:
	_p.visuals.setup(false)
	_p.view_model.set_process(false)  # it shows itself again every frame
	_p.view_model.visible = false
	_chase = Camera3D.new()
	_chase.fov = 42.0
	_main.get_node(^"Match").add_child(_chase)
	_beside = true
	for layer: Node in _main.find_children("*", "CanvasLayer", true, false):
		(layer as CanvasLayer).visible = false


## Killed the way `how` says (a DeathStyle.Kind), shot from the front, seen from a camera that stays put.
func _die(how: String, at: Vector3) -> void:
	_goal.y = 0.0
	_combat._ev_respawned(1, at + Vector3.UP * 0.1, NetworkTime.tick + 8, _p.health.max_hp, how, true, _gun)
	await _wait(4.0)  # spawn protection
	var away := Basis(Vector3.UP, _goal.x + PI)  # -z: where the shot sends the body
	var style := DeathStyle.new()
	style.kind = DeathStyle.Kind.get(how, DeathStyle.Kind.PLAIN)
	style.limb = &"arm_l" if how == "RIDDLED" else &"leg_r"
	var speed: float = {"CUT": 5.5, "BITS": 8.0, "LIMB": 8.0, "BLAST": 4.0, "HOME_RUN": 21.0, "HEAD_OFF": 6.0}.get(how, 5.0)
	style.push = away * Vector3(0.0, DeathStyle.LIFT * (3.5 if how == "HOME_RUN" else 1.0), -speed)
	var wall: StaticBody3D
	if how == "HOME_RUN":
		wall = _wall(at + away * Vector3(0.0, 0.5, -8.5), Basis(Vector3.UP, _goal.x + PI / 2.0), 6.0)
	var far: bool = how in ["HOME_RUN", "BLAST"]
	_watch_at = _p.global_position + away * Vector3(0.0, 0.8, -3.6 if how == "HOME_RUN" else -1.2)
	_chase.look_at_from_position(_watch_at + away * Vector3(6.2 if far else 4.2, 0.9, 0.6), _watch_at)
	_start(how)
	_record.set_recording_active(true)
	await _wait(0.7)
	if how == "RUN":
		Input.action_press(&"move_forward")
		await _wait(0.8)
	var hit: Vector3 = {"LEG": Vector3(0.14, 0.35, 0.0), "SHOULDER": Vector3(0.2, 1.3, 0.0)}.get(how, Vector3(0.0, 1.15, 0.0))
	style.at = _p.global_position + Basis(Vector3.UP, _goal.x) * hit
	_combat._kill(1, 1, "suicide", false)
	if how == "BLAST":
		_combat._ev_grenade_burst.rpc(-1, _p.global_position + away * Vector3(0.2, 0.1, 0.8))
	_combat.ragdolls.drop(1, _p, style)
	Input.action_release(&"move_forward")
	await _wait(4.2)
	_finish_part(how)
	_watch_at = Vector3.INF
	if wall != null:
		wall.queue_free()


func _die_first_person(at: Vector3) -> void:
	_goal.y = 0.0
	_combat._ev_respawned(1, at + Vector3.UP * 0.1, NetworkTime.tick + 8, _p.health.max_hp, "eyes", true, _gun)
	await _wait(4.0)
	_start("eyes")
	_record.set_recording_active(true)
	Input.action_press(&"move_forward")
	await _wait(1.0)
	_combat._kill(1, 1, "shotgun", false)
	_combat.ragdolls.body_of(1).knock(&"chest", Basis(Vector3.UP, _goal.x) * Vector3(2.0, DeathStyle.LIFT, 7.0), 0.6)
	Input.action_release(&"move_forward")
	await _wait(5.0)
	_finish_part("eyes")


## One move, twice over: seen from the side, then from ahead.
func _move_about(move: String, at: Vector3) -> void:
	_goal.y = 0.0
	var fwd := Basis(Vector3.UP, _goal.x)
	var wall: StaticBody3D
	if move == "wall":
		wall = _wall(at + fwd * Vector3(0.95, 2.0, -8.5), fwd)
	for view: String in ["side", "front"]:
		_body_from = Vector3(-3.6, 0.3, -1.0) if view == "side" else Vector3(-1.2, 0.35, -3.8)
		_combat._ev_respawned(1, at + Vector3.UP * 0.1, NetworkTime.tick + 8, _p.health.max_hp, move + view, true, _gun)
		await _wait(4.0)  # spawn protection
		_start(move + "_" + view)
		_record.set_recording_active(true)
		await _wait(0.3)
		Input.action_press(&"move_forward")
		match move:
			"slide":
				await _wait(0.6)
				Input.action_press(&"crouch")
				await _wait(1.2)
				Input.action_release(&"move_forward")
				Input.action_release(&"crouch")
				await _wait(0.8)
			"jump":
				await _wait(0.3)
				await _tap(&"jump")
				await _wait(0.32)
				await _tap(&"jump")
				await _wait(0.85)
				Input.action_release(&"move_forward")
				await _wait(0.8)
			"wall":
				await _wait(0.3)
				Input.action_press(&"move_right")
				await _tap(&"jump")
				await _wait(0.9)
				Input.action_release(&"move_right")
				await _tap(&"jump")
				await _wait(0.8)
				Input.action_release(&"move_forward")
				await _wait(0.5)
		_finish_part(move + "_" + view)
	if wall != null:
		wall.queue_free()


## The heading from `at` with the most open ground ahead (and beside, for the wall).
func _open_way(at: Vector3) -> float:
	var space: PhysicsDirectSpaceState3D = _p.get_world_3d().direct_space_state
	var best: Vector2 = Vector2.ZERO  # yaw, m
	for i: int in 72:
		var turn := Basis(Vector3.UP, TAU * i / 72.0)
		var clear: float = 40.0
		for x: float in [-1.2, -0.4, 0.4, 1.2]:
			for y: float in [0.35, 0.9, 1.7]:
				var from: Vector3 = at + turn * Vector3(x, y, 0.0)
				var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(from, from + turn * Vector3(0.0, 0.0, -40.0), Combat.MASK_WALLS))
				if not hit.is_empty():
					clear = minf(clear, from.distance_to(hit.position))
		if clear > best.y:
			best = Vector2(TAU * i / 72.0, clear)
	print("CLIP open way: %.0f degrees, %.1f m" % [rad_to_deg(best.x), best.y])
	return best.x


## One ability used (or a ledge climbed), seen from the side and a little ahead.
func _use(id: String, at: Vector3) -> void:
	_goal.y = 0.0
	var fwd := Basis(Vector3.UP, _goal.x)
	var across := Basis(Vector3.UP, _goal.x + PI / 2.0)
	var wall: StaticBody3D
	if id == "mantle":
		wall = _wall(at + fwd * Vector3(0.0, -0.75, -5.0), across, 2.6)  # its top 1.75 m up
	elif id == "grapple":
		wall = _wall(at + fwd * Vector3(0.0, 9.0, -17.0), across)
	_body_from = Vector3(-2.3, 0.35, -3.3)
	if id == "mantle":
		_body_from = Vector3(3.8, 0.5, 0.4)
	elif id == "magnet" or id == "uav":
		_body_from = Vector3(-2.2, 0.2, -2.8)
	if id != "mantle":
		Lobby.req_loadout.rpc(_gun["weapon"], id, _gun["passive"])  # training hands it over at once
	_combat._ev_respawned(1, at + Vector3.UP * 0.1, NetworkTime.tick + 8, _p.health.max_hp, id, true)
	await _wait(4.0)  # spawn protection
	_start(id)
	_record.set_recording_active(true)
	await _wait(0.3)
	match id:
		"grapple":
			_goal.y = deg_to_rad(24.0)
			await _wait(0.4)
			Input.action_press(&"ability")
			await _wait(1.3)
			Input.action_release(&"ability")
			await _wait(0.8)
		"rocket_jump":
			Input.action_press(&"move_forward")
			await _tap(&"ability")
			await _wait(0.4)
			await _tap(&"jump")
			await _wait(0.9)
			Input.action_release(&"move_forward")
			await _wait(1.0)
		"warp", "phantom":
			Input.action_press(&"move_forward")
			await _wait(0.4)
			await _tap(&"ability")
			await _wait(1.0 if id == "warp" else 1.4)
			Input.action_release(&"move_forward")
			await _wait(0.5)
		"mantle":
			Input.action_press(&"move_forward")
			await _wait(0.35)
			Input.action_press(&"jump")
			await _wait(1.0)
			Input.action_release(&"jump")
			await _wait(0.3)
			Input.action_release(&"move_forward")
			await _wait(0.3)
		"magnet":
			_p.visuals.animator().set(&"_cast_up", false)
			_p.visuals.animator().set(&"_cast_t", _p.visuals.animator().cast_time)  # only the gesture: there is no teammate here to pull
			await _wait(1.2)
		_:
			await _tap(&"ability")
			await _wait(1.2)
	_finish_part(id)
	if wall != null:
		wall.queue_free()


## A weapon held and used, or the body hit from the front, both sides and behind, then in the head and by a burst.
func _hit(part: String, at: Vector3) -> void:
	_goal.y = 0.0
	_body_from = Vector3(-2.2, 0.2, -2.8)
	_gun["weapon"] = "ar" if part == "hits" else part
	Lobby.req_loadout.rpc(_gun["weapon"], _gun["active"], _gun["passive"])
	_combat._ev_respawned(1, at + Vector3.UP * 0.1, NetworkTime.tick + 8, _p.health.max_hp, part, true)
	await _wait(4.0)  # spawn protection
	_start(part)
	_record.set_recording_active(true)
	await _wait(1.0)
	if part == "hits":
		var hp: float = _p.health.max_hp
		for from: Vector3 in [Vector3.FORWARD, Vector3.RIGHT, Vector3.LEFT, Vector3.BACK]:
			_combat._ev_damaged(1, 0, hp, 50.0, false, _p.global_position + _p.global_basis * from * 6.0)
			await _wait(0.6)
		_combat._ev_damaged(1, 0, hp, 80.0, true, _p.global_position + _p.global_basis * Vector3.FORWARD * 6.0)
		await _wait(0.8)
		for i: int in 8:
			_combat._ev_damaged(1, 0, hp, 24.0, false, _p.global_position + _p.global_basis * Vector3.FORWARD * 6.0)
			await _wait(0.1)
		await _wait(0.8)
	else:
		await _tap(&"fire")
		await _wait(1.9)
		Input.action_press(&"move_forward")
		await _wait(0.8)
		await _tap(&"fire")
		await _wait(0.9)
		Input.action_release(&"move_forward")
		await _wait(0.4)
	_finish_part(part)


## A plain wall to run along, standing in the street.
func _wall(at: Vector3, facing: Basis, length: float = 13.0) -> StaticBody3D:
	var box := BoxMesh.new()
	box.size = Vector3(0.4, 5.0, length)
	var paint := StandardMaterial3D.new()
	paint.albedo_color = Color(0.62, 0.58, 0.52)
	box.material = paint
	var shown := MeshInstance3D.new()
	shown.mesh = box
	var shape := CollisionShape3D.new()
	var solid := BoxShape3D.new()
	solid.size = box.size
	shape.shape = solid
	var wall := StaticBody3D.new()
	wall.collision_layer = Motor.L_WALL
	wall.add_child(shown)
	wall.add_child(shape)
	_main.get_node(^"Match").add_child(wall)
	wall.global_transform = Transform3D(facing, at)
	return wall


## Standing, running every way and crouching, with a stop between them.
func _moves_body(part: String, at: Vector3) -> void:
	_goal.y = 0.0
	_combat._ev_respawned(1, at + Vector3.UP * 0.1, NetworkTime.tick + 8, _p.health.max_hp, part, true, _gun)
	await _wait(4.0)  # spawn protection
	_start(part)
	_record.set_recording_active(true)
	await _wait(2.0)
	for keys: Array in [[&"move_forward"], [&"move_back"], [&"move_right"], [&"move_left"], [&"move_forward", &"move_right"], [&"move_back", &"move_left"]]:
		for k: StringName in keys:
			Input.action_press(k)
		await _wait(1.1)
		for k: StringName in keys:
			Input.action_release(k)
		await _wait(0.5)
	Input.action_press(&"crouch")
	await _wait(2.0)
	for k: StringName in [&"move_forward", &"move_back", &"move_right", &"move_left"]:
		await _hold(k, 1.3)
		await _wait(0.3)
	Input.action_release(&"crouch")
	await _wait(0.8)
	_finish_part(part)


## Saves the sound and ends the recording of `part`.
func _finish_part(part: String) -> void:
	var wav: AudioStreamWAV = _record.get_recording()
	_record.set_recording_active(false)
	if wav != null:
		wav.save_to_wav("%s/%s.wav" % [_out, part])
	_stop()


## The same for a gun with a magazine.
func _moves_magazine(part: String, at: Vector3) -> void:
	_start(part)
	_record.set_recording_active(true)
	await _wait(0.2)
	_combat._ev_respawned(1, at + Vector3.UP * 0.1, NetworkTime.tick + 8, _p.health.max_hp, part, true, _gun)
	await _wait(1.5)
	await _hold(&"fire", 0.7)
	await _wait(0.5)
	await _tap(&"reload")
	await _wait(2.7)
	if _beside:
		(_main.get_node(RELAY) as InspectRelay).req_inspect()
	else:
		_p.view_model.inspect()
	await _wait(3.3)
	_goal.x += PI
	await _wait(0.4)
	await _hold(&"move_forward", 1.5)
	_goal.x += PI
	await _wait(0.6)
	Input.action_press(&"ads")
	await _wait(0.5)
	await _hold(&"fire", 0.4)
	Input.action_release(&"ads")
	await _wait(0.3)
	Input.action_press(&"fire")
	while _p.weapon.ammo > 0:
		await _wait(0.05)
	Input.action_release(&"fire")
	await _wait(0.35)
	await _tap(&"reload")
	await _wait(2.9)
	await _hold(&"fire", 0.4)
	await _wait(0.6)
	var wav: AudioStreamWAV = _record.get_recording()
	_record.set_recording_active(false)
	if wav != null:
		wav.save_to_wav("%s/%s.wav" % [_out, part])
	_stop()


## The same for the bat: single swings, two in a row, the twirl and the inspect.
func _moves_bat(part: String, at: Vector3) -> void:
	_start(part)
	_record.set_recording_active(true)
	await _wait(0.2)
	_combat._ev_respawned(1, at + Vector3.UP * 0.1, NetworkTime.tick + 8, _p.health.max_hp, part, true, _gun)
	await _wait(1.6)
	await _tap(&"fire")
	await _wait(2.1)
	await _hold(&"fire", 1.9)
	await _wait(1.8)
	for twirl: bool in [true, false]:
		if _beside:
			(_main.get_node(RELAY) as InspectRelay).req_inspect(twirl)
			await _wait(0.5)
		elif twirl:
			_p.view_model.twirl()
		else:
			_p.view_model.inspect()
		await _wait(1.4 if twirl else 3.2)
	_goal.x += PI
	await _wait(0.4)
	Input.action_press(&"move_forward")
	await _wait(0.8)
	await _tap(&"fire")
	await _wait(1.0)
	Input.action_release(&"move_forward")
	await _wait(1.0)
	_finish_part(part)


## The same for the sniper: every shot leads into its reload.
func _moves_bolt(part: String, at: Vector3) -> void:
	_start(part)
	_record.set_recording_active(true)
	await _wait(0.2)
	_combat._ev_respawned(1, at + Vector3.UP * 0.1, NetworkTime.tick + 8, _p.health.max_hp, part, true, _gun)
	await _wait(1.6)
	for i: int in 2:
		await _tap(&"fire")
		await _wait(3.2)
	if _beside:
		(_main.get_node(RELAY) as InspectRelay).req_inspect()
	else:
		_p.view_model.inspect()
	await _wait(3.5)
	_goal.x += PI
	await _wait(0.4)
	await _hold(&"move_forward", 1.5)
	_goal.x += PI
	await _wait(0.6)
	Input.action_press(&"ads")
	await _wait(0.7)
	await _tap(&"fire")
	await _wait(0.3)
	Input.action_release(&"ads")
	await _wait(3.1)
	var wav: AudioStreamWAV = _record.get_recording()
	_record.set_recording_active(false)
	if wav != null:
		wav.save_to_wav("%s/%s.wav" % [_out, part])
	_stop()


## The same for the shotgun: every shot pumped, two shells put back one by one, then all six from empty.
func _moves_shells(part: String, at: Vector3) -> void:
	_start(part)
	_record.set_recording_active(true)
	await _wait(0.2)
	_combat._ev_respawned(1, at + Vector3.UP * 0.1, NetworkTime.tick + 8, _p.health.max_hp, part, true, _gun)
	await _wait(1.6)
	for i: int in 2:
		await _tap(&"fire")
		await _wait(1.1)
	await _wait(0.2)
	await _tap(&"reload")
	await _wait(2.7)
	if _beside:
		(_main.get_node(RELAY) as InspectRelay).req_inspect()
	else:
		_p.view_model.inspect()
	await _wait(3.3)
	_goal.x += PI
	await _wait(0.4)
	await _hold(&"move_forward", 1.5)
	_goal.x += PI
	await _wait(0.6)
	Input.action_press(&"ads")
	await _wait(0.5)
	await _tap(&"fire")
	await _wait(1.1)
	Input.action_release(&"ads")
	await _wait(0.2)
	while _p.weapon.ammo > 0:
		await _tap(&"fire")
		await _wait(0.97)
	await _tap(&"reload")
	await _wait(4.1)
	await _tap(&"fire")
	await _wait(1.3)
	var wav: AudioStreamWAV = _record.get_recording()
	_record.set_recording_active(false)
	if wav != null:
		wav.save_to_wav("%s/%s.wav" % [_out, part])
	_stop()


func _hold(action: StringName, s: float) -> void:
	Input.action_press(action)
	await _wait(s)
	Input.action_release(action)


## One grenade from beside it, all the way to the burst.
func _ride(targets: Array) -> void:
	await _wait(2.5)
	_look_at(targets[0])
	_goal.y += deg_to_rad(12.0)
	await _wait(0.8)
	_chase = Camera3D.new()
	_chase.fov = 40.0
	_chase.near = 0.02
	_main.get_node(^"Match").add_child(_chase)
	Engine.max_fps = 0
	_tap(&"fire")
	var g: Grenade = null
	for i: int in 300:
		if g != null:
			break
		await get_tree().process_frame
		g = _find_grenade(_main)
	if g == null:
		print("CLIP FAIL: no grenade, %s, %d rounds" % [_p.weapon.weapon_id, _p.weapon.ammo])
		return
	for layer: Node in _main.find_children("*", "CanvasLayer", true, false):
		(layer as CanvasLayer).visible = false
	_start("ride")
	var ahead: Vector3 = g.vel.normalized()
	var side: Vector3 = ahead.cross(Vector3.UP).normalized()
	var m: Vector3 = g.model_position()
	while is_instance_valid(g) and not g.is_queued_for_deletion():
		m = g.model_position()
		_chase.look_at_from_position(m + side * 0.62 - ahead * 0.35 + Vector3.UP * 0.16, m)
		_chase.make_current()
		await get_tree().process_frame
	_chase.look_at_from_position(m + side * 3.5 - ahead * 6.0 + Vector3.UP, m)
	await _wait(0.7)
	_stop()


func _find_grenade(n: Node) -> Grenade:
	for c: Node in n.find_children("Grenade*", "", true, false):
		if c is Grenade:
			return c as Grenade
	return null


func _process(delta: float) -> void:
	if _p == null or _p.input == null:
		return
	var k: float = 1.0 - exp(-9.0 * delta)
	_p.input.yaw = lerp_angle(_p.input.yaw, _goal.x, k)
	_p.input.pitch = lerpf(_p.input.pitch, _goal.y, k)
	if _watch_at.is_finite():
		var body: Ragdoll = _combat.ragdolls.body_of(1)
		if body != null:  # follows the body, and stays where it blew up
			_watch_at = _watch_at.lerp(body.center(), 1.0 - exp(-5.0 * delta))
			_chase.look_at(_watch_at)
		_chase.make_current()
		return
	if _beside:
		var chest: Vector3 = _p.visuals.global_position + Vector3.UP * 1.25
		if _body:
			var mid: Vector3 = _p.visuals.global_position + Vector3.UP * 0.85
			_chase.look_at_from_position(mid + Basis(Vector3.UP, _goal.x) * _body_from, mid)
			_chase.make_current()
			return
		_chase.look_at_from_position(chest + Basis(Vector3.UP, _p.input.yaw) * (BESIDE * Vector3(-1.0 if _gun["weapon"] == "sniper" else 1.0, 1.0, 1.0)), chest)  # the sniper from its bolt's side
		_chase.make_current()


## Looks so that a grenade lands on `at`.
func _look_at(at: Vector3) -> void:
	var d: Vector3 = at + Vector3.UP * 0.9 - _p.head.global_position
	var flat: float = Vector2(d.x, d.z).length()
	if _gun["weapon"] != "gl":
		_goal = Vector2(atan2(-d.x, -d.z), atan2(d.y, flat) + deg_to_rad(14.0))  # over their heads: only the gun is heard
		return
	var v2: float = SPEED * SPEED
	var root: float = sqrt(maxf(v2 * v2 - FALL * (FALL * flat * flat + 2.0 * d.y * v2), 0.0))
	_goal = Vector2(atan2(-d.x, -d.z), atan((v2 - root) / (FALL * flat)))


func _tap(action: StringName) -> void:
	Input.action_press(action)
	await _wait(0.08)
	Input.action_release(action)


func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout


## Stands the nearest dummies on the open street around the middle of the map: [where you stand,
## where they stand].
func _spot() -> Array:
	var training := _main.find_children("*", "TrainingMatch", true, false)[0] as TrainingMatch
	var space: PhysicsDirectSpaceState3D = training.get_world_3d().direct_space_state
	var ahead: Vector3 = (STREET_LOOK - STREET).normalized()
	var side: Vector3 = ahead.cross(Vector3.UP)
	var seen: Array = []
	for at: Vector2 in DUMMIES:
		var to: Vector3 = STREET + ahead * at.y + side * at.x
		var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(to + Vector3.UP * 4.0, to + Vector3.DOWN * 3.0, Combat.MASK_WALLS | Motor.L_FLOOR))
		var d: TrainingDummy = training.dummies()[seen.size()]
		d.global_position = hit.position if not hit.is_empty() else to
		d.rotation.y = atan2(ahead.x, ahead.z)
		seen.append(d.global_position)
	return [STREET, seen]


# ---- recording

## Records the game's sound while keeping it off the speakers: the recorder sits before a cut to silence.
func _hear() -> void:
	_record = AudioEffectRecord.new()
	var hush := AudioEffectAmplify.new()
	hush.volume_db = -80.0
	AudioServer.add_bus_effect(0, _record)
	AudioServer.add_bus_effect(0, hush)
	AudioServer.set_bus_mute(0, false)


func _start(part: String) -> void:
	_part = part
	_list = []
	_frames = 0
	DirAccess.make_dir_recursive_absolute("%s/%s" % [_out, part])
	_last_us = Time.get_ticks_usec()
	RenderingServer.frame_post_draw.connect(_grab)


func _grab() -> void:
	var img: Image = get_tree().root.get_texture().get_image()
	var now: int = Time.get_ticks_usec()
	if _frames > 0:
		_list.append("duration %.6f" % ((now - _last_us) / 1000000.0))
	_last_us = now
	var file: String = "%s/%05d.jpg" % [_part, _frames]
	_list.append("file '%s'" % file)
	_frames += 1
	var path: String = _out + "/" + file
	_jobs.append(WorkerThreadPool.add_task(func() -> void: img.save_jpg(path, 0.93)))


func _stop() -> void:
	RenderingServer.frame_post_draw.disconnect(_grab)
	var f: FileAccess = FileAccess.open("%s/%s.txt" % [_out, _part], FileAccess.WRITE)
	f.store_string("\n".join(_list) + "\n")
	f.close()
	print("CLIP %s: %d frames" % [_part, _frames])
