extends MoveTestBase
## Screenshots of the ability props (AbilityVisuals, the Bubble): another player seen from outside
## with each prop out, then your own first-person view grappling and holding the magnet. One PNG per
## shot into --out=<dir> (default user://ability_shots). Needs a window (not --headless):
##   <godot> --path . res://tests/tools/ability_shots.tscn -- --out=<dir>

var _out: String = "user://ability_shots"
var _cam: Camera3D


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
	DirAccess.make_dir_recursive_absolute(_out)
	await _setup(120.0)
	get_tree().root.size = Vector2i(1600, 900)
	await _place(Vector3(50, 0.05, 80))
	var p: Player = _p
	var s: AbilitySlots = p.slots
	p.set_physics_process(false)
	# Seen from outside: another player's copy.
	p.input.set_multiplayer_authority(2)
	p.refresh_owner()
	_cam = Camera3D.new()
	add_child(_cam)
	_cam.current = true
	var at: Vector3 = p.global_position + Vector3(0, 1.0, 0)
	# Grapple, latched up and ahead.
	s.grapple_state = AbilitySlots.GrappleState.ATTACHED
	s.grapple_point = p.global_position + Vector3(-1.5, 4.0, -5.0)
	_look(at + Vector3(3.5, 0.8, 2.5), at + Vector3(-0.6, 1.2, -2.0))
	await _shot("grapple_side")
	_look(s.grapple_point + Vector3(1.0, -0.3, 1.2), s.grapple_point)
	await _shot("hook_close")
	s.grapple_state = AbilitySlots.GrappleState.NONE
	# UAV drone above.
	s.uav_left = 3
	for i: int in 90:
		p.ability_visuals.update(DT)
	_look(at + Vector3(3.0, 1.5, 3.5), at + Vector3(0, 2.4, 0))
	await _shot("uav")
	_look(p.ability_visuals.drone_node().global_position + Vector3(0.9, 0.5, 0.9), p.ability_visuals.drone_node().global_position)
	await _shot("uav_close")
	s.uav_left = 0
	for i: int in 120:
		p.ability_visuals.update(DT)
	# Rocket pack, armed and firing.
	s.rocket_armed = true
	_look(at + Vector3(1.8, 0.4, 2.6), at + Vector3(0, 0.1, 0))
	await _shot("rocket_armed")
	s.rocket_armed = false
	p.events.jumped.emit(Motor.JumpKind.ROCKET)
	p.ability_visuals.update(0.0)
	await _shot("rocket_fire")
	for i: int in 60:
		p.ability_visuals.update(DT)
	# Magnet in the bean's hand.
	var was: Ability = s.active
	s.active = MagnetAbility.new()
	p.events.ability_used.emit(PlayerEvents.ACTIVE_SLOT, s.active)
	p.ability_visuals.update(0.0)
	_look(at + Vector3(-2.0, 0.6, -2.4), at + Vector3(-0.2, 0.2, 0))
	await _shot("magnet")
	for i: int in 60:
		p.ability_visuals.update(DT)
	# Bubble, plain and just hit.
	p.visuals.set_bubble(true)
	_look(at + Vector3(2.5, 0.6, 3.2), at)
	await _shot("bubble")
	p.health.strike()
	await _shot("bubble_hit")
	p.visuals.set_bubble(false)
	# First person: your own view grappling, then holding the magnet.
	p.input.set_multiplayer_authority(1)
	p.refresh_owner()
	_cam.current = false
	p.weapon.weapon_id = "ar"
	p.view_model.fov_ease = 0.0
	p.view_model._process(0.0)
	s.grapple_state = AbilitySlots.GrappleState.ATTACHED
	s.grapple_point = p.head.global_position + Vector3(-3.0, 6.0, -9.0)
	for i: int in 20:
		p.view_model._process(DT)
		p.ability_visuals.update(DT)
	await _shot("fp_grapple")
	s.grapple_state = AbilitySlots.GrappleState.NONE
	p.events.ability_used.emit(PlayerEvents.ACTIVE_SLOT, s.active)
	for i: int in 12:
		p.ability_visuals.update(DT)
		p.view_model._process(DT)
	await _shot("fp_magnet")
	# The same holds with the bat (held tilted: the holds are in your view, not on the weapon).
	p.weapon.weapon_id = "bat"
	p.view_model._process(0.0)
	p.events.ability_used.emit(PlayerEvents.ACTIVE_SLOT, s.active)
	for i: int in 12:
		p.ability_visuals.update(DT)
		p.view_model._process(DT)
	await _shot("fp_bat_magnet")
	for i: int in 60:
		p.ability_visuals.update(DT)
	s.grapple_state = AbilitySlots.GrappleState.ATTACHED
	for i: int in 20:
		p.view_model._process(DT)
		p.ability_visuals.update(DT)
	await _shot("fp_bat_grapple")
	s.grapple_state = AbilitySlots.GrappleState.NONE
	s.active = was
	_finish()


func _look(from: Vector3, to: Vector3) -> void:
	_cam.global_position = from
	_cam.look_at(to)


func _shot(label: String) -> void:
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var path: String = "%s/%s.png" % [_out, label]
	get_viewport().get_texture().get_image().save_png(path)
	print("shot ", path)
