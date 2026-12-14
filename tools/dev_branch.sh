#!/usr/bin/env bash
# The dev test branch, rebuilt from scratch: main plus every open PR labeled "on-dev" on GitHub
# (docs/decisions/2026-12-11-dev-rebuild.md). Nothing is ever merged into or pushed to `dev` by
# hand: the next rebuild replaces it. `tools/release.sh dev-publish` builds and publishes it.
#
#   tools/dev_branch.sh on <pr>...     label these PRs (numbers) and rebuild dev      ("merge dev")
#   tools/dev_branch.sh off <pr>...    take the label off and rebuild dev
#   tools/dev_branch.sh rebuild        rebuild dev from main and the labeled PRs' latest commits
#   tools/dev_branch.sh fix            after a stop: save the conflict fix and finish the rebuild
#   tools/dev_branch.sh list           the PRs on dev
#
#   --dry-run    do everything but push dev        --discard    drop a conflict fix left half done
#
# Conflicts: the rebuild stops at a new one, leaves dev as it was, and names the PR and the files in
# its own clone (~/.cache/creation-release/dev-branch). Edit them there, then run `fix`: git rerere
# records the fix, it is kept on the `dev-fixes` branch, and every later rebuild on any PC reuses it,
# so no PR has to carry another PR's code. To redo a bad fix, delete its folder from `dev-fixes`.
# PRs can also break each other without a conflict (one renames a function the other calls). After a
# finished rebuild (use --dry-run first), edit any file in the clone and run `fix`: the edits are
# kept on `dev-fixes` as one patch per file (extra/) and applied at the end of every rebuild.
set -euo pipefail
cd "$(dirname "$0")/.."
REPO=$(pwd)
LABEL=on-dev
DEV=dev
FIXES=dev-fixes
CACHE=${CREATION_RELEASE_CACHE:-$HOME/.cache/creation-release}
CLONE=$CACHE/dev-branch
LOCK=$CACHE/dev-branch.lock
DRY=0
DISCARD=0

die() { echo "dev: $*" >&2; exit 1; }
g() { git -C "$CLONE" -c rerere.enabled=true -c rerere.autoUpdate=true -c core.autocrlf=false "$@"; }

# labeled: number<TAB>base branch<TAB>head branch<TAB>title of every open PR on dev, lowest number first.
# Read from the PR list itself: `gh pr list --label` goes through GitHub's search, which misses a
# label added a moment ago.
labeled() {
	gh api --paginate 'repos/{owner}/{repo}/pulls?state=open&per_page=100' \
		--jq ".[] | select(any(.labels[]; .name == \"$LABEL\")) | [.number, .base.ref, .head.ref, .title] | @tsv" 2>/dev/null | sort -n
}

# One rebuild at a time on this PC (a lock left by a killed run expires after 30 minutes).
lock() {
	mkdir -p "$CACHE"
	[ -z "$(find "$LOCK" -maxdepth 0 -mmin +30 2>/dev/null)" ] || rmdir "$LOCK"
	mkdir "$LOCK" 2>/dev/null || die "another rebuild is running on this PC; try again when it ends"
	trap 'rmdir "$LOCK" 2>/dev/null || true' EXIT
}

merging() { [ -f "$CLONE/.git/MERGE_HEAD" ]; }

refuse_half_done() {
	[ -d "$CLONE/.git" ] && { merging || [ -n "$(g status --porcelain)" ]; } || return 0
	[ "$DISCARD" = 1 ] || die "a fix is half done in $CLONE: finish it with 'fix', or pass --discard"
	g merge --abort 2>/dev/null || true
}

# A clone of its own, not a worktree: git rerere keeps its state per repository, and turning it on
# in the shared one would change how every other thread's merges behave.
ready_clone() {
	if [ ! -d "$CLONE/.git" ]; then
		rm -rf "$CLONE"
		git clone -q --no-checkout "$REPO" "$CLONE"
		g remote set-url origin "$(git remote get-url origin)"
	fi
	# dev builds have notes of their own, so a clash in the live release's notes never stops a rebuild.
	g config merge.keep-main.driver true
	echo 'docs/release-notes/unreleased.md merge=keep-main' >"$CLONE/.git/info/attributes"
	g fetch -q --prune --no-tags origin '+refs/heads/*:refs/remotes/origin/*'
	rm -rf "$CLONE/.git/rr-cache"
	mkdir -p "$CLONE/.git/rr-cache"
	if g rev-parse -q --verify "origin/$FIXES" >/dev/null; then
		g archive "origin/$FIXES" | tar -xmf - -C "$CLONE/.git/rr-cache"
	fi
}

