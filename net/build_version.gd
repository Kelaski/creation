class_name BuildVersion
extends RefCounted
## Which release this build is: the `version.txt` tools/release.sh puts beside the game (its tag,
## e.g. v2026.12.04.2, then its commit). The editor and the checks have none: a "dev build".
## Also GameVersion, which gates joining and is this tag
## (docs/decisions/2026-12-03-releases.md).

const FILE: String = "version.txt"
## Tags of the dev test channel start with this: dev-v2026.12.10.1 (docs/decisions/2026-12-09-dev-channel.md).
const DEV_PREFIX: String = "dev-"


## Whether `tag` is a build of the dev test channel (a GitHub prerelease), not a live release.
static func is_dev(tag: String) -> bool:
	return tag.begins_with(DEV_PREFIX + "v")


## A release tag as numbers: "v2026.12.04.2" (or the dev build "dev-v2026.12.04.2") ->
## [2026, 12, 4, 2]; anything else -> [].
static func parse(tag: String) -> Array[int]:
	var out: Array[int] = []
	if is_dev(tag):
		tag = tag.substr(DEV_PREFIX.length())
	if not tag.begins_with("v"):
		return out
	var parts: PackedStringArray = tag.substr(1).split(".")
	if parts.size() != 4:
		return out
	for p: String in parts:
		if not p.is_valid_int():
			return [] as Array[int]
		out.append(p.to_int())
	return out


## Whether release `a` came after release `b` (false if either isn't a release tag, or one is a
## dev build and the other live: the two channels never replace each other).
static func is_newer(a: String, b: String) -> bool:
	if is_dev(a) != is_dev(b):
		return false
	var x: Array[int] = parse(a)
	var y: Array[int] = parse(b)
	if x.is_empty() or y.is_empty():
		return false
	for i: int in x.size():
		if x[i] != y[i]:
			return x[i] > y[i]
	return false


## {tag, commit} from the version.txt in `dir`, or {} without one.
static func read(dir: String) -> Dictionary:
	var path: String = dir.path_join(FILE)
	if not FileAccess.file_exists(path):
		return {}
	var lines: PackedStringArray = FileAccess.get_file_as_string(path).strip_edges().split("\n")
	var tag: String = lines[0].strip_edges() if lines.size() > 0 else ""
	if parse(tag).is_empty():
		return {}
	return {"tag": tag, "commit": lines[1].strip_edges() if lines.size() > 1 else ""}


## The folder the game runs from (where an update goes).
static func install_dir() -> String:
	return OS.get_executable_path().get_base_dir()


## This build's {tag, commit}; {} in the editor and anywhere without a version.txt.
static func current() -> Dictionary:
	if OS.has_feature("editor"):
		return {}
	return read(install_dir())


static func label_text(v: Dictionary) -> String:
	var tag: String = str(v.get("tag", ""))
	if is_dev(tag):
		return "DEV " + tag.substr(DEV_PREFIX.length())
	return tag if not v.is_empty() else "dev build"
