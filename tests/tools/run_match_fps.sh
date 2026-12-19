#!/usr/bin/env bash
# Times a whole ten-player match (tests/tools/match_fps_probe.gd): a headless server process and your
# game on a hidden desktop, with their own user folder so your settings stay alone.
#   tests/tools/run_match_fps.sh [the probe's options]
#   LAG_MS=75 tests/tools/run_match_fps.sh ...    # your game that far from the server, each way, 2% loss
#   PROFILE=1 tests/tools/run_match_fps.sh ...   # also lists the scripts' functions by cost (slows the game)
# Ends only the processes it started.
set -u
cd "$(dirname "$0")/../.."
WIN_GODOT=$HOME/Downloads/Godot_v4.8-stable_win64.exe/Godot_v4.8-stable_win64.exe
[ -x "$WIN_GODOT" ] && GODOT="${GODOT:-$WIN_GODOT}" || GODOT="${GODOT:-$(command -v godot4 || command -v godot)}"
OUT=.superpowers/match_fps
mkdir -p "$OUT/appdata"
PORT=${PORT:-27480}
TOKEN="fps-$$-$RANDOM"
SCENE=res://tests/tools/match_fps_probe.tscn
command -v cygpath > /dev/null && export APPDATA="$(cygpath -w "$PWD/$OUT/appdata")"
tools/run_background.sh --prepare || exit 1
timeout "${RUN_TIMEOUT:-300}" "$GODOT" --headless --path . $SCENE -- --server --port=$PORT --dual-port=$((PORT + 1)) \
	--owner-token=$TOKEN "$@" > "$OUT/server.out" 2>&1 &
SERVER=$!
LISTENER=
PROXY=
JOIN=$PORT
trap 'kill $SERVER $LISTENER $PROXY 2>/dev/null' EXIT
trap 'exit 130' INT TERM
if [ -n "${LAG_MS:-}" ]; then
	JOIN=$((PORT + 7))
	python -I tests/tools/lag_proxy.py --listen $JOIN --target $PORT --delay-ms "$LAG_MS" --loss 0.02 \
		--seconds "${RUN_TIMEOUT:-300}" &
	PROXY=$!
fi
sleep 1
FLAGS=(${GAME_FLAGS:-})
if [ -n "${PROFILE:-}" ]; then
	timeout "${RUN_TIMEOUT:-300}" "$GODOT" --headless --path . --script res://tests/tools/profile_listener.gd -- \
		--port=$((PORT + 5)) ${PROFILE_ARGS:-} > "$OUT/profile.out" 2>&1 &
	LISTENER=$!
	FLAGS+=(--remote-debug tcp://127.0.0.1:$((PORT + 5)))
	sleep 2
fi
RUN_TIMEOUT="${RUN_TIMEOUT:-300}" GODOT="$GODOT" tools/run_background.sh $SCENE ${FLAGS[@]+"${FLAGS[@]}"} -- \
	--join=127.0.0.1 --port=$JOIN --owner-token=$TOKEN "$@" > "$OUT/game.out" 2>&1 < /dev/null
code=$?
grep -aE "^MATCHFPS|SCRIPT ERROR" "$OUT/game.out"
grep -aE "^MATCHFPS" "$OUT/server.out"
grep -aE "SCRIPT ERROR" "$OUT/server.out" | sort | uniq -c | head -5
[ -n "$LISTENER" ] && wait "$LISTENER" && grep -aE "^(PROFILE|  +[0-9])" "$OUT/profile.out"
exit $code
