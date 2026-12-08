class_name AbilityVisuals
extends Node3D
## The ability props everyone sees (docs/decisions/2026-12-04-ability-models.md), drawn every frame
## from the player's rewound ability state (AbilitySlots view state) and PlayerEvents, so every game
## shows the same thing and nothing here is state:
## - Grapple: the claw hook where the state puts it (flying out, or latched) and a taut rope to it
##   from your left hand (in first person the ViewModel's left ball hand, else the bean's left side).
## - UAV: a drone rises above you while pulses are left, rotors spinning and its light blinking,
##   then climbs away for DRONE_LINGER seconds after the last.
## - Rocket Jump: the pack on your back while armed; a rocket jump fires its flames and it goes.
## - Magnet: the magnet in your left hand for MAGNET_SHOW seconds after a use.
## The hook, rope and drone are world props (top level: everyone, you included, sees them). The pack
## and the held magnet hang under Visuals, so they hide with the body (your own, the dead, Hider).
## The Bubble is PlayerVisuals'.

## The bean's left hand, in Visuals' frame: where another player's rope and magnet start.
const HAND_OFFSET: Vector3 = Vector3(-0.4, 1.15, -0.12)
const ROPE_RADIUS: float = 0.014
## Your own rope is this much thinner: it starts a hand's length from your eye.
const OWN_ROPE_THIN: float = 0.35
const ROPE_COLOR: Color = Color(0.78, 0.68, 0.48)
const HOOK_SCALE: float = 1.6
const DRONE_SCALE: float = 1.7
const DRONE_HEIGHT: float = 2.4  ## m above the head while pulsing
const DRONE_FOLLOW: float = 6.0  ## how fast it keeps up with you (share per second)
const DRONE_LINGER: float = 1.2  ## s it stays, climbing away, after the last pulse
const ROTOR_SPEED: float = 40.0  ## rad/s
const BLINK_RATE: float = 2.0  ## light flashes a second
const PACK_SCALE: float = 1.4
const PACK_OFFSET: Vector3 = Vector3(0.0, 1.0, 0.36)  ## on the back, in Visuals' frame
const FLAME_TIME: float = 0.35  ## s the flames burn after a rocket jump
const MAGNET_SHOW: float = 0.8  ## s the magnet is out after a use
const MAGNET_SCALE: float = 1.3

var _p: Player
var _hook: Node3D
var _rope: Node3D
var _rope_len: float = 0.0
var _drone: Node3D
var _rotors: Array[Node3D] = []
var _drone_light: OmniLight3D
var _drone_age: float = 0.0  ## s since the drone came out
var _drone_left: float = 0.0  ## s of linger left after the last pulse (0: gone or still pulsing)
var _drone_on: bool = false
var _pack: Node3D
var _flames: Array[Node3D] = []
var _flame_t: float = 0.0
var _magnet: Node3D
var _magnet_t: float = 0.0
var _time: float = 0.0  ## s since bound (flame flicker)


func bind(p: Player) -> void:
	_p = p
	_build()
	p.events.ability_used.connect(_on_ability_used)
	p.events.jumped.connect(_on_jumped)
	p.events.died.connect(_on_died)


func _process(delta: float) -> void:
	if _p != null:
		update(delta)


## One frame of every prop (the checks call it directly).
func update(delta: float) -> void:
	_time += delta
	var local: bool = _local()
	_update_grapple(local)
	_update_drone(delta)
	_flame_t = maxf(0.0, _flame_t - delta)
	_pack.visible = _p.slots.rocket_armed or _flame_t > 0.0
	for f: Node3D in _flames:
		f.visible = _flame_t > 0.0
		f.scale = Vector3(1.0, 0.85 + 0.15 * sin(_time * 60.0), 1.0)  # a flicker
	_magnet_t = maxf(0.0, _magnet_t - delta)
	_magnet.visible = _magnet_t > 0.0
	if _magnet.visible:
		_magnet.position = _p.visuals.left_hand(HAND_OFFSET) + Vector3(0.0, 0.0, -0.1)
	if local:
		var hold: StringName = &""
		if _p.slots.grapple_state != AbilitySlots.GrappleState.NONE:
			hold = &"rope"
		elif _magnet_t > 0.0:
			hold = &"magnet"
		_p.view_model.set_left_hold(hold)
		_p.view_model.set_cloak(_p.visuals.cloak_strength())


## Where the rope starts: your first-person left hand on screen, or another player's bean hand.
func hand_point() -> Vector3:
	if _local():
		return _p.view_model.left_hand_point()
	return _p.visuals.global_transform * _p.visuals.left_hand(HAND_OFFSET)


func rope_length() -> float:
	return _rope_len


func hook_node() -> Node3D:
	return _hook


func rope_node() -> Node3D:
	return _rope


func drone_node() -> Node3D:
	return _drone


func pack_node() -> Node3D:
	return _pack


func magnet_node() -> Node3D:
	return _magnet


func flaming() -> bool:
	return _flame_t > 0.0


func _local() -> bool:
	return _p.input.is_multiplayer_authority()


