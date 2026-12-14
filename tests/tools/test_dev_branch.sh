#!/usr/bin/env bash
# Tests tools/dev_branch.sh on a throwaway repo with a stand-in `gh` (no network, no Godot).
#   tests/tools/test_dev_branch.sh
set -uo pipefail
SRC=$(cd "$(dirname "$0")/../.." && pwd)
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t
export GIT_CONFIG_GLOBAL=/dev/null CREATION_RELEASE_CACHE=$TMP/cache FAKE_PRS=$TMP/prs
R=$TMP/repo
fails=0
ok() { if [ "$1" = 0 ]; then [ "${CHECK_VERBOSE:-}" = 1 ] && echo "PASS $2"; else echo "FAIL $2"; fails=$((fails + 1)); fi; return 0; }
eq() { [ "$1" = "$2" ]; ok $? "$3 (got '$1', want '$2')"; }

# The stand-in gh: `api` (the PR list) prints number<TAB>base<TAB>head<TAB>title; `pr edit` sets or drops the label.
mkdir -p "$TMP/bin"
cat >"$TMP/bin/gh" <<'GH'
#!/usr/bin/env bash
[ "$1" != api ] || { cat "$FAKE_PRS"; exit; }
case "$1 $2" in
"pr list") ;;  # its label filter goes through GitHub's search, which lags: a fresh label isn't in it
"pr edit") case "$4" in
	--add-label) grep -P "^$3\t" "$FAKE_PRS.all" >>"$FAKE_PRS" ;;
	--remove-label) grep -vP "^$3\t" "$FAKE_PRS" >"$FAKE_PRS.x"; mv "$FAKE_PRS.x" "$FAKE_PRS" ;;
	esac ;;
esac
GH
chmod +x "$TMP/bin/gh"
export PATH=$TMP/bin:$PATH

git init -q --bare "$TMP/origin.git"
git init -q -b main "$R"
cd "$R"
git remote add origin "$TMP/origin.git"
mkdir -p tools tests/tools docs/release-notes
echo live >docs/release-notes/unreleased.md
cp "$SRC/tools/dev_branch.sh" tools/
cp "$SRC/.gitattributes" .
printf 'a_check 5\n' >tests/tools/check_times.txt
printf 'one\ntwo\nthree\n' >code.gd
git add -A; git commit -qm base; git push -q origin main

# pr <number> <base> <title> <command>: a PR branched off main (or off the base branch) that runs the command.
pr() {
	git checkout -q -b "pr$1" "$2"
	eval "$4"
	git add -A; git commit -qm "$3"
	git push -q origin "pr$1" "+HEAD:refs/pull/$1/head"
	printf '%s\t%s\tpr%s\t%s\n' "$1" "$2" "$1" "$3" >>"$FAKE_PRS.all"
	git checkout -q main
}
# more <number> <command>: another commit on a PR.
more() { git checkout -q "pr$1"; eval "$2"; git add -A; git commit -qm more; git push -q origin "pr$1" "+HEAD:refs/pull/$1/head"; git checkout -q main; }
show() { git --git-dir="$TMP/origin.git" show "dev:$1" 2>/dev/null; }
tip() { git --git-dir="$TMP/origin.git" rev-parse -q --verify dev; }
dev() { bash tools/dev_branch.sh "$@" >"$TMP/out" 2>&1; }

pr 1 main "one" 'echo one >docs/release-notes/unreleased.md; echo x >one.txt; echo "one_check 1" >>tests/tools/check_times.txt; sed -i s/two/two-from-1/ code.gd'
pr 2 main "two" 'echo two >docs/release-notes/unreleased.md; echo x >two.txt; echo "two_check 2" >>tests/tools/check_times.txt'
pr 3 main "three" 'echo x >three.txt; sed -i s/two/two-from-3/ code.gd'
pr 4 pr2 "four, on top of two" 'echo x >four.txt'
: >"$FAKE_PRS"

dev rebuild; ok $? "rebuild with no PRs"
eq "$(tip)" "$(git rev-parse main)" "dev is main when no PR is on it"

