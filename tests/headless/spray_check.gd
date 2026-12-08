extends MoveTestBase
## Sprays (docs/decisions/2026-12-03-sprays.md): the picture is cropped and scaled to 256 x 256 and
## kept small; the host takes only valid pictures from lobby members; a spray request is checked
## (alive, cooldown, reach, line of sight) and puts one decal per player on the surface; the
## "show other players' sprays" toggle hides everyone's but your own. Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/spray_check.tscn

const SPRAY_PATH: String = "user://spray_check.webp"
const SRC_PATH: String = "user://spray_check_src.png"
const WALL_Z: float = 57.5  ## the wall's middle; its front face is 0.2 nearer

var _combat: Combat
var _layer: SprayLayer


func _ready() -> void:
	await _setup()
	SprayImage.path_override = SPRAY_PATH
	_image()
	_share()
	await _layer_checks()
	SprayImage.path_override = ""
	DirAccess.remove_absolute(ProjectSettings.globalize_path(SPRAY_PATH))
	DirAccess.remove_absolute(ProjectSettings.globalize_path(SRC_PATH))
	Lobby.reset()
	_check(Lobby.sprays.textures.is_empty(), "leaving the lobby forgets every spray")
	_finish()


func _picture(w: int, h: int) -> Image:
	var img := Image.create(w, h, false, Image.FORMAT_RGBA8)
	for y: int in h:
		for x: int in w:
			img.set_pixel(x, y, Color(float(x) / w, float(y) / h, 0.5 + 0.5 * sin(x * 0.2), 1.0))
	return img


func _image() -> void:
	var p: Image = SprayImage.prepare(_picture(400, 200))
	_check(p.get_width() == 256 and p.get_height() == 256, "a 400x200 picture becomes 256x256 (%dx%d)" % [p.get_width(), p.get_height()])
	var bytes: PackedByteArray = SprayImage.encode(p)
	_check(not bytes.is_empty() and bytes.size() <= SprayImage.MAX_BYTES, "it is kept as WebP under 64 KB (%d bytes)" % bytes.size())
	_check(SprayImage.decode(bytes) != null, "and reads back")
	var small: PackedByteArray = _picture(128, 128).save_webp_to_buffer(true, 0.8)
	_check(SprayImage.decode(small) == null, "a picture that isn't 256x256 is refused")
	_check(SprayImage.decode(PackedByteArray([1, 2, 3, 4])) == null, "junk is refused")
	var big := PackedByteArray()
	big.resize(SprayImage.MAX_BYTES + 1)
	_check(SprayImage.decode(big) == null, "anything over 64 KB is refused")
	_picture(300, 500).save_png(SRC_PATH)
	_check(SprayImage.import_file(ProjectSettings.globalize_path(SRC_PATH)) == OK and not SprayImage.load_saved().is_empty(), "picking an image file saves it as the spray")
	_check(SprayImage.import_file("C:/nowhere/none.png") != OK, "a missing file is an error, not a crash")


func _share() -> void:
	Lobby.sprays.req_upload(SprayImage.load_saved())
	_check(Lobby.sprays.texture_of(1) == null, "the host takes no spray from someone outside the lobby")
	Lobby.host_init("Tester")
	Lobby.sprays.req_upload(PackedByteArray([1, 2, 3]))
	_check(Lobby.sprays.texture_of(1) == null, "nor a picture that isn't valid")
	Lobby.sprays.req_upload(SprayImage.load_saved())
	var t: Texture2D = Lobby.sprays.texture_of(1)
	_check(t != null and t.get_width() == 256, "a lobby member's spray reaches everyone as a 256x256 texture")


