extends MoveTestBase
## The gun's draw when you spawn and its inspect (Y): GunShow (docs/decisions/2026-12-15-animation-redo.md).
## Both play in your own view and on the gun others see, end where they began, and firing, aiming or
## reloading cancels them at once. The sprint carry shows on other players too.
##   tests/tools/run_headless.sh gun_show_check

const IDS: Array[String] = ["gl", "bat"]  ## the guns whose round is done

var _vm: ViewModel
var _wm: WorldModel
var _relay: InspectRelay


func _ready() -> void:
	await _setup()
	var combat := Combat.new()
	combat.name = "Combat"
	add_child(combat)
	_p.input.set_multiplayer_authority(1)
	combat.register(_p)
	_relay = InspectRelay.new()
	_relay.combat = combat
	add_child(_relay)
	_p.head.setup(_p, true)
	_vm = _p.view_model
	_wm = _p.world_model
	_vm.setup(_p, true)
	await _place(Vector3(50, 0.05, 80))
	for n: Node in [_p, _p.motor, _p.head, _vm, _wm, _p.events]:
		n.set_process(false)
		n.set_physics_process(false)
	for id: String in IDS:
		_p.weapon.weapon_id = id
		_run(40)
		_draw(id)
		_inspect(id)
		_cancels(id)
		if id != "bat":  # it stays raised
			_carry(id)
	_key()
	_belly()
	_finish()


func _run(frames: int) -> void:
	for i: int in frames:
		_vm._process(DT)
		_wm._process(DT)


func _draw(id: String) -> void:
	var rest: Transform3D = _vm.transform
	var far: Transform3D = _wm._model.transform
	_p.life.respawn_count += 1
	_run(1)
	_check(_vm.transform.origin.y < rest.origin.y - 0.1, "%s: you spawn with the gun still coming up (%.2f m)" % [id, rest.origin.y - _vm.transform.origin.y])
	_check(_wm._model.position.y < far.origin.y - 0.1, "%s: others see it come up too" % id)
	_run(50)
	_check(_vm.transform.is_equal_approx(rest) or _near(_vm.transform, rest), "%s: the draw ends in the hip hold" % id)
	_check(_near(_wm._model.transform, far), "%s: for others too" % id)


func _inspect(id: String) -> void:
	var rest: Transform3D = _vm.transform
	var far: Transform3D = _wm._model.transform
	_relay._host_last.clear()
	_relay.req_inspect()
	_vm.inspect()
	var turned: float = 0.0
	var far_turned: float = 0.0
	for i: int in 220:
		_run(1)
		turned = maxf(turned, _angle(_vm.transform, rest))
		far_turned = maxf(far_turned, _angle(_wm._model.transform, far))
	_check(turned > 20.0, "%s: inspecting turns the gun over in your hands (%.0f deg)" % [id, turned])
	_check(far_turned > 20.0, "%s: and in the hands others see (%.0f deg)" % [id, far_turned])
	_check(_near(_vm.transform, rest) and _near(_wm._model.transform, far), "%s: then it is back in its hold" % id)


func _cancels(id: String) -> void:
	var rest: Transform3D = _vm.transform
	_vm.inspect()
	_run(50)
	_vm.raise_for_shot()
	_check(_near(_vm.transform, rest), "%s: a shot cancels the inspect before it is drawn" % id)
	if id == "bat":
		return  # it has no reload and no sights
	_vm.inspect()
	_run(50)
	_p.weapon.reloading = _p.weapon.reload_duration()
	_run(8)
	_check(not _vm.showing(), "%s: a reload cancels the inspect" % id)
	_vm.inspect()
	_check(not _vm.showing(), "%s: no inspect during a reload" % id)
	_p.weapon.reloading = 0.0
	_run(60)
	_vm.inspect()
	_run(50)
	_p.weapon.ads_t = 0.2
	_run(8)
	_check(not _vm.showing(), "%s: aiming cancels the inspect" % id)
	_p.weapon.ads_t = 0.0
	_run(30)


func _carry(id: String) -> void:
	var far: Transform3D = _wm._model.transform
	_p.motor.sprinting = true
	_p.motor._on_floor = true
	_run(60)
	_check(_angle(_wm._model.transform, far) > 25.0, "%s: others see it lowered while you sprint (%.0f deg)" % [id, _angle(_wm._model.transform, far)])
	_p.motor.sprinting = false
	_run(60)
	_check(_near(_wm._model.transform, far), "%s: and back up after" % id)


## A launcher reload seen from outside: the grenade comes up in front of the body, never through it.
## Measured in the body's frame (x right, z back) on the skinned mesh's own front at each height.
func _belly() -> void:
	_p.weapon.weapon_id = "gl"
	_run(30)
	var front: Dictionary = _fronts()
	_p.weapon.ammo = 1
	var full: float = _p.weapon.reload_duration()
	var worst: float = INF
	var at: String = ""
	for i: int in 24:  # the gun tips into its reload
		_p.weapon.reloading = full * 0.99
		_wm._process(DT)
	for i: int in 60:
		var t: float = float(i) / 60.0
		_p.weapon.reloading = full * (1.0 - t) if t > 0.0 else full
		_wm._process(DT)
		var can := _wm._model.get_node(^"Round") as Node3D
		if not can.visible:
			continue
		var c: Vector3 = _wm.gun_transform() * can.position
		var cell := Vector2i(roundi(c.x / 0.05), roundi(c.y / 0.05))
		var gap: float = float(front.get(cell, 1.0)) - c.z
		if gap < worst:
			worst = gap
			at = "%.2f through it, at %s" % [t, c]
	_p.weapon.reloading = 0.0
	_check(worst > 0.03, "gl: others see each grenade come up in front of the body (%.3f m clear, %s)" % [worst, at])


## The body's front (least z) in 5 cm cells of x and height, arms left out.
func _fronts() -> Dictionary:
	var out: Dictionary = {}
	for n: Node in _p.visuals.find_children("*", "MeshInstance3D", true, false):
		var mi := n as MeshInstance3D
		if mi.skin == null or mi.mesh == null:
			continue
		for s: int in mi.mesh.get_surface_count():
			for v: Vector3 in mi.mesh.surface_get_arrays(s)[Mesh.ARRAY_VERTEX] as PackedVector3Array:
				if absf(v.x) > 0.2:
					continue
				var cell := Vector2i(roundi(v.x / 0.05), roundi(v.y / 0.05))
				out[cell] = minf(float(out.get(cell, 1.0)), v.z)
	return out


func _key() -> void:
	PlayerInput.ensure_interact_action()
	_check(InputMap.action_get_events(PlayerInput.INSPECT_ACTION).any(func(e: InputEvent) -> bool: return e is InputEventKey and (e as InputEventKey).keycode == KEY_Y), "inspect is on Y")
	_check(GameSettings.ACTIONS.has(PlayerInput.INSPECT_ACTION) and GameSettings.ACTION_LABELS.has(PlayerInput.INSPECT_ACTION), "and can be rebound")


func _near(a: Transform3D, b: Transform3D) -> bool:
	return a.origin.distance_to(b.origin) < 0.004 and _angle(a, b) < 0.8


func _angle(a: Transform3D, b: Transform3D) -> float:
	return rad_to_deg(a.basis.orthonormalized().get_rotation_quaternion().angle_to(b.basis.orthonormalized().get_rotation_quaternion()))