dev on 1 2; ok $? "two PRs that only share the times list and the release notes go on together"
eq "$(show one.txt)$(show two.txt)" "xx" "both PRs are on dev"
eq "$(show tests/tools/check_times.txt | sort | tr '\n' ' ')" "a_check 5 one_check 1 two_check 2 " "the times list keeps both lines"

t=$(tip); dev rebuild; eq "$(tip)" "$t" "a rebuild with nothing new leaves dev alone"

dev on 3; [ $? -ne 0 ]; ok $? "a new conflict stops the rebuild"
eq "$(tip)" "$t" "a stopped rebuild doesn't touch dev"
grep -q '#3' "$TMP/out" && grep -q 'code.gd' "$TMP/out"; ok $? "it names the PR and the file"
dev fix; [ $? -ne 0 ]; ok $? "fix refuses while conflict markers are left"
eq "$(tip)" "$t" "a refused fix doesn't touch dev"
printf 'one\ntwo-from-both\nthree\n' >"$TMP/cache/dev-branch/code.gd"
dev fix; ok $? "fix saves the fix and finishes the rebuild"
eq "$(show code.gd | sed -n 2p)" "two-from-both" "dev has the fixed file"
eq "$(show three.txt)" "x" "the third PR is on dev"

more 2 'echo y >two.txt'
dev rebuild; ok $? "the saved fix is reused"
eq "$(show two.txt)$(show code.gd | sed -n 2p)" "ytwo-from-both" "a PR's new commits go in, with the saved fix"

rm -rf "$TMP/cache"; more 2 'echo z >two.txt'
dev rebuild; ok $? "another PC gets the saved fix from GitHub"
eq "$(show code.gd | sed -n 2p)" "two-from-both" "and it gives the same file"

echo m >main.txt; git add -A; git commit -qm "main moves"; git push -q origin main
dev off 3; ok $? "a PR comes off dev"
eq "$(show three.txt)$(show code.gd | sed -n 2p)$(show main.txt)" "two-from-1m" "its changes are gone and main's are in"

dev off 2; dev on 4; [ $? -ne 0 ]; ok $? "a PR stacked on one that isn't on dev is refused"
dev on 2; ok $? "and goes in once the one below is on dev"
eq "$(show four.txt)" "x" "the stacked PR is on dev"

t=$(tip); dev on 9; [ $? -ne 0 ]; ok $? "a PR that isn't open can't go on dev"
eq "$(tip)" "$t" "and dev stays as it was"

t=$(tip); more 2 'echo w >two.txt'
dev rebuild --dry-run; ok $? "a dry run works"
eq "$(tip)" "$t" "a dry run pushes nothing"

# PRs that merge cleanly but break each other: edits outside any conflict.
C=$TMP/cache/dev-branch
dev rebuild; echo "fits one" >"$C/two.txt"; echo new >"$C/glue.txt"
dev rebuild; [ $? -ne 0 ]; ok $? "a rebuild won't throw away edits that aren't saved"
dev fix; ok $? "fix saves edits outside a conflict"
eq "$(show two.txt) $(show glue.txt)" "fits one new" "the edits are on dev"
more 1 'echo y >one.txt'; rm -rf "$TMP/cache"
dev rebuild; eq "$(show one.txt) $(show two.txt) $(show glue.txt)" "y fits one new" "later rebuilds apply them again, on any PC"
t=$(tip); dev rebuild; eq "$(tip)" "$t" "and a rebuild with nothing new still leaves dev alone"
echo "fits better" >"$C/two.txt"; dev fix; eq "$(show two.txt) $(show glue.txt)" "fits better new" "a saved edit can be changed"
dev off 4; dev off 2; ok $? "a PR with a saved edit can come off dev"
eq "$(show two.txt)" "" "its file is gone"
dev on 2; eq "$(show two.txt)" "fits better" "the edit is back when the PR is"
more 2 'echo other >two.txt'; dev rebuild; ok $? "an edit that no longer fits doesn't stop the rebuild"
grep -q 'WARNING.*two.txt' "$TMP/out"; ok $? "it warns"
rm "$C/glue.txt"; dev fix; eq "$(show glue.txt)" "" "a saved edit can be taken back"

[ "$fails" = 0 ] && echo "test_dev_branch: ok" || { echo "test_dev_branch: $fails failed"; cat "$TMP/out"; exit 1; }
