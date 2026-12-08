#!/usr/bin/env bash
# Two-player visual check (tests/tools/two_player/README.md): a headless server (Main --server), the
# owner's game and a friend's game in two windows side by side, over ENet on this PC. The scenario
# poses both players and each game screenshots its own view.
#   tests/tools/run_two_player_shots.sh [scenario]     # default face_off
# Needs a real GPU (run it on the PC, not in the cloud). PNGs and logs go to
# .superpowers/two_player/<scenario>/. Exits 0 when every game ends on RESULT PASS. Ends only the
# processes it started.
set -u
cd "$(dirname "$0")/../.."
WIN_GODOT=$HOME/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64.exe
[ -x "$WIN_GODOT" ] && GODOT="${GODOT:-$WIN_GODOT}" || GODOT="${GODOT:-$(command -v godot4 || command -v godot)}"
SCENARIO="${1:-face_off}"
PORT=27460
TOKEN="shots-$$-$RANDOM"
OUT=".superpowers/two_player/$SCENARIO"
mkdir -p "$OUT"
rm -f "$OUT"/*.png "$OUT"/*.log "$OUT"/*.out "$OUT"/sync-*
ABS_OUT=$(cd "$OUT" && (pwd -W 2>/dev/null || pwd))
# The two games are background test copies (tools/run_background.sh): on a hidden desktop on
# Windows, no mouse grab, muted. Run with CREATION_BACKGROUND=onscreen to watch them side by side.
export CREATION_BACKGROUND="${CREATION_BACKGROUND:-1}"
tools/run_background.sh --prepare || exit 1
PIDS=""
cleanup() { for p in $PIDS; do kill "$p" 2>/dev/null; done; PIDS=""; }
trap cleanup EXIT
trap 'cleanup; exit 130' INT TERM
game() {  # role, extra Godot flags (before --), Main's connection flags (after)
	local role=$1 gflags=$2; shift 2
	local scene=res://tests/tools/two_player/two_player_shots.tscn
	if [ "$role" = server ]; then
		timeout 150 "$GODOT" $gflags --path . $scene -- "$@" \
			--role=$role --scenario="$SCENARIO" --out="$ABS_OUT" > "$OUT/$role.out" 2>&1 &
	else
		RUN_TIMEOUT=150 GODOT="$GODOT" tools/run_background.sh $scene $gflags -- "$@" \
			--role=$role --scenario="$SCENARIO" --out="$ABS_OUT" > "$OUT/$role.out" 2>&1 &
	fi
	PIDS="$PIDS $!"
}
game server "--headless" --server --port=$PORT --dual-port=$((PORT + 1)) --owner-token=$TOKEN
sleep 1
game owner "--resolution 960x540 --position 0,40" --join=127.0.0.1 --port=$PORT --owner-token=$TOKEN
sleep 1
# The server's local side admits only its owner, so the friend uses the second (stand-in Steam) port.
game friend "--resolution 960x540 --position 960,40" --join=127.0.0.1 --port=$((PORT + 1))
wait $PIDS
fail=0
for role in server owner friend; do
	echo "== $role"
	grep -E "^(FAIL|RESULT|SHOT)" "$OUT/$role.log" 2>/dev/null
	grep -q "^RESULT PASS" "$OUT/$role.log" 2>/dev/null || fail=1
	errs=$(grep -E "SCRIPT ERROR|Node not found" "$OUT/$role.out" 2>/dev/null | head -5)
	[ -n "$errs" ] && { echo "$errs"; fail=1; }
done
[ $fail = 0 ] && echo "RESULT: PASS (two-player shots, $SCENARIO) -> $OUT" || echo "RESULT: FAIL (two-player shots, $SCENARIO)"
exit $fail
