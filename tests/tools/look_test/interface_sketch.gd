extends Control
## Sketches for the Interface track (docs/decisions/2026-12-13-hud-ui-direction.md): the main menu over
## the small map in three layouts, three ability icon styles, and the HUD bar's states. 1920x1080:
##   tools/run_background.sh res://tests/tools/look_test/interface_sketch.tscn -- --out=<dir> --shots=<dir>
## --shots holds arena_shots pictures as dusk/ and night/. Pictures only: nothing here is the game's UI.

const SIZE: Vector2 = Vector2(1920, 1080)
const BOLD: Font = preload("res://assets/fonts/BarlowCondensed-Bold.ttf")
const SEMI: Font = preload("res://assets/fonts/BarlowCondensed-SemiBold.ttf")
const BONE: Color = Color("e9e1cc")
const DIM: Color = Color("a39d8e")
const ORANGE: Color = Color("d98a2b")
const INK: Color = Color("15130f")
const RUST: Color = Color("8a4a22")
const HAZARD: Color = Color("e3b21c")
const GREEN: Color = Color("8fbf4a")
const RED: Color = Color("d9483b")
const STEEL: Color = Color(0.13, 0.135, 0.13, 0.88)
const PAGES: Array[String] = ["menu_a", "menu_b", "menu_c", "icons", "states"]
const ICONS: Array[String] = ["grapple", "bubble", "magnet", "phantom", "rocket jump", "uav"]

var _page: String = ""
var _out: String = "user://interface_sketch"
var _shots: String = ""
var _tex: Dictionary[String, Texture2D] = {}


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
		elif a.begins_with("--shots="):
			_shots = a.trim_prefix("--shots=")
	DirAccess.make_dir_recursive_absolute(_out)
	get_tree().root.content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED
	get_tree().root.content_scale_factor = 1.0
	get_tree().root.size = Vector2i(SIZE)
	size = SIZE
	for n: String in ["dusk/small_square", "dusk/small_cinema", "dusk/small_overview_north", "dusk/small_main_street_west"]:
		_tex[n] = ImageTexture.create_from_image(Image.load_from_file(_shots.path_join(n + ".jpg")))
	for p: String in PAGES:
		_page = p
		queue_redraw()
		for f: int in 8:
			await get_tree().process_frame
		get_viewport().get_texture().get_image().save_png(_out.path_join(p + ".png"))
	print("RESULT: PASS")
	get_tree().quit(0)


func _draw() -> void:
	match _page:
		"menu_a": _menu_a()
		"menu_b": _menu_b()
		"menu_c": _menu_c()
		"icons": _icons_page()
		"states": _states_page()


func _t(at: Vector2, s: String, px: int, col: Color, align: int = 0, font: Font = BOLD, soft: bool = false) -> void:
	var w: float = font.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	var p: Vector2 = at - Vector2(w * 0.5 * align, 0)
	if soft:
		draw_string_outline(font, p + Vector2(0, 1), s, HORIZONTAL_ALIGNMENT_LEFT, -1, px, maxi(px / 8, 4), Color(0, 0, 0, 0.55))
	draw_string(font, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, px, col)


func _cut(r: Rect2, k: float) -> PackedVector2Array:
	return PackedVector2Array([r.position + Vector2(k, 0), Vector2(r.end.x, r.position.y), r.end - Vector2(0, k), r.end - Vector2(k, 0), Vector2(r.position.x, r.end.y), r.position + Vector2(0, k)])


## The scuffed steel plate: cut corners, a thin pale edge, scratches, a rust-worn rim.
func _steel(r: Rect2, seed_n: int, k: float = 12.0, hazard: bool = true, fill: Color = STEEL) -> void:
	var pts: PackedVector2Array = _cut(r, k)
	draw_colored_polygon(pts, fill)
	pts.append(pts[0])
	draw_polyline(pts, Color(0.72, 0.68, 0.6, 0.35), 1.5)
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_n
	var area: float = r.size.x * r.size.y
	for i: int in clampi(int(area / 1100.0), 8, 260):
		var a := Vector2(rng.randf_range(r.position.x + 14, r.end.x - 60), rng.randf_range(r.position.y + 6, r.end.y - 8))
		draw_line(a, a + Vector2(rng.randf_range(8, 46), rng.randf_range(-3, 3)), Color(1, 1, 1, rng.randf_range(0.02, 0.07)), 1.0)
	for i: int in int(r.size.x / 15.0):
		var y: float = r.position.y + 1 if rng.randf() < 0.5 else r.end.y - 3
		draw_rect(Rect2(rng.randf_range(r.position.x + k + 2, r.end.x - k - 14), y, rng.randf_range(3, 12), 2), Color(RUST, rng.randf_range(0.3, 0.7)))
	if hazard:
		_ticks(Vector2(r.position.x + 6, r.end.y - 6))


