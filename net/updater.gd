class_name Updater
extends CanvasLayer
## At launch, asks GitHub for the latest release (docs/decisions/2026-12-04-auto-update.md); the
## dev test client asks for its newest dev build instead (2026-12-09-dev-channel.md). If it
## is newer than this build (BuildVersion), a prompt offers it: Update now downloads this
## platform's build from the repo's releases, unpacks it, and hands over to a small helper script
## that waits for the game to close, copies the new files over it and starts it again. Later
## closes the prompt (asked again next launch). If the game's folder can't be written, the prompt
## opens the release page instead. Builds without a version.txt (the editor, the checks) and
## servers never ask. Nothing here touches the match.
##
## --update-accept on the command line takes the update without asking (the end-to-end test).

const REPO: String = "Kelaski/creation"
const LATEST_URL: String = "https://api.github.com/repos/" + REPO + "/releases/latest"
## The test client (a dev build) lists recent releases instead: "latest" never names a prerelease.
const LIST_URL: String = "https://api.github.com/repos/" + REPO + "/releases?per_page=30"
const DOWNLOAD_PREFIX: String = "https://github.com/" + REPO + "/releases/download/"
const USER_AGENT: String = "creation-updater"
const WORK_DIR: String = "user://update"
const TIMEOUT_S: float = 10.0  ## the version check; the download has no time limit
const NOTES_MAX_H: float = 320.0  ## px of patch notes shown before they scroll
const NOTES_SCREEN_SHARE: float = 0.45  ## ...or this share of the window's height, if smaller

var _own: Dictionary = {}
var _req: HTTPRequest
var _release: Dictionary = {}
var _asset: Dictionary = {}
var _panel: PanelContainer
var _title: Label
var _you_have: Label
var _scroll: ScrollContainer
var _body: Label
var _bar: ProgressBar
var _buttons: HBoxContainer
var _update_btn: Button
var _later_btn: Button


func _init() -> void:
	name = "Updater"
	layer = 70  # over every screen


func _ready() -> void:
	_own = BuildVersion.current()
	if _own.is_empty() or DisplayServer.get_name() == "headless":
		return
	for left: String in ["apply.cmd", "apply.sh"]:  # the last update's helper, done by now
		DirAccess.remove_absolute(ProjectSettings.globalize_path(WORK_DIR.path_join(left)))
	_req = HTTPRequest.new()
	_req.timeout = TIMEOUT_S
	add_child(_req)
	_req.request_completed.connect(_on_latest)
	if _req.request(releases_url(str(_own.get("tag", ""))), _headers()) != OK:
		_done()


## Whether the version check or a download is under way.
func checking() -> bool:
	return _req != null


func _headers() -> PackedStringArray:
	return PackedStringArray(["User-Agent: " + USER_AGENT, "Accept: application/vnd.github+json"])


# ---- Pure pieces (tested in update_check)

## Where a build at `own_tag` asks GitHub for its update: the latest live release, or the list of
## releases for the dev test client.
static func releases_url(own_tag: String) -> String:
	return LIST_URL if BuildVersion.is_dev(own_tag) else LATEST_URL


## The release to offer a build at `own_tag`, from GitHub's answer to releases_url (one release,
## or a list of them), or {}. The test client takes its newest dev build (a prerelease); the live
## client only a newer live release. Neither ever takes the other's builds or a draft.
static func pick_release(data: Variant, own_tag: String) -> Dictionary:
	if data is Dictionary:
		return data if wants_update(data, own_tag) else {}
	if not data is Array:
		return {}
	if not BuildVersion.is_dev(own_tag):
		return _pick_live(data, own_tag)
	var best: Dictionary = {}
	for r: Variant in data:
		var rel := r as Dictionary
		if rel == null or bool(rel.get("draft", false)) or not bool(rel.get("prerelease", false)):
			continue
		var tag: String = str(rel.get("tag_name", ""))
		if not BuildVersion.is_newer(tag, own_tag):
			continue
		if best.is_empty() or BuildVersion.is_newer(tag, str(best.get("tag_name", ""))):
			best = rel
	return best


