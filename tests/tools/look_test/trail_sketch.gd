extends Node
## Sketches of Trail3D trails (Godot 4.8) on the bat's swing and dash, Warp and the launcher's grenade,
## in the looks of trail_sketch.gdshaderinc, next to the game as it is. Every frame of every move goes
## to <out>/<move>_<look>/NNN.jpg. Run with a fixed clock:
##   tools/run_background.sh res://tests/tools/look_test/trail_sketch.tscn --fixed-fps 240 -- --out=<dir> [--only=view,swing,warp,grenade] [--looks=today,ribbon]

const PLAYER: PackedScene = preload("res://player/player.tscn")
const ARENA: PackedScene = preload("res://maps/arena_small_01.tscn")
const LOOKS: Array[String] = ["today", "ribbon", "cartoon", "smoke", "lines"]
const BLUE: Color = Color(0.2, 0.5, 1.0)
const VIOLET: Color = Color(0.78, 0.4, 1.0)  ## AbilityFx.WARP_COLOR
const ORANGE: Color = Color(1.0, 0.55, 0.15)
const SUB: int = 4  ## game frames for each one kept, so the trail gets the swing's in-between poses
const DT: float = 1.0 / (60.0 * SUB)


## One Trail3D, fed a few in-between poses a frame so a fast arc stays round.
class Trail:
	extends RefCounted
	var node: Trail3D = Trail3D.new()
	var mat: ShaderMaterial = ShaderMaterial.new()
	var life: float = 0.15
	var last: Transform3D
	var fed: bool = false
	var steps: PackedFloat32Array = []
	var gone: float = 0.0

	func _init(parent: Node, look: int, width: float, seconds: float, tint: Color, view: bool = false, ribbon: bool = false) -> void:
		life = seconds
		mat.shader = load("res://tests/tools/look_test/trail_sketch_%s.gdshader" % ("view" if view else "world")) as Shader
		mat.set_shader_parameter(&"look", look)
		mat.set_shader_parameter(&"tint", tint)
		mat.set_shader_parameter(&"wide", width)
		mat.render_priority = 2
		node.top_level = true
		node.limit_mode = Trail3D.LIMIT_MODE_MAX_LENGTH
		node.max_length = 0.01
		node.min_section_length = 0.03
		node.mesh_alignment = LineBase3D.MESH_ALIGNMENT_LOCAL if view or ribbon else LineBase3D.MESH_ALIGNMENT_BILLBOARD
		node.tiling_mode = LineBase3D.TILING_MODE_STRETCH
		node.width = width
		node.material_mode = LineBase3D.MATERIAL_MODE_CUSTOM
		node.material = mat
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.extra_cull_margin = 16000.0
		parent.add_child(node)

	## `pose` places the holder now; `local` is the trail's place on it. `on`: still drawing.
	func feed(pose: Transform3D, local: Transform3D, on: bool) -> void:
		if not fed:
			last = pose
			fed = true
			node.global_transform = pose * local
			node.clear()
			return
		var before: Vector3 = last * local.origin
		var moved: float = 0.0
		node.max_length += (pose * local.origin).distance_to(before) * 2.0  # room for this frame; trimmed below
		if on:
			var sub: int = clampi(ceili((pose * local.origin).distance_to(before) / 0.05), 1, 60)
			for i: int in range(1, sub + 1):
				var at: Transform3D = last.interpolate_with(pose, float(i) / float(sub)) * local
				moved += before.distance_to(at.origin)
				before = at.origin
				node.global_transform = at
				node.force_update_transform()
		last = pose
		steps.append(moved)
		while steps.size() > maxi(1, roundi(life / DT)):
			steps.remove_at(0)
		var total: float = 0.0
		for s: float in steps:
			total += s
		node.max_length = maxf(total, 0.01)
		node.visible = total > 0.05
		mat.set_shader_parameter(&"meters", maxf(total, 0.05))

	func drop() -> void:
		node.queue_free()


