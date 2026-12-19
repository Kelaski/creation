#!/usr/bin/env bash
# Checks tools/install-sync-task.ps1 with a real, temporary scheduled task ("creation main sync check")
# on a throwaway clone; the real task and checkout are not touched. Windows only.
#   bash tests/tools/sync_install_check.sh
set -u
cd "$(dirname "$0")/../.."
task="creation main sync check"
work=$(mktemp -d "$USERPROFILE/.sync-install-check.XXXXXX")
cleanup() {
	powershell.exe -NoProfile -Command "Unregister-ScheduledTask -TaskName '$task' -Confirm:\$false -ErrorAction SilentlyContinue"
	rm -rf "$work"
}
trap cleanup EXIT
git init -q --bare -b main "$work/hub.git"
git clone -q "$work/hub.git" "$work/dev" 2>/dev/null
cd "$work/dev" && git config user.name check && git config user.email check@example.invalid
echo one > a.txt && git add . && git commit -qm one && git push -q origin HEAD:main
git clone -q "$work/hub.git" "$work/pc"
echo two > a.txt && git commit -qam two && git push -q origin HEAD:main
cd - > /dev/null
out=$(powershell.exe -NoProfile -ExecutionPolicy Bypass -File tools/install-sync-task.ps1 \
	-Repo "$(cygpath -w "$work/pc")" -Dest "$(cygpath -w "${DEST:-$work/installed}")" -TaskName "$task" 2>&1)
code=$?
echo "$out"
if [ $code = 0 ] && [ "$(cat "$work/pc/a.txt")" = two ]; then echo "sync_install_check: passed"
else echo "FAIL the task did not update the clone"; exit 1; fi
