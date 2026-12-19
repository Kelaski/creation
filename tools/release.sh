#!/usr/bin/env bash
# Builds and publishes a release: a Windows and a Linux build of one commit, attached to a GitHub
# Release under a numbered date tag: v2026.12.03.1, then v2026.12.03.2, .3 ... the same day.
# Each archive also carries version.txt (tag and commit) so a downloaded build says which it is.
#
#   tools/release.sh notes [ref]          the unreleased patch notes and the commits since the last release
#   tools/release.sh build [ref]          export + package + check both builds, publish nothing
#   tools/release.sh publish [notes.md] [ref]
#                                         build, then create the tag and the GitHub Release
#
# Patch notes come from docs/release-notes/unreleased.md as it is in the released commit (or the
# notes.md given). After publishing, the notes are kept as docs/release-notes/<tag>.md and
# unreleased.md starts over, in one commit pushed to main if main is still the released commit.
#
# ref defaults to origin/main. The build runs in a separate git worktree of that commit
# (~/.cache/creation-release/worktree, kept between runs so only changed assets re-import), never
# in the editor's project folder. The export presets are this checkout's export_presets.cfg (local
# build settings, like the export templates). Archives land in build/releases/<tag>/, named
# creation-auto-update-windows.zip / -linux.tar.gz (no version: the game updates itself in place).
# Nothing here runs on push or merge: a release happens only when this is run.
#
# The dev test channel (docs/decisions/2026-12-09-dev-channel.md): the `dev` branch is rebuilt by
# tools/dev_branch.sh as main plus the open PRs labeled "on-dev"; its builds are GitHub prereleases
# tagged dev-v2026.12.10.1 (own counter), packed as creation-dev-windows.zip / -linux.tar.gz with an
# override.cfg that renames the game "<name> DEV" (own window title and user data). Only the test
# client updates to them.
#
#   tools/release.sh dev-notes            the PRs on dev, and its commits since the last dev build
#   tools/release.sh dev-build            export + package + check a dev build of origin/dev (tag dev-v<today>.0)
#   tools/release.sh dev-publish <notes.md> [--anyway]
#                                         rebuild dev, wait for its GitHub checks, build it, then
#                                         create the dev tag and prerelease. Failed checks stop it
#                                         unless --anyway (only when the user says "publish anyway").
#
# Dev patch notes are written from dev-notes for each dev build; unreleased.md is left alone.
set -euo pipefail
cd "$(dirname "$0")/.."
REPO=$(pwd)
WIN_GODOT=$HOME/Downloads/Godot_v4.8-stable_win64.exe/Godot_v4.8-stable_win64.exe
[ -x "$WIN_GODOT" ] && GODOT="${GODOT:-$WIN_GODOT}" || GODOT="${GODOT:-$(command -v godot4 || command -v godot)}"
PY=""  # the first Python that runs (on Windows `python3` can be the Microsoft Store stub)
for c in python3 python py; do command -v "$c" >/dev/null && "$c" -c "" 2>/dev/null && { PY=$c; break; }; done
CACHE=${CREATION_RELEASE_CACHE:-$HOME/.cache/creation-release}
WT=$CACHE/worktree
ENGINE=${CREATION_ENGINE:-$CACHE/engine-4.8}  # our patched export templates (tools/engine/build.sh)
TAG_GLOB='v[0-9][0-9][0-9][0-9].[0-9][0-9].[0-9][0-9]*'
DEV_TAG_GLOB="dev-$TAG_GLOB"
DEV_BRANCH=dev
DEV_REF=origin/$DEV_BRANCH
CHECKS=headless-checks.yml
DEV_SUFFIX=" DEV"  # net/dev_channel.gd NAME_SUFFIX
NOTES_DIR=docs/release-notes
UNRELEASED=$NOTES_DIR/unreleased.md
NOTES_TEMPLATE='**New**

**Changed**

**Fixed**
'

die() { echo "release: $*" >&2; exit 1; }

last_tag() { git describe --tags --abbrev=0 --match "$TAG_GLOB" "$1" 2>/dev/null || true; }

# next_tag [prefix]: the next free tag today, e.g. v2026.12.10.2 or (prefix dev-) dev-v2026.12.10.1.
next_tag() {
	local base n
	base="${1:-}v$(date +%Y.%m.%d)"
	git fetch -q --tags origin || true
	n=1
	while git rev-parse -q --verify "refs/tags/$base.$n" >/dev/null; do n=$((n + 1)); done
	echo "$base.$n"
}

# clean_notes < notes.md: drop blank lines and sections with no lines under them.
clean_notes() {
	awk '
		/^\*\*.*\*\*[[:space:]]*$/ { head = $0; next }
		/^[[:space:]]*$/ { next }
		{ if (head != "") { if (out) print ""; print head; head = "" } print; out = 1 }
	'
}