static func _pick_live(list: Array, own_tag: String) -> Dictionary:
	var best: Dictionary = {}
	for r: Variant in list:
		var rel := r as Dictionary
		if rel != null and wants_update(rel, own_tag) and (best.is_empty() or BuildVersion.is_newer(str(rel.get("tag_name", "")), str(best.get("tag_name", "")))):
			best = rel
	return best


## Whether GitHub's latest release should be offered to a live build at `own_tag` (never a draft,
## a prerelease or a dev build).
static func wants_update(release: Dictionary, own_tag: String) -> bool:
	if bool(release.get("draft", false)) or bool(release.get("prerelease", false)):
		return false
	if BuildVersion.is_dev(str(release.get("tag_name", ""))) or BuildVersion.is_dev(own_tag):
		return false
	return BuildVersion.is_newer(str(release.get("tag_name", "")), own_tag)


## This platform's archive among the release's assets ({name, browser_download_url, size}), or
## {} if there is none, or it isn't served from this repo's releases.
static func pick_asset(release: Dictionary, os_name: String) -> Dictionary:
	var suffix: String = {"Windows": "-windows.zip", "Linux": "-linux.tar.gz"}.get(os_name, "")
	if suffix == "":
		return {}
	for a: Variant in release.get("assets", []):
		var asset := a as Dictionary
		if asset == null or not str(asset.get("name", "")).ends_with(suffix):
			continue
		var url: String = str(asset.get("browser_download_url", ""))
		if url.begins_with(DOWNLOAD_PREFIX + str(release.get("tag_name", "")) + "/"):
			return asset
	return {}


## The release's patch notes as the prompt shows them: whole, without Markdown bold marks.
static func notes_text(body: String) -> String:
	return body.replace("**", "").strip_edges()


## Unpacks `zip_path` into `out_dir`, dropping the archive's one top folder. "" or an error.
static func unzip_flat(zip_path: String, out_dir: String) -> String:
	var z := ZIPReader.new()
	if z.open(zip_path) != OK:
		return "can't open the download"
	DirAccess.make_dir_recursive_absolute(out_dir)
	for f: String in z.get_files():
		var cut: int = f.find("/")
		var rel: String = f.substr(cut + 1) if cut >= 0 else f
		if rel == "" or rel.ends_with("/"):
			continue
		if rel.contains(".."):
			z.close()
			return "a file in the download points outside its folder"
		var dest: String = out_dir.path_join(rel)
		DirAccess.make_dir_recursive_absolute(dest.get_base_dir())
		var w := FileAccess.open(dest, FileAccess.WRITE)
		if w == null:
			z.close()
			return "can't write %s" % rel
		w.store_buffer(z.read_file(f))
		w.close()
	z.close()
	return ""


## The script that finishes an update once the game (`pid`) has closed: copies `src` over `dest`,
## starts `exe` again and deletes `src`.
static func helper_script(os_name: String, pid: int, src: String, dest: String, exe: String) -> String:
	if os_name == "Windows":
		var s: String = src.replace("/", "\\")
		var d: String = dest.replace("/", "\\")
		return "\r\n".join([
			"@echo off",
			":wait",
			"tasklist /FI \"PID eq %d\" 2>nul | find \" %d \" >nul" % [pid, pid],
			"if not errorlevel 1 (",
			"  timeout /t 1 /nobreak >nul",
			"  goto wait",
			")",
			"robocopy \"%s\" \"%s\" /E /NFL /NDL /NJH /NJS /NP >nul" % [s, d],
			"start \"\" \"%s\\%s\"" % [d, exe],
			"rmdir /S /Q \"%s\"" % s,
			""])
	return "\n".join([
		"#!/bin/sh",
		"while kill -0 %d 2>/dev/null; do sleep 0.5; done" % pid,
		"cp -rf \"%s/.\" \"%s/\"" % [src, dest],
		"chmod +x \"%s/%s\"" % [dest, exe],
		"rm -rf \"%s\"" % src,
		"\"%s/%s\" >/dev/null 2>&1 &" % [dest, exe],
		""])


