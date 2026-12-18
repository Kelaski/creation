#!/usr/bin/env bash
# Every script and shader in git needs its .uid file in git too. Without it, each PC's Godot makes up
# its own untracked one, and when a later commit adds the file, git refuses to update main there.
#   bash tests/tools/uid_check.sh
set -u
cd "$(dirname "$0")/../.."
files=$(git ls-files)
missing=$(LC_ALL=C comm -23 \
	<(grep -E '\.(gd|gdshader|gdshaderinc)$' <<< "$files" | sed 's/$/.uid/' | LC_ALL=C sort) \
	<(grep -E '\.uid$' <<< "$files" | LC_ALL=C sort) )
[ -z "$missing" ] && { echo "uid_check: passed"; exit 0; }
echo "FAIL these .uid files are not in git. Open the project in Godot once so it makes them, then git add them:"
echo "$missing"
exit 1
