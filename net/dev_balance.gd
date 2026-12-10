class_name DevBalance
extends Node
## Dev balancing (docs/decisions/2026-12-10-dev-balancing.md): in dev builds the lobby owner can
## change any exported number or on/off value of the weapons, abilities and movement tuning.
##
## The catalog (static: the resources are shared by the whole game) lists every tunable value with
## its file default. `values` holds this lobby's changes (key -> value, defaults left out); the
## Lobby's host takes them from its owner, cleans them and sends them to everyone in its snapshot,
## and each game applies them to the cached resources (the server process too). The catalog holds
## every resource it lists, so Godot's cache never drops an edited one and reloads it from disk.
## Keys look like "weapon/ar:rps", "active/grapple:reach", "movement/move_tuning:sprint".

signal changed

## Largest size of any value (numbers are capped to ±LIMIT).
const LIMIT: float = 1000000.0
const PRESET_FILE: String = "user://dev_balance_presets.cfg"
const MOVE_TUNING: String = "res://player/motor/move_tuning.tres"
## Exported values that are not balance: names and the ability kind.
const SKIP: Array[String] = ["name", "display_name", "is_active"]
const GROUP_TITLES: Dictionary = {"weapon": "Weapon", "active": "Active", "passive": "Passive", "movement": "Movement"}

## This lobby's changes: key -> value, every one different from its default.
var values: Dictionary = {}
## Whether received values are applied to the resources (checks with several games in one
## process turn it off: they share one resource cache).
var apply_live: bool = true

## Checks: act as a live release (enabled() false) to prove it ignores balance values.
static var live_for_checks: bool = false
static var _entries: Array[Dictionary] = []
static var _by_key: Dictionary = {}
static var _groups: Array[String] = []


## Whether this build has dev balancing: the editor and debug builds, and dev channel exports.
## A live release never does.
static func enabled() -> bool:
	if live_for_checks:
		return false
	return enabled_for(OS.has_feature("editor") or OS.is_debug_build(), str(BuildVersion.current().get("tag", "")))


## Whether a build has dev balancing: a debug build (the editor, the checks), or a release export
## whose version.txt tag is a dev tag. A live release (`v...` tag, or no version.txt) never does:
## its panel is never made, its server takes no balance requests and its game applies none it is
## sent. A faked dev tag also changes GameVersion, so such a game can only meet the same fake.
static func enabled_for(debug_build: bool, tag: String) -> bool:
	return debug_build or BuildVersion.is_dev(tag)


# --- The catalog --------------------------------------------------------------------------------

## Every tunable value's key, weapons first, then actives, passives and movement.
static func keys() -> Array[String]:
	_build()
	var out: Array[String] = []
	for e: Dictionary in _entries:
		out.append(e["key"])
	return out


## The groups ("weapon/ar", "active/grapple", ...) in the panel's order.
static func groups() -> Array[String]:
	_build()
	return _groups.duplicate()


## The entries of one group, in the file's order.
static func entries_in(group: String) -> Array[Dictionary]:
	_build()
	var out: Array[Dictionary] = []
	for e: Dictionary in _entries:
		if e["group"] + "/" + e["id"] == group:
			out.append(e)
	return out


## {key, group, id, prop, section, file, type, default, hint, hint_string, res}, or {}.
static func entry(key: String) -> Dictionary:
	_build()
	return _by_key.get(key, {})


static func default_of(key: String) -> Variant:
	return entry(key).get("default")


## "Weapon: Assault Rifle"-style title for a group.
static func group_title(group: String) -> String:
	var parts: PackedStringArray = group.split("/")
	var kind: String = GROUP_TITLES.get(parts[0], parts[0].capitalize())
	var id: String = parts[1] if parts.size() > 1 else ""
	var shown: String = id.capitalize()
	if parts[0] == "weapon":
		shown = Weapons.display_name(id)
	else:
		var e: Array[Dictionary] = entries_in(group)
		if not e.is_empty():
			var dn: Variant = (e[0]["res"] as Resource).get("display_name")
			if dn is String and dn != "":
				shown = dn
	return kind + ": " + shown


static func _build() -> void:
	if not _entries.is_empty():
		return
	for id: String in Weapons.ORDER:
		_add("weapon", id, Weapons.of(id))
	for id: String in Loadout.actives():
		if id != "":
			_add("active", id, load(Loadout.ACTIVE_DIR + id + ".tres"))
	for id: String in Loadout.passives():
		if id != "":
			_add("passive", id, load(Loadout.PASSIVE_DIR + id + ".tres"))
	_add("movement", "move_tuning", load(MOVE_TUNING))


static func _add(group: String, id: String, res: Resource) -> void:
	if res == null:
		return
	var section: String = ""
	var any: bool = false
	for p: Dictionary in res.get_property_list():
		var usage: int = p["usage"]
		if usage & PROPERTY_USAGE_CATEGORY:
			section = ""
			continue
		if usage & PROPERTY_USAGE_GROUP:
			section = p["name"]
			continue
		if not (usage & PROPERTY_USAGE_SCRIPT_VARIABLE) or not (usage & PROPERTY_USAGE_EDITOR):
			continue
		var t: int = p["type"]
		var prop: String = p["name"]
		if not t in [TYPE_INT, TYPE_FLOAT, TYPE_BOOL] or prop in SKIP:
			continue
		var key: String = "%s/%s:%s" % [group, id, prop]
		var e: Dictionary = {
			"key": key, "group": group, "id": id, "prop": prop, "section": section,
			"file": res.resource_path, "type": t, "default": res.get(prop),
			"hint": p["hint"], "hint_string": p["hint_string"], "res": res,
		}
		_entries.append(e)
		_by_key[key] = e
		any = true
	if any:
		_groups.append(group + "/" + id)


