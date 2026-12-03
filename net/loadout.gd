class_name Loadout
extends RefCounted
## The loadout choices a lobby member can make: a weapon, an active ability and a passive ability
## ("" for no ability). Ability ids are the .tres basenames under res://abilities/active|passive/.

const ACTIVE_DIR: String = "res://abilities/active/"
const PASSIVE_DIR: String = "res://abilities/passive/"
## Where this player's last loadout is remembered (docs/decisions/2026-12-03-loadout-screen.md).
const SAVE_PATH: String = "user://loadout.cfg"


## Where to remember the loadout in this run: SAVE_PATH, or "" (nowhere) in headless runs, so the
## checks never touch the player's file (as GameSettings).
static func save_path() -> String:
	return "" if DisplayServer.get_name() == "headless" else SAVE_PATH


static func weapons() -> Array[String]:
	var out: Array[String] = []
	out.assign(Weapons.ORDER)
	return out


static func actives() -> Array[String]:
	return _ids(ACTIVE_DIR)


static func passives() -> Array[String]:
	return _ids(PASSIVE_DIR)


static func is_valid(weapon: String, active: String, passive: String) -> bool:
	return weapon in weapons() and active in actives() and passive in passives()


## This player's remembered loadout {weapon, active, passive}, or {} when there is none or it no
## longer fits the lists (a removed ability).
static func load_saved(path: String) -> Dictionary:
	var cfg := ConfigFile.new()
	if path == "" or cfg.load(path) != OK:
		return {}
	var w: String = str(cfg.get_value("loadout", "weapon", ""))
	var a: String = str(cfg.get_value("loadout", "active", ""))
	var p: String = str(cfg.get_value("loadout", "passive", ""))
	return {"weapon": w, "active": a, "passive": p} if is_valid(w, a, p) else {}


## Remembers this loadout for next time.
static func save(weapon: String, active: String, passive: String, path: String) -> void:
	if path == "":
		return
	var cfg := ConfigFile.new()
	cfg.set_value("loadout", "weapon", weapon)
	cfg.set_value("loadout", "active", active)
	cfg.set_value("loadout", "passive", passive)
	cfg.save(path)


## "" first, then the sorted .tres basenames in dir (exports list them as .tres.remap).
static func _ids(dir: String) -> Array[String]:
	var found: Array[String] = []
	for file: String in DirAccess.get_files_at(dir):
		var f: String = file.trim_suffix(".remap")
		if f.ends_with(".tres"):
			found.append(f.get_basename())
	found.sort()
	var out: Array[String] = [""]
	out.append_array(found)
	return out
