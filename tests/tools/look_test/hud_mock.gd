extends Control
## HUD mockups for the art direction review (docs/decisions/2026-12-13-art-direction.md): the same
## made-up moment drawn in three HUD styles over a look-test frame, at 1920x1080. Needs a window:
##   tools/run_background.sh res://tests/tools/look_test/hud_mock.tscn -- --out=<dir> --backdrop=<png>
## Pictures only: nothing here is the game's HUD.

const SIZE: Vector2i = Vector2i(1920, 1080)
const FONT: Font = preload("res://assets/fonts/BarlowCondensed-Bold.ttf")
const AMBER: Color = Color("f0a830")
const STEEL: Color = Color("3a3d3f")
const BONE: Color = Color("e9e1cc")
const RUST: Color = Color("8a4a22")
const HAZARD: Color = Color("e3b21c")
const PINK: Color = Color("ff3d9a")
const CYAN: Color = Color("3fe8ff")
const STYLES: Array[String] = ["A  Today: dark glass + amber", "B  Scrap signs: painted metal plates", "C  Neon tubes: glowing signs, no panels", "D  Bare: no panels, centered", "E  Slim strip: one clean bar", "F  Worn strip: one bar, scuffed steel", "F2  Worn strip with ability names, icon and weapon name"]

var _style: int = 0
var _out: String = "user://look_shots"
var _backdrop: Texture2D


func _ready() -> void:
	var path: String = ""
	for a: String in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			_out = a.trim_prefix("--out=")
		elif a.begins_with("--backdrop="):
			path = a.trim_prefix("--backdrop=")
	get_tree().root.content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED
	get_tree().root.content_scale_factor = 1.0
	get_tree().root.size = SIZE
	size = Vector2(SIZE)
	if path != "":
		_backdrop = ImageTexture.create_from_image(Image.load_from_file(path))
	for i: int in STYLES.size():
		_style = i
		queue_redraw()
		for f: int in 8:
			await get_tree().process_frame
		get_viewport().get_texture().get_image().save_png(_out.path_join("hud_%s.png" % ["a", "b", "c", "d", "e", "f", "f2"][i]))
		print("hud ", i)
	get_tree().quit(0)


func _draw() -> void:
	if _backdrop != null:
		draw_texture_rect(_backdrop, Rect2(Vector2.ZERO, Vector2(SIZE)), false)
	else:
		draw_rect(Rect2(Vector2.ZERO, Vector2(SIZE)), Color(0.45, 0.5, 0.55))
	_text(Vector2(960.0, 120.0), STYLES[_style], 28, Color(1, 1, 1, 0.9), HORIZONTAL_ALIGNMENT_CENTER, 6)
	_crosshair()
	match _style:
		0: _glass()
		1: _scrap()
		2: _neon()
		3: _compact(0)
		4: _compact(1)
		5: _compact(2)
		6: _compact(3)


func _crosshair() -> void:
	var c: Vector2 = Vector2(960.0, 540.0)
	for d: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
		draw_line(c + d * 6.0, c + d * 16.0, Color.BLACK, 4.0)
		draw_line(c + d * 7.0, c + d * 15.0, Color(0.3, 1.0, 0.4), 2.0)


func _text(at: Vector2, s: String, px: int, col: Color, align: HorizontalAlignment = HORIZONTAL_ALIGNMENT_LEFT, outline: int = 0, outline_col: Color = Color.BLACK) -> void:
	var w: float = 800.0
	var p: Vector2 = at
	if align == HORIZONTAL_ALIGNMENT_CENTER:
		p.x -= w * 0.5
	elif align == HORIZONTAL_ALIGNMENT_RIGHT:
		p.x -= w
	if outline > 0:
		draw_string_outline(FONT, p, s, align, w, px, outline, outline_col)
	draw_string(FONT, p, s, align, w, px, col)


# --- A: today's look -------------------------------------------------------------------------

func _glass_panel(r: Rect2) -> void:
	draw_rect(r, Color(0.055, 0.063, 0.078, 0.82))
	draw_rect(r, Color(1, 1, 1, 0.1), false, 1.0)


