extends Node
## The build's version (version.txt beside the game), the corner label that shows it, and the
## updater's pieces: comparing release tags, picking this platform's download from GitHub's answer,
## unpacking it and the helper script that swaps the files once the game has closed.
## Exits 0 on a pass:
##   godot --headless --path . res://tests/headless/update_check.tscn

const DIR: String = "user://update_check"

var _failed: int = 0


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1


func _ready() -> void:
	_clean(DIR)
	DirAccess.make_dir_recursive_absolute(DIR)
	_tags()
	_dev_channel()
	_version_file()
	_assets()
	_unzip()
	_helper()
	await _label()
	await _prompt_scrolls()
	await _no_check_without_version()
	_clean(DIR)
	print("TEST %s" % ("PASS" if _failed == 0 else "FAIL (%d)" % _failed))
	get_tree().quit(1 if _failed else 0)


func _tags() -> void:
	_check(BuildVersion.parse("v2026.12.04.2") == [2026, 12, 4, 2], "a release tag reads as numbers")
	_check(BuildVersion.parse("dev").is_empty() and BuildVersion.parse("").is_empty() and BuildVersion.parse("v1.x").is_empty(), "anything else is no version")
	_check(BuildVersion.is_newer("v2026.12.04.2", "v2026.12.04.1"), "a later release the same day is newer")
	_check(BuildVersion.is_newer("v2026.12.05.1", "v2026.12.04.9"), "the next day is newer")
	_check(BuildVersion.is_newer("v2026.12.04.10", "v2026.12.04.9"), "release 10 is newer than 9 (numbers, not text)")
	_check(not BuildVersion.is_newer("v2026.12.04.1", "v2026.12.04.1") and not BuildVersion.is_newer("v2026.12.03.5", "v2026.12.04.1"), "the same or older is not newer")
	_check(not BuildVersion.is_newer("v2026.12.04.2", "dev") and not BuildVersion.is_newer("junk", "v2026.12.04.1"), "no version on either side: never newer")


## The dev test channel (docs/decisions/2026-12-09-dev-channel.md): dev-v... prerelease tags, a
## DEV label, the test client following only dev builds, and its first-launch copy of live data.
func _dev_channel() -> void:
	_check(BuildVersion.parse("dev-v2026.12.10.1") == [2026, 12, 10, 1], "a dev tag reads as numbers")
	_check(BuildVersion.is_dev("dev-v2026.12.10.1") and not BuildVersion.is_dev("v2026.12.10.1") and not BuildVersion.is_dev(""), "dev tags are told from live ones")
	_check(BuildVersion.is_newer("dev-v2026.12.10.2", "dev-v2026.12.10.1"), "a later dev build is newer")
	_check(not BuildVersion.is_newer("v2026.12.11.1", "dev-v2026.12.10.1") and not BuildVersion.is_newer("dev-v2026.12.11.1", "v2026.12.10.1"),
			"dev and live never count as newer than each other")
	_check(BuildVersion.label_text({"tag": "dev-v2026.12.10.1"}) == "DEV v2026.12.10.1", "the label of a dev build says DEV")
	var live_rel: Dictionary = {"tag_name": "v2026.12.11.1"}
	var dev_rel: Dictionary = {"tag_name": "dev-v2026.12.11.1", "prerelease": true}
	_check(not Updater.wants_update(dev_rel, "v2026.12.10.1") and not Updater.wants_update({"tag_name": "dev-v2026.12.11.1"}, "v2026.12.10.1"),
			"the live client never takes a dev build")
	var list: Array = [
		live_rel,
		{"tag_name": "dev-v2026.12.11.3", "prerelease": true, "draft": true},
		{"tag_name": "dev-v2026.12.11.1", "prerelease": true},
		{"tag_name": "dev-v2026.12.11.2", "prerelease": true},
		{"tag_name": "dev-v2026.12.09.1", "prerelease": true},
	]
	_check(Updater.pick_release(list, "dev-v2026.12.10.1").get("tag_name", "") == "dev-v2026.12.11.2",
			"the test client takes the newest dev build, never a draft or a live release")
	_check(Updater.pick_release(list, "dev-v2026.12.11.2").is_empty(), "the test client on the newest dev build: no offer")
	_check(Updater.pick_release([live_rel], "v2026.12.10.1").get("tag_name", "") == "v2026.12.11.1" and Updater.pick_release(list, "v2026.12.11.1").is_empty(),
			"the live client takes only a newer live release")
	_check(Updater.releases_url("dev-v2026.12.10.1").ends_with("/releases?per_page=30") and Updater.releases_url("v2026.12.10.1").ends_with("/releases/latest"),
			"the test client lists releases; the live client asks for the latest")
	# First launch of the test client: it copies the live client's files once, never later.
	var live: String = DIR + "/The Poop Game"
	var dev: String = DIR + "/The Poop Game DEV"
	DirAccess.make_dir_recursive_absolute(live + "/update")
	for f: String in ["settings.cfg", "loadout.cfg", "spray.webp", "local_server.log", "update/new.zip"]:
		var w := FileAccess.open(live.path_join(f), FileAccess.WRITE)
		w.store_string("live " + f)
		w.close()
	_check(DevChannel.live_dir_name("The Poop Game DEV") == "The Poop Game" and DevChannel.live_dir_name("The Poop Game") == "", "the live folder is the dev folder without DEV")
	_check(DevChannel.adopt_live_data(dev, live) == 3, "the first launch copies the settings, loadout and spray")
	_check(FileAccess.get_file_as_string(dev + "/settings.cfg") == "live settings.cfg" and not FileAccess.file_exists(dev + "/local_server.log") and not DirAccess.dir_exists_absolute(dev + "/update"),
			"settings come over; logs and downloads don't")
	var w2 := FileAccess.open(dev + "/settings.cfg", FileAccess.WRITE)
	w2.store_string("dev settings")
	w2.close()
	_check(DevChannel.adopt_live_data(dev, live) == 0 and FileAccess.get_file_as_string(dev + "/settings.cfg") == "dev settings", "later launches keep the test client's own settings")
	_check(DevChannel.adopt_live_data(DIR + "/fresh", DIR + "/no live") == 0, "no live install: nothing copied")


