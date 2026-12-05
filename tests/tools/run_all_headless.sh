#!/usr/bin/env bash
# Runs every headless check in tests/headless/ (not the net checks; those go through
# run_net_check.sh) and prints one RESULT line each, then a summary. Exits 1 if any failed.
#   tests/tools/run_all_headless.sh            # all of them
#   tests/tools/run_all_headless.sh ffa tag    # only checks whose names contain one of these
set -u
cd "$(dirname "$0")/../.."
failed=()
n=0
for scene in tests/headless/*.tscn; do
	name=$(basename "$scene" .tscn)
	case "$name" in net_check|lobby_net_check|server_net_check) continue ;; esac
	if [ $# -gt 0 ]; then
		hit=0
		for f in "$@"; do case "$name" in *"$f"*) hit=1 ;; esac; done
		[ $hit = 1 ] || continue
	fi
	n=$((n + 1))
	if ! bash tests/tools/run_headless.sh "$name"; then
		failed+=("$name")
	fi
done
echo "== $((n - ${#failed[@]})) of $n checks passed"
if [ ${#failed[@]} -gt 0 ]; then
	echo "Failed: ${failed[*]}"
	exit 1
fi
