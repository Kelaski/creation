class_name DevChannel
extends RefCounted
## The dev test channel's test client (docs/decisions/2026-12-09-dev-channel.md). A dev build is
## a GitHub prerelease tagged dev-v2026.12.10.1 (BuildVersion.is_dev). tools/release.sh puts an
## override.cfg beside it that renames the game to "<name> DEV": the window title says so, and
## Godot keeps its user data in its own folder (app_userdata/<name> DEV), so a dev build never
## touches the live client's settings. On its first launch it copies the live client's settings,
## keybinds, loadout and spray once (adopt_live_data); after that the two are separate.

## What override.cfg appends to the game's name in a dev build.
const NAME_SUFFIX: String = " DEV"
## Written into the test client's user folder once the live data has been copied (or there was
## none), so it is copied only once.
const MARKER: String = ".adopted_live_data"
## Top-level user files the copy leaves out: logs and the updater's downloads.
const SKIP_EXTENSIONS: PackedStringArray = ["log", "tmp"]


## The live client's user folder name for the dev one's (`"X DEV"` -> `"X"`), or "" if `dev_name`
## isn't a dev one.
static func live_dir_name(dev_name: String) -> String:
	if not dev_name.ends_with(NAME_SUFFIX) or dev_name.length() == NAME_SUFFIX.length():
		return ""
	return dev_name.left(dev_name.length() - NAME_SUFFIX.length())


## Copies the live client's top-level user files (settings, keybinds, loadout, spray, lobby and
## bans) from `live_dir` into `dev_dir`, once: never again after the first call, and never over a
## file the test client already has. Folders (the updater's downloads) and logs stay behind.
## Returns how many files were copied.
static func adopt_live_data(dev_dir: String, live_dir: String) -> int:
	dev_dir = ProjectSettings.globalize_path(dev_dir)
	live_dir = ProjectSettings.globalize_path(live_dir)
	DirAccess.make_dir_recursive_absolute(dev_dir)
	var marker: String = dev_dir.path_join(MARKER)
	if FileAccess.file_exists(marker):
		return 0
	var copied: int = 0
	var src := DirAccess.open(live_dir)
	if src != null:
		for f: String in src.get_files():
			if f.begins_with(".") or f.get_extension().to_lower() in SKIP_EXTENSIONS:
				continue
			var dest: String = dev_dir.path_join(f)
			if FileAccess.file_exists(dest):
				continue
			if DirAccess.copy_absolute(live_dir.path_join(f), dest) == OK:
				copied += 1
	var w := FileAccess.open(marker, FileAccess.WRITE)
	if w != null:
		w.store_string("copied %d files from %s\n" % [copied, live_dir])
		w.close()
	return copied


## At the game's start, before anything reads user data: in a dev build, the first-launch copy
## of the live client's data. Does nothing in live builds, the editor and the checks.
static func adopt_on_start() -> void:
	if not BuildVersion.is_dev(str(BuildVersion.current().get("tag", ""))):
		return
	var dev_dir: String = OS.get_user_data_dir()
	var live_name: String = live_dir_name(dev_dir.get_file())
	if live_name == "":
		return  # no override.cfg beside the game: it shares the live folder anyway
	adopt_live_data(dev_dir, dev_dir.get_base_dir().path_join(live_name))
