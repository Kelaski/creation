extends Node
## The main menu's news (docs/decisions/2026-12-11-training-lobby-news.md): which releases count, the
## notes packed with a build, how they are laid out, and the window's two tabs. Nothing goes online.
##   tests/tools/run_headless.sh news_check

const DIR: String = "user://news_check"

var _failed: int = 0


func _ready() -> void:
	_releases()
	_merged()
	_packed()
	_lines()
	await _panel()
	for f: String in DirAccess.get_files_at(DIR):
		DirAccess.remove_absolute(DIR.path_join(f))
	DirAccess.remove_absolute(DIR)
	print("TEST PASS" if _failed == 0 else "TEST FAIL (%d)" % _failed)
	get_tree().quit(0 if _failed == 0 else 1)


func _releases() -> void:
	var got: Array[Dictionary] = NewsFeed.releases([
		{"tag_name": "v2026.12.05.1", "body": "old"},
		{"tag_name": "dev-v2026.12.10.1", "body": "dev", "prerelease": true},
		{"tag_name": "v2026.12.11.1", "body": "draft", "draft": true},
		{"tag_name": "v2026.12.09.2", "body": "new"}, {"tag_name": "junk"}, "nonsense"])
	_check(got.size() == 2 and got[0].tag == "v2026.12.09.2" and got[1].tag == "v2026.12.05.1", "published live releases only, newest first (%s)" % [got])
	_check(NewsFeed.releases({"message": "API rate limit exceeded"}).is_empty() and NewsFeed.releases(null).is_empty(), "an error answer gives no releases")
	_check(NewsFeed.date_of("v2026.12.09.2") == "December 9, 2026" and NewsFeed.date_of("junk") == "", "a tag reads as a date (%s)" % NewsFeed.date_of("v2026.12.09.2"))


## Coming next: the Release notes sections of the PRs merged since the last live release.
func _merged() -> void:
	var rel: Array = [{"tag_name": "dev-v2026.12.10.1", "prerelease": true, "created_at": "2026-12-10T20:00:00Z"},
		{"tag_name": "v2026.12.05.1", "created_at": "2026-12-05T05:00:00Z"}, {"tag_name": "v2026.12.09.2", "created_at": "2026-12-10T05:52:01Z"}]
	_check(NewsFeed.last_commit_time(rel) == "2026-12-10T05:52:01Z" and NewsFeed.last_commit_time(null) == "", "counts from the newest live release's commit (%s)" % NewsFeed.last_commit_time(rel))
	var answer: Dictionary = {"items": [
		_pr("2026-12-10T05:52:02Z", "## Release notes\n**New**\n- Shipped already."),
		_pr("2026-12-11T01:00:00Z", "## Summary\r\n- Internal.\r\n\r\n## Release notes\r\n**New**\r\n- Training.\r\n\r\n**Fixed**\r\n- A bug.\r\n\r\n## Testing\r\n- Checks."),
		_pr("2026-12-11T03:00:00Z", "## Release notes\n**New**\n- Bots.\n- A robot."),
		_pr("2026-12-11T02:00:00Z", "## Summary\n- No notes here."),
		_pr("2026-12-11T02:00:00Z", "## Release notes\nNone, internal only."), {"body": null}, "nonsense"]}
	var got: Array[Array] = NewsFeed.lines(NewsFeed.merged_notes(answer, "2026-12-10T05:52:01Z"))
	_check(got == [[true, "New"], [false, "Bots."], [false, "A robot."], [false, "Training."], [true, "Fixed"], [false, "A bug."]], "merged PRs' notes, newest first under one set of headings (%s)" % [got])
	_check(NewsFeed.merged_notes({"message": "rate limit"}, "2026-12-10T05:52:01Z") == "" and NewsFeed.merged_notes(null, "") == "", "an error answer gives nothing")


func _pr(merged_at: String, body: String) -> Dictionary:
	return {"body": body, "pull_request": {"merged_at": merged_at}}


func _packed() -> void:
	DirAccess.make_dir_recursive_absolute(DIR)
	_write("v2026.12.05.1.md", "**New**\n- Old thing.")
	_write("unreleased.md", "**New**\n- Fresh thing.")
	_write("README.md", "not notes")
	var editor: Dictionary = NewsFeed.packed_news(DIR, "")
	_check(editor.notes.size() == 1 and (editor.next as String).contains("Fresh"), "the editor: unreleased notes are what comes next (%s)" % [editor])
	var build: Dictionary = NewsFeed.packed_news(DIR, "v2026.12.11.1")
	_check(build.notes.size() == 2 and build.notes[0].tag == "v2026.12.11.1" and (build.notes[0].body as String).contains("Fresh") and build.next == "", "a build: they are its own patch notes (%s)" % [build])
	_check(NewsFeed.packed_news("user://no_such_folder", "v2026.12.11.1").notes.is_empty(), "no packed notes: nothing, and no error")


func _lines() -> void:
	var got: Array[Array] = NewsFeed.lines("**New**\n\n**Changed**\n- One **bold** word.\n- Two.\n\n**Fixed**\n")
	_check(got == [[true, "Changed"], [false, "One bold word."], [false, "Two."]], "headings and lines, no empty sections (%s)" % [got])


func _panel() -> void:
	var feed := NewsFeed.new()
	var panel := NewsPanel.new()
	panel.feed = feed
	add_child(panel)
	await get_tree().process_frame
	feed._packed_notes.assign([{"tag": "v2026.12.09.2", "body": "**New**\n- Robots."}])
	feed._packed_next = "**New**\n- Training."
	feed.changed.emit()
	_check(panel.texts() == PackedStringArray(["December 9, 2026", "NEW", "• Robots."]), "opens on the patch notes (%s)" % [panel.texts()])
	panel.next_tab().button_pressed = true
	panel.next_tab().pressed.emit()
	_check(panel.texts() == PackedStringArray(["NEW", "• Training."]), "Coming next shows the unreleased notes (%s)" % [panel.texts()])
	feed._packed_next = ""
	feed.changed.emit()
	_check(panel.texts() == PackedStringArray([NewsPanel.NO_NEXT]), "nothing known: it says so")
	var menu := (load("res://ui/main/main_menu.tscn") as PackedScene).instantiate() as MainMenu
	add_child(menu)
	await get_tree().process_frame
	var on_menu := menu.get_node_or_null(^"NewsPanel") as NewsPanel
	_check(on_menu != null, "the main menu has the news window")
	if on_menu != null:
		var view: Rect2 = get_viewport().get_visible_rect()
		var r: Rect2 = on_menu.get_global_rect()
		_check(view.encloses(r) and r.end.x > view.size.x - 60.0 and r.position.y < 60.0, "in the top right corner, on screen (%s of %s)" % [r, view.size])
		_check(not r.intersects((menu.get_node(^"Column") as Control).get_global_rect()), "clear of the menu's list")


func _write(file: String, text: String) -> void:
	var f := FileAccess.open(DIR.path_join(file), FileAccess.WRITE)
	f.store_string(text)
	f.close()


func _check(ok: bool, what: String) -> void:
	if not ok or OS.has_environment("CHECK_VERBOSE"):
		print("%s %s" % ["PASS" if ok else "FAIL", what])
	if not ok:
		_failed += 1