cmd_notes() {
	local ref=${1:-origin/main} prev
	git fetch -q origin
	echo "# $UNRELEASED on $ref"
	git show "$ref:$UNRELEASED" 2>/dev/null | clean_notes || echo "(none)"
	echo
	prev=$(last_tag "$ref")
	if [ -n "$prev" ]; then
		echo "# commits since $prev"
		git log --no-merges --format='- %s' "$prev..$ref"
	else
		echo "# no release yet: every commit on $ref"
		git log --no-merges --format='- %s' "$ref"
	fi
}

# The Windows build draws on its own thread, in our build of Godot 4.8: the official one can freeze for good
# that way (docs/decisions/2026-12-18-godot-4-8-render-thread.md). Set only in the build worktree, so every
# editor stays the official one. Without the template: the official engine, drawing on the main thread.
use_patched_engine() {
	local template=$ENGINE/windows_release_x86_64.exe
	if [ ! -f "$template" ]; then
		echo "== no $template: official engine, no separate render thread"
		return
	fi
	command -v cygpath >/dev/null && template=$(cygpath -m "$template")
	awk -v t="$template" '
		/^name=/ { windows = ($0 ~ /"Windows Desktop"/) }
		windows && /^custom_template\/release=/ { print "custom_template/release=\"" t "\""; next }
		{ print }
	' "$WT/export_presets.cfg" >"$WT/export_presets.tmp" && mv "$WT/export_presets.tmp" "$WT/export_presets.cfg"
	grep -qF "custom_template/release=\"$template\"" "$WT/export_presets.cfg" || die "could not set the Windows export template"
	sed -i 's|^\[rendering\]\r\{0,1\}$|[rendering]\n\ndriver/threads/thread_model.windows=2|' "$WT/project.godot"
	grep -q '^driver/threads/thread_model.windows=2' "$WT/project.godot" || die "could not turn the render thread on"
	echo "== Windows: our Godot 4.8 build, drawing on its own thread"
}

