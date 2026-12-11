class_name NewsFeed
extends Node
## The main menu's news (docs/decisions/2026-12-11-training-lobby-news.md): the patch notes of the latest
## published releases, and what is coming next (docs/release-notes/unreleased.md on main), both from
## GitHub, asked for once per launch. Until they arrive, and with no internet, the notes packed with
## the build (tools/release.sh packs docs/release-notes). Headless copies never ask.

signal changed

const RELEASES_URL: String = "https://api.github.com/repos/" + Updater.REPO + "/releases?per_page=20"
const NEXT_URL: String = "https://raw.githubusercontent.com/" + Updater.REPO + "/main/docs/release-notes/unreleased.md"
const NOTES_DIR: String = "res://docs/release-notes"
const UNRELEASED: String = "unreleased.md"
const TIMEOUT_S: float = 10.0
const MAX_RELEASES: int = 5
const MAX_CHARS: int = 20000  ## of one release's notes: longer is cut

## Kept for the whole run, so coming back to the menu asks nothing again.
static var _online_notes: Array[Dictionary] = []
static var _online_next: String = ""
static var _asked: bool = false

var _packed_notes: Array[Dictionary] = []
var _packed_next: String = ""


func _init() -> void:
	name = &"NewsFeed"


func _ready() -> void:
	var own: String = str(BuildVersion.current().get("tag", ""))
	var packed: Dictionary = packed_news(NOTES_DIR, own)
	_packed_notes.assign(packed.notes)
	_packed_next = packed.next
	if _asked or DisplayServer.get_name() == "headless":
		return
	_asked = true
	_ask(RELEASES_URL, func(text: String) -> void: _online_notes = releases(JSON.parse_string(text)))
	_ask(NEXT_URL, func(text: String) -> void: _online_next = text.left(MAX_CHARS))


## The latest releases' notes, newest first: [{"tag": String, "body": String}].
func notes() -> Array[Dictionary]:
	return _online_notes if not _online_notes.is_empty() else _packed_notes


## What is coming in the next release ("" when nothing is known).
func next() -> String:
	return _online_next if _online_next != "" else _packed_next


func _ask(url: String, take: Callable) -> void:
	var req := HTTPRequest.new()
	req.timeout = TIMEOUT_S
	add_child(req)
	req.request_completed.connect(func(result: int, code: int, _h: PackedStringArray, body: PackedByteArray) -> void:
		req.queue_free()
		if result == HTTPRequest.RESULT_SUCCESS and code == 200:
			take.call(body.get_string_from_utf8())
			changed.emit())
	if req.request(url, PackedStringArray(["User-Agent: " + Updater.USER_AGENT])) != OK:
		req.queue_free()


# ---- Pure pieces (tested in news_check)

## GitHub's list of releases as notes(): published live ones only (no drafts, no dev builds).
static func releases(data: Variant) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	if not data is Array:
		return out
	for r: Variant in data:
		if not r is Dictionary or r.get("draft", false) == true or r.get("prerelease", false) == true:
			continue
		var tag: String = str(r.get("tag_name", ""))
		if BuildVersion.parse(tag).is_empty() or BuildVersion.is_dev(tag):
			continue
		out.append({"tag": tag, "body": str(r.get("body", "")).left(MAX_CHARS)})
	return _newest(out)


## The notes in `dir`, as {"notes": notes(), "next": String}. A build is made from the commit whose
## unreleased.md is that release's own notes, so in build `own_tag` they are its patch notes; with no
## tag (the editor) they are what comes next.
static func packed_news(dir: String, own_tag: String) -> Dictionary:
	var out: Array[Dictionary] = []
	for f: String in DirAccess.get_files_at(dir):
		var tag: String = f.trim_suffix(".md")
		if f.ends_with(".md") and not BuildVersion.parse(tag).is_empty():
			out.append({"tag": tag, "body": FileAccess.get_file_as_string(dir.path_join(f))})
	var unreleased: String = FileAccess.get_file_as_string(dir.path_join(UNRELEASED)) if FileAccess.file_exists(dir.path_join(UNRELEASED)) else ""
	if own_tag == "" or BuildVersion.is_dev(own_tag):
		return {"notes": _newest(out), "next": unreleased}
	if unreleased.contains("- ") and not out.any(func(n: Dictionary) -> bool: return n.tag == own_tag):
		out.append({"tag": own_tag, "body": unreleased})
	return {"notes": _newest(out), "next": ""}


static func _newest(list: Array[Dictionary]) -> Array[Dictionary]:
	list.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return BuildVersion.is_newer(a.tag, b.tag))
	return list.slice(0, MAX_RELEASES)


## Notes as lines to show: [[is a heading, text]]. "**New**" is a heading, "- x" a line; sections
## with nothing under them are left out, and other Markdown bold marks are dropped.
static func lines(body: String) -> Array[Array]:
	var out: Array[Array] = []
	for raw: String in body.split("\n"):
		var l: String = raw.strip_edges()
		if l == "":
			continue
		var heading: bool = l.begins_with("**") and l.ends_with("**")
		if heading and not out.is_empty() and out[-1][0]:
			out.pop_back()
		out.append([heading, l.replace("**", "").trim_prefix("- ").strip_edges()])
	if not out.is_empty() and out[-1][0]:
		out.pop_back()
	return out


## "v2026.12.09.2" as a player reads it: "December 9, 2026" ("" for anything else).
static func date_of(tag: String) -> String:
	const MONTHS: PackedStringArray = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
	var v: Array[int] = BuildVersion.parse(tag)
	if v.is_empty() or v[1] < 1 or v[1] > 12:
		return ""
	return "%s %d, %d" % [MONTHS[v[1] - 1], v[2], v[0]]