func _glass() -> void:
	_glass_panel(Rect2(40, 950, 300, 90))
	_text(Vector2(60, 1020), "100", 72, BONE)
	draw_rect(Rect2(190, 1000, 130, 6), Color(1, 1, 1, 0.12))
	draw_rect(Rect2(190, 1000, 130, 6), Color("46a758"))
	_text(Vector2(190, 990), "HEALTH", 20, Color("8f959c"))
	_glass_panel(Rect2(1580, 950, 300, 90))
	_text(Vector2(1790, 1020), "24", 72, BONE, HORIZONTAL_ALIGNMENT_RIGHT)
	_text(Vector2(1800, 1020), "/ 30", 30, Color("8f959c"))
	_glass_panel(Rect2(916, 940, 88, 88))
	draw_arc(Vector2(960, 984), 30.0, -PI * 0.5, PI * 0.9, 32, AMBER, 5.0)
	_text(Vector2(960, 996), "Q", 34, BONE, HORIZONTAL_ALIGNMENT_CENTER)
	_text(Vector2(960, 928), "GRAPPLE", 20, BONE, HORIZONTAL_ALIGNMENT_CENTER, 4)
	_text(Vector2(960, 1050), "+ KILLSTREAK  x3", 18, AMBER, HORIZONTAL_ALIGNMENT_CENTER, 4)
	draw_circle(Vector2(140, 140), 92.0, Color(0.055, 0.063, 0.078, 0.82))
	draw_arc(Vector2(140, 140), 92.0, 0.0, TAU, 64, Color(1, 1, 1, 0.15), 1.5)
	_map_marks(Vector2(140, 140), BONE, Color("e5484d"), AMBER)
	_glass_panel(Rect2(860, 24, 200, 50))
	_text(Vector2(960, 62), "4:32", 36, BONE, HORIZONTAL_ALIGNMENT_CENTER)
	for i: int in 2:
		_glass_panel(Rect2(1560, 30 + i * 40, 320, 34))
		_text(Vector2(1575, 55 + i * 40), ["keter   [AR]   Marmite", "Bot Dave   [BAT]   keter"][i], 22, BONE)


func _map_marks(c: Vector2, me: Color, enemy: Color, tag: Color) -> void:
	draw_colored_polygon(PackedVector2Array([c + Vector2(0, -11), c + Vector2(8, 9), c + Vector2(-8, 9)]), me)
	draw_circle(c + Vector2(38, -30), 6.0, enemy)
	draw_circle(c + Vector2(-44, 18), 6.0, Color("3e8ed0"))
	draw_colored_polygon(PackedVector2Array([c + Vector2(20, 40), c + Vector2(28, 50), c + Vector2(20, 60), c + Vector2(12, 50)]), tag)


# --- B: scrap signs --------------------------------------------------------------------------

## A worn painted metal plate, a little crooked, with bolts, chipped edges and rust.
func _plate(r: Rect2, tilt_deg: float, col: Color, seed_n: int, stripe: bool = false) -> void:
	draw_set_transform(r.get_center(), deg_to_rad(tilt_deg), Vector2.ONE)
	var q: Rect2 = Rect2(-r.size * 0.5, r.size)
	draw_rect(Rect2(q.position + Vector2(4, 5), q.size), Color(0, 0, 0, 0.45))
	draw_rect(q, col)
	draw_rect(q, col.darkened(0.55), false, 4.0)
	draw_line(q.position + Vector2(4, 4), q.position + Vector2(q.size.x - 4, 4), col.lightened(0.25), 2.0)
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = seed_n
	for i: int in 46:
		var edge: bool = rng.randf() < 0.75
		var p: Vector2 = Vector2(rng.randf_range(q.position.x, q.end.x), rng.randf_range(q.position.y, q.end.y))
		if edge:
			if rng.randf() < 0.5:
				p.x = q.position.x + rng.randf_range(0.0, 14.0) if rng.randf() < 0.5 else q.end.x - rng.randf_range(0.0, 14.0)
			else:
				p.y = q.position.y + rng.randf_range(0.0, 10.0) if rng.randf() < 0.5 else q.end.y - rng.randf_range(0.0, 10.0)
		var s: float = rng.randf_range(2.0, 9.0)
		draw_rect(Rect2(p, Vector2(s * rng.randf_range(0.6, 2.2), s)).intersection(q), Color(RUST, rng.randf_range(0.35, 0.9)) if rng.randf() < 0.7 else Color(col.darkened(0.4), 0.8))
	if stripe:
		var x: float = q.position.x + 4.0
		var n: int = int((q.size.y - 8.0) / 14.0)
		for i: int in n:
			var y: float = q.position.y + 4.0 + float(i) * 14.0
			draw_colored_polygon(PackedVector2Array([Vector2(x, y + 7), Vector2(x + 14, y), Vector2(x + 14, y + 7), Vector2(x, y + 14)]), HAZARD if i % 2 == 0 else Color("1b1b1b"))
	for b: Vector2 in [q.position + Vector2(26 if stripe else 10, 10), Vector2(q.end.x - 10, q.position.y + 10), Vector2(q.position.x + (26 if stripe else 10), q.end.y - 10), q.end - Vector2(10, 10)]:
		draw_circle(b, 4.5, col.darkened(0.6))
		draw_circle(b + Vector2(-1, -1), 2.2, col.lightened(0.3))


