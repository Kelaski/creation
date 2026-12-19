#!/usr/bin/env bash
# Times a whole ten-player match (tests/tools/match_fps_probe.gd): a headless server process and your
# game on a hidden desktop, with their own user folder so your settings stay alone.
#   tests/tools/run_match_fps.sh [the probe's options]
#   LAG_MS=75 tests/tools/run_match_fps.sh ...    # your game that far from the server, each way, 2% loss
#   LAG_LOSS=0.1 loses more; PORT and OUT (a folder) of its own let a second match run beside the first
#   GUESTS=3 LAG_MS=75 tests/tools/run_match_fps.sh ...  # times the server: you and 3 more players, each lagged
#   PROFILE=1 tests/tools/run_match_fps.sh ...   # also lists the scripts' functions by cost (slows the game)
# Ends only the processes it started.
set -u
cd "$(dirname "$0")/../.."
WIN_GODOT=$HOME/Downloads/Godot_v4.8-stable_win64.exe/Godot_v4.8-stable_win64.exe
[ -x "$WIN_GODOT" ] && GODOT="${GODOT:-$WIN_GODOT}" || GODOT="${GODOT:-$(command -v godot4 || command -v godot)}"
OUT=${OUT:-.superpowers/match_fps}
mkdir -p "$OUT/appdata"
# The games write their own logs: with stderr sent to a file or a pipe, this build takes 4 to 15 ms over
# each error it prints, and a joiner on a bad connection then never catches up (a release does not).
LOGS=$(cd "$OUT" && (pwd -W 2>/dev/null || pwd))
rm -f "$OUT"/*.out
PORT=${PORT:-27480}
TOKEN="fps-$$-$RANDOM"
SCENE=res://tests/tools/match_fps_probe.tscn
command -v cygpath > /dev/null && export APPDATA="$(cygpath -w "$PWD/$OUT/appdata")"
tools/run_background.sh --prepare || exit 1
LISTENER=
SERVER_FLAGS=
if [ -n "${PROFILE:-}" ] && [ -n "${GUESTS:-}" ]; then  # with guests it is the server that is profiled
	timeout "${RUN_TIMEOUT:-300}" "$GODOT" --headless --path . --script res://tests/tools/profile_listener.gd -- \
		--port=$((PORT + 5)) ${PROFILE_ARGS:-} > "$OUT/profile.out" 2>&1 &
	LISTENER=$!
	SERVER_FLAGS="--remote-debug tcp://127.0.0.1:$((PORT + 5))"
	sleep 2
fi
timeout "${RUN_TIMEOUT:-300}" "$GODOT" --headless --path . $SCENE $SERVER_FLAGS --log-file "$LOGS/server.out" -- --server --port=$PORT --dual-port=$((PORT + 1)) \
	--owner-token=$TOKEN "$@" > /dev/null 2>&1 &
SERVER=$!
PROXY=
JOIN=$PORT
OTHERS=
trap 'kill $SERVER $LISTENER $PROXY $OTHERS 2>/dev/null' EXIT
trap 'exit 130' INT TERM
if [ -n "${LAG_MS:-}" ]; then
	JOIN=$((PORT + 7))
	python -I tests/tools/lag_proxy.py --listen $JOIN --target $PORT --delay-ms "$LAG_MS" --loss "${LAG_LOSS:-0.02}" \
		--seconds "${RUN_TIMEOUT:-300}" &
	PROXY=$!
fi
sleep 1
FLAGS=(${GAME_FLAGS:-})
if [ -n "${GUESTS:-}" ]; then
	for i in $(seq 1 "$GUESTS"); do
		P=$((PORT + 1))  # the first port is the owner's alone
		if [ -n "${LAG_MS:-}" ]; then
			P=$((PORT + 10 + i))
			python -I tests/tools/lag_proxy.py --listen $P --target $((PORT + 1)) --delay-ms "$LAG_MS" --loss "${LAG_LOSS:-0.02}" \
				--seconds "${RUN_TIMEOUT:-300}" &
			OTHERS="$OTHERS $!"
		fi
		timeout "${RUN_TIMEOUT:-300}" "$GODOT" --headless --path . $SCENE --log-file "$LOGS/guest$i.out" -- --join=127.0.0.1 --port=$P --guest=$i \
			--fps=144 "$@" > /dev/null 2>&1 &
		OTHERS="$OTHERS $!"
	done
	timeout "${RUN_TIMEOUT:-300}" "$GODOT" --headless --path . $SCENE --log-file "$LOGS/game.out" -- --join=127.0.0.1 --port=$JOIN \
		--owner-token=$TOKEN --guests="$GUESTS" --fps=144 "$@" > /dev/null 2>&1 < /dev/null
	grep -aE "^MATCHFPS (FAIL|server)|SCRIPT ERROR" "$OUT/game.out"
	wait $SERVER
	grep -aE "^MATCHFPS" "$OUT/server.out"
	grep -ahE "SCRIPT ERROR" "$OUT/server.out" "$OUT"/guest*.out | sort | uniq -c | head -5
	[ -n "$LISTENER" ] && wait "$LISTENER" && grep -aE "^(PROFILE|  +[0-9])" "$OUT/profile.out"
	exit 0
fi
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