func _version_file() -> void:
	var f := FileAccess.open(DIR + "/version.txt", FileAccess.WRITE)
	f.store_string("v2026.12.04.2\n0785b8e1234\n")
	f.close()
	var v: Dictionary = BuildVersion.read(ProjectSettings.globalize_path(DIR))
	_check(v.get("tag", "") == "v2026.12.04.2" and str(v.get("commit", "")).begins_with("0785b8e"), "version.txt gives the tag and commit (%s)" % v)
	_check(BuildVersion.read(ProjectSettings.globalize_path(DIR + "/none")).is_empty(), "no version.txt: no version")
	_check(BuildVersion.label_text({"tag": "v2026.12.04.2", "commit": "0785b8e1234"}) == "v2026.12.04.2", "the label shows the tag")
	_check(BuildVersion.label_text({}) == "dev build", "without a version.txt the label says dev build")


func _assets() -> void:
	var release: Dictionary = {"tag_name": "v2026.12.05.1", "html_url": "https://github.com/Kelaski/creation/releases/tag/v2026.12.05.1",
		"assets": [
			{"name": "creation-v2026.12.05.1-linux.tar.gz", "browser_download_url": "https://github.com/Kelaski/creation/releases/download/v2026.12.05.1/creation-v2026.12.05.1-linux.tar.gz", "size": 57000000},
			{"name": "creation-v2026.12.05.1-windows.zip", "browser_download_url": "https://github.com/Kelaski/creation/releases/download/v2026.12.05.1/creation-v2026.12.05.1-windows.zip", "size": 84000000},
		]}
	var win: Dictionary = Updater.pick_asset(release, "Windows")
	_check(str(win.get("name", "")).ends_with("-windows.zip"), "Windows picks the zip (%s)" % win.get("name"))
	var lin: Dictionary = Updater.pick_asset(release, "Linux")
	_check(str(lin.get("name", "")).ends_with("-linux.tar.gz"), "Linux picks the tarball (%s)" % lin.get("name"))
	_check(Updater.pick_asset(release, "macOS").is_empty(), "no build for this platform: nothing")
	var odd: Dictionary = release.duplicate(true)
	odd["assets"][1]["browser_download_url"] = "https://example.com/creation-v2026.12.05.1-windows.zip"
	_check(Updater.pick_asset(odd, "Windows").is_empty(), "a download from anywhere but this repo's releases is refused")
	var fixed: Dictionary = {"tag_name": "v2026.12.10.1", "assets": [
			{"name": "creation-auto-update-windows.zip", "browser_download_url": "https://github.com/Kelaski/creation/releases/download/v2026.12.10.1/creation-auto-update-windows.zip"},
			{"name": "creation-auto-update-linux.tar.gz", "browser_download_url": "https://github.com/Kelaski/creation/releases/download/v2026.12.10.1/creation-auto-update-linux.tar.gz"},
		]}
	_check(Updater.pick_asset(fixed, "Windows").get("name", "") == "creation-auto-update-windows.zip" and Updater.pick_asset(fixed, "Linux").get("name", "") == "creation-auto-update-linux.tar.gz",
			"downloads named without the version (creation-auto-update-*) are still found")
	_check(Updater.wants_update(release, "v2026.12.04.2"), "a newer release than ours: offer it")
	_check(not Updater.wants_update(release, "v2026.12.05.1") and not Updater.wants_update({"tag_name": "v2026.12.05.1", "draft": true}, "v2026.12.04.2"), "ours, or a draft: no offer")


