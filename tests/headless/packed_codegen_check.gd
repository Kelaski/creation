extends Node
## The generated pack and unpack code of the player's components (Motor, AbilitySlots, PlayerWeapon,
## Life): each has, between "#region generated" and "#endregion", one pair of functions for its
## STATE_PROPS and one for its VIEW_PROPS that read and write the fields directly. They give the
## same bytes as PackedState's generic loop over the field names, several times faster
## (docs/decisions/2026-12-09-netcode-audit.md).
##
## Checks that each file's generated code is what its lists give now, and that it packs and unpacks
## exactly as PackedState does. After changing a STATE_PROPS or VIEW_PROPS list, write the code anew:
##   godot --headless --path . res://tests/headless/packed_codegen_check.tscn -- --write
## Exits 0 on a pass:
##   tests/tools/run_headless.sh packed_codegen_check

const FILES: PackedStringArray = [
	"res://player/motor/motor.gd",
	"res://player/ability_slots.gd",
	"res://player/player_weapon.gd",
	"res://player/life.gd",
]
const BEGIN: String = "#region generated: packed state (tests/headless/packed_codegen_check -- --write). Do not edit."
const END: String = "#endregion"
const ROUNDS: int = 200

var _failed: int = 0


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _ready() -> void:
	var write: bool = OS.get_cmdline_user_args().has("--write")
	for path: String in FILES:
		var script: GDScript = load(path)
		var code: String = _generate(script)
		var text: String = FileAccess.get_file_as_string(path)
		var at: int = text.find(BEGIN)
		var current: String = text.substr(at) if at >= 0 else ""
		if write:
			if current != code:
				var head: String = text.substr(0, at) if at >= 0 else text.rstrip("\n") + "\n\n\n"
				var f := FileAccess.open(path, FileAccess.WRITE)
				f.store_string(head + code)
				f.close()
				print("WROTE %s" % path)
			continue
		_check(current == code, "%s: the generated code matches its STATE_PROPS and VIEW_PROPS (run with -- --write)" % path.get_file())
		if current == code:
			_compare(script, path.get_file())
	if write:
		print("TEST PASS")
		get_tree().quit(0)
		return
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(1 if _failed else 0)


## The generated functions against PackedState, over random field values (many of them zero).
func _compare(script: GDScript, name: String) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 20261209
	var consts: Dictionary = script.get_script_constant_map()
	for kind: Array in [["STATE_PROPS", "_NET", "_pack_state", "_unpack_state"], ["VIEW_PROPS", "_VIEW", "_pack_view", "_unpack_view"]]:
		var props: PackedStringArray = consts[kind[0]]
		var generic: PackedState = PackedState.new(props)
		var bad: int = 0
		for round: int in ROUNDS:
			var a: Object = script.new()
			var b: Object = script.new()
			for p: String in props:
				a.set(p, _random(rng, typeof(a.get(p)), round))
				b.set(p, _random(rng, typeof(b.get(p)), round + 1))
			var want: PackedByteArray = generic.pack(a)
			var got: PackedByteArray = a.call(kind[2])
			var ok: bool = want == got and b.call(kind[3], want) == true and generic.pack(b) == want
			if not ok:
				bad += 1
			a.free()
			b.free()
		_check(bad == 0, "%s %s: generated pack and unpack equal PackedState's (%d of %d rounds differ)" % [name, kind[0], bad, ROUNDS])
		var c: Object = script.new()
		_check(c.call(kind[3], null) == false and c.call(kind[3], PackedByteArray()) == false,
			"%s %s: null and too-short data are refused" % [name, kind[0]])
		c.free()


func _random(rng: RandomNumberGenerator, type: int, round: int) -> Variant:
	var zero: bool = rng.randf() < (0.0 if round == 0 else 0.4)
	match type:
		TYPE_BOOL:
			return rng.randf() < 0.5
		TYPE_INT:
			return 0 if zero else rng.randi_range(-100000, 100000)
		TYPE_FLOAT:
			return 0.0 if zero else rng.randf_range(-500.0, 500.0)
		TYPE_VECTOR3:
			return Vector3.ZERO if zero else Vector3(rng.randf_range(-50, 50), rng.randf_range(-50, 50), rng.randf_range(-50, 50))
		TYPE_VECTOR2:
			return Vector2.ZERO if zero else Vector2(rng.randf_range(-50, 50), rng.randf_range(-50, 50))
		TYPE_STRING:
			return "" if zero else "k%d" % rng.randi_range(0, 99999)
	return null


