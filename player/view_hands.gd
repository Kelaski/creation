class_name ViewHands
extends RefCounted
## Your two hands in first person: floating cartoon balls, no arms (decision 2026-12-03-view-hands).
## Each hand holds a spot on the gun, a binding [part, offset]: part "" is the gun itself, VIEW a
## point in your view (off the gun), else one of its moving parts ("Mag", "Pump", "Bolt", "Round"...),
## so the hand rides that part as WeaponModel's tracks move it. WeaponModel.pose says which binding
## each hand has now (its "hands" windows in the reload / cycle tables, else the gun's rest grip;
## ViewModel's left-hand ability holds over that); when a binding changes, the hand travels from the
## old one to the new over REACH_TIME, both followed live, so it reaches for the magazine, works the
## bolt and comes back. Children of the gun model, so every kick, bob and chest carry moves them too;
## drawn like the gun (ViewModel's layer and shader). Only your own view: others see the body's arms.

const RADIUS: float = 0.045  ## m: a 9 cm ball, a bit bigger than a fist
const COLOR: Color = Color(0.93, 0.91, 0.86)  ## off-white, until the player's color is known (ViewModel.set_hand_color)
const REACH_TIME: float = 0.12  ## s from one hold to the next
const HANDS: Array[StringName] = [&"R", &"L"]
## A binding's part naming a point in your view (the head's frame) instead of on the gun: the left
## hand's ability holds, so they sit in the same place whatever you hold.
const VIEW: StringName = &"@view"

var _model: Node3D
var _nodes: Dictionary = {}  ## hand -> MeshInstance3D
var _now: Dictionary = {}  ## hand -> its binding [part, offset]
var _was: Dictionary = {}  ## hand -> the binding it is leaving
var _blend: Dictionary = {}  ## hand -> 0..1 of the way from _was to _now


## Puts two hand balls on `model` (scaled `scale` by ViewModel: the hands keep their own size).
func attach(model: Node3D, scale: float, material: Material) -> void:
	_model = model
	var mesh := SphereMesh.new()
	mesh.radius = RADIUS
	mesh.height = RADIUS * 2.0
	mesh.radial_segments = 24
	mesh.rings = 12
	for h: StringName in HANDS:
		var mi := MeshInstance3D.new()
		mi.name = "Hand" + String(h)
		mi.mesh = mesh
		mi.material_override = material
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.layers = ViewModel.VIEW_LAYER
		mi.extra_cull_margin = ViewModel.CULL_MARGIN  # never culled at any FOV pairing
		mi.scale = Vector3.ONE / maxf(scale, 0.01)
		model.add_child(mi)
		_nodes[h] = mi
		_now.erase(h)


## A material for the hands as `drawn` turns it (ViewModel.view_material).
static func base_material() -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = COLOR
	m.roughness = 1.0
	return m


## Moves the hands to `bindings` (WeaponModel.pose's third element), traveling on a change.
func update(bindings: Dictionary, delta: float) -> void:
	if _model == null or not is_instance_valid(_model):
		return
	for h: StringName in HANDS:
		var b: Array = bindings.get(h, ["", Vector3.ZERO]) as Array
		if not _now.has(h):
			_now[h] = b
			_was[h] = b
			_blend[h] = 1.0
		elif not _same(_now[h] as Array, b):
			_was[h] = _now[h]
			_now[h] = b
			_blend[h] = 0.0
		_blend[h] = minf(1.0, float(_blend[h]) + delta / REACH_TIME)
		var w: float = smoothstep(0.0, 1.0, float(_blend[h]))
		(_nodes[h] as Node3D).position = _at(_was[h] as Array).lerp(_at(_now[h] as Array), w)


## Hand `h`'s ball (null before attach): what a held item hangs from.
func node(h: StringName) -> Node3D:
	return _nodes.get(h) as Node3D


## Where hand `h` is now, in the gun's frame (checks).
func position_of(h: StringName) -> Vector3:
	return (_nodes[h] as Node3D).position if _nodes.has(h) else Vector3.ZERO


## A binding's point in the gun's frame, following its part's current pose.
func _at(b: Array) -> Vector3:
	var part := StringName(b[0])
	var off: Vector3 = b[1] as Vector3
	if part == &"":
		return off
	if part == VIEW:  # a point in your view (ViewModel's parent, the head), wherever the gun is
		var vm := _model.get_parent() as Node3D
		return (vm.transform * _model.transform).affine_inverse() * off if vm != null else off
	var p := _model.get_node_or_null(NodePath(String(part))) as Node3D
	return p.transform * off if p != null else off


static func _same(a: Array, b: Array) -> bool:
	return StringName(a[0]) == StringName(b[0]) and (a[1] as Vector3).is_equal_approx(b[1] as Vector3)