var _out: String = "user://trail_sketch"
var _only: PackedStringArray = ["view", "swing", "warp", "grenade"]
var _looks: PackedStringArray = []
var _cam: Camera3D
var _start: Vector3 = Vector3.ZERO  ## a clear stretch of street...
var _yaw: float = 0.0  ## ...and the way along it
var _dir: String = ""
var _n: int = 0


func _ready() -> void:
	_looks = PackedStringArray(LOOKS)
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
		elif a.begins_with("--only="):
			_only = a.trim_prefix("--only=").split(",")
		elif a.begins_with("--looks="):
			_looks = a.trim_prefix("--looks=").split(",")
	get_window().size = Vector2i(1920, 1080)
	var arena: Node3D = ARENA.instantiate() as Node3D
	add_child(arena)
	(arena.get_node(^"TimeOfDay") as ArenaTimeOfDay).use_preset("day")
	_cam = Camera3D.new()
	_cam.far = 600.0
	add_child(_cam)
	_cam.make_current()
	for i: int in 30:
		await get_tree().process_frame
	_find_lane()
	for move: String in _only:
		for look: String in _looks:
			_dir = "%s/%s_%s" % [_out, move, look]
			DirAccess.make_dir_recursive_absolute(_dir)
			_n = 0
			await call("_" + move, LOOKS.find(look) - 1)
			print("done ", move, " ", look)
	get_tree().quit()


## The clearest stretch: as much room as there is for a run, 3 m to its left and a camera to its right, nearest the square.
func _find_lane() -> void:
	var space: PhysicsDirectSpaceState3D = _cam.get_world_3d().direct_space_state
	var q := PhysicsShapeQueryParameters3D.new()
	var box := BoxShape3D.new()
	q.shape = box
	q.collision_mask = Combat.MASK_WALLS
	for room: Vector2 in [Vector2(10, 19), Vector2(9, 17), Vector2(8.5, 15), Vector2(8, 13), Vector2(7.5, 12), Vector2(7, 11)]:
		box.size = Vector3(room.x, 1.5, room.y)
		var best: float = INF
		for turn: int in 8:
			var b := Basis(Vector3.UP, PI * 0.25 * turn)
			for x: int in range(-34, 35):
				for z: int in range(-34, 35):
					var at := Vector3(x, 0.05, z)
					var away: float = (at + b * Vector3(0, 0, -8)).length()
					if away >= best:
						continue
					q.transform = Transform3D(b, at + b * Vector3(room.x * 0.5 - 3.0, 1.15, 1.0 - room.y * 0.5))
					if not space.intersect_shape(q, 1).is_empty():
						continue
					var flat: bool = true
					var low: float = INF
					var top: float = -INF
					for k: int in 8:
						var p: Vector3 = at + b * Vector3(0, 0, -room.y / 8.0 * k)
						var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * 2.0, p + Vector3.DOWN, 0xFFFFFFFF))
						flat = flat and not hit.is_empty() and absf((hit.position as Vector3).y) < 0.3
						low = minf(low, (hit.position as Vector3).y if flat else 0.0)
						top = maxf(top, (hit.position as Vector3).y if flat else 9.0)
					if flat and top - low < 0.04:
						best = away
						_start = Vector3(at.x, top + 0.01, at.z)
						_yaw = PI * 0.25 * turn
		if best < INF:
			print("lane ", _start, " yaw ", rad_to_deg(_yaw), " room ", room)
			return


## A point `right`, `up`, `ahead` of the start, along the lane.
func _at(right: float, up: float, ahead: float) -> Vector3:
	return _start + Basis(Vector3.UP, _yaw) * Vector3(right, up, -ahead)


func _player(local: bool, weapon: String, at: Vector3, yaw: float) -> Player:
	var p: Player = PLAYER.instantiate() as Player
	p.get_node(^"PlayerInput").set_multiplayer_authority(1 if local else 2)
	add_child(p)
	await get_tree().physics_frame
	p.set_physics_process(false)
	p.refresh_owner()
	p.remote_view.active = false
	p.remote_view.set_process(false)
	p.weapon.weapon_id = weapon
	p.visuals.set_color(BLUE)
	_put(p, at, yaw)
	for i: int in 70 * SUB:  # drawn, held, settled
		await get_tree().process_frame
	return p


