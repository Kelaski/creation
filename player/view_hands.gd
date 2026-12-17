class_name ViewHands
extends RefCounted
## Your two hands in first person: floating work gloves, no arms (decisions 2026-12-03-view-hands,
## 2026-12-15-animation-redo; made by assets/source/characters/hands_py/glove.py).
## Each hand holds a spot on the gun, a binding [part, offset, grip]: part "" is the gun itself, VIEW a
## point in your view (off the gun), else one of its moving parts ("Mag", "Pump", "Bolt", "Round"...),
## so the hand rides that part as WeaponModel's tracks move it. WeaponModel.pose says which binding
## each hand has now (its "hands" windows in the reload / cycle tables, else the gun's rest grip;
## ViewModel's left-hand ability holds over that); when a binding changes, the hand travels from the
## old one to the new over REACH_TIME, both followed live, so it reaches for the magazine, works the
## bolt and comes back. Children of the gun model, so every kick, bob and chest carry moves them too;
## drawn like the gun (ViewModel's layer and shader). Only your own view: others see the body's arms.

const RADIUS: float = 0.045  ## m: about how far a glove reaches round what it holds (checks)
const GLOVE: String = "res://assets/models/hands/glove.glb"
const COLOR: Color = Color(0.93, 0.91, 0.86)  ## off-white, until the player's color is known (ViewModel.set_hand_color)
const REACH_TIME: float = 0.12  ## s from one hold to the next
const HANDS: Array[StringName] = [&"R", &"L"]
## A binding's part naming a point in your view (the head's frame) instead of on the gun: the left
## hand's ability holds, so they sit in the same place whatever you hold.
const VIEW: StringName = &"@view"
## How a hand holds: [which way its thumb side points, which way its palm sits from what it holds, how
## far it closes (0 round a gun's handle, 1 on a thin knob, below 0 opened flat), a nudge (m)], all in the held
## part's frame. A hold with a shape of its own in the glove (glove.py's HOLDS, same name) has the hand laid
## round that very thing, so its closure stays 0 and its numbers match the ones there.
const GRIPS: Dictionary[StringName, Array] = {
	&"grip_ar": [Vector3(0.0, 0.953, -0.304), Vector3(0.5, 0.0, 0.85), 0.0, Vector3.ZERO],
	&"grip_shotgun": [Vector3(0.0, 0.953, -0.301), Vector3(0.5, 0.0, 0.85), 0.0, Vector3.ZERO],
	&"grip_sniper": [Vector3(0.0, 0.95, -0.311), Vector3(0.5, 0.0, 0.85), 0.0, Vector3.ZERO],
	&"grip_gl": [Vector3(0.0, 0.956, -0.294), Vector3(0.5, 0.0, 0.85), 0.0, Vector3.ZERO],
	&"fore_ar": [Vector3(0.0, 0.0, -1.0), Vector3(-0.35, -0.95, 0.0), 0.0, Vector3.ZERO],
	&"fore_shotgun": [Vector3(0.0, 0.0, -1.0), Vector3(-0.35, -0.95, 0.0), 0.0, Vector3.ZERO],
	&"fore_sniper": [Vector3(0.0, 0.0, -1.0), Vector3(-0.35, -0.95, 0.0), 0.0, Vector3.ZERO],
	&"under_sniper": [Vector3(0.0, 0.0, -1.0), Vector3(-0.87, 0.51, 0.0), 0.0, Vector3.ZERO],
	&"fore_gl": [Vector3(0.0, 1.0, 0.0), Vector3(-0.7, 0.0, 0.7), 0.0, Vector3.ZERO],
	&"mag_ar": [Vector3(0.0, 0.87, 0.492), Vector3(-0.64, -0.38, 0.67), 0.0, Vector3.ZERO],
	&"base": [Vector3(-0.4, 0.35, -0.8), Vector3(-0.35, -0.87, -0.3), -1.0, Vector3.ZERO],
	&"rack": [Vector3(-1.0, 0.0, 0.0), Vector3(0.0, 0.2, 1.0), 0.0, Vector3.ZERO],
	&"knob": [Vector3(-0.88, -0.46, 0.11), Vector3(0.48, -0.63, 1.17), 0.0, Vector3.ZERO],
	&"knob_over": [Vector3(0.98, 0.21, 0.0), Vector3(0.24, -1.15, 0.79), 0.0, Vector3.ZERO],
	&"can": [Vector3(1.0, -0.1, 0.0), Vector3(-0.3, -0.45, 1.0), 0.0, Vector3.ZERO],
	&"push": [Vector3(1.0, -0.1, 0.0), Vector3(-0.3, -0.25, 1.0), -1.0, Vector3.ZERO],
	&"slap": [Vector3(-0.34, 0.94, -0.2), Vector3(-0.94, -0.34, 0.3), -0.85, Vector3.ZERO],
	&"slap_over": [Vector3(0.34, -0.94, -0.2), Vector3(0.94, 0.34, 0.3), -0.85, Vector3.ZERO],  # the same on a part held upside down
	&"prop": [Vector3(-0.42, 0.3, -0.85), Vector3(-0.84, 0.24, 0.5), -0.6, Vector3.ZERO],
	&"plate": [Vector3(0.0, 1.0, 0.25), Vector3(-0.95, -0.25, 0.5), 0.6, Vector3.ZERO],
	&"cartridge": [Vector3(0.121, 0.624, 0.772), Vector3(0.761, -0.982, 0.676), 0.0, Vector3.ZERO],
	&"cartridge_push": [Vector3(0.121, 0.624, 0.772), Vector3(0.761, -0.982, 0.676), 0.0, Vector3.ZERO],
	&"shell": [Vector3(-1.0, 0.0, 0.0), Vector3(0.0, -1.0, 1.0), 0.0, Vector3.ZERO],
	&"shell_push": [Vector3(-1.0, 0.0, 0.0), Vector3(0.0, -1.0, 1.0), 0.0, Vector3.ZERO],
	&"bat_r": [Vector3(0.0, 0.0, -1.0), Vector3(0.97, 0.23, 0.0), 0.0, Vector3.ZERO],
	&"bat_l": [Vector3(0.0, 0.0, -1.0), Vector3(-0.6, 0.8, 0.0), 0.0, Vector3.ZERO],
	&"rope": [Vector3(0.0, 0.9, -0.4), Vector3(-0.7, 0.0, 0.7), 1.0, Vector3.ZERO],
	&"magnet": [Vector3(0.0, 0.9, -0.4), Vector3(-0.7, 0.0, 0.7), 0.3, Vector3.ZERO],
}
const LEATHER_ROUGHNESS: float = 0.8
## The way from the left glove to its cuff, as modeled (glove.py's WR, mirrored): where its arm would be.
const CUFF_L: Vector3 = Vector3(-0.026, -0.03, 0.056)
const LET_GO: float = 0.9  ## how far the fingers open halfway between two holds
const ROLLS: Array[StringName] = [&"shell", &"shell_push", &"cartridge", &"cartridge_push", &"fore_sniper", &"under_sniper"]  ## from one of these to another it never lets go
## Holds on something round that turns in the palm: the hand follows where its part goes, but keeps its own angle.
const TURNS_IN_PALM: Array[StringName] = [&"knob", &"knob_over"]

