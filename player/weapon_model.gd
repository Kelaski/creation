class_name WeaponModel
extends RefCounted
## The weapon models (assets/models/weapons/<id>.glb, made by assets/source/weapons/weapons_py/
## weapons.py). The same model is the first-person view model and the gun other players hold. A
## node called "Muzzle" marks the barrel tip (shots and the muzzle flash come from there). Guns
## point along -z, their origin at the grip. Moving parts are their own nodes: "Pump" (shotgun),
## "Mag" (rifle), "Bolt" (sniper), "Drum" (launcher); `pose` moves them. Purely visual.

const PATH: String = "res://assets/models/weapons/%s.glb"
const PUMP_DELAY: float = 0.12  ## s after the shot before the pump racks
const PUMP_TIME: float = 0.35
const PUMP_TRAVEL: float = 0.08  ## m back
const BOLT_DELAY: float = 0.2
const BOLT_TIME: float = 0.5
const BOLT_TRAVEL: float = 0.07
const MAG_DROP: float = 0.3  ## m down while out
const MAG_OUT: float = 0.3  ## share of the reload spent pulling it out (and putting it back)

static var _scenes: Dictionary = {}


## A new model for weapon `id` ("grenade": the launcher's round). An id with no model gets an
## empty node with a Muzzle half a metre out.
static func build(id: String) -> Node3D:
	var root: Node3D
	var scene: PackedScene = _scene(id)
	if scene != null:
		root = scene.instantiate() as Node3D
	else:
		root = Node3D.new()
	root.name = "Model_" + id
	if root.get_node_or_null(^"Muzzle") == null:
		var muzzle := Marker3D.new()
		muzzle.name = "Muzzle"
		muzzle.position = Vector3(0.0, 0.02, -0.5)
		root.add_child(muzzle)
	_no_shadows(root)
	for part: Node in root.get_children():
		if part is Node3D:
			part.set_meta(&"rest", (part as Node3D).position)
	return root


## Puts the moving parts where they are `since_fire` seconds after the last shot, `reload_frac`
## (0..1) into a reload (-1: not reloading), with the drum turned to `drum_angle` radians.
static func pose(model: Node3D, id: String, since_fire: float, reload_frac: float, drum_angle: float) -> void:
	match id:
		"shotgun":
			_slide(model, ^"Pump", Vector3(0.0, 0.0, PUMP_TRAVEL * _rack(since_fire, PUMP_DELAY, PUMP_TIME)))
		"sniper":
			_slide(model, ^"Bolt", Vector3(0.0, 0.0, BOLT_TRAVEL * _rack(since_fire, BOLT_DELAY, BOLT_TIME)))
		"ar":
			_slide(model, ^"Mag", Vector3(0.0, -MAG_DROP * _mag_out(reload_frac), 0.0))
		"gl":
			var drum := model.get_node_or_null(^"Drum") as Node3D
			if drum != null:
				drum.rotation.z = drum_angle


static func _slide(model: Node3D, part_path: NodePath, offset: Vector3) -> void:
	var p := model.get_node_or_null(part_path) as Node3D
	if p != null:
		p.position = (p.get_meta(&"rest", p.position) as Vector3) + offset


## 0 at rest, up to 1 and back over `dur` seconds starting `delay` after the shot.
static func _rack(t: float, delay: float, dur: float) -> float:
	var x: float = (t - delay) / dur
	if x <= 0.0 or x >= 1.0:
		return 0.0
	return sin(PI * x)


## How far out the magazine is `r` into a reload: out over the first MAG_OUT, held, back in over
## the last MAG_OUT.
static func _mag_out(r: float) -> float:
	if r < 0.0:
		return 0.0
	if r < MAG_OUT:
		return smoothstep(0.0, MAG_OUT, r)
	if r > 1.0 - MAG_OUT:
		return 1.0 - smoothstep(1.0 - MAG_OUT, 1.0, r)
	return 1.0


static func _scene(id: String) -> PackedScene:
	if not _scenes.has(id):
		var path: String = PATH % id
		_scenes[id] = load(path) as PackedScene if ResourceLoader.exists(path) else null
	return _scenes[id] as PackedScene


static func _no_shadows(n: Node) -> void:
	if n is GeometryInstance3D:
		(n as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for c: Node in n.get_children():
		_no_shadows(c)
