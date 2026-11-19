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


# --- Letter tiles (ruling R18) ------------------------------------------------------------------
## Roof letters: the name is built as one chunky 3D tile per glyph standing on the face (the
## Label3D stays, hidden, so sign_label().text still follows sign_text).
@export var letter_tiles: bool = false
## Characters of the name (indices into sign_text) whose tile leans over on a sheared bolt.
@export var tilted_letters: PackedInt32Array = PackedInt32Array()
## Characters of the name whose tile has fallen off: no tile, the bare frame shows through.
@export var missing_letters: PackedInt32Array = PackedInt32Array()
## How far a tilted tile leans, about its bottom corner.
@export var tilt_degrees: float = 7.0
## Tile thickness behind the face plane, and the glyph's extrusion (it sinks into the tile and
## stands this proud of it).
@export var tile_depth: float = 0.14
@export var glyph_depth: float = 0.1
@export var glyph_proud: float = 0.05
## Gap between neighbouring tiles, and the tile's margin around its glyph.
@export var tile_gap: float = 0.04
@export var tile_margin: float = 0.04
## Glyph faces (ruling R19): cream, lit a little from within (the lamps on them) so the name reads
## from the street against the dark tiles whatever the sun does; each glyph a touch grimier or
## cleaner than the last, up to glyph_grime darker.
@export var glyph_color: Color = Color(1.0, 0.95, 0.82)
@export_range(0.0, 2.0, 0.05) var glyph_glow: float = 0.45
@export_range(0.0, 0.5, 0.01) var glyph_grime: float = 0.12

const LETTERS_NAME: StringName = &"Letters"
const LETTER_FONT_PX: int = 64


## The built letter tiles (Letter<i> Node3Ds under the face), in reading order.
func letters() -> Array[Node3D]:
	var out: Array[Node3D] = []
	var f: Node3D = face()
	var root: Node3D = f.get_node_or_null(NodePath(LETTERS_NAME)) as Node3D if f != null else null
	if root == null:
		return out
	for c: Node in root.get_children():
		out.append(c as Node3D)
	return out


## Builds one tile per non-space glyph of text across the face, bottoms on the face's bottom edge,
## readable towards the face's -Z: a tile in tile_color, its glyph extruded in glyph_color. Old
## tiles are replaced; nothing is saved (no owner).
func build_letters(text: String, tile_color: Color, font: Font) -> void:
	var f: Node3D = face()
	if f == null:
		return
	var old: Node = f.get_node_or_null(NodePath(LETTERS_NAME))
	if old != null:
		f.remove_child(old)
		old.free()
	var size: Vector2 = face_size()
	var root: Node3D = Node3D.new()
	root.name = LETTERS_NAME
	f.add_child(root)
	var font_h: float = font.get_height(LETTER_FONT_PX)
	var adv: PackedFloat32Array = PackedFloat32Array()
	var sum_adv: float = 0.0
	for i: int in text.length():
		var a: float = font.get_string_size(text[i], HORIZONTAL_ALIGNMENT_LEFT, -1, LETTER_FONT_PX).x
		adv.append(a)
		sum_adv += a
	var n: int = text.length()
	var fixed: float = float(n) * 2.0 * tile_margin + float(maxi(n - 1, 0)) * tile_gap
	# Metres per font pixel: the tallest tiles the face height allows, narrowed to fit its width.
	var px: float = minf((size.y - 2.0 * tile_margin) / font_h, (size.x - fixed) / maxf(sum_adv, 1.0))
	var tile_h: float = font_h * px + 2.0 * tile_margin
	var tile_mat: StandardMaterial3D = StandardMaterial3D.new()
	tile_mat.albedo_color = tile_color
	tile_mat.roughness = 0.85
	# Read from the face's -Z, its local +X runs to the reader's left: lay the text from +X to -X.
	var total: float = sum_adv * px + fixed
	var x: float = total * 0.5
	for i: int in n:
		var w: float = adv[i] * px + 2.0 * tile_margin
		var cx: float = x - w * 0.5
		x -= w + tile_gap
		if text[i] == " " or missing_letters.has(i):
			continue
		var tile: Node3D = Node3D.new()
		tile.name = "Letter%d" % i
		root.add_child(tile)
		# The pivot is the tile's bottom front corner on the reader's right (local -X); a tilted tile
		# turns about it, its top leaning right (towards the next gap: tilt a word's last letter).
		var bottom: float = -size.y * 0.5
		var lean: float = -1.0
		tile.position = Vector3(cx + lean * w * 0.5, bottom, 0.0)
		if tilted_letters.has(i):
			tile.rotation.z = deg_to_rad(tilt_degrees)
		var body: MeshInstance3D = MeshInstance3D.new()
		body.name = "Tile"
		var bm: BoxMesh = BoxMesh.new()
		bm.size = Vector3(w, tile_h, tile_depth)
		body.mesh = bm
		body.material_override = tile_mat
		body.position = Vector3(-lean * w * 0.5, tile_h * 0.5, tile_depth * 0.5)
		tile.add_child(body)
		var glyph: MeshInstance3D = MeshInstance3D.new()
		glyph.name = "Glyph"
		var tm: TextMesh = TextMesh.new()
		tm.text = text[i]
		tm.font = font
		tm.font_size = LETTER_FONT_PX
		tm.pixel_size = px
		tm.depth = glyph_depth
		glyph.mesh = tm
		# Grime varies per glyph (a fixed pattern, so every build looks the same).
		var dirt: float = glyph_grime * float((i * 7) % 5) / 4.0
		var gc: Color = glyph_color.darkened(dirt)
		var glyph_mat: StandardMaterial3D = StandardMaterial3D.new()
		glyph_mat.albedo_color = gc
		glyph_mat.roughness = 0.6
		glyph_mat.emission_enabled = glyph_glow > 0.0
		glyph_mat.emission = gc
		glyph_mat.emission_energy_multiplier = glyph_glow
		glyph.material_override = glyph_mat
		tile.add_child(glyph)
		# TextMesh reads towards +Z: turn it to the face's -Z, centre it on the tile, its front
		# glyph_proud in front of the tile's front and its back buried in the tile.
		var gb: AABB = tm.get_aabb()
		glyph.rotation_degrees = Vector3(0.0, 180.0, 0.0)
		var c: Vector3 = gb.get_center()
		glyph.position = Vector3(-lean * w * 0.5 + c.x, tile_h * 0.5 - c.y, -glyph_proud + gb.end.z)
