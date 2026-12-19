#!/usr/bin/env bash
# Checks tools/sync-main.ps1 (the "creation main sync" task) on throwaway clones: never on the real
# checkout, and no pop-ups (-NoticeFile writes the notice to a file instead). Windows only.
#   bash tests/tools/sync_main_check.sh
set -u
cd "$(dirname "$0")/../.."
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
fails=0
ok() { if [ "$2" = "$3" ]; then [ "${CHECK_VERBOSE:-}" = 1 ] && echo "PASS $1"; else echo "FAIL $1: got '$2', want '$3'"; fails=$((fails + 1)); fi; }
has() { if grep -qF -- "$3" "$2" 2>/dev/null; then ok "$1" 1 1; else ok "$1" "$(cat "$2" 2>/dev/null)" "...$3..."; fi; }

# A fresh "GitHub", this PC's checkout one commit behind it, and an installed copy of the script.
setup() {
	dir="$work/$1"; pc="$dir/pc folder"; mkdir -p "$dir/installed"
	cp tools/sync-main.ps1 "$dir/installed/"
	git init -q --bare -b main "$dir/hub.git"
	git clone -q "$dir/hub.git" "$dir/dev" 2>/dev/null
	git -C "$dir/dev" config user.name check; git -C "$dir/dev" config user.email check@example.invalid
	printf '* text=auto eol=lf\n' > "$dir/dev/.gitattributes"; echo one > "$dir/dev/a.txt"; push
	git clone -q "$dir/hub.git" "$pc"
	git -C "$pc" config user.name check; git -C "$pc" config user.email check@example.invalid
}
push() { git -C "$dir/dev" add -A; git -C "$dir/dev" commit -qm change; git -C "$dir/dev" push -q origin HEAD:main; }
sync() {
	powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File "$(cygpath -w "$dir/installed/sync-main.ps1")" \
		-Repo "$(cygpath -w "$pc")" -NoticeFile "$(cygpath -w "$dir/notice.txt")" > "$dir/out.txt" 2>&1
}
level() { [ "$(git -C "$pc" rev-parse HEAD)" = "$(git -C "$dir/hub.git" rev-parse main)" ] && echo current || echo behind; }
notices() { [ -f "$dir/notice.txt" ] && sed 's/^\xEF\xBB\xBF//' "$dir/notice.txt" | grep -c '^NOTICE' || true; }

setup plain; echo two > "$dir/dev/a.txt"; push; sync
ok "plain update" "$(level)" current
ok "plain update shows nothing" "$(notices)" ""

setup same; mkdir "$dir/dev/sub dir"; echo new > "$dir/dev/sub dir/b.txt"; push
mkdir "$pc/sub dir"; printf 'new\r\n' > "$pc/sub dir/b.txt"; echo mine > "$pc/notes.txt"; sync
ok "identical untracked file (other line endings)" "$(level)" current
ok "unrelated untracked file kept" "$(cat "$pc/notes.txt")" mine
ok "identical file shows nothing" "$(notices)" ""

setup uid; echo 'uid://abc123' > "$dir/dev/x.gd.uid"; push; echo 'uid://zzz999' > "$pc/x.gd.uid"; sync
ok "generated .uid with another id" "$(level)" current
ok "generated .uid takes GitHub's id" "$(cat "$pc/x.gd.uid")" "uid://abc123"
has "replaced id is in the log" "$dir/installed/sync.log" "uid://zzz999"

# One file it may replace and one it may not: nothing at all moves, and the notice names the second.
setup mine; echo theirs > "$dir/dev/c.txt"; echo 'uid://abc123' > "$dir/dev/x.gd.uid"; push
echo mine > "$pc/c.txt"; echo 'uid://zzz999' > "$pc/x.gd.uid"; sync
ok "different untracked file blocks" "$(level)" behind
ok "different untracked file kept" "$(cat "$pc/c.txt")" mine
ok "nothing else replaced when blocked" "$(cat "$pc/x.gd.uid")" "uid://zzz999"
ok "blocked shows a notice" "$(notices)" 1
has "notice names the file" "$dir/notice.txt" "c.txt"
has "log names the file" "$dir/installed/sync.log" "c.txt"
sync; ok "same problem does not nag every run" "$(notices)" 1
rm "$pc/c.txt"; sync
ok "unblocked" "$(level)" current
has "says when it works again" "$dir/notice.txt" "FIXED"

setup edit; echo two > "$dir/dev/a.txt"; push; echo mine > "$pc/a.txt"; sync
ok "edited file kept" "$(cat "$pc/a.txt")" mine
ok "edited file shows a notice" "$(notices)" 1

setup ignored; echo '*.log' > "$dir/dev/.gitignore"; push; git -C "$pc" pull -q
echo theirs > "$dir/dev/d.log"; git -C "$dir/dev" add -f d.log; push; echo mine > "$pc/d.log"; sync
ok "ignored file kept" "$(cat "$pc/d.log")" mine
ok "ignored file shows a notice" "$(notices)" 1

setup branch; echo two > "$dir/dev/a.txt"; push; git -C "$pc" checkout -q -b other; sync
ok "other branch shows a notice" "$(notices)" 1

# Offline is normal for a while; a notice only after a day without reaching GitHub.
setup offline; sync; mv "$dir/hub.git" "$dir/gone.git"; sync
ok "short offline shows nothing" "$(notices)" ""
touch -d '2 days ago' "$dir/installed/last-fetch"; sync
ok "long offline shows a notice" "$(notices)" 1

[ $fails = 0 ] && echo "sync_main_check: all passed" || { echo "sync_main_check: $fails FAILED"; exit 1; }
