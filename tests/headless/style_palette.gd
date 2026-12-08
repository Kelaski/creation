extends RefCounted
## The shared style palette (res://assets/source/style/palette.json, docs/art/style-kit.md) for the
## headless checks: the same on_palette rule as style_kit.py (a swatch times a gray shading factor).
## Colors are Blender base color values (linear): compare a material's albedo after srgb_to_linear(),
## vertex colors as they are.

const PATH: String = "res://assets/source/style/palette.json"
const TOL: float = 0.025
const LO: float = 0.45
const HI: float = 1.05

var swatches: Dictionary = {}  # name -> {"family": String, "color": Color}


func _init() -> void:
	var f: FileAccess = FileAccess.open(PATH, FileAccess.READ)
	if f == null:
		return
	var data: Variant = JSON.parse_string(f.get_as_text())
	if not (data is Dictionary) or not (data as Dictionary).has("swatches"):
		return
	var sw: Dictionary = (data as Dictionary)["swatches"]
	for k: String in sw:
		var s: Dictionary = sw[k]
		var c: Array = s["color"]
		swatches[k] = {"family": String(s["family"]), "color": Color(float(c[0]), float(c[1]), float(c[2]))}


func on_palette(c: Color) -> bool:
	for k: String in swatches:
		var s: Color = swatches[k]["color"]
		var d: float = s.r * s.r + s.g * s.g + s.b * s.b
		if d < 1e-6:
			continue
		var t: float = (c.r * s.r + c.g * s.g + c.b * s.b) / d
		if t >= LO and t <= HI and absf(c.r - t * s.r) <= TOL and absf(c.g - t * s.g) <= TOL and absf(c.b - t * s.b) <= TOL:
			return true
	return false