func _build() -> void:
	_hook = AbilityModel.build("hook")
	_hook.top_level = true
	_hook.scale = Vector3.ONE * HOOK_SCALE
	_hook.visible = false
	add_child(_hook)
	_rope = Node3D.new()
	_rope.name = "Rope"
	_rope.top_level = true
	_rope.visible = false
	var cyl := MeshInstance3D.new()
	var mesh := CylinderMesh.new()
	mesh.top_radius = ROPE_RADIUS
	mesh.bottom_radius = ROPE_RADIUS
	mesh.height = 1.0
	mesh.radial_segments = 6
	mesh.rings = 1
	var mat := StandardMaterial3D.new()
	mat.albedo_color = ROPE_COLOR
	mat.roughness = 1.0
	mesh.material = mat
	cyl.mesh = mesh
	cyl.rotation_degrees = Vector3(90.0, 0.0, 0.0)  # along the parent's z, which is stretched to length
	cyl.position = Vector3(0.0, 0.0, -0.5)
	cyl.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_rope.add_child(cyl)
	add_child(_rope)
	_drone = AbilityModel.build("uav")
	_drone.top_level = true
	_drone.scale = Vector3.ONE * DRONE_SCALE
	_drone.visible = false
	for k: int in 4:
		var r := _drone.get_node_or_null(NodePath("Rotor%d" % k)) as Node3D
		if r != null:
			_rotors.append(r)
	var at := _drone.get_node_or_null(^"Light") as Node3D
	_drone_light = OmniLight3D.new()
	_drone_light.light_color = Color(1.0, 0.25, 0.3)
	_drone_light.omni_range = 1.2
	_drone_light.shadow_enabled = false
	_drone_light.position = at.position if at != null else Vector3.UP * 0.1
	_drone.add_child(_drone_light)
	add_child(_drone)
	# The pack and the magnet go under Visuals: they hide with the body.
	_pack = AbilityModel.build("rocket_pack")
	_pack.scale = Vector3.ONE * PACK_SCALE
	_pack.position = PACK_OFFSET
	_pack.visible = false
	for n: String in ["Nozzle0", "Nozzle1"]:
		var nz := _pack.get_node_or_null(NodePath(n)) as Node3D
		if nz != null:
			var f := _flame()
			nz.add_child(f)
			_flames.append(f)
	_p.visuals.add_child(_pack)
	_magnet = AbilityModel.build("magnet")
	_magnet.scale = Vector3.ONE * MAGNET_SCALE
	_magnet.position = HAND_OFFSET + Vector3(0.0, 0.0, -0.1)
	_magnet.visible = false
	_p.visuals.add_child(_magnet)


## A rocket flame: a bright cone pointing down from a nozzle.
func _flame() -> Node3D:
	var m := MeshInstance3D.new()
	m.name = "Flame"
	var c := CylinderMesh.new()
	c.top_radius = 0.035
	c.bottom_radius = 0.0
	c.height = 0.3
	c.radial_segments = 10
	c.rings = 1
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = Color(1.0, 0.6, 0.15)
	c.material = mat
	m.mesh = c
	m.position = Vector3(0.0, -0.15, 0.0)
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.visible = false
	return m


func _update_grapple(local: bool) -> void:
	var s: AbilitySlots = _p.slots
	var on: bool = s.grapple_state != AbilitySlots.GrappleState.NONE and _p.life.alive
	_hook.visible = on
	_rope.visible = on
	if not on:
		_rope_len = 0.0
		return
	var tip: Vector3 = s.grapple_point
	if s.grapple_state == AbilitySlots.GrappleState.FLYING:
		tip = s.hook_pos + s.hook_dir * s.hook_dist
	var from: Vector3 = hand_point()
	var d: Vector3 = tip - from
	_rope_len = d.length()
	var dir: Vector3 = d / _rope_len if _rope_len > 0.0001 else -_p.global_basis.z
	var up: Vector3 = Vector3.UP if absf(dir.y) < 0.99 else Vector3.RIGHT
	var thin: float = OWN_ROPE_THIN if local else 1.0
	# The hook's eye at the tip, claws on along the rope; the rope from the hand to the eye.
	_hook.global_transform = Transform3D(Basis.looking_at(dir, up).scaled(Vector3.ONE * HOOK_SCALE), tip)
	_rope.global_transform = Transform3D(Basis.looking_at(dir, up) * Basis.from_scale(Vector3(thin, thin, maxf(_rope_len, 0.001))), from)
	if local:
		_hook.visible = _rope_len > 0.3  # not in your face on the throw's first frame


func _update_drone(delta: float) -> void:
	var pulsing: bool = _p.slots.uav_left > 0 and _p.life.alive
	var over: Vector3 = _p.global_position + Vector3.UP * (1.8 + DRONE_HEIGHT)
	if pulsing and not _drone_on:
		_drone_on = true
		_drone_age = 0.0
		_drone_left = 0.0
		_drone.global_position = _p.global_position + Vector3.UP * 1.4  # out of your pocket
	elif not pulsing and _drone_on and _drone_left <= 0.0:
		_drone_left = DRONE_LINGER
	if _drone_on and not pulsing:
		_drone_left -= delta
		over = _drone.global_position + Vector3.UP * 3.0  # climbing away
		if _drone_left <= 0.0:
			_drone_on = false
	_drone.visible = _drone_on
	_drone_age += delta
	if not _drone_on:
		return
	var p: Vector3 = _drone.global_position.lerp(over, clampf(DRONE_FOLLOW * delta, 0.0, 1.0))
	p.y += sin(_drone_age * 2.5) * 0.004  # a lazy hover bob
	_drone.global_position = p
	_drone.global_rotation = Vector3(0.0, _p.global_rotation.y, sin(_drone_age * 1.7) * 0.06)
	for r: Node3D in _rotors:
		r.rotation.y = fmod(_drone_age * ROTOR_SPEED, TAU)
	_drone_light.light_energy = 0.6 if fmod(_drone_age * BLINK_RATE, 1.0) < 0.3 else 0.0


func _on_ability_used(_slot: int, ability: Ability) -> void:
	if ability is MagnetAbility:
		_magnet_t = MAGNET_SHOW


func _on_jumped(kind: int) -> void:
	if kind == Motor.JumpKind.ROCKET:
		_flame_t = FLAME_TIME


func _on_died() -> void:
	_flame_t = 0.0
	_magnet_t = 0.0