func _ticks(at: Vector2, n: int = 3) -> void:
	for i: int in n:
		var x: float = at.x + i * 9.0
		draw_colored_polygon(PackedVector2Array([Vector2(x, at.y), Vector2(x + 6, at.y), Vector2(x + 12, at.y - 12), Vector2(x + 6, at.y - 12)]), Color(HAZARD, 0.75))


func _back(n: String, dark: float) -> void:
	draw_texture_rect(_tex[n], Rect2(Vector2.ZERO, SIZE), false)
	draw_rect(Rect2(Vector2.ZERO, SIZE), Color(0.03, 0.03, 0.04, dark))


func _button(r: Rect2, s: String, main: bool, seed_n: int, center: bool = false) -> void:
	_steel(r, seed_n, 9.0, false, ORANGE if main else Color(0.2, 0.205, 0.2, 0.92))
	var at := Vector2(r.get_center().x if center else r.position.x + 22, r.get_center().y + (12 if main else 10))
	_t(at, s, 34 if main else 28, INK if main else BONE, 1 if center else 0)


func _news(at: Vector2) -> void:
	var r := Rect2(at, Vector2(440, 400))
	_steel(r, 31)
	_t(at + Vector2(24, 46), "NEWS", 32, BONE)
	_button(Rect2(at + Vector2(24, 64), Vector2(190, 40)), "", true, 5)
	_t(at + Vector2(119, 92), "Patch notes", 22, INK, 1)
	_button(Rect2(at + Vector2(226, 64), Vector2(190, 40)), "", false, 6)
	_t(at + Vector2(321, 92), "Coming next", 22, BONE, 1)
	var y: float = 142.0
	for l: Array in [["DECEMBER 13", BONE], ["New", ORANGE], ["Training with target dummies", DIM], ["A news window on the main menu", DIM], ["Changed", ORANGE], ["The match settings fold into one line", DIM], ["Settings tabs sorted like CS2", DIM]]:
		_t(at + Vector2(24, y), l[0], 22, l[1], 0, SEMI)
		y += 34.0


func _party(at: Vector2) -> void:
	_t(at, "PARTY", 18, DIM)
	_t(at + Vector2(0, 30), "keter", 24, BONE, 0, SEMI)
	_button(Rect2(at + Vector2(0, 46), Vector2(168, 40)), "", false, 8)
	_t(at + Vector2(84, 74), "Invite to party", 22, BONE, 1, SEMI)
	_button(Rect2(at + Vector2(180, 46), Vector2(168, 40)), "", false, 9)
	_t(at + Vector2(264, 74), "Banned players", 22, BONE, 1, SEMI)


func _menu_a() -> void:
	_back("dusk/small_square", 0.12)
	_steel(Rect2(60, 60, 440, 960), 3, 18.0)
	_t(Vector2(96, 170), "THE POOP", 88, BONE)
	_t(Vector2(96, 250), "GAME", 88, BONE)
	for i: int in 4:
		_button(Rect2(96, 330 + i * 78 + (10 if i > 0 else 0), 368, 72 if i == 0 else 62), ["PLAY", "Training", "Settings", "Quit"][i], i == 0, 20 + i)
	_party(Vector2(96, 880))
	_news(Vector2(1420, 60))
	_t(Vector2(1860, 1050), "A", 26, BONE, 2, BOLD, true)


func _menu_b() -> void:
	_back("dusk/small_cinema", 0.1)
	_t(Vector2(72, 150), "THE POOP GAME", 104, BONE, 0, BOLD, true)
	_steel(Rect2(460, 934, 1000, 90), 3, 14.0)
	_button(Rect2(500, 948, 300, 62), "PLAY", true, 21, true)
	for i: int in 3:
		_button(Rect2(816 + i * 204, 948, 192, 62), ["Training", "Settings", "Quit"][i], false, 22 + i, true)
	_steel(Rect2(48, 892, 390, 132), 12)
	_party(Vector2(70, 922))
	_news(Vector2(1420, 60))
	_t(Vector2(1860, 1050), "B", 26, BONE, 2, BOLD, true)