# ---- The check and the prompt

func _on_latest(result: int, code: int, _headers_in: PackedStringArray, body: PackedByteArray) -> void:
	if result != HTTPRequest.RESULT_SUCCESS or code != 200:
		_done()
		return
	var data: Variant = JSON.parse_string(body.get_string_from_utf8())
	var pick: Dictionary = pick_release(data, str(_own.get("tag", "")))
	if pick.is_empty():
		_done()
		return
	_release = pick
	_asset = pick_asset(_release, OS.get_name())
	_show_prompt()
	if "--update-accept" in OS.get_cmdline_user_args():
		_on_update()


func _show_prompt() -> void:
	_panel = PanelContainer.new()
	var bg := StyleBoxFlat.new()
	bg.bg_color = GameTheme.PANEL
	bg.border_color = GameTheme.LINE
	bg.set_border_width_all(1)
	bg.set_corner_radius_all(GameTheme.RADIUS)
	bg.set_content_margin_all(20)
	_panel.add_theme_stylebox_override(&"panel", bg)
	_panel.set_anchors_preset(Control.PRESET_CENTER)
	_panel.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_panel.grow_vertical = Control.GROW_DIRECTION_BOTH
	_panel.custom_minimum_size.x = 480
	add_child(_panel)
	var box := VBoxContainer.new()
	box.add_theme_constant_override(&"separation", 10)
	_panel.add_child(box)
	_title = Label.new()
	_title.theme_type_variation = &"HeaderLabel"
	_title.text = "Update available: %s" % _release.get("tag_name", "")
	box.add_child(_title)
	_you_have = Label.new()
	_you_have.text = "You have %s." % _own.get("tag", "")
	box.add_child(_you_have)
	# The notes scroll once they outgrow the box, so long patch notes are shown whole.
	_scroll = ScrollContainer.new()
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.custom_minimum_size.x = 440
	box.add_child(_scroll)
	_body = Label.new()
	_body.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_body.text = notes_text(str(_release.get("body", "")))
	_scroll.add_child(_body)
	_body.resized.connect(_fit_notes)
	_bar = ProgressBar.new()
	_bar.custom_minimum_size.y = 10
	_bar.show_percentage = false
	_bar.visible = false
	box.add_child(_bar)
	_buttons = HBoxContainer.new()
	_buttons.alignment = BoxContainer.ALIGNMENT_END
	_buttons.add_theme_constant_override(&"separation", 10)
	box.add_child(_buttons)
	_later_btn = Button.new()
	_later_btn.text = "Later"
	_later_btn.custom_minimum_size.x = 120
	_later_btn.pressed.connect(_done)
	_buttons.add_child(_later_btn)
	_update_btn = Button.new()
	_update_btn.text = "Update now" if _can_install() else "Open download page"
	_update_btn.custom_minimum_size.x = 160
	_update_btn.pressed.connect(_on_update)
	_buttons.add_child(_update_btn)
	_update_btn.grab_focus.call_deferred()


## The notes box is as tall as its text, up to NOTES_MAX_H (less on a short window), then scrolls.
func _fit_notes() -> void:
	var cap: float = minf(NOTES_MAX_H, get_viewport().get_visible_rect().size.y * NOTES_SCREEN_SHARE)
	var want: float = minf(_body.get_combined_minimum_size().y, cap)
	if not is_equal_approx(_scroll.custom_minimum_size.y, want):
		_scroll.custom_minimum_size.y = want


## Shows a progress or error line in place of the notes.
func _status(message: String) -> void:
	_body.text = message
	_you_have.visible = false
	_scroll.scroll_vertical = 0