## The generated region for a component: both pairs of functions.
func _generate(script: GDScript) -> String:
	var types: Dictionary = {}
	for p: Dictionary in script.get_script_property_list():
		types[p.name] = p.type
	var consts: Dictionary = script.get_script_constant_map()
	var out: PackedStringArray = [BEGIN]
	out.append("# The same bytes as PackedState gives for STATE_PROPS and VIEW_PROPS, reading the fields directly.")
	out.append_array(_functions(consts["STATE_PROPS"], types, "state"))
	out.append_array(_functions(consts["VIEW_PROPS"], types, "view"))
	out.append(END)
	return "\n".join(out) + "\n"


func _functions(props: PackedStringArray, types: Dictionary, suffix: String) -> PackedStringArray:
	var mask_len: int = (props.size() + 7) >> 3
	var p: PackedStringArray = []  # pack
	var u: PackedStringArray = []  # unpack
	p.append("func _pack_%s() -> PackedByteArray:" % suffix)
	p.append("\tvar b := StreamPeerBuffer.new()")
	p.append("\tb.resize(%d)" % mask_len)
	p.append("\tb.seek(%d)" % mask_len)
	u.append("func _unpack_%s(data: Variant) -> bool:" % suffix)
	u.append("\tif not data is PackedByteArray or (data as PackedByteArray).size() < %d:" % mask_len)
	u.append("\t\treturn false")
	u.append("\tvar d: PackedByteArray = data")
	u.append("\tvar b := StreamPeerBuffer.new()")
	u.append("\tb.data_array = d")
	u.append("\tb.seek(%d)" % mask_len)
	for k: int in mask_len:
		p.append("\tvar m%d: int = 0" % k)
		u.append("\tvar m%d: int = d[%d]" % [k, k])
	for i: int in props.size():
		var n: String = props[i]
		var m: String = "m%d" % (i >> 3)
		var bit: int = 1 << (i & 7)
		assert(types.has(n), "%s is not a declared field" % n)
		match types[n]:
			TYPE_BOOL:
				p.append("\tif %s:\n\t\t%s |= %d" % [n, m, bit])
				u.append("\t%s = %s & %d != 0" % [n, m, bit])
			TYPE_INT:
				p.append("\tif %s != 0:\n\t\tb.put_32(%s)\n\t\t%s |= %d" % [n, n, m, bit])
				u.append("\t%s = b.get_32() if %s & %d else 0" % [n, m, bit])
			TYPE_FLOAT:
				p.append("\tif %s != 0.0:\n\t\tb.put_float(%s)\n\t\t%s |= %d" % [n, n, m, bit])
				u.append("\t%s = b.get_float() if %s & %d else 0.0" % [n, m, bit])
			TYPE_VECTOR3:
				p.append("\tif %s != Vector3.ZERO:\n\t\tb.put_float(%s.x)\n\t\tb.put_float(%s.y)\n\t\tb.put_float(%s.z)\n\t\t%s |= %d" % [n, n, n, n, m, bit])
				u.append("\t%s = Vector3(b.get_float(), b.get_float(), b.get_float()) if %s & %d else Vector3.ZERO" % [n, m, bit])
			TYPE_VECTOR2:
				p.append("\tif %s != Vector2.ZERO:\n\t\tb.put_float(%s.x)\n\t\tb.put_float(%s.y)\n\t\t%s |= %d" % [n, n, n, m, bit])
				u.append("\t%s = Vector2(b.get_float(), b.get_float()) if %s & %d else Vector2.ZERO" % [n, m, bit])
			TYPE_STRING:
				p.append("\tif not %s.is_empty():\n\t\tb.put_utf8_string(%s)\n\t\t%s |= %d" % [n, n, m, bit])
				u.append("\t%s = b.get_utf8_string() if %s & %d else \"\"" % [n, m, bit])
			_:
				assert(false, "%s: a type the generated code does not pack (%s)" % [n, type_string(types[n])])
	p.append("\tvar out: PackedByteArray = b.data_array")
	for k: int in mask_len:
		p.append("\tout[%d] = m%d" % [k, k])
	p.append("\treturn out")
	u.append("\treturn true")
	var both: PackedStringArray = [""]
	both.append_array(p)
	both.append("")
	both.append("")
	both.append_array(u)
	both.append("")
	return both
