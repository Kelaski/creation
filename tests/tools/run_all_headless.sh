#!/usr/bin/env bash
# Runs every headless check in tests/headless/ (not the net checks; those go through
# run_net_check.sh) and prints one RESULT line each, then a summary. Exits 1 if any failed.
#   tests/tools/run_all_headless.sh                # all of them, several at once
#   tests/tools/run_all_headless.sh ffa tag        # only checks whose names contain one of these
#   tests/tools/run_all_headless.sh -j 1           # one at a time (default: half the cores, at least 2)
#   tests/tools/run_all_headless.sh --shard 2/3    # the second of three balanced slices (GitHub Actions)
# Checks run as separate headless Godot copies (no window, no mouse, no focus), the longest first
# (tests/tools/check_times.txt, seconds one at a time on 4 cores), so a slow one never starts last.
# Every check uses its own ports, so they can run side by side; each one's output prints whole when
# it ends. CHECK_TIMES=1 adds each check's wall time to its RESULT line.
set -u
cd "$(dirname "$0")/../.."
cores=$(nproc 2>/dev/null || echo "${NUMBER_OF_PROCESSORS:-2}")
jobs=$((cores / 2))
[ "$jobs" -lt 2 ] && jobs=2
shard=""
filters=()
while [ $# -gt 0 ]; do
	case "$1" in
		-j) jobs=$2; shift 2 ;;
		-j*) jobs=${1#-j}; shift ;;
		--shard) shard=$2; shift 2 ;;
		*) filters+=("$1"); shift ;;
	esac
done

# The checks to run, longest first (unknown ones count 5 s).
list=$(for scene in tests/headless/*.tscn; do
	name=$(basename "$scene" .tscn)
	case "$name" in net_check|lobby_net_check|server_net_check|scrapyard_net_check|bot_net_check) continue ;; esac
	if [ ${#filters[@]} -gt 0 ]; then
		hit=0
		for f in "${filters[@]}"; do case "$name" in *"$f"*) hit=1 ;; esac; done
		[ $hit = 1 ] || continue
	fi
	echo "$name"
done | awk 'NR == FNR { t[$1] = $2; next } { print ($1 in t ? t[$1] : 5), $1 }' tests/tools/check_times.txt - | sort -k1,1nr -k2,2)

# --shard i/n: greedy balance (each check, longest first, joins the slice with the least time so far).
if [ -n "$shard" ]; then
	list=$(echo "$list" | awk -v s="${shard%/*}" -v n="${shard#*/}" '
		NF { best = 1; for (i = 2; i <= n; i++) if (load[i] < load[best]) best = i
			load[best] += $1; if (best == s) print }')
fi
names=$(echo "$list" | awk 'NF { print $2 }')
n=$(echo "$names" | grep -c .)
[ "$n" -gt 0 ] || { echo "== no checks match"; exit 1; }

out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
start=$(date +%s)
# Side by side, a check gets more wall time than alone (run_headless.sh's default is 180 s).
[ "$jobs" -gt 1 ] && export CHECK_TIMEOUT="${CHECK_TIMEOUT:-360}"
export OUT_DIR="$out"
echo "$names" | xargs -P "$jobs" -I{} bash -c '
	t0=$(date +%s)
	bash tests/tools/run_headless.sh "$1" > "$OUT_DIR/$1.log" 2>&1
	code=$?
	[ "${CHECK_TIMES:-}" = 1 ] && sed -i "\$s/\$/ $(( $(date +%s) - t0 )) s/" "$OUT_DIR/$1.log"
	[ $code = 0 ] || touch "$OUT_DIR/$1.failed"
	cat "$OUT_DIR/$1.log"
' _ {}
failed=()
for name in $names; do [ -f "$out/$name.failed" ] && failed+=("$name"); done
echo "== $((n - ${#failed[@]})) of $n checks passed ($(( $(date +%s) - start )) s, $jobs at a time)"
if [ ${#failed[@]} -gt 0 ]; then
	echo "Failed: ${failed[*]}"
	exit 1
fi
