extends MoveTestBase
## Ability models (docs/decisions/2026-12-04-ability-models.md), drawn by AbilityVisuals from the
## rewound ability state and PlayerVisuals' bubble: every model loads with its named parts; the
## hook sits where the state says (flying, latched, gone) with the rope from the hand to it; the UAV
## drone shows while pulses are left and flies off after; the rocket pack shows while armed and
## flames on a rocket jump; the magnet shows after a Magnet use; the bubble flashes when its owner
## is hit; in first person the left hand leaves the gun for the rope and the magnet. Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/ability_visuals_check.tscn

var _av: AbilityVisuals


func _ready() -> void:
	await _setup(60.0)
	await _place(Vector3(50, 0.05, 80))
	_av = _p.ability_visuals
	_models_load()
	_as_remote()
	_hook_follows_state()
	_drone_while_pulsing()
	_rocket_pack_and_flame()
	_magnet_after_use()
	_bubble_flashes_on_hit()
	_as_local()
	_left_hand_holds()
	_left_side_every_weapon()
	_hider_shows_on_view()
	_finish()


func _as_remote() -> void:
	_p.input.set_multiplayer_authority(2)
	_p.refresh_owner()


func _as_local() -> void:
	_p.input.set_multiplayer_authority(1)
	_p.refresh_owner()


func _models_load() -> void:
	for id: String in AbilityModel.IDS:
		var m: Node3D = AbilityModel.build(id)
		_check(m.find_children("*", "MeshInstance3D", true, false).size() > 0, "%s model has meshes" % id)
		m.free()
	var uav: Node3D = AbilityModel.build("uav")
	for n: String in ["Rotor0", "Rotor1", "Rotor2", "Rotor3", "Light"]:
		_check(uav.get_node_or_null(NodePath(n)) != null, "uav has %s" % n)
	uav.free()
	var pack: Node3D = AbilityModel.build("rocket_pack")
	for n: String in ["Nozzle0", "Nozzle1"]:
		_check(pack.get_node_or_null(NodePath(n)) != null, "rocket_pack has %s" % n)
	pack.free()


func _hook_follows_state() -> void:
	var s: AbilitySlots = _p.slots
	s.grapple_state = AbilitySlots.GrappleState.NONE
	_av.update(DT)
	_check(not _av.hook_node().visible and not _av.rope_node().visible, "no hook or rope without a grapple")
	s.grapple_state = AbilitySlots.GrappleState.FLYING
	s.hook_pos = _p.global_position + Vector3(0, 1.6, 0)
	s.hook_dir = Vector3(0, 0, -1)
	s.hook_dist = 7.0
	_av.update(DT)
	var want: Vector3 = s.hook_pos + s.hook_dir * s.hook_dist
	_check(_av.hook_node().visible and _av.hook_node().global_position.distance_to(want) < 0.001,
		"a flying hook is at thrown-from + dir * distance (%s vs %s)" % [_av.hook_node().global_position, want])
	var hand: Vector3 = _av.hand_point()
	_check(_av.rope_node().visible and absf(_av.rope_length() - hand.distance_to(want)) < 0.001,
		"the rope runs from the hand to the hook (%.3f vs %.3f)" % [_av.rope_length(), hand.distance_to(want)])
	_check(hand.distance_to(_p.global_position + Vector3(0, 1.2, 0)) < 0.6, "another player's rope starts at their left hand")
	s.grapple_state = AbilitySlots.GrappleState.ATTACHED
	s.grapple_point = _p.global_position + Vector3(3, 6, -4)
	_av.update(DT)
	_check(_av.hook_node().global_position.distance_to(s.grapple_point) < 0.001, "a latched hook is at the grapple point")
	s.grapple_state = AbilitySlots.GrappleState.NONE
	_av.update(DT)
	_check(not _av.hook_node().visible and not _av.rope_node().visible, "letting go hides the hook and rope")


func _drone_while_pulsing() -> void:
	var s: AbilitySlots = _p.slots
	s.uav_left = 3
	for i: int in 60:
		_av.update(DT)
	var d: Node3D = _av.drone_node()
	_check(d.visible and d.global_position.y > _p.global_position.y + 2.0, "the drone hovers above you while pulses are left")
	s.uav_left = 0
	_av.update(DT)
	_check(d.visible, "the drone stays a moment after the last pulse")
	for i: int in int(AbilityVisuals.DRONE_LINGER / DT) + 2:
		_av.update(DT)
	_check(not d.visible, "then it is gone")


func _rocket_pack_and_flame() -> void:
	var s: AbilitySlots = _p.slots
	s.rocket_armed = false
	_av.update(DT)
	_check(not _av.pack_node().visible, "no rocket pack when not armed")
	s.rocket_armed = true
	_av.update(DT)
	_check(_av.pack_node().visible, "the rocket pack shows while armed")
	s.rocket_armed = false
	_p.events.jumped.emit(Motor.JumpKind.ROCKET)
	_av.update(DT)
	_check(_av.pack_node().visible and _av.flaming(), "a rocket jump fires the pack's flames")
	for i: int in int(AbilityVisuals.FLAME_TIME / DT) + 2:
		_av.update(DT)
	_check(not _av.pack_node().visible and not _av.flaming(), "then the pack goes")


