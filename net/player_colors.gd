class_name PlayerColors
extends RefCounted
## Each player's body colour (docs/decisions/2026-12-03-player-colors.md): one of PALETTE, picked in
## the lobby, no two players the same. The roster entry's "color" is the palette index; the host
## hands out a free one on a clash. Render-only: never part of rollback state.

const PALETTE: Array[Color] = [
	Color("e0503f"),  # tomato
	Color("3f7fd6"),  # sky blue
	Color("f2c230"),  # mustard
	Color("4fae4a"),  # grass
	Color("9a5ad6"),  # grape
	Color("f08a2e"),  # tangerine
	Color("3fc4c0"),  # teal
	Color("e36fb0"),  # bubblegum
	Color("8a5a3a"),  # cocoa
	Color("e8e2d0"),  # chalk
]
const NAMES: Array[String] = [
	"Tomato", "Sky", "Mustard", "Grass", "Grape", "Tangerine", "Teal", "Bubblegum", "Cocoa", "Chalk",
]


## Tag mode's team colours (0 red, 1 blue): bodies, lobby rows and the tag HUD.
const TEAM: Array[Color] = [Color(0.92, 0.28, 0.22), Color(0.28, 0.52, 0.95)]
const TEAM_NAMES: Array[String] = ["RED", "BLUE"]

## Where this player's own colour choice is remembered.
const SAVE_PATH: String = "user://player.cfg"


## SAVE_PATH, or "" (nowhere) in headless runs, so the checks never touch the player's file.
static func save_path() -> String:
	return "" if DisplayServer.get_name() == "headless" else SAVE_PATH


## The remembered colour index, or -1.
static func load_saved(path: String) -> int:
	var cfg := ConfigFile.new()
	if path == "" or cfg.load(path) != OK:
		return -1
	var c: Variant = cfg.get_value("player", "color", -1)
	return c if c is int and valid(c) else -1


static func save(index: int, path: String) -> void:
	if path == "" or not valid(index):
		return
	var cfg := ConfigFile.new()
	cfg.load(path)
	cfg.set_value("player", "color", index)
	cfg.save(path)


static func valid(index: int) -> bool:
	return index >= 0 and index < PALETTE.size()


## The palette index `id` has: its roster entry's, else one picked from the id (offline, checks).
static func index_of(id: int, lobby: Node = null) -> int:
	if lobby == null:
		var tree := Engine.get_main_loop() as SceneTree
		if tree != null:
			lobby = tree.root.get_node_or_null(^"Lobby")
	if lobby != null:
		var roster: Dictionary[int, Dictionary] = lobby.get("roster")
		var c: Variant = roster.get(id, {}).get("color", -1)
		if c is int and valid(c):
			return c
	return absi(id) % PALETTE.size()


static func color_of(id: int, lobby: Node = null) -> Color:
	return PALETTE[index_of(id, lobby)]


## The first index nobody in `roster` has other than `except` (or `preferred` when it is free).
## -1 only when every colour is taken (more players than colours: then colours repeat).
static func free_index(roster: Dictionary, preferred: int = -1, except: int = 0) -> int:
	var taken: Dictionary[int, bool] = {}
	for id: int in roster:
		if id != except:
			var c: Variant = (roster[id] as Dictionary).get("color", -1)
			if c is int:
				taken[c] = true
	if valid(preferred) and not taken.has(preferred):
		return preferred
	for i: int in PALETTE.size():
		if not taken.has(i):
			return i
	return -1
