extends MoveTestBase
## Screenshots of the HUD in the small arena: the minimap (a teammate, the tag, an enemy a UAV
## showed), with its options (square, north up, whole arena; small and zoomed), your death screen, Hider running (the slot filling, your gun see-through) and your Bubble's vignette. One PNG
## per shot into --out=<dir> (default user://hud_shots). Needs a window (not --headless):
##   <godot> --path . res://tests/tools/hud_shots.tscn -- --out=<dir>

const ARENA: PackedScene = preload("res://maps/arena_small_01.tscn")

var _out: String = "user://hud_shots"


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
	DirAccess.make_dir_recursive_absolute(_out)
	NetworkTime._tickrate = roundi(1.0 / DT)
	get_tree().root.size = Vector2i(1920, 1080)
	GameSettings.apply_ui_scale()
	var arena: Node3D = ARENA.instantiate() as Node3D
	add_child(arena)
	var combat := Combat.new()
	combat.spawn_root = arena.get_node(^"Spawns")
	add_child(combat)
	_p = PLAYER_SCENE.instantiate() as Player
	add_child(_p)
	await get_tree().physics_frame
	await _place(Vector3(12, 0.05, 25), Vector3.ZERO, PI)
	_p.set_physics_process(false)
	var mate: Player = _other(2, _p.team, Vector3(18, 0.05, 15))
	var enemy: Player = _other(3, _p.team + 1, Vector3(4, 0.05, 2))
	var hud := (load("res://ui/player_hud.tscn") as PackedScene).instantiate() as PlayerHud
	hud.combat = combat
	add_child(hud)
	var tm := TagMatch.new()
	tm.combat = combat
	add_child(tm)
	tm.now_tick = func() -> int: return 1000
	hud.tag_match = tm
	hud.bind(_p)
	var d: Dictionary = tm.state.to_dict()
	d["phase"] = TagRound.Phase.RUSH
	d["round_num"] = 1
	d["tag_pos"] = Vector3(-6, 0, 20)
	tm.state.apply_dict(d)
	tm.state_changed.emit()
	_p.slots.uav_t = 60.0  # your UAV shows the enemy
	for i: int in 20:
		await get_tree().process_frame
	await _bar_shots(combat)
	await _weapon_shots(combat)
	var s: AbilitySlots = _p.slots
	var hider := load("res://abilities/active/hider.tres") as HiderAbility
	s.active = hider
	s.invis_t = hider.time * 0.6
	for i: int in 10:
		await get_tree().process_frame
	await _shot("hider_minimap")
	s.invis_t = 0.0
	s.active = load("res://abilities/active/bubble.tres") as Ability
	s.bubble_t = 2.0
	_p.events.bubble_changed.emit(true)
	for i: int in 20:
		await get_tree().process_frame
	await _shot("bubble")
	_p.health.strike()
	await _shot("bubble_hit")
	s.bubble_t = 0.0
	_p.events.bubble_changed.emit(false)
	# Minimap options: big, square, north up, the whole arena, big markers.
	GameSettings.minimap_size = 1.5
	GameSettings.minimap_shape = 1
	GameSettings.minimap_rotate = false
	GameSettings.minimap_centered = false
	GameSettings.minimap_icon_scale = 1.6
	await _shot("minimap_square_whole")
	# Small, zoomed in, faint.
	GameSettings.minimap_size = 0.7
	GameSettings.minimap_shape = 0
	GameSettings.minimap_centered = true
	GameSettings.minimap_zoom = 2.0
	GameSettings.minimap_opacity = 0.4
	await _shot("minimap_small_zoom")
	GameSettings.reset_minimap()
	# Your death: killed by the enemy with the shotgun, a headshot, at 63 of 150 health.
	combat.died.emit({"victim": combat.id_of(_p), "killer": 3, "weapon": "shotgun", "head": true,
			"respawn": 4.0, "killer_hp": 63.0, "killer_max": 150.0})
	for i: int in 30:
		await get_tree().process_frame
	await _shot("death_screen")
	mate.free()
	_finish()


