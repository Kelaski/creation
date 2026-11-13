class_name Loadout
extends RefCounted
## The loadout choices a lobby member can make: a weapon, an active ability and a passive ability
## ("" for no ability). Ability ids are the .tres basenames under res://abilities/active|passive/.

const ACTIVE_DIR: String = "res://abilities/active/"
const PASSIVE_DIR: String = "res://abilities/passive/"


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