func _unzip() -> void:
	var zip_path: String = DIR + "/build.zip"
	var z := ZIPPacker.new()
	z.open(zip_path)
	for name: String in ["creation-v2026.12.05.1-windows/creation.exe", "creation-v2026.12.05.1-windows/version.txt", "creation-v2026.12.05.1-windows/sub/x.txt"]:
		z.start_file(name)
		z.write_file(name.to_utf8_buffer())
		z.close_file()
	z.close()
	var out: String = DIR + "/new"
	var err: String = Updater.unzip_flat(zip_path, out)
	_check(err == "", "the zip unpacks (%s)" % err)
	_check(FileAccess.file_exists(out + "/creation.exe") and FileAccess.file_exists(out + "/version.txt") and FileAccess.file_exists(out + "/sub/x.txt"),
			"its one top folder is dropped: the files land straight in the folder")
	_check(FileAccess.get_file_as_string(out + "/sub/x.txt") == "creation-v2026.12.05.1-windows/sub/x.txt", "the files keep their contents")


func _helper() -> void:
	var win: String = Updater.helper_script("Windows", 4242, "C:/Users/me/Games/new", "C:/Users/me/Games/creation", "creation.exe")
	_check(win.contains("4242") and win.contains("C:\\Users\\me\\Games\\new") and win.contains("C:\\Users\\me\\Games\\creation") and win.contains("creation.exe"),
			"the Windows helper waits for this game, copies the new files over it and starts it again")
	var lin: String = Updater.helper_script("Linux", 4242, "/home/me/new", "/home/me/creation", "creation.x86_64")
	_check(lin.begins_with("#!/bin/sh") and lin.contains("kill -0 4242") and lin.contains("/home/me/new") and lin.contains("chmod +x"),
			"the Linux helper does the same and keeps the game executable")


func _label() -> void:
	var l := VersionLabel.new()
	add_child(l)
	await get_tree().process_frame
	var lab: Label = l.label
	_check(lab.text == BuildVersion.label_text(BuildVersion.current()), "the corner label shows this build's version (%s)" % lab.text)
	var r: Rect2 = lab.get_global_rect()
	var vp: Vector2 = lab.get_viewport_rect().size
	_check(r.position.x < 20.0 and r.end.y > vp.y - 20.0, "it sits in the bottom left (%s in %s)" % [r, vp])
	_check(lab.mouse_filter == Control.MOUSE_FILTER_IGNORE, "it never takes a click")
	l.free()


## The patch notes in the prompt are shown whole, in a box that scrolls once they outgrow it.
func _prompt_scrolls() -> void:
	var lines: PackedStringArray = []
	for i: int in 60:
		lines.append("- **Fixed** patch note line %d, long enough to wrap a little in the prompt box" % i)
	var notes: String = "\n".join(lines)
	_check(Updater.notes_text(notes) == notes.replace("**", ""), "the patch notes are kept whole, only bold marks dropped")
	var u := Updater.new()
	add_child(u)
	u._own = {"tag": "v2026.12.04.2"}
	u._release = {"tag_name": "v2026.12.05.1", "body": notes, "assets": []}
	u._show_prompt()
	await get_tree().process_frame
	await get_tree().process_frame
	var scroll: ScrollContainer = u._body.get_parent() as ScrollContainer
	_check(scroll != null, "the notes sit in a scroll box")
	_check(u._body.text.contains("line 59") and not u._body.text.ends_with("..."), "the last line is there, not cut at 700 characters")
	if scroll != null:
		var vp: Vector2 = scroll.get_viewport_rect().size
		_check(u._panel.size.y <= vp.y, "the prompt stays on screen (%s in %s)" % [u._panel.size, vp])
		var bar: VScrollBar = scroll.get_v_scroll_bar()
		_check(bar.max_value > bar.page + 1.0, "long notes scroll (%.0f of %.0f px shown)" % [bar.page, bar.max_value])
		_check(scroll.horizontal_scroll_mode == ScrollContainer.SCROLL_MODE_DISABLED, "it never scrolls sideways")
	u.free()


func _no_check_without_version() -> void:
	var u := Updater.new()
	add_child(u)
	await get_tree().process_frame
	_check(not u.checking(), "no version.txt (the editor, the checks): the updater never asks GitHub")
	u.free()


func _clean(path: String) -> void:
	var abs_path: String = ProjectSettings.globalize_path(path)
	if not DirAccess.dir_exists_absolute(abs_path):
		return
	var d := DirAccess.open(abs_path)
	for f: String in d.get_files():
		d.remove(f)
	for sub: String in d.get_directories():
		_clean(path + "/" + sub)
	DirAccess.remove_absolute(abs_path)