var _model: Node3D
var _scale: float = 1.0  ## undoes the gun's own scale
var _nodes: Dictionary = {}  ## hand -> MeshInstance3D
var _now: Dictionary = {}  ## hand -> its binding [part, offset, grip]
var _was: Dictionary = {}  ## hand -> the binding it is leaving
var _blend: Dictionary = {}  ## hand -> 0..1 of the way from _was to _now


static var _meshes: Dictionary[StringName, Mesh] = {}  ## hand -> its glove
static var _leather: StandardMaterial3D


## Puts your two gloves on `model` (scaled `scale` by ViewModel: the hands keep their own size),
## `material` on the part in your color.
func attach(model: Node3D, scale: float, material: Material) -> void:
	_model = model
	_scale = 1.0 / maxf(scale, 0.01)
	if _meshes.is_empty():
		var lib: Node = (load(GLOVE) as PackedScene).instantiate()
		for h: StringName in HANDS:
			_meshes[h] = (lib.get_node("Glove_" + String(h)) as MeshInstance3D).mesh
		lib.free()
	for h: StringName in HANDS:
		var mi := MeshInstance3D.new()
		mi.name = "Hand" + String(h)
		mi.mesh = _meshes[h]
		for s: int in mi.mesh.get_surface_count():
			var leather: bool = mi.mesh.surface_get_material(s).resource_name == "Leather"
			mi.set_surface_override_material(s, ViewModel.view_material(leather_material()) if leather else material)
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.layers = ViewModel.VIEW_LAYER
		mi.extra_cull_margin = ViewModel.CULL_MARGIN  # never culled at any FOV pairing
		mi.scale = Vector3.ONE * _scale
		model.add_child(mi)
		_nodes[h] = mi
		_now.erase(h)


## A material for the hands as `drawn` turns it (ViewModel.view_material).
static func base_material() -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = COLOR
	m.roughness = 1.0
	m.vertex_color_use_as_albedo = true  # the glove's painted folds and grime, over your color
	return m


