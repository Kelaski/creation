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
		_place_lamps(root, w / model_width)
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


## Layout for a board of a known face size (the rooftop billboard): the headline is broken into
## the one to three lines that give the biggest letters, the tagline takes a strip under it, and
## the stack is centered on the face (center_y up, size.x by size.y) inside FIT_PAD. Lines are
## measured with the font, so no wrapping is left to chance.
const FIT_PAD: float = 0.24
const FIT_GAP: float = 0.1
const FIT_HEAD_MAX: float = 1.15
const FIT_SUB_MAX: float = 0.42
const FIT_SUB_SHARE: float = 0.24
const FIT_FEWER_LINES_BIAS: float = 1.12
const FIT_REF_PX: int = 100


static func apply_fitted(root: Node3D, width: float, model_width: float, face: Vector2, center_y: float,
		board_color: Color, text_color: Color, headline: String, subline: String) -> void:
	var w: float = maxf(width, MIN_WIDTH)
	var k: float = w / model_width
	var model: Node3D = root.find_child("Model", false, false) as Node3D
	if model != null:
		model.scale = Vector3(k, 1.0, 1.0)
		_place_lamps(root, k)
		var board: MeshInstance3D = model.find_child("Board", true, false) as MeshInstance3D
		if board != null:
			var mat: StandardMaterial3D = StandardMaterial3D.new()
			mat.albedo_color = board_color
			mat.roughness = 1.0
			board.material_override = mat
	var font: Font = ThemeDB.fallback_font
	var inner: Vector2 = Vector2(face.x * k - 2.0 * FIT_PAD, face.y - 2.0 * FIT_PAD)
	var sub_text: String = subline.strip_edges()
	var has_sub: bool = sub_text != ""
	var sub_m: float = 0.0
	var sub_h: float = 0.0
	if has_sub:
		sub_m = _fit_m(font, [sub_text], inner.x, inner.y * FIT_SUB_SHARE, FIT_SUB_MAX)
		sub_h = _block_h(font, 1, sub_m)
	var head_zone: float = inner.y - (sub_h + FIT_GAP if has_sub else 0.0)
	var best: PackedStringArray = [headline]
	var best_m: float = 0.0
	for lines: PackedStringArray in _splits(headline.strip_edges()):
		var m: float = _fit_m(font, lines, inner.x, head_zone, FIT_HEAD_MAX)
		if m > best_m * (FIT_FEWER_LINES_BIAS if lines.size() > best.size() else 1.0):
			best = lines
			best_m = m
	var head_h: float = _block_h(font, best.size(), best_m)
	var total: float = head_h + (sub_h + FIT_GAP if has_sub else 0.0)
	var top: float = center_y + total / 2.0
	var head: Label3D = _label(root, "Headline", "\n".join(best), int(best_m / PIXEL_SIZE), top - head_h / 2.0, inner.x, board_color, text_color)
	head.autowrap_mode = TextServer.AUTOWRAP_OFF
	var sub: Label3D = _label(root, "Subline", sub_text, maxi(int(sub_m / PIXEL_SIZE), 1), top - total + sub_h / 2.0, inner.x, board_color, text_color)
	sub.autowrap_mode = TextServer.AUTOWRAP_OFF
	sub.visible = has_sub


## Keeps the lights under the `Lamps` child inside the model's bulbs when the width stretches it.
static func _place_lamps(root: Node3D, k: float) -> void:
	var lamps: Node = root.get_node_or_null(^"Lamps")
	if lamps == null:
		return
	for c: Node in lamps.get_children():
		var lamp: Node3D = c as Node3D
		if not lamp.has_meta(&"built_x"):
			lamp.set_meta(&"built_x", lamp.position.x)
		lamp.position.x = (lamp.get_meta(&"built_x") as float) * k


## The headline as one line, and every way to break it at a space into two or three lines.
static func _splits(text: String) -> Array[PackedStringArray]:
	var words: PackedStringArray = text.split(" ", false)
	var out: Array[PackedStringArray] = [PackedStringArray([" ".join(words)])]
	for i: int in range(1, words.size()):
		out.append(PackedStringArray([" ".join(words.slice(0, i)), " ".join(words.slice(i))]))
	for i: int in range(1, words.size()):
		for j: int in range(i + 1, words.size()):
			out.append(PackedStringArray([" ".join(words.slice(0, i)), " ".join(words.slice(i, j)), " ".join(words.slice(j))]))
	return out


## The largest letter size (m) at which these lines fit max_w by max_h, outline included.
static func _fit_m(font: Font, lines: PackedStringArray, max_w: float, max_h: float, cap: float) -> float:
	var widest: float = 1.0
	for line: String in lines:
		widest = maxf(widest, font.get_string_size(line, HORIZONTAL_ALIGNMENT_LEFT, -1.0, FIT_REF_PX).x)
	var ref_m: float = FIT_REF_PX * PIXEL_SIZE
	# per meter of letter size: the widest line and the block height, each plus the outline (a tenth)
	var w_per_m: float = widest * PIXEL_SIZE / ref_m + 0.2
	var h_per_m: float = _block_h(font, lines.size(), ref_m) / ref_m
	return minf(cap, minf(max_w / w_per_m, max_h / h_per_m))


static func _block_h(font: Font, line_count: int, size_m: float) -> float:
	return (font.get_height(FIT_REF_PX) / FIT_REF_PX * line_count + 0.2) * size_m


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
	l.shaded = true  # lit by the board's own lamps: painted letters do not glow
	l.double_sided = false
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.width = avail / PIXEL_SIZE
	# Label3D faces +Z by default; turn it to face -Z, where the viewer stands.
	l.rotation_degrees = Vector3(0.0, 180.0, 0.0)
	l.position = Vector3(0.0, y, LABEL_Z)
	return l
