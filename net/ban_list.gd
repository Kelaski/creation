class_name BanList
extends RefCounted
## The players this player has banned from the games they host
## (docs/decisions/2026-12-08-bans-quickplay-parties.md): Steam id -> the name at the time of the
## ban. Lasts until unbanned. Saved by the game with the host's controls; a server process keeps no
## file and gets the ids from its owner's game (Lobby).

signal changed

const SAVE_PATH: String = "user://bans.cfg"
const SECTION: String = "bans"
const MAX: int = 200  ## oldest bans drop off past this

## Where the list is saved ("": nowhere).
var path: String = ""

var _names: Dictionary[int, String] = {}  ## in the order banned


## Where to keep the list in this run: SAVE_PATH, or "" (nowhere) in headless runs, so checks and
## server processes never touch the player's file.
static func default_path() -> String:
	return "" if DisplayServer.get_name() == "headless" else SAVE_PATH


## Steam ids as a host takes them from its owner's game: positive ints only, at most MAX.
static func clean_ids(value: Variant) -> Dictionary[int, bool]:
	var out: Dictionary[int, bool] = {}
	if not value is PackedInt64Array:
		return out
	for id: int in value as PackedInt64Array:
		if id > 0 and out.size() < MAX:
			out[id] = true
	return out


## Reads the list saved at `from` (and saves there from now on). A missing or broken file: empty.
func load_from(from: String) -> void:
	path = from
	_names.clear()
	var cfg := ConfigFile.new()
	if path != "" and cfg.load(path) == OK and cfg.has_section(SECTION):
		for key: String in cfg.get_section_keys(SECTION):
			var id: int = key.to_int() if key.is_valid_int() else 0
			if id > 0 and _names.size() < MAX:
				_names[id] = SteamLobbies.sanitize(str(cfg.get_value(SECTION, key, "")))
	changed.emit()


func has(steam_id: int) -> bool:
	return _names.has(steam_id)


func size() -> int:
	return _names.size()


## False: no Steam id to ban (a local test player), or banned already.
func add(steam_id: int, player_name: String) -> bool:
	if steam_id <= 0 or _names.has(steam_id):
		return false
	while _names.size() >= MAX:
		_names.erase(_names.keys()[0])
	_names[steam_id] = SteamLobbies.sanitize(player_name)
	_save()
	changed.emit()
	return true


func remove(steam_id: int) -> bool:
	if not _names.erase(steam_id):
		return false
	_save()
	changed.emit()
	return true


func ids() -> PackedInt64Array:
	return PackedInt64Array(_names.keys())


## {"id", "name"} per banned player, the newest ban first.
func entries() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	for id: int in _names:
		out.push_front({"id": id, "name": _names[id]})
	return out


func _save() -> void:
	if path == "":
		return
	var cfg := ConfigFile.new()
	for id: int in _names:
		cfg.set_value(SECTION, str(id), _names[id])
	if _names.is_empty():
		DirAccess.remove_absolute(path)
	else:
		cfg.save(path)