func _plate_text(center: Vector2, tilt_deg: float, off: Vector2, s: String, px: int, col: Color, align: HorizontalAlignment = HORIZONTAL_ALIGNMENT_LEFT) -> void:
	draw_set_transform(center, deg_to_rad(tilt_deg), Vector2.ONE)
	_text(off + Vector2(2, 3), s, px, Color(0, 0, 0, 0.5), align)
	_text(off, s, px, col, align)


func _scrap() -> void:
	var hp: Rect2 = Rect2(36, 944, 320, 100)
	_plate(hp, -1.6, STEEL, 11, true)
	_plate_text(hp.get_center(), -1.6, Vector2(-128, 30), "100", 80, BONE)
	_plate_text(hp.get_center(), -1.6, Vector2(8, -14), "HEALTH", 22, HAZARD)
	draw_rect(Rect2(8, -2, 136, 16), Color("1b1b1b"))
	draw_rect(Rect2(11, 1, 130, 10), Color("7ac043"))
	var am: Rect2 = Rect2(1564, 944, 320, 100)
	_plate(am, 1.3, STEEL, 23)
	_plate_text(am.get_center(), 1.3, Vector2(50, 30), "24", 80, BONE, HORIZONTAL_ALIGNMENT_RIGHT)
	_plate_text(am.get_center(), 1.3, Vector2(62, 30), "/ 30", 34, Color("b9b19c"))
	for i: int in 8:
		draw_rect(Rect2(-140 + i * 9, -34, 6, 20), Color("d4a548") if i < 6 else Color("1b1b1b"))
	var ab: Rect2 = Rect2(908, 932, 104, 104)
	_plate(ab, 2.0, Color("2f4a52"), 37)
	draw_arc(Vector2.ZERO, 36.0, -PI * 0.5, PI * 0.9, 32, CYAN, 7.0)
	_plate_text(ab.get_center(), 2.0, Vector2(0, 14), "Q", 44, BONE, HORIZONTAL_ALIGNMENT_CENTER)
	var tape: Rect2 = Rect2(880, 898, 160, 30)
	_plate(tape, -2.5, Color("c9c2ad"), 41)
	_plate_text(tape.get_center(), -2.5, Vector2(0, 8), "GRAPPLE", 22, Color("1b1b1b"), HORIZONTAL_ALIGNMENT_CENTER)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	_text(Vector2(960, 1056), "+ KILLSTREAK  x3", 20, HAZARD, HORIZONTAL_ALIGNMENT_CENTER, 6)
	# Minimap: a round road sign with a painted rim.
	draw_circle(Vector2(144, 146), 96.0, Color(0, 0, 0, 0.45))
	draw_circle(Vector2(140, 140), 96.0, Color("5c2f1c"))
	draw_circle(Vector2(140, 140), 88.0, BONE.darkened(0.08))
	draw_circle(Vector2(140, 140), 80.0, Color("2b3033"))
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = 5
	for i: int in 30:
		var a: float = rng.randf() * TAU
		draw_circle(Vector2(140, 140) + Vector2.from_angle(a) * rng.randf_range(82.0, 95.0), rng.randf_range(1.5, 5.0), Color(RUST, 0.8))
	_map_marks(Vector2(140, 140), BONE, Color("ff5a4d"), HAZARD)
	var tm: Rect2 = Rect2(850, 20, 220, 58)
	_plate(tm, -0.8, Color("7a2e22"), 53)
	_plate_text(tm.get_center(), -0.8, Vector2(0, 16), "4:32", 44, BONE, HORIZONTAL_ALIGNMENT_CENTER)
	for i: int in 2:
		var kf: Rect2 = Rect2(1548, 28 + i * 46, 336, 38)
		_plate(kf, [0.9, -1.1][i], Color("c9c2ad") if i == 0 else STEEL, 60 + i)
		_plate_text(kf.get_center(), [0.9, -1.1][i], Vector2(-152, 9), ["keter   [AR]   Marmite", "Bot Dave   [BAT]   keter"][i], 24, Color("1b1b1b") if i == 0 else BONE)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


