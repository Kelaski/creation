extends MoveTestBase
## Screenshots of the player model (docs/decisions/2026-12-07-player-model-hitboxes.md): four players
## in their colors (standing, crouched, side on, holding different guns) from the front, the back and
## close up, then the same with their hitboxes drawn over them. One PNG per shot into --out=<dir>
## (default user://player_model_shots). Needs a window:
##   <godot> --path . res://tests/tools/player_model_shots.tscn -- --out=<dir> [--weapon=<id>]
## --weapon puts one gun in every player's hands, and adds a close side view of it.

const SPOT: Vector3 = Vector3(50, 0.05, 80)

var _out: String = "user://player_model_shots"
var _weapon: String = ""
var _cam: Camera3D
var _players: Array[Player] = []


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
		elif a.begins_with("--weapon="):
			_weapon = a.trim_prefix("--weapon=")
	DirAccess.make_dir_recursive_absolute(_out)
	await _setup(120.0)
	get_tree().root.size = Vector2i(1600, 900)
	_p.global_position = SPOT + Vector3(0, 0, 40)  # the test base's player, out of the way
	var setups: Array[Array] = [  # x offset, yaw, crouched, weapon, color
		[-2.1, 0.0, false, "ar", 0], [-0.7, 0.0, true, "shotgun", 1],
		[0.7, PI * 0.5, false, "sniper", 3], [2.1, 0.35, false, "bat", 6]]
	for s: Array in setups:
		var p: Player = PLAYER_SCENE.instantiate() as Player
		add_child(p)
		await get_tree().physics_frame
		p.set_physics_process(false)
		p.input.set_multiplayer_authority(2)
		p.refresh_owner()
		p.global_position = SPOT + Vector3(float(s[0]), 0, 0)
		p.rotation.y = float(s[1])
		p.weapon.weapon_id = _weapon if _weapon != "" else String(s[3])
		p.visuals.set_color(PlayerColors.PALETTE[int(s[4])])
		p.motor.crouching = bool(s[2])
		_players.append(p)
	_cam = Camera3D.new()
	add_child(_cam)
	_cam.current = true
	_cam.fov = 60.0
	var mid: Vector3 = SPOT + Vector3(0, 0.8, 0)
	for view: Array in [["front", Vector3(0, 0.6, -5.2)], ["back", Vector3(0, 0.8, 5.2)],
			["close", Vector3(-1.4, 0.5, -2.2)]]:
		_look(mid + (view[1] as Vector3), mid if view[0] != "close" else SPOT + Vector3(-1.4, 0.8, 0))
		await _shot(String(view[0]))
	if _weapon != "":
		_look(SPOT + Vector3(0.15, 1.35, -1.5), SPOT + Vector3(0.15, 1.0, 0))
		await _shot("side")
	for p: Player in _players:
		_draw_hitboxes(p)
	_look(mid + Vector3(0, 0.6, -5.2), mid)
	await _shot("hitboxes_front")
	_look(mid + Vector3(3.6, 1.0, -3.6), mid)
	await _shot("hitboxes_angle")
	_finish()


## Translucent shapes where `p`'s hitboxes are: red head, yellow torso, blue legs.
func _draw_hitboxes(p: Player) -> void:
	var colors: Dictionary = {PlayerHitboxes.Zone.HEAD: Color(1, 0.2, 0.2, 0.45),
			PlayerHitboxes.Zone.TORSO: Color(1, 0.85, 0.1, 0.45), PlayerHitboxes.Zone.LEGS: Color(0.2, 0.5, 1, 0.45)}
	for part: Dictionary in PlayerHitboxes.PARTS:
		var seg: Array[Vector3] = PlayerHitboxes.segment(part, 1.0 if p.motor.crouching else 0.0)
		var r: float = part.r
		var mesh := CapsuleMesh.new()
		mesh.radius = r
		mesh.height = seg[0].distance_to(seg[1]) + 2.0 * r
		var mat := StandardMaterial3D.new()
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.no_depth_test = true
		mat.albedo_color = colors[part.zone]
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		mi.material_override = mat
		var up: Vector3 = (seg[1] - seg[0]).normalized() if seg[0].distance_to(seg[1]) > 0.001 else Vector3.UP
		var basis := Basis(Quaternion(Vector3.UP, up))
		mi.transform = Transform3D(basis, (seg[0] + seg[1]) * 0.5)
		p.add_child(mi)


func _look(from: Vector3, to: Vector3) -> void:
	_cam.global_position = from
	_cam.look_at(to)


func _shot(label: String) -> void:
	for i: int in 20:  # the crouch pose eases in
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var path: String = "%s/%s.png" % [_out, label]
	get_viewport().get_texture().get_image().save_png(path)
	print("shot ", path)