func _menu_c() -> void:
	_back("dusk/small_overview_north", 0.12)
	_t(Vector2(96, 220), "THE POOP", 100, BONE, 0, BOLD, true)
	_t(Vector2(96, 310), "GAME", 100, BONE, 0, BOLD, true)
	for i: int in 4:
		_button(Rect2(96, 380 + i * 76 + (10 if i > 0 else 0), 320 - (0 if i == 0 else 40), 70 if i == 0 else 60), ["PLAY", "Training", "Settings", "Quit"][i], i == 0, 20 + i)
	_steel(Rect2(72, 886, 396, 132), 12)
	_party(Vector2(96, 916))
	_news(Vector2(1420, 60))
	_t(Vector2(1860, 1050), "C", 26, BONE, 2, BOLD, true)


# --- icons -----------------------------------------------------------------------------------

func _icons_page() -> void:
	_back("dusk/small_main_street_west", 0.55)
	_t(Vector2(960, 80), "Ability icons: large, and at their real size in the bar", 36, BONE, 1, BOLD, true)
	for row: int in 3:
		var y: float = 130.0 + row * 310.0
		_steel(Rect2(90, y, 1740, 280), 40 + row, 16.0)
		_t(Vector2(130, y + 60), ["1  Line", "2  Stencil", "3  Two-tone"][row], 40, BONE)
		_t(Vector2(130, y + 96), ["thin strokes, as today", "solid shapes with stencil cuts", "solid bone with an orange part"][row], 22, DIM, 0, SEMI)
		for i: int in ICONS.size():
			var c := Vector2(560 + i * 220, y + 110)
			_icon(ICONS[i], c, 62.0, row)
			var sq := Rect2(c + Vector2(-26, 84), Vector2(52, 52))
			draw_rect(sq, Color(0, 0, 0, 0.5))
			draw_rect(sq, Color(BONE, 0.5), false, 1.5)
			_icon(ICONS[i], sq.get_center(), 19.0, row)
			_t(Vector2(c.x, y + 268), ICONS[i].to_upper(), 18, DIM, 1)


func _poly(c: Vector2, s: float, pts: Array, col: Color) -> void:
	var out := PackedVector2Array()
	for p: Vector2 in pts:
		out.append(c + p * s)
	draw_colored_polygon(out, col)


## style 0 strokes, 1 solid with stencil cuts, 2 solid with an orange part. s = half the icon's size.
func _icon(id: String, c: Vector2, s: float, style: int) -> void:
	var a: Color = BONE
	var b: Color = ORANGE if style == 2 else BONE
	var w: float = maxf(2.0, s * (0.13 if style == 0 else 0.34))
	var cut := Color(0.1, 0.1, 0.1)
	match id:
		"grapple":
			draw_line(c + Vector2(0, -0.95) * s, c + Vector2(0, 0.6) * s, b, w * 0.8, true)
			draw_arc(c + Vector2(0, 0.0) * s, s * 0.72, 0.12 * PI, 0.88 * PI, 24, a, w, true)
			for sx: float in [-1.0, 1.0]:
				_poly(c, s, [Vector2(sx * 0.98, 0.42), Vector2(sx * 0.42, 0.3), Vector2(sx * 0.82, -0.25)], a)
		"bubble":
			if style == 0:
				draw_arc(c, s * 0.85, 0, TAU, 48, a, w, true)
			else:
				draw_circle(c, s * 0.9, a, true, -1.0, true)
				_poly(c, s, [Vector2(-0.42, -0.45), Vector2(0.42, -0.45), Vector2(0.38, 0.15), Vector2(0, 0.55), Vector2(-0.38, 0.15)], cut if style == 1 else b)
			draw_arc(c, s * 0.6, PI * 1.1, PI * 1.45, 10, a if style == 0 else cut, maxf(1.5, s * 0.08), true)
		"magnet":
			draw_arc(c + Vector2(0, 0.1) * s, s * 0.6, 0, PI, 28, a, w * 1.15, true)
			for sx: float in [-0.6, 0.6]:
				draw_line(c + Vector2(sx, 0.12) * s, c + Vector2(sx, -0.35) * s, a, w * 1.15, true)
				draw_line(c + Vector2(sx, -0.5 if style > 0 else -0.35) * s, c + Vector2(sx, -0.88) * s, b, w * 1.15, true)
		"phantom":
			var body: Array = [Vector2(-0.68, 0.9), Vector2(-0.68, -0.15), Vector2(-0.5, -0.62), Vector2(0, -0.9), Vector2(0.5, -0.62), Vector2(0.68, -0.15), Vector2(0.68, 0.9), Vector2(0.34, 0.62), Vector2(0, 0.9), Vector2(-0.34, 0.62)]
			if style == 0:
				var pts := PackedVector2Array()
				for p: Vector2 in body + [body[0]]:
					pts.append(c + p * s)
				draw_polyline(pts, a, w, true)
			else:
				_poly(c, s, body, a)
			for sx: float in [-0.27, 0.27]:
				draw_circle(c + Vector2(sx, -0.18) * s, s * 0.15, a if style == 0 else (cut if style == 1 else b), true, -1.0, true)
		"rocket jump":
			if style == 0:
				draw_polyline(PackedVector2Array([c + Vector2(-0.5, -0.35) * s, c + Vector2(0, -0.9) * s, c + Vector2(0.5, -0.35) * s]), a, w, true)
				draw_line(c + Vector2(0, -0.85) * s, c + Vector2(0, 0.3) * s, a, w, true)
			else:
				_poly(c, s, [Vector2(0, -0.95), Vector2(0.62, -0.25), Vector2(0.25, -0.25), Vector2(0.25, 0.22), Vector2(-0.25, 0.22), Vector2(-0.25, -0.25), Vector2(-0.62, -0.25)], a)
			for k: float in [-0.55, 0.0, 0.55]:
				draw_line(c + Vector2(k * 0.7, 0.45) * s, c + Vector2(k * 1.4, 0.95) * s, b, w * 0.8, true)
		"uav":
			draw_circle(c + Vector2(0, 0.62) * s, s * 0.2, a, true, -1.0, true)
			for k: float in [0.62, 1.15]:
				draw_arc(c + Vector2(0, 0.62) * s, s * k, PI * 1.22, PI * 1.78, 20, a if k < 1.0 else b, w * 0.85, true)