## An update can install itself if this platform has a build and the game's folder is writable.
func _can_install() -> bool:
	if _asset.is_empty():
		return false
	var probe: String = BuildVersion.install_dir().path_join(".update_probe")
	var f := FileAccess.open(probe, FileAccess.WRITE)
	if f == null:
		return false
	f.close()
	DirAccess.remove_absolute(probe)
	return true


func _on_update() -> void:
	if not _can_install():
		OS.shell_open(str(_release.get("html_url", "https://github.com/" + REPO + "/releases/latest")))
		_done()
		return
	_update_btn.disabled = true
	_later_btn.disabled = true
	_bar.visible = true
	_status("Downloading %s..." % _release.get("tag_name", ""))
	DirAccess.make_dir_recursive_absolute(WORK_DIR)
	_req.queue_free()
	_req = HTTPRequest.new()
	_req.download_file = WORK_DIR.path_join(str(_asset.get("name", "update")))
	add_child(_req)
	_req.request_completed.connect(_on_downloaded)
	if _req.request(str(_asset.get("browser_download_url", "")), PackedStringArray(["User-Agent: " + USER_AGENT])) != OK:
		_fail("The download couldn't start.")


func _process(_delta: float) -> void:
	if _bar != null and _bar.visible and _req != null:
		var total: int = _req.get_body_size()
		if total <= 0:
			total = int(_asset.get("size", 0))
		if total > 0:
			_bar.value = 100.0 * float(_req.get_downloaded_bytes()) / float(total)


func _on_downloaded(result: int, code: int, _h: PackedStringArray, _b: PackedByteArray) -> void:
	if result != HTTPRequest.RESULT_SUCCESS or code != 200:
		_fail("The download failed (%s). Try again next launch." % (code if code != 0 else result))
		return
	_status("Installing...")
	var archive: String = ProjectSettings.globalize_path(_req.download_file)
	var src: String = ProjectSettings.globalize_path(WORK_DIR.path_join("new"))
	_remove_tree(src)
	var err: String = ""
	if OS.get_name() == "Windows":
		err = unzip_flat(archive, src)
	else:
		DirAccess.make_dir_recursive_absolute(src)
		if OS.execute("tar", ["-xzf", archive, "-C", src, "--strip-components=1"]) != 0:
			err = "can't unpack the download"
	DirAccess.remove_absolute(archive)
	if err == "" and BuildVersion.read(src).is_empty():
		err = "the download has no version.txt"
	if err != "":
		_fail("The update couldn't be installed: %s." % err)
		return
	var exe: String = OS.get_executable_path().get_file()
	var script: String = helper_script(OS.get_name(), OS.get_process_id(), src, BuildVersion.install_dir(), exe)
	var script_path: String = ProjectSettings.globalize_path(WORK_DIR.path_join("apply.cmd" if OS.get_name() == "Windows" else "apply.sh"))
	var f := FileAccess.open(script_path, FileAccess.WRITE)
	if f == null:
		_fail("The update couldn't be installed: can't write its helper.")
		return
	f.store_string(script)
	f.close()
	var pid: int = OS.create_process("cmd.exe", ["/c", script_path]) if OS.get_name() == "Windows" else OS.create_process("sh", [script_path])
	if pid <= 0:
		_fail("The update couldn't be installed: its helper didn't start.")
		return
	_status("Restarting...")
	await get_tree().create_timer(0.3).timeout
	get_tree().quit()


func _fail(message: String) -> void:
	_status(message)
	_bar.visible = false
	_update_btn.visible = false
	_later_btn.disabled = false
	_later_btn.text = "Close"
	if _req != null:
		_req.queue_free()
		_req = null


func _done() -> void:
	if _req != null:
		_req.cancel_request()
		_req.queue_free()
		_req = null
	if _panel != null:
		_panel.queue_free()
		_panel = null


static func _remove_tree(path: String) -> void:
	if not DirAccess.dir_exists_absolute(path):
		return
	var d := DirAccess.open(path)
	for f: String in d.get_files():
		d.remove(f)
	for sub: String in d.get_directories():
		_remove_tree(path.path_join(sub))
	DirAccess.remove_absolute(path)
