extends MoveTestBase
## Placeholder effects and sounds: one `fired` event shows one muzzle flash and one tracer per
## end point, a poll with nothing new shows nothing, another player's shot draws from the host's
## _ev_shot_fx (never your own), recoil nudges the look, a grenade burst shows a blast, and Sfx has
## every sound this pass plays. Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/effects_check.tscn

var _combat: Combat
var _fx: Effects


func _ready() -> void:
	await _setup(60.0)
	_combat = Combat.new()
	_combat.name = "Combat"
	add_child(_combat)
	_p.input.set_multiplayer_authority(1)
	_combat.register(_p)
	_fx = Effects.new()
	_fx.name = "Effects"
	_fx.combat = _combat
	add_child(_fx)
	await _place(Vector3(50, 0.05, 80))
	_sounds_exist()
	_own_shot_once()
	_nothing_new_on_repoll()
	_shotgun_tracer_per_end()
	await _other_players_shot()
	_recoil_nudges_pitch()
	_blast_on_burst()
	_finish()


func _count(group: StringName) -> int:
	return get_tree().get_nodes_in_group(group).size()


func _clear() -> void:
	for g: StringName in [&"fx_tracer", &"fx_flash", &"fx_blast"]:
		for n: Node in get_tree().get_nodes_in_group(g):
			n.free()


func _fire(tick: int) -> void:
	_p.weapon.shot_count += 1
	_p.weapon.last_shot_tick = tick
	_p.events.poll()


func _sounds_exist() -> void:
	var missing: Array[String] = []
	for key: String in Effects.SOUNDS_USED:
		if not Sfx.streams.has(key):
			missing.append(key)
	_check(missing.is_empty(), "Sfx has every sound this pass plays (missing: %s)" % [missing])


func _own_shot_once() -> void:
	_clear()
	_p.weapon.weapon_id = "ar"
	_p.events.bind(_p.motor, _p.slots, _p.weapon, _p.life)
	_fire(5)
	_check(_count(&"fx_flash") == 1, "one fired event shows exactly one muzzle flash (%d)" % _count(&"fx_flash"))
	_check(_count(&"fx_tracer") == 1, "an AR shot shows one tracer (%d)" % _count(&"fx_tracer"))
	var flash := get_tree().get_first_node_in_group(&"fx_flash") as MeshInstance3D
	if flash != null:
		var r: float = (flash.mesh as SphereMesh).radius
		_check(r > Effects.MUZZLE_RADIUS["ar"] as float and r < (Effects.MUZZLE_RADIUS["ar"] as float) * 1.5, "the flash is a touch wider than the muzzle (%.1f cm, muzzle %.1f cm)" % [r * 100.0, (Effects.MUZZLE_RADIUS["ar"] as float) * 100.0])
		_check(flash.material_override is ShaderMaterial and flash.layers == ViewModel.VIEW_LAYER, "your own flash draws like your gun, so the gun does not hide it")


func _nothing_new_on_repoll() -> void:
	_p.events.poll()
	_p.events.poll()
	_check(_count(&"fx_flash") == 1 and _count(&"fx_tracer") == 1, "polling again with no new shot shows nothing new")


func _shotgun_tracer_per_end() -> void:
	_clear()
	_p.weapon.weapon_id = "shotgun"
	var pellets: int = (Weapons.of("shotgun") as ShotgunStats).pellets
	var want: int = (pellets + 2) / 3  # every third pellet, as the host sends
	_fire(40)
	_check(_count(&"fx_tracer") == want, "a shotgun shows a tracer per end point (%d of %d)" % [_count(&"fx_tracer"), want])
	_check(_count(&"fx_flash") == 1, "and still one muzzle flash")
	_p.weapon.weapon_id = "ar"


func _other_players_shot() -> void:
	_clear()
	var v := PLAYER_SCENE.instantiate() as Player
	v.get_node(^"PlayerInput").set_multiplayer_authority(2)
	add_child(v)
	await get_tree().physics_frame
	_combat.register(v)
	v.global_position = Vector3(60, 0.05, 80)
	var ends := PackedVector3Array([Vector3(60, 1, 70), Vector3(61, 1, 70)])
	_combat._ev_shot_fx(2, ends, "ar")
	_check(_count(&"fx_tracer") == 2, "another player's shot draws one tracer per end point from the host's event (%d)" % _count(&"fx_tracer"))
	_clear()
	_combat._ev_shot_fx(1, ends, "ar")
	_check(_count(&"fx_tracer") == 0, "the host's event for your own shot draws nothing (drawn at once from fired)")
	v.weapon.shot_count += 1
	v.events.poll()
	_check(_count(&"fx_flash") == 1, "another player's fired event shows a muzzle flash")


func _recoil_nudges_pitch() -> void:
	_p.input.pitch = 0.0
	_fire(80)
	var want: float = deg_to_rad((Weapons.of("ar") as WeaponStats).kick * 0.35)
	_check(is_equal_approx(_p.input.pitch, want), "recoil kicks the look up by kick * 0.35 degrees (%f vs %f)" % [_p.input.pitch, want])
	var ar: RifleStats = Weapons.of("ar") as RifleStats
	_p.weapon.ads_t = 1.0
	_p.input.pitch = 0.0
	_fire(85)
	_check(is_equal_approx(_p.input.pitch, deg_to_rad((ar.kick + ar.ads_kick) * 0.35)), "aimed in, the AR kicks by kick + ads_kick (%f)" % _p.input.pitch)
	_check(ar.kick + ar.ads_kick > 0.0 and ar.kick + ar.ads_kick < ar.kick, "aimed recoil is less than hipfire, and still kicks")
	_p.weapon.ads_t = 0.0
	_p.input.pitch = deg_to_rad(88.99)
	_fire(90)
	_check(_p.input.pitch <= deg_to_rad(89.0) + 0.00001, "the kick stops at the look limit")


func _blast_on_burst() -> void:
	_clear()
	_combat._ev_grenade_burst(7, Vector3(50, 1, 75))
	_check(_count(&"fx_blast") == 1, "a grenade burst shows one blast (%d)" % _count(&"fx_blast"))