# --- bar states ------------------------------------------------------------------------------

func _states_page() -> void:
	_back("dusk/small_main_street_west", 0.2)
	var labels: Array[String] = ["Normal, ability ready", "Low health: red number and bar, red edge line", "Reloading: the count fills the plate from the left", "Ability cooling down: dark band drains, seconds left", "Ability running: orange icon, band empties", "Kill confirmed: the edge line flashes orange, passive count pops"]
	for i: int in 6:
		var c := Vector2(500 + (i % 2) * 920, 220 + (i / 2) * 320)
		_bar(c, i)
		_t(c + Vector2(0, -90), labels[i], 26, BONE, 1, SEMI, true)


func _bar(c: Vector2, st: int) -> void:
	var r := Rect2(c - Vector2(250, 28), Vector2(500, 56))
	_steel(r, 9)
	var edge: PackedVector2Array = _cut(r, 12.0)
	edge.append(edge[0])
	if st == 1 or st == 5:
		draw_polyline(edge, Color(RED if st == 1 else ORANGE, 0.95), 2.5, true)
	if st == 2:
		draw_rect(Rect2(c.x + 66, r.position.y + 3, 110, 50), Color(ORANGE, 0.28))
		draw_rect(Rect2(c.x + 175, r.position.y + 3, 2, 50), ORANGE)
	var low: bool = st == 1
	_t(Vector2(r.position.x + 44, c.y + 16), "22" if low else "100", 46, RED if low else BONE)
	_t(Vector2(r.position.x + 122, c.y - 6), "HP", 16, DIM)
	for i: int in 10:
		draw_rect(Rect2(r.position.x + 122 + i * 9, c.y + 4, 7, 10), (RED if low else GREEN) if i < (2 if low else 10) else Color(0, 0, 0, 0.5))
	var sq := Rect2(c - Vector2(26, 26), Vector2(52, 52))
	draw_rect(sq, Color(0, 0, 0, 0.5))
	if st == 4:
		draw_rect(Rect2(sq.position + Vector2(0, 18), Vector2(52, 34)), Color(ORANGE, 0.35))
	draw_rect(sq, Color(ORANGE, 0.9) if st == 4 else Color(BONE, 0.5), false, 2.0 if st == 4 else 1.5)
	_icon("grapple", c, 18.0, 1)
	if st == 3:
		draw_rect(Rect2(sq.position, Vector2(52, 34)), Color(0, 0, 0, 0.72))
		_t(c + Vector2(0, 9), "6", 28, BONE, 1)
	draw_rect(Rect2(sq.end - Vector2(17, 17), Vector2(17, 17)), ORANGE)
	_t(sq.end + Vector2(-8.5, -3), "Q", 15, INK, 1)
	_t(c + Vector2(0, -38), "GRAPPLE", 18, BONE if st != 3 else DIM, 1, BOLD, true)
	_t(c + Vector2(0, 47), "KILLSTREAK  x4" if st == 5 else "KILLSTREAK  x3", 21 if st == 5 else 16, ORANGE, 1, BOLD, true)
	_t(c + Vector2(76, 8), "AK-47", 22, DIM)
	_t(c + Vector2(182, 16), "--" if st == 2 else "24", 46, BONE, 2)
	_t(c + Vector2(190, 16), "/ 30", 20, DIM)
