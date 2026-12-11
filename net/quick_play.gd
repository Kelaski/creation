class_name QuickPlay
extends RefCounted
## One quick play search (docs/decisions/2026-12-08-bans-quickplay-parties.md): the mode asked for
## and the lobbies already tried. Each next() gives the lobby to join, or 0: host a public lobby
## instead (nothing fits, or MAX_TRIES joins did not work out).

const MODE_ANY: String = ""
const ANY_LABEL: String = "Any mode"
const MODE_LABELS: Dictionary[String, String] = {"ffa": "Free for all", "tag": "Tag", "scrapyard": "Scrapyard"}
const MAX_TRIES: int = 3

var mode: String = MODE_ANY
## How many places the lobby must have free (a party joins together).
var party_size: int = 1
var tried: PackedInt64Array = []


## What the player can pick: any mode, then every mode a lobby can run.
static func choices() -> Array[String]:
	var out: Array[String] = [MODE_ANY]
	out.append_array(Lobby.MODES)
	return out


static func label(m: String) -> String:
	return ANY_LABEL if m == MODE_ANY else MODE_LABELS.get(m, m.capitalize())


func _init(wanted_mode: String = MODE_ANY, places: int = 1) -> void:
	mode = wanted_mode if wanted_mode in Lobby.MODES else MODE_ANY
	party_size = maxi(places, 1)


## The lobby to join now, from the browser's list (`found`: SteamLobbies.listed), or 0 to host.
func next(found: Array[Dictionary], version: String, banned_hosts: PackedInt64Array) -> int:
	if tried.size() >= MAX_TRIES:
		return 0
	var id: int = SteamLobbies.pick_quick(found, version, mode, party_size, banned_hosts, tried)
	if id != 0:
		tried.append(id)
	return id
