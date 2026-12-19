#!/usr/bin/env bash
# Runs one headless check scene; fails if it doesn't print TEST PASS or any script error appears.
#   tests/tools/run_headless.sh movement_check
# Checks print only FAIL lines (printing is slow on Windows); CHECK_VERBOSE=1 prints every PASS too.
# net_check and lobby_net_check run only through run_net_check.sh.
set -u
cd "$(dirname "$0")/../.."
# GODOT can point at the Godot 4.8 executable. Unset: the Windows build this project is made with,
# or else `godot` on the PATH (Linux, macOS).
WIN_GODOT=$HOME/Downloads/Godot_v4.8-stable_win64.exe/Godot_v4.8-stable_win64.exe
[ -x "$WIN_GODOT" ] && GODOT="${GODOT:-$WIN_GODOT}" || GODOT="${GODOT:-$(command -v godot4 || command -v godot)}"
# Frames run as fast as the machine allows with a fixed step (--fixed-fps): the same ticks and
# results as real time, many times faster. Checks of frame-rate behavior get their own simulated
# rate; the two that talk over real ENet run in real time (game-time timeouts would beat packets).
FPS="--fixed-fps 60"
# The hand-made buildings are dense: over 3 minutes here, over 6 on GitHub. Never less than this, also
# under run_all_headless.sh's own limit.
[ "$1" = zfight_check ] && [ "${CHECK_TIMEOUT:-0}" -lt 900 ] && export CHECK_TIMEOUT=900
case "$1" in
	prop_contact_check) FPS="--fixed-fps 240" ;;  # netfox ticking from a 240 fps process loop
	camera_follow_probe) FPS="--fixed-fps 144" ;;
	main_check|training_check|net_session_check|dual_peer_check|robot_net_check|bot_match_check|bot_escape_check|robot_door_check|match_ping_check) FPS="" ;;
esac
# CHECK_TIMEOUT: seconds before the copy is stopped (run_all_headless.sh raises it when checks share the CPU).
out=$(timeout "${CHECK_TIMEOUT:-180}" "$GODOT" --headless $FPS --path . "res://tests/headless/$1.tscn" 2>&1)
code=$?
echo "$out" | grep -E "^(PASS|FAIL|WARN|TEST|HIT)|SCRIPT ERROR"
if [ $code -ne 0 ] || ! echo "$out" | grep -q "^TEST PASS" || echo "$out" | grep -q "SCRIPT ERROR"; then
	echo "RESULT: FAIL ($1)"
	exit 1
fi
echo "RESULT: PASS ($1)"
