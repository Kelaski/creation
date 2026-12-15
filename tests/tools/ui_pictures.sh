#!/usr/bin/env bash
# Pictures of the HUD and menus at 1080p, compared with the ones last approved, so a change nobody
# meant to make shows up. Needs a real GPU and a window (it runs on the hidden desktop), so it runs on
# the PC, not in CI.
#   tests/tools/ui_pictures.sh check [part of a name]    # take them and compare; exits 1 on a change
#   tests/tools/ui_pictures.sh approve [part of a name]  # the pictures last taken become the approved ones
# New pictures and <name>.diff.png (what moved, in red) land in .superpowers/ui_pictures/new.
# The approved ones are in .superpowers/ui_pictures/approved of the MAIN folder, shared by every worktree
# and never committed: text and edges are drawn a little differently on another graphics card.
set -u
cd "$(dirname "$0")/../.." || exit 2
MAIN=$(cd "$(git rev-parse --git-common-dir)/.." && pwd) || exit 2
HERE=$PWD
if command -v cygpath > /dev/null; then
	MAIN=$(cygpath -m "$MAIN")
	HERE=$(cygpath -m "$HERE")
fi
REF=$MAIN/.superpowers/ui_pictures/approved
NEW=$HERE/.superpowers/ui_pictures/new
ONLY=${2:-}
case "${1:-}" in
	check)
		mkdir -p "$REF" "$NEW"
		rm -f "${NEW:?}"/*.png
		out=$(tools/run_background.sh res://tests/tools/ui_pictures.tscn --fixed-fps 60 -- "--out=$NEW" "--ref=$REF" "--only=$ONLY" 2>&1)
		echo "$out" | grep -E "^(NEW|CHANGED|MISSING|RESULT)|SCRIPT ERROR"
		if echo "$out" | grep -q "SCRIPT ERROR" || ! echo "$out" | grep -q "^RESULT"; then
			echo "FAIL: the pictures weren't all taken"
			exit 2
		fi
		echo "$out" | grep -q "^RESULT: SAME"
		;;
	approve)
		mkdir -p "$REF"
		n=0
		for f in "$NEW"/*"$ONLY"*.png; do
			[ -f "$f" ] || continue
			case "$f" in *.diff.png) continue ;; esac
			cp "$f" "$REF/" && n=$((n + 1))
		done
		[ $n -gt 0 ] || { echo "nothing to approve: run check first"; exit 1; }
		echo "approved $n pictures"
		;;
	*)
		grep '^#   ' "$0" | cut -c5-
		exit 2
		;;
esac