# --- Values -------------------------------------------------------------------------------------

## Untrusted values (from the wire, a preset) made safe: known keys only, each of its field's type
## (an int is taken for a float), finite, capped to ±LIMIT; values equal to the default dropped.
static func clean(raw: Variant) -> Dictionary:
	var out: Dictionary = {}
	if not raw is Dictionary:
		return out
	_build()
	var d: Dictionary = raw
	for k: Variant in d:
		if not k is String or not _by_key.has(k):
			continue
		var e: Dictionary = _by_key[k]
		var x: Variant = d[k]
		var c: Variant = null
		match e["type"] as int:
			TYPE_BOOL:
				if x is bool:
					c = x
			TYPE_INT:
				if x is int:
					c = clampi(x, -int(LIMIT), int(LIMIT))
				elif x is float and is_finite(x):
					c = clampi(roundi(x), -int(LIMIT), int(LIMIT))
			TYPE_FLOAT:
				if (x is float or x is int) and is_finite(float(x)):
					c = clampf(float(x), -LIMIT, LIMIT)
		if c == null or c == e["default"]:
			continue
		out[k] = c
	return out


## Sets every catalogued value on its resource: the one in `changes`, else the default.
static func apply(changes: Dictionary) -> void:
	_build()
	for e: Dictionary in _entries:
		var want: Variant = changes.get(e["key"], e["default"])
		var res: Resource = e["res"]
		if res.get(e["prop"]) != want:
			res.set(e["prop"], want)


## This lobby's values from the host (or the host's own, cleaned): stored and applied.
func receive(raw: Variant) -> void:
	var c: Dictionary = clean(raw) if enabled() else {}
	if c == values:
		return
	values = c
	if apply_live:
		apply(values)
	changed.emit()


## Back to the defaults (leaving a lobby).
func clear() -> void:
	receive({})


## The current value of a key in this lobby.
func value_of(key: String) -> Variant:
	return values.get(key, default_of(key))


## `values` with one key changed (a default removes it), for Lobby.set_balance.
func with_value(key: String, value: Variant) -> Dictionary:
	var out: Dictionary = values.duplicate()
	out[key] = value
	return clean(out)


# --- Presets and text ---------------------------------------------------------------------------

## Where presets are saved in this run: PRESET_FILE, or "" (nowhere) in headless runs.
static func preset_path() -> String:
	return "" if DisplayServer.get_name() == "headless" else PRESET_FILE


static func preset_names(path: String) -> Array[String]:
	var out: Array[String] = []
	var cfg := ConfigFile.new()
	if path == "" or cfg.load(path) != OK:
		return out
	out.assign(cfg.get_sections())
	out.sort()
	return out


## Saves `changes` as preset `preset_name` (replacing one of that name). An empty name, or no
## changes, saves nothing.
static func save_preset(path: String, preset_name: String, changes: Dictionary) -> void:
	preset_name = preset_name.strip_edges()
	var c: Dictionary = clean(changes)
	if path == "" or preset_name == "" or c.is_empty():
		return
	var cfg := ConfigFile.new()
	cfg.load(path)
	if cfg.has_section(preset_name):
		cfg.erase_section(preset_name)
	for k: String in c:
		cfg.set_value(preset_name, k, c[k])
	cfg.save(path)


static func load_preset(path: String, preset_name: String) -> Dictionary:
	var cfg := ConfigFile.new()
	if path == "" or cfg.load(path) != OK or not cfg.has_section(preset_name):
		return {}
	var raw: Dictionary = {}
	for k: String in cfg.get_section_keys(preset_name):
		raw[k] = cfg.get_value(preset_name, k)
	return clean(raw)


static func delete_preset(path: String, preset_name: String) -> void:
	var cfg := ConfigFile.new()
	if path == "" or cfg.load(path) != OK or not cfg.has_section(preset_name):
		return
	cfg.erase_section(preset_name)
	if cfg.get_sections().is_empty():
		DirAccess.remove_absolute(path)
	else:
		cfg.save(path)


## The changes as text to paste to Claude: each file, then `property = value (default x)`.
static func to_text(changes: Dictionary) -> String:
	var c: Dictionary = clean(changes)
	if c.is_empty():
		return "Dev balancing: no changes (all defaults)."
	var lines: PackedStringArray = ["Dev balancing changes (%d):" % c.size()]
	var file: String = ""
	for e: Dictionary in _entries:
		if not c.has(e["key"]):
			continue
		if e["file"] != file:
			file = e["file"]
			lines.append(file)
		lines.append("  %s = %s (default %s)" % [e["prop"], c[e["key"]], e["default"]])
	return "\n".join(lines)