# --- C: neon tubes ---------------------------------------------------------------------------

func _glow_text(at: Vector2, s: String, px: int, col: Color, align: HorizontalAlignment = HORIZONTAL_ALIGNMENT_LEFT) -> void:
	_text(at, s, px, Color(0, 0, 0, 0), align, px / 3, Color(0, 0, 0, 0.25))
	for o: Array in [[px / 4, 0.1], [px / 7, 0.2], [px / 12, 0.45]]:
		_text(at, s, px, Color(0, 0, 0, 0), align, maxi(int(o[0]), 2), Color(col, o[1]))
	_text(at, s, px, col.lerp(Color.WHITE, 0.75), align)


func _tube(a: Vector2, b: Vector2, col: Color, w: float = 5.0) -> void:
	for o: Array in [[w * 5.0, 0.08], [w * 3.0, 0.16], [w * 1.8, 0.4]]:
		draw_line(a, b, Color(col, o[1]), o[0], true)
	draw_line(a, b, col.lerp(Color.WHITE, 0.75), w, true)


func _neon() -> void:
	_glow_text(Vector2(50, 1024), "100", 84, PINK)
	_tube(Vector2(196, 1006), Vector2(340, 1006), PINK)
	_glow_text(Vector2(196, 986), "HEALTH", 22, PINK)
	_glow_text(Vector2(1790, 1024), "24", 84, CYAN, HORIZONTAL_ALIGNMENT_RIGHT)
	_glow_text(Vector2(1802, 1024), "/ 30", 32, CYAN)
	for o: Array in [[26.0, 0.08], [16.0, 0.18], [9.0, 0.4]]:
		draw_arc(Vector2(960, 984), 34.0, -PI * 0.5, PI * 0.9, 40, Color(HAZARD, o[1]), o[0], true)
	draw_arc(Vector2(960, 984), 34.0, -PI * 0.5, PI * 0.9, 40, HAZARD.lerp(Color.WHITE, 0.7), 5.0, true)
	_glow_text(Vector2(960, 998), "Q", 36, HAZARD, HORIZONTAL_ALIGNMENT_CENTER)
	_glow_text(Vector2(960, 928), "GRAPPLE", 22, HAZARD, HORIZONTAL_ALIGNMENT_CENTER)
	_glow_text(Vector2(960, 1054), "+ KILLSTREAK  x3", 18, HAZARD, HORIZONTAL_ALIGNMENT_CENTER)
	draw_circle(Vector2(140, 140), 92.0, Color(0, 0, 0, 0.4))
	for o: Array in [[22.0, 0.08], [12.0, 0.2], [6.0, 0.45]]:
		draw_arc(Vector2(140, 140), 92.0, 0.0, TAU, 64, Color(CYAN, o[1]), o[0], true)
	draw_arc(Vector2(140, 140), 92.0, 0.0, TAU, 64, CYAN.lerp(Color.WHITE, 0.75), 3.0, true)
	_map_marks(Vector2(140, 140), Color.WHITE, PINK, HAZARD)
	_glow_text(Vector2(960, 66), "4:32", 44, PINK, HORIZONTAL_ALIGNMENT_CENTER)
	for i: int in 2:
		_glow_text(Vector2(1880, 56 + i * 40), ["keter   [AR]   Marmite", "Bot Dave   [BAT]   keter"][i], 24, CYAN if i == 0 else PINK, HORIZONTAL_ALIGNMENT_RIGHT)


# --- D, E, F: compact, everything at the bottom middle (as Valorant groups it) ------------------

