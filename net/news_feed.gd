class_name NewsFeed
extends Node
## The main menu's news (docs/decisions/2026-12-11-training-lobby-news.md): the patch notes of the latest
## published releases, and what is coming next (the "Release notes" sections of the PRs merged to main
## since the last one), both from GitHub, asked for once per launch. Until they arrive, and with no
## internet, the notes packed with the build (tools/release.sh packs docs/release-notes). Headless
## copies never ask.

signal changed

const RELEASES_URL: String = "https://api.github.com/repos/" + Updater.REPO + "/releases?per_page=20"
## The PRs merged to main after a time (%s).
const MERGED_URL: String = "https://api.github.com/search/issues?per_page=50&q=is:pr+is:merged+base:main+repo:" + Updater.REPO + "+merged:%%3E%s"
const NOTES_HEADING: String = "## release notes"
const SECTIONS: Array[String] = ["New", "Changed", "Fixed"]
const SAME_MERGE_S: float = 60.0  ## a release's own last merge can read a moment later than its commit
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
	_ask(RELEASES_URL, _on_releases)


## The latest releases' notes, newest first: [{"tag": String, "body": String}].
func notes() -> Array[Dictionary]:
	return _online_notes if not _online_notes.is_empty() else _packed_notes


## What is coming in the next release ("" when nothing is known).
func next() -> String:
	return _online_next if _online_next != "" else _packed_next


func _on_releases(text: String) -> void:
	var data: Variant = JSON.parse_string(text)
	_online_notes = releases(data)
	var since: String = last_commit_time(data)
	if since != "":
		_ask(MERGED_URL % since.uri_encode(), func(merged: String) -> void: _online_next = merged_notes(JSON.parse_string(merged), since))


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


## When the newest live release's commit was made ("2026-12-10T05:52:01Z"), "" if unknown.
static func last_commit_time(data: Variant) -> String:
	var live: Array[Dictionary] = releases(data)
	if live.is_empty():
		return ""
	for r: Variant in data:
		if r is Dictionary and r.get("tag_name") == live[0].tag:
			return str(r.get("created_at", ""))
	return ""


## GitHub's search answer (merged PRs) as one set of notes: every line of their "## Release notes"
## sections merged after `since`, the newest PR first under New, Changed and Fixed.
static func merged_notes(data: Variant, since: String) -> String:
	if not data is Dictionary or not data.get("items") is Array:
		return ""
	var prs: Array[Dictionary] = []
	for i: Variant in data["items"]:
		if not i is Dictionary or not i.get("pull_request") is Dictionary or not i.get("body") is String:
			continue
		var at: float = _unix(str(i["pull_request"].get("merged_at", "")))
		if at > _unix(since) + SAME_MERGE_S:
			prs.append({"at": at, "body": i["body"]})
	prs.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.at > b.at)
	var by_section: Dictionary[String, PackedStringArray] = {}
	for p: Dictionary in prs:
		var inside: bool = false
		var section: String = ""
		for raw: String in (p.body as String).split("\n"):
			var l: String = raw.strip_edges()
			if l.begins_with("## "):
				inside = l.to_lower() == NOTES_HEADING
			elif inside and l.begins_with("**") and l.ends_with("**"):
				section = l.replace("**", "").strip_edges()
			elif inside and l.begins_with("- ") and section in SECTIONS:
				var list: PackedStringArray = by_section.get(section, PackedStringArray())
				list.append(l)
				by_section[section] = list
	var out: PackedStringArray = PackedStringArray()
	for s: String in SECTIONS:
		if by_section.has(s):
			out.append("**%s**" % s)
			out.append_array(by_section[s])
	return "\n".join(out).left(MAX_CHARS)


static func _unix(time: String) -> float:
	return float(Time.get_unix_time_from_datetime_string(time.trim_suffix("Z"))) if time != "" else 0.0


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