func _put(p: Player, at: Vector3, yaw: float, vel: Vector3 = Vector3.ZERO) -> void:
	p.global_position = at
	p.rotation.y = yaw
	p.input.yaw = yaw
	p.velocity = vel
	p.motor.hvel = Vector3(vel.x, 0.0, vel.z)


func _swing_now(p: Player) -> void:
	p.weapon.swing_t = 1.0
	p.weapon.fire_cd = 1.75
	p.weapon.shot_count += 1
	if p.input.is_local():
		p.view_model.on_fired()


func _keep() -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_jpg("%s/%03d.jpg" % [_dir, _n], 0.9)
	_n += 1


## On the bat: across its barrel, UV.y = 0 at the tip. x is along the bat.
func _on_bat(width: float) -> Transform3D:
	var tip: float = -0.78
	return Transform3D(Basis(Vector3(0, 0, -1), Vector3(0, 1, 0), Vector3(1, 0, 0)), Vector3(0, 0, tip + width * 0.5))


const BAT_WIDTH: Array[float] = [0.46, 0.36, 0.4, 0.5]
const BAT_LIFE: Array[float] = [0.11, 0.1, 0.16, 0.12]


## Your own swing.
func _view(look: int) -> void:
	var p: Player = await _player(true, "bat", _start, _yaw)
	p.head.camera.make_current()
	var t: Trail
	if look >= 0:
		t = Trail.new(self, look, BAT_WIDTH[look], BAT_LIFE[look], BLUE, true)
		t.mat.set_shader_parameter(&"nose", 0.0)
		t.mat.set_shader_parameter(&"edge_bias", 1.0)
	for j: int in 50 * SUB:
		var i: int = j / SUB
		if j == 6 * SUB:
			_swing_now(p)
		if i >= 6:
			p.global_position += -p.global_basis.z * 5.0 * DT * maxf(0.0, 1.0 - float(i - 6) / 30.0)
		await get_tree().process_frame
		await RenderingServer.frame_pre_draw  # everything has moved
		if t != null:
			var gun: Node3D = p.view_model.get(&"_model") as Node3D
			t.mat.set_shader_parameter(&"view_fov", ViewModel._view_fov)
			t.mat.set_shader_parameter(&"view_shift", ViewModel.view_shift())
			var rel: Transform3D = p.head.camera.global_transform.affine_inverse() * gun.global_transform
			t.feed(rel, _on_bat(BAT_WIDTH[look]), i >= 6 and i < 24)
		if j % SUB == SUB - 1:
			await _keep()
	if t != null:
		t.drop()
	p.queue_free()
	_cam.make_current()


## Another player running, swinging the bat and dashing past.
func _swing(look: int) -> void:
	var p: Player = await _player(false, "bat", _start, _yaw)
	var bat: Trail
	var body: Array[Trail] = []
	var spots: Array[Vector3] = []
	if look >= 0:
		bat = Trail.new(self, look, BAT_WIDTH[look], BAT_LIFE[look], BLUE, false, true)
		bat.mat.set_shader_parameter(&"edge_bias", 1.0)
		bat.mat.set_shader_parameter(&"nose", 0.0)
		match look:
			0:
				spots = [Vector3(-0.26, 1.25, 0.0), Vector3(0.26, 1.25, 0.0)]
			1:
				spots = [Vector3(0, 1.0, 0)]
			2:
				spots = [Vector3(0, 0.36, 0.05)]
			3:
				spots = [Vector3(0, 0.95, 0)]
		for s: Vector3 in spots:
			body.append(Trail.new(self, look, [0.14, 0.75, 0.7, 1.2][look], [0.22, 0.16, 0.4, 0.2][look], BLUE))
	var ahead: float = 0.0
	for j: int in 62 * SUB:
		var i: int = j / SUB
		var v: float = 7.4 if i < 14 else lerpf(15.0, 8.0, clampf(float(i - 34) / 20.0, 0.0, 1.0))
		ahead += v * DT
		_put(p, _at(0, 0, ahead), _yaw, Basis(Vector3.UP, _yaw) * Vector3(0, 0, -v))
		p.motor.sprinting = i < 14
		if j == 14 * SUB:
			_swing_now(p)
		_cam.fov = 60.0
		_cam.look_at_from_position(_at(4.4, 1.7, ahead + 1.2), _at(0, 1.0, ahead - 1.0))
		await get_tree().process_frame
		await RenderingServer.frame_pre_draw  # everything has moved
		if bat != null:
			var gun: Node3D = p.world_model.get(&"_model") as Node3D
			bat.feed(gun.global_transform, _on_bat(BAT_WIDTH[look]), i >= 14 and i < 32)
			for k: int in body.size():
				body[k].feed(p.global_transform, Transform3D(Basis.IDENTITY, spots[k]), i >= 14 and i < 44)
		if j % SUB == SUB - 1:
			await _keep()
	if bat != null:
		bat.drop()
	for b: Trail in body:
		b.drop()
	p.queue_free()