func _soft(at: Vector2, t: String, px: int, col: Color, align: HorizontalAlignment = HORIZONTAL_ALIGNMENT_LEFT) -> void:
	_text(at, t, px, col, align, maxi(px / 9, 3), Color(0, 0, 0, 0.55))


## grit 0: no panel. 1: one slim dark bar. 2: the bar as scuffed steel with cut corners.
func _compact(grit_in: int) -> void:
	var named: bool = grit_in == 3
	var grit: int = mini(grit_in, 2)
	var c: Vector2 = Vector2(960.0, 1018.0)
	var half: float = 250.0
	var ink: Color = BONE
	var dim: Color = Color("a39d8e")
	var accent: Color = Color("d98a2b") if grit == 2 else AMBER
	if grit == 1:
		draw_rect(Rect2(c.x - half, c.y - 28, half * 2.0, 56), Color(0.06, 0.065, 0.07, 0.78))
		draw_line(Vector2(c.x - half, c.y - 28), Vector2(c.x + half, c.y - 28), Color(1, 1, 1, 0.14), 1.0)
	elif grit == 2:
		var k: float = 12.0
		var pts: PackedVector2Array = PackedVector2Array([Vector2(c.x - half + k, c.y - 28), Vector2(c.x + half, c.y - 28), Vector2(c.x + half, c.y + 28 - k), Vector2(c.x + half - k, c.y + 28), Vector2(c.x - half, c.y + 28), Vector2(c.x - half, c.y - 28 + k)])
		draw_colored_polygon(pts, Color(0.13, 0.135, 0.13, 0.86))
		pts.append(pts[0])
		draw_polyline(pts, Color(0.72, 0.68, 0.6, 0.35), 1.5)
		var rng: RandomNumberGenerator = RandomNumberGenerator.new()
		rng.seed = 9
		for i: int in 26:  # fine scratches
			var a: Vector2 = Vector2(rng.randf_range(c.x - half + 16, c.x + half - 16), rng.randf_range(c.y - 24, c.y + 24))
			draw_line(a, a + Vector2(rng.randf_range(8, 46), rng.randf_range(-3, 3)), Color(1, 1, 1, rng.randf_range(0.03, 0.09)), 1.0)
		for i: int in 34:  # worn edge
			var x: float = rng.randf_range(c.x - half + 14, c.x + half - 14)
			var y: float = c.y - 27 if rng.randf() < 0.5 else c.y + 25
			draw_rect(Rect2(x, y, rng.randf_range(3, 12), 2), Color(RUST, rng.randf_range(0.25, 0.6)))
		for i: int in 3:  # hazard ticks at the left end
			draw_colored_polygon(PackedVector2Array([Vector2(c.x - half + 6 + i * 9, c.y + 22), Vector2(c.x - half + 12 + i * 9, c.y + 22), Vector2(c.x - half + 18 + i * 9, c.y + 10), Vector2(c.x - half + 12 + i * 9, c.y + 10)]), Color(HAZARD, 0.75))
	# Health, left of the middle.
	var hx: float = c.x - half + (44.0 if grit == 2 else 24.0)
	if grit == 0:
		_soft(Vector2(hx, c.y + 16), "100", 46, ink)
		_soft(Vector2(hx + 78, c.y - 6), "HP", 16, dim)
	else:
		_text(Vector2(hx, c.y + 16), "100", 46, ink)
		_text(Vector2(hx + 78, c.y - 6), "HP", 16, dim)
	if grit == 2:
		for i: int in 10:
			draw_rect(Rect2(hx + 78 + i * 9, c.y + 4, 7, 10), Color("8fbf4a") if i < 10 else Color(0, 0, 0, 0.5))
	else:
		draw_rect(Rect2(hx + 78, c.y + 6, 90, 5), Color(0, 0, 0, 0.5))
		draw_rect(Rect2(hx + 78, c.y + 6, 90, 5), Color("6fbf5a"))
	# Ability, in the middle.
	if named:
		_named_ability(c, ink, dim, accent)
	else:
		_plain_ability(c, grit, ink, accent)
	# Ammo, right of the middle.
	var ax: float = c.x + half - 24.0
	if grit == 0:
		_soft(Vector2(ax - 44, c.y + 16), "24", 46, ink, HORIZONTAL_ALIGNMENT_RIGHT)
		_soft(Vector2(ax - 38, c.y + 16), "/ 30", 20, dim)
	else:
		_text(Vector2(ax - 44, c.y + 16), "24", 46, ink, HORIZONTAL_ALIGNMENT_RIGHT)
		_text(Vector2(ax - 38, c.y + 16), "/ 30", 20, dim)
	if grit != 0:
		for x: float in [c.x - 62.0, c.x + 62.0]:
			draw_line(Vector2(x, c.y - 16), Vector2(x, c.y + 16), Color(1, 1, 1, 0.12), 1.0)
	if named:
		_text(Vector2(ax + 0.0, c.y - 8), "AK-47", 16, dim, HORIZONTAL_ALIGNMENT_RIGHT)
	# Small minimap, timer and kill feed.
	var m: Vector2 = Vector2(104, 104)
	draw_circle(m, 76.0, Color(0.06, 0.065, 0.07, 0.6))
	draw_arc(m, 76.0, 0.0, TAU, 64, Color(ink, 0.45), 1.5, true)
	if grit == 2:
		for i: int in 12:
			var d: Vector2 = Vector2.from_angle(float(i) * TAU / 12.0)
			draw_line(m + d * 70.0, m + d * 76.0, Color(ink, 0.5), 1.5)
	_map_marks(m, ink, Color("e5544b"), accent)
	_soft(Vector2(960, 48), "4:32", 30, ink, HORIZONTAL_ALIGNMENT_CENTER)
	for i: int in 2:
		_soft(Vector2(1890, 44 + i * 28), ["keter   [AR]   Marmite", "Bot Dave   [BAT]   keter"][i], 20, ink if i == 0 else dim, HORIZONTAL_ALIGNMENT_RIGHT)


