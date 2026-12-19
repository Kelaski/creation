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
	await _tracer_follows_muzzle()
	await _sniper_trail_lingers()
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


func _tracer_follows_muzzle() -> void:
	_clear()
	_fx.tracer_speed = 2.0  # slow enough to look at: after two frames its tail has barely left the muzzle
	_p.weapon.weapon_id = "ar"
	_fire(8)
	var tr: MeshInstance3D = get_tree().get_first_node_in_group(&"fx_tracer") as MeshInstance3D
	_check(tr != null, "a tracer to follow")
	if tr == null:
		_fx.tracer_speed = Effects.TRACER_SPEED
		return
	_p.global_position += Vector3(0.7, 0.0, 0.0)
	await get_tree().process_frame
	await get_tree().process_frame
	var tail: Vector3 = tr.global_position + tr.global_transform.basis.z * 0.5
	var muzzle: Vector3 = _p.shot_from()
	_check(tr.visible and tail.distance_to(muzzle) < 0.2, "the tracer's tail follows the muzzle as the gun moves (%.3f m apart)" % tail.distance_to(muzzle))
	_fx.tracer_speed = Effects.TRACER_SPEED
	_check(Effects.TRACER_SPEED >= 1000.0, "tracers are quick: hitscan streaks do not hang in the air")
	_clear()


## The sniper's streak stays as a trail that thins out after it lands; the AR's is gone at once.
func _sniper_trail_lingers() -> void:
	for id: String in ["ar", "sniper"]:
		_clear()
		_p.weapon.weapon_id = id
		_fire(9 if id == "ar" else 10)
		var frames: int = 0
		var first_width: float = 0.0
		var last_width: float = 0.0
		while _count(&"fx_tracer") > 0 and frames < 240:
			await get_tree().process_frame
			frames += 1
			var tr := get_tree().get_first_node_in_group(&"fx_tracer") as MeshInstance3D
			if tr != null and tr.visible:
				last_width = tr.global_transform.basis.x.length()
				first_width = maxf(first_width, last_width)
		var shown: float = frames / 60.0  # run_headless.sh's fixed step
		if id == "ar":
			_check(shown < 0.35, "the AR's tracer is gone at once (%.2f s)" % shown)
		else:
			var linger: float = Effects.TRACER_LINGER["sniper"]
			_check(shown > linger and shown < linger + 0.35, "the sniper's trail stays about %.2f s more (%.2f s)" % [linger, shown])
			_check(last_width < first_width * 0.5, "...thinning out to nothing (%.2f of its width at the end)" % (last_width / maxf(first_width, 0.001)))
	_p.weapon.weapon_id = "ar"
	_clear()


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
	var ar: RifleStats = Weapons.of("ar") as RifleStats
	_fx._recoils.clear()  # earlier shots in this run are not part of this spray
	_p.input.pitch = 0.0
	_p.input.yaw = 0.0
	_fire(80)
	_check(is_zero_approx(_p.input.pitch), "the look doesn't jump on the shot itself (%f)" % _p.input.pitch)
	_fx._process(0.2)
	var want: float = deg_to_rad(ar.pattern[0].y * ar.kick * 0.35)
	_check(is_equal_approx(_p.input.pitch, want), "the AR's first shot kicks the look up by the pattern's first point (%f vs %f)" % [_p.input.pitch, want])
	_p.weapon.ads_t = 1.0
	_fx._recoils.clear()
	_fx._recoil_of(_p).shot(ar, ar.kick, Time.get_ticks_msec() / 1000.0)  # the spray's first shot
	_fx._recoil_of(_p).glide(1.0)  # already landed
	_p.input.pitch = 0.0
	_p.input.yaw = 0.0
	_fire(85)
	_fx._process(0.2)
	# 5 s of wall time never passed, so this is the pattern's second point; aimed, the kick is smaller
	_check(_p.input.pitch > 0.0 and _p.input.pitch < deg_to_rad(ar.pattern[1].y * ar.kick * 0.35), "aimed in, the AR kicks less than at the hip (%f)" % _p.input.pitch)
	_p.weapon.ads_t = 0.0
	_p.input.pitch = deg_to_rad(88.99)
	_fire(90)
	_fx._process(0.2)
	_check(_p.input.pitch <= deg_to_rad(89.0) + 0.00001, "the kick stops at the look limit")


func _blast_on_burst() -> void:
	_clear()
	_combat._ev_grenade_burst(7, Vector3(50, 1, 75))
	_check(_count(&"fx_blast") == 1, "a grenade burst shows one blast (%d)" % _count(&"fx_blast"))
	var in_air := get_tree().get_first_node_in_group(&"fx_blast") as BlastFx
	_check(in_air != null and not in_air.grounded, "up in the air it leaves no scorch mark")
	_clear()
	var floor_hit: Dictionary = _p.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(50, 3, 75), Vector3(50, -3, 75), Combat.MASK_WALLS))
	_combat._ev_grenade_burst(8, (floor_hit.position as Vector3) + Vector3.UP * 0.1)
	for n: Node in get_tree().get_nodes_in_group(&"fx_blast"):
		var b := n as BlastFx
		if b == null or b.is_queued_for_deletion() or b == in_air:
			continue
		_check(b.grounded and b.up.is_equal_approx(Vector3.UP), "on the floor it faces up and scorches it")
		_check(b.clear_after() <= 1.0, "its fire and puffs are gone within a second (%.2f s)" % b.clear_after())
		b.step(BlastFx.SCORCH_LIFE + 0.1)
		_check(b.is_queued_for_deletion(), "and it cleans itself up")