## The glove's strap, cuff and knuckle pads: their paint is all in the model.
static func leather_material() -> StandardMaterial3D:
	if _leather == null:
		_leather = StandardMaterial3D.new()
		_leather.roughness = LEATHER_ROUGHNESS
		_leather.vertex_color_use_as_albedo = true
	return _leather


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
		var from: Transform3D = _at(h, _was[h] as Array)
		var to: Transform3D = _at(h, _now[h] as Array)
		var turn: Quaternion = from.basis.get_rotation_quaternion().slerp(to.basis.get_rotation_quaternion(), w)
		var mi := _nodes[h] as MeshInstance3D
		mi.transform = Transform3D(Basis(turn).scaled(Vector3.ONE * _scale), from.origin.lerp(to.origin, w))
		# It lets go to travel and closes as it arrives.
		var fist: float = lerpf(_fist(_was[h] as Array), _fist(_now[h] as Array), w)
		var rolls: bool = _shape(_was[h] as Array) in ROLLS and _shape(_now[h] as Array) in ROLLS
		var open: float = maxf(0.0 if rolls else sin(PI * w) * LET_GO, -fist)
		mi.set_blend_shape_value(mi.find_blend_shape_by_name(&"open"), open)
		mi.set_blend_shape_value(mi.find_blend_shape_by_name(&"fist"), maxf(fist, 0.0) * (1.0 - open))
		var old: int = mi.find_blend_shape_by_name(_shape(_was[h] as Array))
		var new: int = mi.find_blend_shape_by_name(_shape(_now[h] as Array))
		for i: int in mi.get_blend_shape_count():
			if String(mi.mesh.get_blend_shape_name(i)) in ["open", "fist"]:
				continue
			mi.set_blend_shape_value(i, ((w if i == new else 0.0) + (1.0 - w if i == old else 0.0)) * (1.0 - open))


## Hand `h`'s glove (null before attach): what a held item hangs from.
func node(h: StringName) -> Node3D:
	return _nodes.get(h) as Node3D


## Where hand `h` is now, in the gun's frame (checks).
func position_of(h: StringName) -> Vector3:
	return (_nodes[h] as Node3D).position if _nodes.has(h) else Vector3.ZERO


## How far hand `h` is closed to a fist, and how far its fingers are open, 0..1 (checks).
func closed(h: StringName) -> float:
	var mi := _nodes[h] as MeshInstance3D
	return mi.get_blend_shape_value(mi.find_blend_shape_by_name(&"fist"))


func let_go(h: StringName) -> float:
	var mi := _nodes[h] as MeshInstance3D
	return mi.get_blend_shape_value(mi.find_blend_shape_by_name(&"open"))


## A binding's place in the gun's frame and the hand's turn there, following its part's current pose.
func _at(h: StringName, b: Array) -> Transform3D:
	var part := StringName(b[0])
	var grip: Array = _grip(b)
	var hold := Transform3D(_turn(h, grip[0] as Vector3, grip[1] as Vector3), (b[1] as Vector3) + (grip[3] as Vector3))
	if part == &"":
		return hold
	if part == VIEW:  # a point in your view (ViewModel's parent, the head), wherever the gun is
		var vm := _model.get_parent() as Node3D
		return (vm.transform * _model.transform).affine_inverse() * hold if vm != null else hold
	var p := _model.get_node_or_null(NodePath(String(part))) as Node3D
	if p == null:
		return hold
	if _shape(b) in TURNS_IN_PALM:
		return Transform3D(hold.basis, p.transform * hold.origin)
	return p.transform * hold


static func _grip(b: Array) -> Array:
	return GRIPS[b[2]] if b.size() > 2 else GRIPS[&"grip_ar"]


static func _shape(b: Array) -> StringName:
	return StringName(b[2]) if b.size() > 2 else &""


static func _fist(b: Array) -> float:
	return float(_grip(b)[2])


## The hand's turn that points its thumb side to `thumb` and has its palm on the `palm` side.
static func _turn(h: StringName, thumb: Vector3, palm: Vector3) -> Basis:
	var side: float = 1.0 if h == &"R" else -1.0
	return _frame(thumb, palm) * _frame(Vector3.UP, Vector3(side, 0.0, 1.0)).inverse()


static func _frame(thumb: Vector3, palm: Vector3) -> Basis:
	var y: Vector3 = thumb.normalized()
	var x: Vector3 = (palm - y * palm.dot(y)).normalized()
	return Basis(x, y, x.cross(y))


static func _same(a: Array, b: Array) -> bool:
	return StringName(a[0]) == StringName(b[0]) and (a[1] as Vector3).is_equal_approx(b[1] as Vector3) and _grip(a) == _grip(b)