func _plain_ability(c: Vector2, grit: int, ink: Color, accent: Color) -> void:
	var sq: Rect2 = Rect2(c.x - 24, c.y - 24, 48, 48)
	draw_rect(sq, Color(0, 0, 0, 0.45))
	draw_rect(sq, Color(ink, 0.5), false, 1.5)
	draw_arc(c, 17.0, -PI * 0.5, PI * 0.9, 28, accent, 3.5, true)
	if grit == 0:
		_soft(Vector2(c.x, c.y + 9), "Q", 24, ink, HORIZONTAL_ALIGNMENT_CENTER)
	else:
		_text(Vector2(c.x, c.y + 9), "Q", 24, ink, HORIZONTAL_ALIGNMENT_CENTER)
	_soft(Vector2(c.x, c.y - 38), "+ KILLSTREAK  x3", 16, accent, HORIZONTAL_ALIGNMENT_CENTER)


## The active ability as an icon (a grapple hook here) with its key on a corner tag, its name
## over the bar and the passive's name and count beside it.
func _named_ability(c: Vector2, ink: Color, dim: Color, accent: Color) -> void:
	var sq: Rect2 = Rect2(c.x - 26, c.y - 26, 52, 52)
	draw_rect(sq, Color(0, 0, 0, 0.5))
	draw_rect(sq, Color(ink, 0.5), false, 1.5)
	draw_rect(Rect2(sq.position, Vector2(52, 52.0 * 0.3)), Color(accent, 0.28))  # cooldown left
	draw_line(c + Vector2(-11, 15), c + Vector2(5, -7), ink, 3.5, true)  # the hook's shaft
	draw_arc(c + Vector2(-1, -11), 7.5, -PI * 0.15, PI * 1.05, 16, ink, 3.5, true)  # its claw
	draw_line(c + Vector2(-11, 15), c + Vector2(-17, 9), ink, 2.0, true)  # rope end
	draw_rect(Rect2(sq.end - Vector2(17, 17), Vector2(17, 17)), accent)
	_text(Vector2(sq.end.x - 8.5, sq.end.y - 3), "Q", 15, Color("15130f"), HORIZONTAL_ALIGNMENT_CENTER)
	_soft(Vector2(c.x, c.y - 38), "GRAPPLE", 18, ink, HORIZONTAL_ALIGNMENT_CENTER)
	_soft(Vector2(c.x + 114, c.y - 38), "KILLSTREAK  x3", 15, accent)
	_soft(Vector2(c.x + 64, c.y - 38), "PASSIVE", 13, dim)