func _layer_checks() -> void:
	var wall := StaticBody3D.new()
	wall.collision_layer = Motor.L_WALL
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(6, 4, 0.4)
	shape.shape = box
	wall.add_child(shape)
	add_child(wall)
	wall.global_position = Vector3(0, 2, WALL_Z)
	_combat = Combat.new()
	add_child(_combat)
	_layer = SprayLayer.new()
	_layer.combat = _combat
	add_child(_layer)
	await _place(Vector3(0, 0.05, 60))
	_combat.register(_p)
	await get_tree().physics_frame
	var face: float = WALL_Z + 0.2
	_layer.req_spray(Vector3(0, 1.6, face), Vector3(0, 0, 1), 0.0)
	var d: Decal = _layer.decal_of(1)
	_check(d != null and d.global_position.distance_to(Vector3(0, 1.6, face)) < 0.01, "a spray on the wall in reach puts a decal there")
	if d != null:
		_check(d.global_basis.y.dot(Vector3(0, 0, 1)) > 0.99 and d.global_basis.z.dot(Vector3.DOWN) > 0.99, "it faces out of the wall, picture upright")
		_check(d.texture_albedo == Lobby.sprays.texture_of(1), "with the player's picture")
	_layer.req_spray(Vector3(1, 1.6, face), Vector3(0, 0, 1), 0.0)
	_check(d != null and d.global_position.x < 0.5, "a second spray within 10 s is refused")
	_layer._host_last.clear()
	_layer.req_spray(Vector3(1, 1.6, face), Vector3(0, 0, 1), 0.0)
	_check(d != null and d.global_position.x > 0.5 and _layer.get_child_count() == 1, "after the wait the spray moves: one per player")
	_layer._host_last.clear()
	_layer.req_spray(Vector3(0, 0.05, 50), Vector3.UP, 0.0)
	_check(d.global_position.z > 55.0, "a spot behind the wall is refused (no line of sight)")
	_layer.req_spray(Vector3(0, 0.0, 66), Vector3.UP, 0.0)
	_check(d.global_position.z < 60.0, "a spot over 4 m away is refused")
	_layer.req_spray(Vector3(0, 1.6, face), Vector3(INF, 0, 0), 0.0)
	_check(d.global_position.x > 0.5, "a broken normal is refused")
	_layer._host_last.clear()
	_layer.req_spray(Vector3(0, 0.0, 61.5), Vector3.UP, PI * 0.5)
	_check(d.global_position.distance_to(Vector3(0, 0, 61.5)) < 0.01 and d.global_basis.y.dot(Vector3.UP) > 0.99, "a spray on the floor lies flat")
	_check(d.global_basis.z.dot(Vector3(1, 0, 0)) > 0.99, "its top points the way the player looked")
	Lobby.sprays.textures[2] = Lobby.sprays.texture_of(1)
	_layer.place(2, Vector3(-1, 1.6, face), Vector3(0, 0, 1), 0.0)
	GameSettings.show_sprays = false
	await get_tree().process_frame  # emitted before _process: wait for the next one
	await get_tree().process_frame
	_check(not _layer.decal_of(2).visible and _layer.decal_of(1).visible, "hiding other players' sprays keeps your own (%s %s %d)" % [_layer.decal_of(2).visible, _layer.decal_of(1).visible, multiplayer.get_unique_id()])
	GameSettings.show_sprays = true
	await get_tree().process_frame
	await get_tree().process_frame
	_check(_layer.decal_of(2).visible, "showing them again")
	# A late joiner: the host sends it every spray already on the map (catch_up, on peer_connected).
	var where: Vector3 = d.global_position
	for id: int in _layer._decals.keys():
		_layer._decals[id].free()
	_layer._decals.clear()
	_layer.catch_up(1)
	_check(_layer.decal_of(1) != null and _layer.decal_of(1).global_position.distance_to(where) < 0.01,
		"a late joiner gets the sprays placed before they joined")
	d = _layer.decal_of(1)
	# A placement whose picture hasn't arrived yet waits for it.
	_layer.place(3, Vector3(2, 1.6, face), Vector3(0, 0, 1), 0.0, true)
	_check(_layer.decal_of(3) == null, "a spray whose picture hasn't arrived waits")
	Lobby.sprays._ev_image(3, SprayImage.load_saved())
	_check(_layer.decal_of(3) != null and _layer.decal_of(3).global_position.x > 1.9, "and shows once the picture comes")
	Lobby.sprays._ev_drop(3)
	_layer.place(2, Vector3(-1, 1.6, face), Vector3(0, 0, 1), 0.0)
	_layer._placed[2] = [Vector3(-1, 1.6, face), Vector3(0, 0, 1), 0.0]
	Lobby.sprays._ev_drop(2)
	await get_tree().process_frame
	_check(_layer.decal_of(2) == null, "a player who leaves takes their spray along")
	_check(not _layer._placed.has(2), "and the host forgets where it was")
	_layer._host_last.clear()
	_layer._my_last = -1000000
	await _place(Vector3(0, 0.05, 60))
	_p.input.pitch = 0.0
	await get_tree().process_frame
	_check(_layer.try_spray(), "T looking at the wall from 2 m sprays")
	_check(d.global_position.z > 57.6 and d.global_position.z < 57.8 and absf(d.global_position.y - _p.motor.eye_position().y) < 0.3, "where the player looks (%s)" % d.global_position)
	_check(not _layer.try_spray(), "pressing again right away does nothing")
	_p.life.alive = false
	_layer._my_last = -1000000
	_check(not _layer.try_spray(), "a dead player can't spray")
	_p.life.alive = true
