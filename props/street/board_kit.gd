class_name BoardKit
extends RefCounted
## Shared layout for the rim billboards and the welcome sign: scales the `Model` child along X to the
## requested width (visuals and collision together), recolours the `Board` mesh, and builds the
## Headline / Subline Label3Ds on the board face (-Z side, reading correctly from -Z).

const MODEL_WIDTH: float = 10.0
const MIN_WIDTH: float = 2.0
const PIXEL_SIZE: float = 0.01
## Average uppercase glyph width as a share of the font size (default font), erring wide.
const GLYPH_EM: float = 0.62
## Label plane sits just in front of the board face (board face is at z = -0.30).
const LABEL_Z: float = -0.33
const BOARD_CENTER_Y: float = 5.0
const SUB_Y: float = 3.9
const HEAD_WITH_SUB_Y: float = 5.6
const ONE_LINE_MAX_PX: int = 150
const TWO_LINE_MAX_PX: int = 100
const SUB_MAX_PX: int = 70
const MIN_PX: int = 40


## text_margin: meters of board width not usable for text (frame, pillars). lift: how far this
## model's board sits above (or, negative, below) the roadside board's height. model_width: the
## width the model was built at.
static func apply(root: Node3D, width: float, board_color: Color, text_color: Color,
		headline: String, subline: String, text_margin: float, lift: float = 0.0,
		model_width: float = MODEL_WIDTH) -> void:
	var w: float = maxf(width, MIN_WIDTH)
	var model: Node3D = root.find_child("Model", false, false) as Node3D
	if model != null:
		model.scale = Vector3(w / model_width, 1.0, 1.0)
		var board: MeshInstance3D = model.find_child("Board", true, false) as MeshInstance3D
		if board != null:
			var mat: StandardMaterial3D = StandardMaterial3D.new()
			mat.albedo_color = board_color
			mat.roughness = 1.0
			board.material_override = mat
	var avail: float = maxf(w - text_margin, 1.0)
	var has_sub: bool = subline.strip_edges() != ""
	var head_y: float = (HEAD_WITH_SUB_Y if has_sub else BOARD_CENTER_Y) + lift
	_label(root, "Headline", headline, _headline_px(headline, avail, has_sub), head_y, avail, board_color, text_color)
	var sub: Label3D = _label(root, "Subline", subline, _sub_px(subline, avail), SUB_Y + lift, avail, board_color, text_color)
	sub.visible = has_sub


static func _headline_px(text: String, avail: float, has_sub: bool) -> int:
	var n: int = maxi(text.length(), 1)
	var one: int = int(avail / (GLYPH_EM * PIXEL_SIZE * n))
	if one >= TWO_LINE_MAX_PX:
		return clampi(one, MIN_PX, ONE_LINE_MAX_PX)
	var per_line: int = int(ceil(n / 2.0)) + 1
	var two: int = int(avail / (GLYPH_EM * PIXEL_SIZE * per_line))
	var cap: int = TWO_LINE_MAX_PX if has_sub else int(TWO_LINE_MAX_PX * 1.3)
	return clampi(two, MIN_PX, cap)


static func _sub_px(text: String, avail: float) -> int:
	var n: int = maxi(text.length(), 1)
	return clampi(int(avail / (GLYPH_EM * PIXEL_SIZE * n)), MIN_PX / 2, SUB_MAX_PX)


static func _label(root: Node3D, label_name: String, text: String, font_px: int, y: float,
		avail: float, board_color: Color, text_color: Color) -> Label3D:
	var l: Label3D = root.get_node_or_null(label_name) as Label3D
	if l == null:
		l = Label3D.new()
		l.name = label_name
		root.add_child(l)
	l.text = text
	l.font_size = font_px
	l.pixel_size = PIXEL_SIZE
	l.outline_size = maxi(font_px / 10, 4)
	l.modulate = text_color
	l.outline_modulate = board_color.darkened(0.55)
	l.shaded = false
	l.double_sided = false
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.width = avail / PIXEL_SIZE
	# Label3D faces +Z by default; turn it to face -Z, where the viewer stands.
	l.rotation_degrees = Vector3(0.0, 180.0, 0.0)
	l.position = Vector3(0.0, y, LABEL_Z)
	return l
