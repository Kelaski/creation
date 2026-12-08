#!/usr/bin/env bash
# Performance check on the small arena (tests/tools/perf_check.md): fixed spots plus a street
# flythrough, about 45 s, in a 1600x900 window (the probe sets it) on this PC's GPU (never in the cloud).
#   tests/tools/run_perf_check.sh                  # compares with the saved baseline, if any
#   tests/tools/run_perf_check.sh --save-baseline  # ...then keeps this run as the new baseline
# Report: .superpowers/perf_check/perf_report.md. Baseline: .superpowers/perf_check/baseline.json
# (per PC; not committed). Ends only the process it started.
set -u
cd "$(dirname "$0")/../.."
WIN_GODOT=$HOME/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64.exe
[ -x "$WIN_GODOT" ] && GODOT="${GODOT:-$WIN_GODOT}" || GODOT="${GODOT:-$(command -v godot4 || command -v godot)}"
OUT=".superpowers/perf_check"
mkdir -p "$OUT"
ABS_OUT=$(cd "$OUT" && (pwd -W 2>/dev/null || pwd))
BASE=""
[ -f "$OUT/baseline.json" ] && BASE="--baseline=$ABS_OUT/baseline.json"
# A background test copy (BackgroundRun: no mouse grab, muted) that stays on screen, so frame pacing
# matches a visible game window.
CREATION_BACKGROUND="${CREATION_BACKGROUND:-onscreen}" timeout 120 "$GODOT" --path . res://tests/tools/frame_time_probe.tscn -- --out="$ABS_OUT" $BASE > "$OUT/run.out" 2>&1
code=$?
grep -E "^FRAMETIME|SCRIPT ERROR" "$OUT/run.out"
[ $code = 0 ] || { echo "FAIL: the probe exited with $code (see $OUT/run.out)"; exit 1; }
if [ "${1:-}" = "--save-baseline" ]; then
	cp "$OUT/perf.json" "$OUT/baseline.json"
	echo "Saved as the baseline: $OUT/baseline.json"
fi
echo "Report: $OUT/perf_report.md"
