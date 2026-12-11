class_name LoadoutPicker
extends VBoxContainer
## Pick a weapon, an active and a passive ability: three rows of toggle buttons, every option
## visible, each row with a line under it describing the chosen option (weapon: what it is, health,
## damage and fire rate; ability: what it does and its cooldown). The lobby room and the in-match
## loadout screen both use it. loadout_changed fires when the player clicks; select() sets the
## buttons silently.

signal loadout_changed(weapon: String, active: String, passive: String)

## Smaller than the menus' own buttons and text, so the lobby shows all three rows at 1080p.
const FONT_SIZE: int = 15
const PAD_X: float = 10.0
const PAD_Y: float = 5.0

var _weapon: String = Lobby.DEFAULT_LOADOUT
var _active: String = ""
var _passive: String = ""
var _buttons: Dictionary = {"weapon": [] as Array[Button], "active": [] as Array[Button], "passive": [] as Array[Button]}
var _info: Dictionary = {}  ## kind -> the Label under its row

@onready var _weapon_row: HFlowContainer = $Weapons
@onready var _active_row: HFlowContainer = $Actives
@onready var _passive_row: HFlowContainer = $Passives


func _ready() -> void:
	theme = _compact_theme()
	_fill("weapon", _weapon_row, Loadout.weapons())
	_fill("active", _active_row, Loadout.actives())
	_fill("passive", _passive_row, Loadout.passives())
	for kind: String in ["weapon", "active", "passive"]:
		var row: HFlowContainer = {"weapon": _weapon_row, "active": _active_row, "passive": _passive_row}[kind]
		var info := Label.new()
		info.name = kind.capitalize() + "Info"
		info.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		info.modulate = Color(1, 1, 1, 0.75)
		add_child(info)
		move_child(info, row.get_index() + 1)
		_info[kind] = info
	select(_weapon, _active, _passive)


## The game's buttons and labels at the picker's size; the rest comes from the game's theme.
static func _compact_theme() -> Theme:
	var base: Theme = ThemeDB.get_default_theme()
	var t := Theme.new()
	for type: StringName in [&"Button", &"Label"]:
		t.set_font_size(&"font_size", type, FONT_SIZE)
	for state: StringName in base.get_stylebox_list(&"Button"):
		var box: StyleBox = base.get_stylebox(state, &"Button").duplicate() as StyleBox
		box.content_margin_left = PAD_X
		box.content_margin_right = PAD_X
		box.content_margin_top = PAD_Y
		box.content_margin_bottom = PAD_Y
		t.set_stylebox(state, &"Button", box)
	return t


## The display name of a weapon id.
static func weapon_label(id: String) -> String:
	return Weapons.display_name(id)


## The display name of an ability id ("None" for ""): its resource's display_name, else the
## capitalized file name.
static func ability_label(dir: String, id: String) -> String:
	if id == "":
		return "None"
	var a: Ability = load("%s%s.tres" % [dir, id]) as Ability
	if a != null and a.display_name != "":
		return a.display_name
	return id.capitalize()


## What an option does, for the line under its row and its tooltip ("" for no ability).
static func describe(kind: String, id: String) -> String:
	if kind == "weapon":
		return Weapons.describe(id)
	if id == "":
		return "No ability."
	var a: Ability = load("%s%s.tres" % [Loadout.ACTIVE_DIR if kind == "active" else Loadout.PASSIVE_DIR, id]) as Ability
	return a.describe() if a != null else ""


## The text under a row now ("weapon", "active" or "passive").
func info_text(kind: String) -> String:
	return (_info[kind] as Label).text if _info.has(kind) else ""


## The option buttons of one row ("weapon", "active" or "passive").
func buttons(kind: String) -> Array[Button]:
	var out: Array[Button] = []
	out.assign(_buttons[kind] as Array)
	return out


## Shows this loadout as chosen, without emitting loadout_changed.
func select(weapon: String, active: String, passive: String) -> void:
	_weapon = weapon
	_active = active
	_passive = passive
	_mark("weapon", weapon)
	_mark("active", active)
	_mark("passive", passive)
	_show_info()


## Grays out every option (true) or makes them clickable again (false).
func set_locked(locked: bool) -> void:
	for kind: String in _buttons:
		for b: Button in buttons(kind):
			b.disabled = locked


func _fill(kind: String, row: HFlowContainer, ids: Array[String]) -> void:
	var group := ButtonGroup.new()
	for id: String in ids:
		var b := Button.new()
		b.toggle_mode = true
		b.button_group = group
		b.set_meta(&"id", id)
		if kind == "weapon":
			b.text = weapon_label(id)
		else:
			b.text = ability_label(Loadout.ACTIVE_DIR if kind == "active" else Loadout.PASSIVE_DIR, id)
		b.tooltip_text = describe(kind, id)
		b.toggled.connect(_on_toggled.bind(kind, id))
		row.add_child(b)
		(_buttons[kind] as Array).append(b)


func _mark(kind: String, id: String) -> void:
	for b: Button in buttons(kind):
		b.set_pressed_no_signal(b.get_meta(&"id") == id)


func _show_info() -> void:
	if _info.is_empty():
		return
	(_info["weapon"] as Label).text = describe("weapon", _weapon)
	(_info["active"] as Label).text = describe("active", _active)
	(_info["passive"] as Label).text = describe("passive", _passive)


func _on_toggled(pressed: bool, kind: String, id: String) -> void:
	if not pressed:
		return
	match kind:
		"weapon":
			_weapon = id
		"active":
			_active = id
		"passive":
			_passive = id
	_show_info()
	loadout_changed.emit(_weapon, _active, _passive)