## Warp: its afterimages, sparkles and ring stay; only the streak takes the trail's look.
func _warp(look: int) -> void:
	var p: Player = await _player(false, "ar", _start, _yaw)
	p.slots.active = load("res://abilities/active/warp.tres") as Ability
	var fx: AbilityFx = p.find_children("*", "AbilityFx", true, false)[0] as AbilityFx
	fx.spawned.connect(func(kind: String, n: Node3D) -> void:
		if look >= 0 and kind == "streak":
			n.visible = false)
	var t: Trail
	if look >= 0:
		t = Trail.new(self, look, [0.5, 0.7, 0.8, 1.1][look], 1.4, VIOLET)
		t.mat.set_shader_parameter(&"smoke", Color(0.5, 0.36, 0.62))
	_cam.fov = 70.0
	_cam.look_at_from_position(_at(4.2, 2.2, 12.6), _at(0, 0.8, 5.6))
	for j: int in 70 * SUB:
		var i: int = j / SUB
		if j == 8 * SUB:
			p.slots.active_use_count += 1
			p.global_position = _at(0, 0, 10.0)
		await get_tree().process_frame
		await RenderingServer.frame_pre_draw  # everything has moved
		if t != null:
			t.feed(Transform3D(Basis.IDENTITY, p.global_position), Transform3D(Basis.IDENTITY, Vector3.UP * 0.95), true)
			t.mat.set_shader_parameter(&"strength", 1.0 - clampf(float(i - 20) / 50.0, 0.0, 1.0))
		if j % SUB == SUB - 1:
			await _keep()
	if t != null:
		t.drop()
	p.queue_free()


## A grenade lobbed down the street, the camera riding beside it.
func _grenade(look: int) -> void:
	var p: Player = await _player(false, "gl", _start, _yaw)
	var g: Grenade = Grenade.new()
	g.setup(1, 2, _at(0.2, 1.5, 0.6), Basis(Vector3.UP, _yaw) * Vector3(0.0, 0.42, -1.0).normalized() * 25.0, 0)
	add_child(g)
	var t: Trail
	if look >= 0:
		t = Trail.new(self, look, [0.16, 0.2, 0.34, 0.34][look], [0.28, 0.2, 0.6, 0.26][look], ORANGE)
		t.mat.set_shader_parameter(&"smoke", Color(0.6, 0.57, 0.53))
		t.mat.set_shader_parameter(&"hot", 1.0 if look == 2 else 0.0)
	for j: int in 60 * SUB:
		var i: int = j / SUB
		if j % SUB == 0:
			g.step(g.get_world_3d().direct_space_state, 1.0 / 60.0)
		_cam.fov = 55.0
		var b := Basis(Vector3.UP, _yaw)
		_cam.look_at_from_position(g.pos + b * Vector3(2.1, 0.35, -0.7), g.pos + b * Vector3(0.0, -0.1, 1.1))
		await get_tree().process_frame
		await RenderingServer.frame_pre_draw  # everything has moved
		if t != null:
			t.feed(Transform3D(Basis.IDENTITY, g.model_position()), Transform3D.IDENTITY, true)
		if j % SUB == SUB - 1:
			await _keep()
	if t != null:
		t.drop()
	g.queue_free()
	p.queue_free()