func _magnet_after_use() -> void:
	var was: Ability = _p.slots.active
	_p.slots.active = MagnetAbility.new()
	_p.events.ability_used.emit(PlayerEvents.ACTIVE_SLOT, _p.slots.active)
	_av.update(DT)
	_check(_av.magnet_node().visible, "using Magnet shows the magnet")
	for i: int in int(AbilityVisuals.MAGNET_SHOW / DT) + 2:
		_av.update(DT)
	_check(not _av.magnet_node().visible, "then it is put away")
	_p.slots.active = was


## Whatever you hold, the left hand's ability holds sit on the left of the screen (they are placed in
## your view, not in each weapon's own frame: the bat is held tilted and twisted).
func _left_side_every_weapon() -> void:
	var vm: ViewModel = _p.view_model
	var s: AbilitySlots = _p.slots
	var was: String = _p.weapon.weapon_id
	for id: String in ["ar", "shotgun", "sniper", "gl", "bat"]:
		_p.weapon.weapon_id = id
		vm._process(DT)  # rebuilds for the weapon
		s.grapple_state = AbilitySlots.GrappleState.FLYING
		for i: int in 20:  # the hand reaches over in REACH_TIME
			_av.update(DT)
			vm._process(DT)
		var hand: Vector3 = _p.head.camera.global_transform.affine_inverse() * vm._hands.node(&"L").global_position
		_check(hand.x < -0.08 and hand.z < 0.0, "%s: holding the rope, the left hand is on the left of the view (%.2f m across; at %s)" % [id, hand.x, hand])
		s.grapple_state = AbilitySlots.GrappleState.NONE
		_av.update(DT)
	_p.weapon.weapon_id = was
	vm._process(DT)


## Hidden by Hider, your own gun and hands are drawn with the same cloak as your body (as others
## see the gun you hold), stronger while moving than standing still.
func _hider_shows_on_view() -> void:
	var vm: ViewModel = _p.view_model
	var s: AbilitySlots = _p.slots
	var was: Ability = s.active
	var hider := load("res://abilities/active/hider.tres") as HiderAbility
	s.active = hider
	_p.velocity = Vector3.ZERO
	_av.update(DT)
	vm._process(DT)
	_check(vm.cloak_material() == null and not _gun_cloaked(vm), "not hidden: your gun is drawn as usual")
	s.invis_t = hider.time
	_av.update(DT)
	vm._process(DT)
	var m: ShaderMaterial = vm.cloak_material()
	_check(m != null and _gun_cloaked(vm), "hidden: your gun and hands are drawn with the cloak")
	var still: float = float(m.get_shader_parameter(&"cloak_strength")) if m != null else -1.0
	_check(is_equal_approx(still, _p.visuals.cloak_strength()), "...at your body's strength standing still (%.2f)" % still)
	_p.velocity = Vector3(6, 0, 0)
	_av.update(DT)
	vm._process(DT)
	var moving: float = float(m.get_shader_parameter(&"cloak_strength")) if m != null else -1.0
	_check(moving > still and is_equal_approx(moving, _p.visuals.cloak_strength()), "hidden and moving: stronger, as your body (%.2f vs %.2f)" % [moving, still])
	s.invis_t = 0.0
	_p.velocity = Vector3.ZERO
	_av.update(DT)
	vm._process(DT)
	_check(vm.cloak_material() == null and not _gun_cloaked(vm), "Hider over: your gun is drawn as usual again")
	s.active = was


## Whether every mesh of the view model is drawn with the view cloak.
func _gun_cloaked(vm: ViewModel) -> bool:
	var any: bool = false
	for n: Node in vm.find_children("*", "MeshInstance3D", true, false):
		var sm := (n as MeshInstance3D).material_override as ShaderMaterial
		if sm == null or sm.shader != Cloak.VIEW_SHADER:
			return false
		any = true
	return any


func _bubble_flashes_on_hit() -> void:
	var v: PlayerVisuals = _p.visuals
	v.set_bubble(true)
	_check(v.bubble_flash() == 0.0, "an unhit bubble is not flashing")
	_p.health.strike()
	_check(v.bubble_flash() > 0.9, "a hit flashes the bubble")
	for i: int in 60:
		v._process(DT)
	_check(v.bubble_flash() == 0.0, "the flash fades")
	v.set_bubble(false)


func _left_hand_holds() -> void:
	var vm: ViewModel = _p.view_model
	var s: AbilitySlots = _p.slots
	vm._process(DT)
	_check(vm.left_hold() == &"", "the left hand is on the gun")
	s.grapple_state = AbilitySlots.GrappleState.FLYING
	_av.update(DT)
	_check(vm.left_hold() == &"rope", "grappling, the left hand holds the rope")
	var hand: Vector3 = _av.hand_point()
	_check(hand.distance_to(_p.head.global_position) < 1.0, "your own rope starts at your first-person hand")
	s.grapple_state = AbilitySlots.GrappleState.NONE
	_av.update(DT)
	_check(vm.left_hold() == &"", "letting go puts the hand back on the gun")
	var was: Ability = _p.slots.active
	_p.slots.active = MagnetAbility.new()
	_p.events.ability_used.emit(PlayerEvents.ACTIVE_SLOT, _p.slots.active)
	_av.update(DT)
	_check(vm.left_hold() == &"magnet", "using Magnet, the left hand holds the magnet")
	_check(vm.left_item() != null and vm.left_item().visible, "the magnet is in your hand")
	for i: int in int(AbilityVisuals.MAGNET_SHOW / DT) + 2:
		_av.update(DT)
	_check(vm.left_hold() == &"", "then the hand goes back to the gun")
	_p.slots.active = was