# save_fixes: add the finished fixes in rr-cache to the dev-fixes branch.
save_fixes() {
	local stage=$CACHE/dev-fixes.stage parent tree d
	parent=$(g rev-parse -q --verify "origin/$FIXES" || true)
	rm -rf "$stage" "$stage.index"
	mkdir -p "$stage"
	for d in "$CLONE"/.git/rr-cache/*/; do
		compgen -G "$d/postimage*" >/dev/null || continue
		mkdir -p "$stage/$(basename "$d")"
		cp "$d"/preimage* "$d"/postimage* "$stage/$(basename "$d")/"
	done
	[ ! -d "$EXTRA" ] || cp -r "$EXTRA" "$stage/extra"
	[ -n "$(ls -A "$stage")" ] || return 0
	export GIT_INDEX_FILE=$stage.index
	[ -z "$parent" ] || { g read-tree "$parent"; g rm -rq --cached --ignore-unmatch extra; }
	(cd "$stage" && git --git-dir="$CLONE/.git" --work-tree="$stage" -c core.autocrlf=false add --ignore-removal .)
	tree=$(g write-tree)
	unset GIT_INDEX_FILE
	rm -rf "$stage" "$stage.index"
	[ -z "$parent" ] || [ "$tree" != "$(g rev-parse "$parent^{tree}")" ] || return 0
	g push -q origin "$(g commit-tree "$tree" ${parent:+-p "$parent"} -m "Saved conflict fixes for rebuilding dev (tools/dev_branch.sh)"):refs/heads/$FIXES" ||
		die "couldn't save the fix to $FIXES (someone else saved one just now?); run fix again"
	echo "== fix saved on $FIXES"
}

# The edits `fix` saves beyond conflicts: from the commit before them to the files as they are now.
BASE_FILE=$CLONE/.git/dev-before-extras
EXTRA=$CLONE/.git/rr-cache/extra

# apply_extras: the saved edits, as one commit on top. A patch for a file no PR on dev has is left
# out; one that no longer fits is left out with a warning (the checks show what it broke).
apply_extras() {
	local p f
	g rev-parse HEAD >"$BASE_FILE"
	[ -d "$EXTRA" ] || return 0
	while read -r p; do
		f=${p#"$EXTRA/"}
		f=${f%.patch}
		g apply --index "$p" 2>/dev/null || { [ ! -f "$CLONE/$f" ] || echo "dev: WARNING: the saved edit of $f doesn't fit any more; left out" >&2; }
	done < <(find "$EXTRA" -name '*.patch' | sort)
	g diff --cached --quiet || { g commit -q -m "dev: edits that make these PRs work together"; echo "  + saved edits: $(g diff --name-only HEAD~1 HEAD | tr '\n' ' ')"; }
}

# collect_extras: turn the edits in the clone into patches, keeping those left out this time.
collect_extras() {
	local base f
	base=$(cat "$BASE_FILE")
	g add -A
	while read -r f; do
		[ -n "$f" ] || continue
		mkdir -p "$(dirname "$EXTRA/$f")"
		g diff --cached --binary "$base" -- "$f" >"$EXTRA/$f.patch"
	done < <(g diff --cached --name-only --no-renames "$base")
	# an edit taken back: its patch applied, and the file is as before it again
	while read -r f; do
		[ -n "$f" ] || continue
		! g diff --cached --quiet "$base" -- "$f" || rm -f "$EXTRA/$f.patch"
	done < <(g diff --name-only --no-renames "$base" HEAD)
}

unmerged() { g diff --name-only --diff-filter=U; }

# stop <pr> <title>: report a conflict no saved fix covers. The clone keeps it for `fix`.
stop() {
	local f tracked
	tracked=$(g rerere status)
	{
		echo "dev: #$1 ($2) conflicts with main or the PRs before it. dev is unchanged."
		unmerged | while read -r f; do
			if grep -qxF "$f" <<<"$tracked"; then echo "  $f"; else echo "  $f  (no text conflict, a fix can't be saved: change one of the PRs)"; fi
		done
		echo "Fix them in $CLONE, then run: tools/dev_branch.sh fix"
	} >&2
	exit 2
}

cmd_rebuild() {
	local prs old new n base head title tip tips=()
	prs=$(labeled) || die "couldn't read the PR list from GitHub"
	while IFS=$'\t' read -r n base head title; do
		[ -n "$n" ] || continue
		[ "$base" = main ] || cut -f3 <<<"$prs" | grep -qxF "$base" ||
			die "#$n ($title) is stacked on $base, which isn't on dev: put that PR on dev too, or take #$n off"
	done <<<"$prs"

	ready_clone
	old=$(g rev-parse -q --verify "origin/$DEV" || true)
	g checkout -q -f --detach origin/main
	g clean -qfd
	while IFS=$'\t' read -r n base head title; do
		[ -n "$n" ] || continue
		g fetch -q --no-tags origin "refs/pull/$n/head" || die "couldn't fetch #$n"
		tip=$(g rev-parse FETCH_HEAD)
		tips+=("$tip")
		if ! g merge -q --no-ff -m "dev: #$n $title" "$tip" >"$CACHE/dev-merge.log" 2>&1; then
			merging || { cat "$CACHE/dev-merge.log" >&2; die "merging #$n failed"; }
			[ -z "$(unmerged)" ] || stop "$n" "$title"
			g commit -q --no-edit
			echo "  #$n $title  (saved fix used)"
		else
			echo "  #$n $title"
		fi
	done <<<"$prs"
	apply_extras

	new=$(g rev-parse HEAD)
	if [ -n "$old" ] && [ "$(g rev-parse "$old^{tree}")" = "$(g rev-parse "$new^{tree}")" ]; then
		local same=1
		for tip in origin/main ${tips[@]+"${tips[@]}"}; do g merge-base --is-ancestor "$tip" "$old" || same=0; done
		[ "$same" = 0 ] || { echo "== $DEV is already up to date ($(g rev-parse --short "$old"))"; return 0; }
	fi
	if [ "$DRY" = 1 ]; then
		echo "== dry run: $DEV would become $(g rev-parse --short "$new"); nothing pushed"
		return 0
	fi
	# The lease is dev as just fetched (empty: it must not exist yet): a rebuild on the other PC wins or loses whole.
	g push -q --force-with-lease="refs/heads/$DEV:$old" origin "$new:refs/heads/$DEV" ||
		die "$DEV changed during the rebuild; run rebuild again"
	echo "== $DEV rebuilt: $(g rev-parse --short "$new")"
}

cmd_label() {
	local flag=$1 n prs on
	shift
	[ $# -gt 0 ] || die "name the PR numbers"
	for n in "$@"; do [[ $n =~ ^[0-9]+$ ]] || die "'$n' isn't a PR number"; done
	for n in "$@"; do gh pr edit "$n" "$flag" "$LABEL" >/dev/null || die "couldn't change the label on #$n"; done
	prs=$(labeled) || die "couldn't read the PR list from GitHub"
	for n in "$@"; do
		on=--remove-label
		! cut -f1 <<<"$prs" | grep -qx "$n" || on=--add-label
		[ "$on" = "$flag" ] || die "GitHub doesn't show the label change on #$n (is the PR open?); dev is unchanged"
	done
}

cmd_fix() {
	local files f left=0
	if ! merging; then
		[ -f "$BASE_FILE" ] && [ -n "$(g status --porcelain)" ] || die "nothing to save: no conflict is waiting and no file in $CLONE is edited"
		collect_extras
		save_fixes
		cmd_rebuild
		return
	fi
	files=$(unmerged)
	[ -z "$({ g diff --name-only; g ls-files --others --exclude-standard; } | grep -vxF "$files")" ] ||
		die "only edit the conflicting files now; change others after this rebuild finishes, then run fix again"
	while read -r f; do
		[ -n "$f" ] || continue
		if [ -f "$CLONE/$f" ] && grep -qE '^(<<<<<<<|=======|>>>>>>>)( |$)' "$CLONE/$f"; then
			echo "dev: conflict markers left in $f" >&2
			left=1
		fi
	done <<<"$files"
	[ "$left" = 0 ] || exit 1
	while read -r f; do [ -z "$f" ] || g add -A -- "$f"; done <<<"$files"
	g commit -q --no-edit
	save_fixes
	cmd_rebuild
}

args=()
for a in "$@"; do
	case "$a" in
		--dry-run) DRY=1 ;;
		--discard) DISCARD=1 ;;
		*) args+=("$a") ;;
	esac
done
set -- ${args[@]+"${args[@]}"}
command -v gh >/dev/null || die "gh (GitHub CLI) not found"
case "${1:-}" in
	on) shift; lock; refuse_half_done; cmd_label --add-label "$@"; cmd_rebuild ;;
	off) shift; lock; refuse_half_done; cmd_label --remove-label "$@"; cmd_rebuild ;;
	rebuild) lock; refuse_half_done; cmd_rebuild ;;
	fix) lock; cmd_fix ;;
	list) labeled | cut -f1,4 ;;
	*) sed -n '2,23p' "$0"; exit 1 ;;
esac
