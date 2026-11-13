class_name LoadoutPicker
extends VBoxContainer
## Pick a weapon, an active and a passive ability: three rows of toggle buttons, every option
## visible. loadout_changed fires when the player clicks; select() sets the buttons silently.

signal loadout_changed(weapon: String, active: String, passive: String)

var _weapon: String = Lobby.DEFAULT_LOADOUT
var _active: String = ""
var _passive: String = ""
var _buttons: Dictionary = {"weapon": [] as Array[Button], "active": [] as Array[Button], "passive": [] as Array[Button]}

@onready var _weapon_row: HFlowContainer = $Weapons
@onready var _active_row: HFlowContainer = $Actives
@onready var _passive_row: HFlowContainer = $Passives


func _ready() -> void:
	_fill("weapon", _weapon_row, Loadout.weapons())
	_fill("active", _active_row, Loadout.actives())
	_fill("passive", _passive_row, Loadout.passives())
	select(_weapon, _active, _passive)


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


## Greys out every option (true) or makes them clickable again (false).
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
		b.toggled.connect(_on_toggled.bind(kind, id))
		row.add_child(b)
		(_buttons[kind] as Array).append(b)


func _mark(kind: String, id: String) -> void:
	for b: Button in buttons(kind):
		b.set_pressed_no_signal(b.get_meta(&"id") == id)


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
	loadout_changed.emit(_weapon, _active, _passive)
