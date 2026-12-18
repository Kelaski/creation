extends MoveTestBase
## Motion trails (docs/decisions/2026-12-18-motion-trails.md): a trail follows what it is fed, stays
## round on a fast arc and runs out when the thing stops; another player's bat swing draws one off the
## bat and two off the body, your own only one in your view; none for other guns, the dead or a
## teleport; grenades and Warp's streak have one. Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/motion_trail_check.tscn

var _trails: SwingTrail


func _ready() -> void:
	await _setup(60.0)
	await _place(Vector3(50, 0.05, 80))
	_p.set_physics_process(false)
	_trails = _p.swing_trail
	_follows_and_runs_out()
	_stays_round()
	await _others_swing()
	await _own_swing()
	await _grenade()
	_warp()
	_finish()


func _at(p: Vector3) -> Transform3D:
	return Transform3D(Basis.IDENTITY, p)


func _follows_and_runs_out() -> void:
	var t := MotionTrail.create(0.2, 0.1, Color.RED)
	add_child(t)
	for i: int in 4:
		t.feed(_at(Vector3(0, 1, -0.3 * i)), DT)
	_check(t.visible and absf(t.length() - 0.9) < 0.02, "a trail is as long as the way just gone (%.2f m)" % t.length())
	for i: int in 10:
		t.feed(_at(Vector3(0, 1, -0.9)), DT)
	_check(not t.visible and t.length() == 0.0, "it runs out once the thing stops (%.2f m)" % t.length())
	t.feed(_at(Vector3(0, 1, 40)), DT)
	_check(t.length() == 0.0, "a teleport draws no line (%.2f m)" % t.length())
	t.free()


## A swing seen at 60 fps: 25 degrees a frame. Halfway between two frames, the points must be on the arc.
func _stays_round() -> void:
	var spots: Array[Vector3] = []
	for i: int in 4:
		spots.append(Vector3(sin(deg_to_rad(25.0 * i)), 0, cos(deg_to_rad(25.0 * i))))
	var ways: Array[Vector3] = []
	for i: int in 3:
		ways.append((spots[i + 1] - spots[i]).normalized())
	var leave: Vector3 = MotionTrail.heading(ways[0], ways[1])
	var arrive: Vector3 = MotionTrail.heading(ways[1], ways[2])
	var worst: float = absf(MotionTrail.between(spots[2], spots[3], leave, arrive, 0.5).length() - 1.0)
	_check(worst < 0.008, "a fast arc stays round between frames (off by %.4f of its radius; straight is 0.024)" % worst)


func _as(peer: int) -> void:
	_p.input.set_multiplayer_authority(peer)
	_p.refresh_owner()


func _swing(weapon: String) -> void:
	_p.weapon.weapon_id = weapon
	for i: int in 5:
		await get_tree().process_frame
	_p.weapon.fire_cd = 1.75
	_p.weapon.shot_count += 1
	if _p.input.is_local():
		_p.view_model.on_fired()


## Runs `n` frames, moving the player along; the longest each trail got.
func _run(n: int) -> PackedFloat32Array:
	var most: PackedFloat32Array = [0.0, 0.0, 0.0]
	for i: int in n:
		_p.global_position += Vector3(0, 0, -0.25)
		await get_tree().process_frame
		_trails.update(DT)
		most[0] = maxf(most[0], _trails.bat_length())
		most[1] = maxf(most[1], _trails.dash_length())
		most[2] = maxf(most[2], _trails.view_length())
	return most


func _others_swing() -> void:
	_as(2)
	await _swing("ar")
	var m: PackedFloat32Array = await _run(20)
	_check(m[0] == 0.0 and m[1] == 0.0, "a rifle shot leaves no trail (%s)" % [m])
	await _swing("bat")
	m = await _run(20)
	_check(m[0] > 0.8 and m[1] > 0.5 and m[2] == 0.0, "another player's swing: a trail off the bat and off the body (%s)" % [m])
	_check(_trails.color().is_equal_approx(_p.visuals.body_color()), "in their color")
	await _run(60)
	_check(not _trails.busy(), "then nothing is left running")
	await _swing("bat")
	await _run(6)
	_p.life.alive = false
	_trails.update(DT)
	_check(not _trails.busy(), "dying ends it")
	_p.life.alive = true
	await _run(60)


func _own_swing() -> void:
	_as(1)
	await _swing("bat")
	var m: PackedFloat32Array = await _run(20)
	_check(m[2] > 0.5 and m[0] == 0.0 and m[1] == 0.0, "your own swing: one trail, in your view (%s)" % [m])
	_check(m[2] < 4.0, "it stays with your view as the swing dashes you (%s)" % [m])
	ViewModel.set_view_fov(61.0)
	_check(is_equal_approx(float(ViewModel.trail_material().get_shader_parameter(&"view_fov")), 61.0), "it is drawn at the Weapon FOV")
	await _run(60)
	_check(not _trails.busy(), "and it ends")


func _grenade() -> void:
	var g := Grenade.new()
	g.setup(1, 2, Vector3(50, 20, 80), Vector3(0, 5, -20), 0)
	add_child(g)
	for i: int in 12:
		g.step(g.get_world_3d().direct_space_state, DT)
		await get_tree().process_frame
	_check(g.trail().length() > 2.0, "a grenade in flight draws a trail (%.2f m)" % g.trail().length())
	g.free()


func _warp() -> void:
	_as(2)
	var got: Array[Node3D] = []
	_p.ability_fx.spawned.connect(func(kind: String, n: Node3D) -> void:
		if kind == "streak":
			got.append(n))
	_p.ability_fx.warp_fx(Vector3(50, 0, 80), Vector3(50, 0, 70))
	var t: MotionTrail = got[0] as MotionTrail if got.size() == 1 else null
	_check(t != null and t.visible and absf(t.length() - 10.0) < 0.1, "Warp's streak is a trail as long as the blink")
