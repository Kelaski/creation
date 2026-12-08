extends Node
## Style kit (docs/decisions/2026-12-08-style-kit.md):
##  palette:  res://assets/source/style/palette.json parses, has every family, colors in 0..1,
##            each wall/masonry trim names a swatch; on_palette takes a shaded swatch and refuses
##            an off color (planted negatives).
##  sample:   the kit's sample sheet (assets/source/style/style_sample.py ->
##            res://assets/models/style/style_sample.glb) came through export as the kit means it:
##            every Swatch_<name> block draws vertex colors through a vertex-color material, the
##            colors are its swatch times a painted shade (on palette, brightest corner near the
##            swatch), and the shading varies over the block (darker foot and creases, not flat);
##            the three column styles, the railings and the window grid are there.
##   tests/tools/run_headless.sh style_kit_check

const StylePalette: GDScript = preload("res://tests/headless/style_palette.gd")
const SAMPLE: String = "res://assets/models/style/style_sample.glb"
const FAMILIES: Array[String] = ["wall", "masonry", "trim", "roof_ground", "wood", "metal", "neutral", "accent", "glow"]
const PARTS: Array[String] = ["ColRoman", "ColBrutalist", "ColModern", "RailSteel", "RailStone", "RailConcrete", "Win"]
## Swatch blocks: shading must spread at least this much (max / min corner value).
const MIN_SPREAD: float = 1.15

var _failed: int = 0


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _ready() -> void:
	var pal: RefCounted = StylePalette.new()
	_palette(pal)
	_sample(pal)
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


func _palette(pal: RefCounted) -> void:
	var sw: Dictionary = pal.get("swatches")
	_check(sw.size() >= 40 and sw.size() <= 80, "palette: %d swatches (40-80)" % sw.size())
	var fams: Dictionary = {}
	for k: String in sw:
		fams[sw[k]["family"]] = true
		var c: Color = sw[k]["color"]
		_check(c.r >= 0.0 and c.r <= 1.0 and c.g >= 0.0 and c.g <= 1.0 and c.b >= 0.0 and c.b <= 1.0, "palette: %s in 0..1" % k)
	for f: String in FAMILIES:
		_check(fams.has(f), "palette: family %s" % f)
	var raw: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(StylePalette.PATH))["swatches"]
	for k: String in raw:
		if raw[k].has("trim"):
			_check(sw.has(String(raw[k]["trim"])), "palette: %s trim %s is a swatch" % [k, raw[k]["trim"]])
	var brick: Color = sw["brick"]["color"]
	_check(pal.call("on_palette", brick), "palette: a swatch is on palette")
	_check(pal.call("on_palette", brick * 0.7), "palette: a shaded swatch is on palette")
	_check(not pal.call("on_palette", Color(0.13, 0.77, 0.21)), "palette: an off color is refused (planted)")


func _sample(pal: RefCounted) -> void:
	_check(ResourceLoader.exists(SAMPLE), "sample: %s exists" % SAMPLE)
	if not ResourceLoader.exists(SAMPLE):
		return
	var root: Node3D = (load(SAMPLE) as PackedScene).instantiate() as Node3D
	add_child(root)
	var sw: Dictionary = pal.get("swatches")
	var blocks: int = 0
	var names: PackedStringArray = []
	for n: Node in root.find_children("*", "MeshInstance3D", true, false):
		var mi: MeshInstance3D = n as MeshInstance3D
		names.append(String(mi.name))
		if not String(mi.name).begins_with("Swatch_"):
			continue
		var key: String = String(mi.name).trim_prefix("Swatch_")
		if not sw.has(key) or sw[key]["family"] == "glow":
			continue
		blocks += 1
		_block(mi, key, sw[key]["color"], pal)
	_check(blocks >= 40, "sample: %d swatch blocks (want every non-glow swatch)" % blocks)
	for p: String in PARTS:
		var found: bool = false
		for nm: String in names:
			if nm.begins_with(p):
				found = true
				break
		_check(found, "sample: has %s" % p)


func _block(mi: MeshInstance3D, key: String, sc: Color, pal: RefCounted) -> void:
	var mesh: Mesh = mi.mesh
	var any_color: bool = false
	var lo: float = INF
	var hi: float = 0.0
	var off: int = 0
	var brightest: Color = Color.BLACK
	for s: int in mesh.get_surface_count():
		var arr: Array = mesh.surface_get_arrays(s)
		var cols: Variant = arr[Mesh.ARRAY_COLOR]
		var m: BaseMaterial3D = mi.get_active_material(s) as BaseMaterial3D
		_check(m != null and m.vertex_color_use_as_albedo, "sample: %s surface %d draws vertex colors" % [mi.name, s])
		if cols == null or (cols as PackedColorArray).is_empty():
			continue
		any_color = true
		for c: Color in cols as PackedColorArray:
			var v: float = maxf(c.r, maxf(c.g, c.b))
			lo = minf(lo, v)
			if v > hi:
				hi = v
				brightest = c
			if not pal.call("on_palette", c):
				off += 1
	_check(any_color, "sample: %s has vertex colors" % mi.name)
	if not any_color:
		return
	_check(off == 0, "sample: %s colors on palette (%d off)" % [mi.name, off])
	_check(lo > 0.0 and hi / lo >= MIN_SPREAD, "sample: %s shading spread %.2f (>= %.2f)" % [mi.name, hi / maxf(lo, 1e-4), MIN_SPREAD])
	var near: bool = absf(brightest.r - sc.r) < 0.1 and absf(brightest.g - sc.g) < 0.1 and absf(brightest.b - sc.b) < 0.1
	_check(near, "sample: %s brightest corner %s near swatch %s" % [mi.name, brightest, sc])