# build <ref> <tag>: export both presets of <ref> and package them into build/releases/<tag>/.
cmd_build() {
	local ref=${1:-origin/main} tag=${2:-} sha out stage
	[ -n "$GODOT" ] || die "no Godot 4.8 found; set GODOT"
	[ -f "$REPO/export_presets.cfg" ] || die "export_presets.cfg missing"
	grep -q '^name="Windows Desktop"' "$REPO/export_presets.cfg" || die "no \"Windows Desktop\" preset"
	grep -q '^name="Linux"' "$REPO/export_presets.cfg" || die "no \"Linux\" preset"
	git fetch -q origin
	sha=$(git rev-parse --verify "$ref^{commit}") || die "unknown ref $ref"
	[ -n "$tag" ] || tag="build-$(git rev-parse --short "$sha")"
	echo "== $tag: $(git log -1 --format='%h %s' "$sha")"

	mkdir -p "$CACHE"
	if [ -d "$WT/.git" ] || [ -f "$WT/.git" ]; then
		git -C "$WT" checkout -q --detach "$sha"
		git -C "$WT" reset -q --hard "$sha"
		git -C "$WT" clean -qfdx -e .godot/
	else
		git worktree prune
		git worktree add -q --detach "$WT" "$sha"
	fi
	cp "$REPO/export_presets.cfg" "$WT/export_presets.cfg"
	# The main menu's news falls back to the notes in the build (net/news_feed.gd); .md files are only
	# exported when named.
	sed -i 's|^include_filter=""|include_filter="docs/release-notes/*.md"|' "$WT/export_presets.cfg"

	"$REPO/tools/stamp_studio.sh" "$WT/export_presets.cfg"
	use_patched_engine

	out=$REPO/build/releases/$tag
	stage=$CACHE/stage
	rm -rf "$out" "$stage"
	mkdir -p "$out" "$stage/windows" "$stage/linux"
	[ -f "$REPO/build/.gdignore" ] || touch "$REPO/build/.gdignore"

	echo "== importing (first run takes a while)"
	"$GODOT" --headless --path "$WT" --import >"$stage/import.log" 2>&1 || true
	# Exports run headless: no shader baking (it skips under --headless, and it never shortened the
	# first-draw stall; docs/decisions/2026-12-03-windows-renderer.md). The map warm-up covers it.
	echo "== exporting Windows"
	"$GODOT" --headless --path "$WT" --export-release "Windows Desktop" "$stage/windows/creation.exe" \
		>"$stage/export_windows.log" 2>&1 || { tail -30 "$stage/export_windows.log"; die "Windows export failed"; }
	echo "== exporting Linux"
	"$GODOT" --headless --path "$WT" --export-release "Linux" "$stage/linux/creation.x86_64" \
		>"$stage/export_linux.log" 2>&1 || { tail -30 "$stage/export_linux.log"; die "Linux export failed"; }

	# Steam reads the app id from steam_appid.txt next to the binary when the game isn't started
	# from the Steam client (Valve's shared test app 480 until the game has its own).
	for p in windows linux; do cp "$WT/steam_appid.txt" "$stage/$p/" 2>/dev/null || echo 480 >"$stage/$p/steam_appid.txt"; done
	for p in windows linux; do printf '%s
%s
' "$tag" "$sha" >"$stage/$p/version.txt"; done
	# A dev test build renames the game: its own window title and its own user data folder
	# (Godot reads override.cfg beside an exported game). DevChannel copies live settings once.
	if [[ $tag == dev-v* ]]; then
		local game_name
		game_name=$(tr -d '\r' <"$WT/project.godot" | sed -n 's/^config\/name="\(.*\)"$/\1/p' | head -1)
		[ -n "$game_name" ] || die "no config/name in project.godot"
		for p in windows linux; do
			printf '[application]\n\nconfig/name="%s%s"\n' "$game_name" "$DEV_SUFFIX" >"$stage/$p/override.cfg"
		done
	fi
	cp "$stage"/*.log "$out/"

	[ -n "$PY" ] || die "no Python found"
	"$PY" -I "$REPO/tools/release_pack.py" "$stage" "$out" "$tag"
	echo "== launch check (Windows, headless)"
	if [ "$(uname -o 2>/dev/null)" = "Msys" ] || [ "$(uname -o 2>/dev/null)" = "Cygwin" ]; then
		"$stage/windows/creation.exe" --headless --quit-after 300 >"$out/launch_windows.log" 2>&1 || true
		if grep -qE "SCRIPT ERROR|Can't open dynamic library|GDExtension.*(fail|error)" "$out/launch_windows.log"; then
			cat "$out/launch_windows.log"; die "the Windows build logged errors at launch"
		fi
		grep -q "^Godot Engine v4.8" "$out/launch_windows.log" || { cat "$out/launch_windows.log"; die "the Windows build didn't start"; }
		echo "launch ok"
	else
		echo "skipped: not on Windows"
	fi
	echo "$sha" >"$out/commit.txt"
	echo "== built: $out"
	ls -la "$out"/*.zip "$out"/*.tar.gz
}

# roll_notes <sha> <tag> <notes>: keep the shipped notes as <tag>.md, start unreleased.md over, and
# push that commit to main. Works in the build worktree, so the editor's checkout is never touched.
roll_notes() {
	local sha=$1 tag=$2 notes=$3 main
	git -C "$WT" checkout -q --detach "$sha"
	cp "$notes" "$WT/$NOTES_DIR/$tag.md"
	printf '%s' "$NOTES_TEMPLATE" >"$WT/$UNRELEASED"
	git -C "$WT" add "$NOTES_DIR/$tag.md" "$UNRELEASED"
	git -C "$WT" commit -q -m "docs(release-notes): $tag shipped; start the next notes"
	main=$(git rev-parse origin/main)
	if [ "$main" = "$sha" ] && git -C "$WT" push -q origin HEAD:main; then
		echo "== $UNRELEASED cleared on main; shipped notes in $NOTES_DIR/$tag.md"
	else
		echo "release: main isn't $sha any more, so $UNRELEASED wasn't cleared." >&2
		echo "release: remove the lines that shipped (now in build/releases/$tag/notes.md) by hand." >&2
	fi
}

cmd_publish() {
	local notes="" ref sha tag out clean
	if [ -n "${1:-}" ] && [ -f "$1" ]; then notes=$1; shift; fi
	ref=${1:-origin/main}
	command -v gh >/dev/null || die "gh (GitHub CLI) not found"
	git fetch -q origin
	sha=$(git rev-parse --verify "$ref^{commit}") || die "unknown ref $ref"
	[ -n "$(git branch -r --contains "$sha")" ] || die "$ref ($sha) isn't on GitHub yet; push it first"
	mkdir -p "$CACHE"
	clean=$CACHE/notes.md
	if [ -n "$notes" ]; then
		clean_notes <"$notes" >"$clean"
	else
		git show "$sha:$UNRELEASED" 2>/dev/null | clean_notes >"$clean" || die "$UNRELEASED missing on $ref"
	fi
	grep -q '^- ' "$clean" || die "no patch notes: add lines to $UNRELEASED (or pass a notes file)"
	echo "== patch notes"; cat "$clean"
	tag=$(next_tag)
	cmd_build "$sha" "$tag"
	out=$REPO/build/releases/$tag
	cp "$clean" "$out/notes.md"
	echo "== publishing $tag"
	gh release create "$tag" --target "$sha" --title "$tag ($(date '+%b %-d, %H:%M'))" --notes-file "$out/notes.md" \
		"$out/creation-auto-update-windows.zip" "$out/creation-auto-update-linux.tar.gz"
	git fetch -q --tags origin
	if [ -z "$notes" ]; then
		roll_notes "$sha" "$tag" "$out/notes.md"
	else
		echo "== notes came from $notes, so $UNRELEASED was left as is"
	fi
}

# ---- The dev test channel

# dev_checks <sha>: wait for the GitHub checks of this dev commit; fails if they did.
dev_checks() {
	local sha=$1 id="" i
	for i in $(seq 1 12); do
		id=$(gh run list --workflow "$CHECKS" --commit "$sha" -L 1 --json databaseId --jq '.[0].databaseId // empty')
		[ -z "$id" ] || break
		# A docs-only change doesn't start the checks by itself.
		[ "$i" != 4 ] || gh workflow run "$CHECKS" --ref "$DEV_BRANCH" >/dev/null
		sleep 10
	done
	[ -n "$id" ] || { echo "release: the checks never started for $sha" >&2; return 1; }
	echo "== waiting for the checks: $(gh run view "$id" --json url --jq .url)"
	timeout 2400 gh run watch "$id" --interval 20 --exit-status >/dev/null
}

cmd_dev_notes() {
	local prev
	git fetch -q --tags origin
	git rev-parse -q --verify "$DEV_REF" >/dev/null || die "no $DEV_BRANCH branch on GitHub yet"
	echo "# PRs on $DEV_BRANCH"
	"$REPO/tools/dev_branch.sh" list
	echo
	# By date, not by ancestry: each rebuild of dev starts over from main, so no dev tag is in its past.
	prev=$(git tag --list "$DEV_TAG_GLOB" --sort=-v:refname | head -1)
	[ -n "$prev" ] || prev=$(last_tag "$DEV_REF")
	echo "# commits on $DEV_BRANCH since ${prev:-the start}"
	if [ -n "$prev" ]; then
		git log --no-merges --format='- %s' "$prev..$DEV_REF"
	else
		git log --no-merges --format='- %s' "$DEV_REF"
	fi
}

cmd_dev_publish() {
	local notes=${1:-} anyway=${2:-} before sha tag out clean
	[ -z "$anyway" ] || [ "$anyway" = --anyway ] || die "unknown option $anyway"
	[ -n "$notes" ] && [ -f "$notes" ] || die "dev-publish needs a notes file (write it from dev-notes)"
	command -v gh >/dev/null || die "gh (GitHub CLI) not found"
	git fetch -q origin
	before=$(git rev-parse -q --verify "$DEV_REF" || true)
	"$REPO/tools/dev_branch.sh" rebuild
	git fetch -q origin
	sha=$(git rev-parse --verify "$DEV_REF^{commit}")
	[ "$sha" = "$before" ] || die "$DEV_BRANCH picked up new commits just now: check them with dev-notes, update the notes and run dev-publish again"
	mkdir -p "$CACHE"
	clean=$CACHE/dev-notes.md
	clean_notes <"$notes" >"$clean"
	grep -q '^- ' "$clean" || die "no patch notes in $notes"
	echo "== dev patch notes"; cat "$clean"
	if ! dev_checks "$sha"; then
		[ "$anyway" = --anyway ] || die "the checks didn't pass on $DEV_BRANCH; nothing was published"
		echo "== the checks didn't pass; publishing anyway"
	fi
	tag=$(next_tag dev-)
	cmd_build "$sha" "$tag"
	out=$REPO/build/releases/$tag
	cp "$clean" "$out/notes.md"
	echo "== publishing $tag (prerelease)"
	gh release create "$tag" --prerelease --target "$sha" --title "DEV $tag ($(date '+%b %-d, %H:%M'))" --notes-file "$out/notes.md" \
		"$out/creation-dev-windows.zip" "$out/creation-dev-linux.tar.gz"
	git fetch -q --tags origin
}

case "${1:-}" in
	notes) shift; cmd_notes "$@" ;;
	build) shift; cmd_build "${1:-origin/main}" ;;
	publish) shift; cmd_publish "$@" ;;
	dev-notes) cmd_dev_notes ;;
	dev-build) cmd_build "$(git fetch -q origin; git rev-parse --verify "$DEV_REF^{commit}")" "dev-v$(date +%Y.%m.%d).0" ;;
	dev-publish) shift; cmd_dev_publish "$@" ;;
	*) sed -n '2,35p' "$0"; exit 1 ;;
esac
