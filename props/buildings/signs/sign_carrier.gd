@tool
class_name SignCarrier
extends Node3D
## A building's modelled sign carrier (ruling R15): a mailbox, yard sign, monument, pole sign...
## from assets/models/buildings/signs/<style>.glb. Building places one at its Sign marker and puts
## its name Label3D on the carrier's printable face.
## The model's "Face" empty marks that face: its centre, the readable side towards its local -Z,
## text up along its local +Y; its glTF extras carry face_size = [width, height] in metres (width
## along local X). Meshes named "Paint..." take the building's sign colour (paint()).

const FACE_NAME: String = "Face"
const PAINT_PREFIX: String = "Paint"


## The Face node (an empty in the .glb), or null.
func face() -> Node3D:
	return find_child(FACE_NAME, true, false) as Node3D


## The printable face's width (along Face X) and height (along Face Y); zero without one.
func face_size() -> Vector2:
	var f: Node3D = face()
	if f == null:
		return Vector2.ZERO
	var extras: Dictionary = f.get_meta(&"extras", {}) as Dictionary
	var s: Array = extras.get("face_size", []) as Array
	if s.size() != 2:
		return Vector2.ZERO
	return Vector2(float(s[0]), float(s[1]))


## Tints every Paint* mesh with c (an override, never saved: the carrier itself is never saved).
func paint(c: Color) -> void:
	for n: Node in find_children(PAINT_PREFIX + "*", "MeshInstance3D", true, false):
		var m: StandardMaterial3D = StandardMaterial3D.new()
		m.albedo_color = c
		m.roughness = 0.85
		(n as MeshInstance3D).material_override = m