## The bottom bar's states: ready, low health, a reload, cooling, running, a kill, every weapon.
func _bar_shots(combat: Combat) -> void:
	var s: AbilitySlots = _p.slots
	var w: PlayerWeapon = _p.weapon
	s.uav_t = 0.0
	s.active = load("res://abilities/active/grapple.tres") as Ability
	s.passive = load("res://abilities/passive/killstreak.tres") as Ability
	s.streak = 3
	for k: int in 3:
		combat.kill_feed.emit([2, 3, 2][k], [3, 2, 3][k], ["ar", "bat", "sniper"][k], k == 2)
	await _settle()
	await _shot("bar_ready")
	_p.health.apply(22.0, 100.0)
	s.active_cd = s.active.cd * 0.6
	await _settle()
	await _shot("bar_low_cooling")
	_p.health.apply(100.0, 100.0)
	s.active_cd = 0.0
	w.reloading = w.reload_time() * 0.4
	s.active = load("res://abilities/active/uav.tres") as Ability
	s.uav_t = (s.active as UavAbility).duration * 0.6
	await _settle()
	await _shot("bar_reload_running")
	w.reloading = 0.0
	s.uav_t = 0.0
	var actives: Array[String] = Loadout.actives()
	for i: int in actives.size():
		if actives[i] == "":
			continue
		s.active = load("res://abilities/active/%s.tres" % actives[i]) as Ability
		w.weapon_id = Weapons.ORDER[i % Weapons.ORDER.size()]
		w.refill()
		await _settle()
		await _shot("bar_%s" % actives[i])
	w.weapon_id = "ar"
	w.refill()
	combat.hit_confirmed.emit(3, 30.0, false, true)
	await _shot("bar_kill")
	s.streak = 0
	s.uav_t = 60.0


func _settle() -> void:
	for i: int in 40:  # past the ready flash
		await get_tree().process_frame


## Hands in your color, the reload ring (a reload, a re-chamber while aiming), the scope with its red
## dot on and off, and the sniper's trail at three moments.
func _weapon_shots(combat: Combat) -> void:
	var w: PlayerWeapon = _p.weapon
	GameSettings.set_value(&"crosshair_ring", true)
	for team: int in 2:  # red, then blue hands
		_p.team_colors = true
		_p.team = team
		_p.apply_color()
		w.weapon_id = "ar" if team == 0 else "shotgun"
		w.refill()
		w.reloading = w.reload_time() * 0.35 if team == 0 else 0.0
		w.fire_cd = 0.0 if team == 0 else w.shot_interval() * 0.6
		for i: int in 20:
			await get_tree().process_frame
		await _shot("ring_reload_red" if team == 0 else "ring_rechamber_blue")
	_p.team_colors = false
	_p.apply_color()
	w.weapon_id = "sniper"
	w.refill()
	var fx := Effects.new()
	fx.combat = combat
	add_child(fx)
	var cam: Transform3D = _p.get_viewport().get_camera_3d().global_transform
	fx.add_tracer(cam * Vector3(5.0, 0.5, -5.0), cam * Vector3(-5.0, -0.5, -5.0), null, Effects.TRACER_LINGER["sniper"])  # someone else's, across your view
	for k: int in 3:
		await get_tree().create_timer(0.1).timeout
		await _shot("sniper_trail_%d" % k)
	fx.queue_free()
	w.ads_t = 1.0
	for dot: bool in [true, false]:
		GameSettings.set_value(&"crosshair_scope_dot", dot)
		for i: int in 30:
			await get_tree().process_frame
		await _shot("scope_dot" if dot else "scope_plain")
	w.ads_t = 0.0
	w.weapon_id = "ar"
	w.refill()
	GameSettings.reset_crosshair()
	for i: int in 20:
		await get_tree().process_frame


func _other(id: int, team: int, at: Vector3) -> Player:
	var o: Player = PLAYER_SCENE.instantiate() as Player
	add_child(o)
	o.global_position = at
	o.input.set_multiplayer_authority(id)
	o.refresh_owner()
	o.team = team
	o.set_physics_process(false)
	return o


func _shot(label: String) -> void:
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var path: String = "%s/%s.png" % [_out, label]
	get_viewport().get_texture().get_image().save_png(path)
	print("shot ", path)
