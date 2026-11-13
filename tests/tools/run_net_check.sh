#!/usr/bin/env bash
# Runs the two-instance prediction check and compares the logs.
#   tests/tools/run_net_check.sh lan    # direct, no added latency
#   tests/tools/run_net_check.sh lag    # through lag_proxy.py: 150 ms round trip, 5% loss each way
#   tests/tools/run_net_check.sh combat      # the player shoots the host's strafing player, direct
#   tests/tools/run_net_check.sh combat-lag  # the same through lag_proxy.py
#   tests/tools/run_net_check.sh dead-join   # the host's player is dead when the other joins: its health after it respawns
#   tests/tools/run_net_check.sh tag         # the host runs tag mode (--mode=tag); the other joins during the countdown
# GODOT can point at the Godot executable; exits 0 on a pass.
set -u
cd "$(dirname "$0")/../.."
GODOT="${GODOT:-$HOME/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64.exe}"
MODE="${1:-lan}"
OUT=".superpowers/net_check"
mkdir -p "$OUT"
HOST_PORT=27205
JOIN_PORT=$HOST_PORT
MAX_CORR=0.05
MAX_RATE=0.5
ARGS=""
HOST_ARGS=""
COMPARE=""
JOIN_AFTER=2
case "$MODE" in
	combat) ARGS="--combat"; COMPARE="--combat --min-hit 1.0 --max-view-lag 6" ;;
	combat-lag) ARGS="--combat"; COMPARE="--combat --min-hit 0.9 --max-view-lag 24" ;;
	dead-join) ARGS="--dead-join"; COMPARE="--dead-join" ;;
	tag) ARGS="--tag"; HOST_ARGS="--mode=tag"; COMPARE="--tag"; JOIN_AFTER=1 ;;
esac
LAGGED=0
case "$MODE" in lag|combat-lag) LAGGED=1 ;; esac
if [ $LAGGED = 1 ]; then
	JOIN_PORT=27206
	MAX_CORR=0.25
	MAX_RATE=1.0
	python -I tests/tools/lag_proxy.py --listen $JOIN_PORT --target $HOST_PORT --delay-ms ${LAG_DELAY:-75} --loss ${LAG_LOSS:-0.05} --seconds 70 &
	PROXY=$!
fi
"$GODOT" --headless --path . res://tests/headless/net_check.tscn -- --host --port=$HOST_PORT --log="$OUT/host-$MODE.log" $ARGS $HOST_ARGS > "$OUT/host-$MODE.out" 2>&1 &
HOST=$!
sleep $JOIN_AFTER
timeout 60 "$GODOT" --headless --path . res://tests/headless/net_check.tscn -- --join=127.0.0.1 --port=$JOIN_PORT --log="$OUT/client-$MODE.log" $ARGS > "$OUT/client-$MODE.out" 2>&1
wait $HOST
[ $LAGGED = 1 ] && kill $PROXY 2>/dev/null
python -I tests/tools/compare_net.py "$OUT/host-$MODE.log" "$OUT/client-$MODE.log" --max-corr $MAX_CORR --max-rate $MAX_RATE $COMPARE
