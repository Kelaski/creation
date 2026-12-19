#!/usr/bin/env bash
# Runs the two-instance prediction check and compares the logs.
#   tests/tools/run_net_check.sh lan    # direct, no added latency
#   tests/tools/run_net_check.sh lag    # through lag_proxy.py: 150 ms round trip, 5% loss each way
#   tests/tools/run_net_check.sh combat      # the player shoots the host's strafing player, direct
#   tests/tools/run_net_check.sh combat-lag  # the same through lag_proxy.py
#   tests/tools/run_net_check.sh combat-dual # combat, the host listening on two ports at once (DualPeer, the server-process
#                                            # prototype); the joiner comes through the second
#   tests/tools/run_net_check.sh server      # a server with no player (Main --server), its owner's game and a friend
#                                            # (tests/headless/server_net_check.gd)
#   tests/tools/run_net_check.sh local       # the host's game starts its own server process and plays as its owner
#   tests/tools/run_net_check.sh dead-join   # the host's player is dead when the other joins: its health after it respawns
#   tests/tools/run_net_check.sh door        # a door in the joiner's path: it opens it (Interact) and walks through
#   tests/tools/run_net_check.sh door-lag    # the same through lag_proxy.py
#   tests/tools/run_net_check.sh respawn     # both players die away from their spawns and respawn: neither game may draw
#                                            # one where it died once it is back (respawn-lag: through lag_proxy.py)
#   tests/tools/run_net_check.sh respawn-lost  # respawn through lag_proxy.py with no random loss; the packet that
#                                            # announces the respawn is always the one lost
#   tests/tools/run_net_check.sh bat         # the movement track holding the bat, swinging (a dash each) all along
#   tests/tools/run_net_check.sh bat-lag     # the same through lag_proxy.py
#   tests/tools/run_net_check.sh tag         # the host runs tag mode (--mode=tag); the other joins during the countdown
#   tests/tools/run_net_check.sh lobby       # three games through Main (tests/headless/lobby_net_check.gd): the lobby,
#                                            # a free-for-all, a tag match, a mid-match join, the host quitting
#   tests/tools/run_net_check.sh crowd [N]      # N joiners (default 3) play the combat track against the host, direct:
#                                            # reports each game's frame cost and smoothness (net_smooth.py), no pass/fail
#   tests/tools/run_net_check.sh crowd-lag [N]  # the same, each joiner through its own lag_proxy.py
#   tests/tools/run_net_check.sh lobby medium  # the same with the host picking that map size (small | medium | large)
#   tests/tools/run_net_check.sh bots [N]    # the host's map runs N bots (default 4); a joiner must see them where
#                                            # the host has them, and the same kills (tests/headless/bot_net_check.gd)
#   tests/tools/run_net_check.sh scrapyard   # two games through Main (tests/headless/scrapyard_net_check.gd): Scrapyard
#                                            # picked in the room, robots come in, the joiner shoots one, the robots
#                                            # win, the end screen, back in the lobby
# NET_SLOT=<1-9>: lobby and scrapyard runs side by side, each slot with its own ports and log folder
# (.superpowers/net_check/slot<n>).
# LOBBY_SPAWNS=<joiner's>,<host's>: the lobby check's free-for-all starts on these arena spawns
# (SpawnE,SpawnA); a run whose joiner never gets its kill logs the line to repeat it with.
# Exits 0 on a pass.
set -u
cd "$(dirname "$0")/../.."
# GODOT can point at the Godot 4.8 executable. Unset: the Windows build this project is made with,
# or else `godot` on the PATH (Linux, macOS).
WIN_GODOT=$HOME/Downloads/Godot_v4.8-stable_win64.exe/Godot_v4.8-stable_win64.exe
[ -x "$WIN_GODOT" ] && GODOT="${GODOT:-$WIN_GODOT}" || GODOT="${GODOT:-$(command -v godot4 || command -v godot)}"
# Python 3: `python` (Windows), or `python3` where only that exists (most Linux distributions).
PYTHON="${PYTHON:-$(command -v python || command -v python3)}"
MODE="${1:-lan}"
SLOT="${NET_SLOT:-0}"
OUT=".superpowers/net_check"
[ "$SLOT" = 0 ] || OUT="$OUT/slot$SLOT"
mkdir -p "$OUT"

# server: a server with no player (Main --server, two ports), the owner's game on the first port with
# the shared token, a friend on the second (tests/headless/server_net_check.gd). Each game's last
# RESULT line counts; its output must be free of missing-node and script errors.
if [ "$MODE" = server ]; then
	PORT=27440
	DUAL=27441
	TOKEN="check-$$-$RANDOM"
	PIDS=""
	cleanup() { for p in $PIDS; do kill "$p" 2>/dev/null; done; PIDS=""; }
	trap cleanup EXIT
	trap 'cleanup; exit 130' INT TERM
	rm -f "$OUT"/server-*.log "$OUT"/server-*.out
	game() {  # role, Main's connection flags...
		local role=$1; shift
		timeout 120 "$GODOT" --headless --path . res://tests/headless/server_net_check.tscn -- "$@" --role=$role --log="$OUT/server-$role.log" > "$OUT/server-$role.out" 2>&1 &
		PIDS="$PIDS $!"
	}
	game server --server --port=$PORT --dual-port=$DUAL --owner-token=$TOKEN
	sleep 1
	game owner --join=127.0.0.1 --port=$PORT --owner-token=$TOKEN
	sleep 1
	game friend --join=127.0.0.1 --port=$DUAL
	sleep 1
	game intruder --join=127.0.0.1 --port=$PORT
	wait $PIDS
	fail=0
	for role in server owner friend intruder; do
		log="$OUT/server-$role.log"
		echo "== $role"
		[ -f "$log" ] && grep -E "^(PASS|FAIL|RESULT)" "$log"
		if [ "$(grep "^RESULT" "$log" 2>/dev/null | tail -1)" != "RESULT PASS" ]; then
			echo "FAIL $role: its last RESULT is not PASS"
			fail=1
		fi
		errs=$(grep -E "Node not found|Failed to find spawner|SCRIPT ERROR|is_inside_tree" "$OUT/server-$role.out" 2>/dev/null)
		if [ -n "$errs" ]; then
			echo "FAIL $role: errors in its output:"
			echo "$errs" | head -10
			fail=1
		fi
	done
	[ $fail = 0 ] && echo "RESULT: PASS (server)" || echo "RESULT: FAIL (server)"
	exit $fail
fi
# local: the host's game starts its own server process (Main --host --local-server) and plays as its
# owner; a friend joins the server's second port; another host's game ends its own server mid-lobby
# (tests/headless/server_net_check.gd).
if [ "$MODE" = local ]; then
	PORT=27450
	PIDS=""
	cleanup() { for p in $PIDS; do kill "$p" 2>/dev/null; done; PIDS=""; }
	trap cleanup EXIT
	trap 'cleanup; exit 130' INT TERM
	rm -f "$OUT"/local-*.log "$OUT"/local-*.out
	# Each game's server writes its own log here, never the player's user://local_server.log.
	ABS_OUT=$(cd "$OUT" && (pwd -W 2>/dev/null || pwd))
	timeout 120 "$GODOT" --headless --path . res://tests/headless/server_net_check.tscn -- --host --local-server --port=$PORT --role=launcher --server-log="$ABS_OUT/local-launcher-server.log" --log="$OUT/local-launcher.log" > "$OUT/local-launcher.out" 2>&1 &
	PIDS="$PIDS $!"
	sleep 3
	timeout 120 "$GODOT" --headless --path . res://tests/headless/server_net_check.tscn -- --join=127.0.0.1 --port=$((PORT + 1)) --role=friend --log="$OUT/local-friend.log" > "$OUT/local-friend.out" 2>&1 &
	PIDS="$PIDS $!"
	timeout 120 "$GODOT" --headless --path . res://tests/headless/server_net_check.tscn -- --host --local-server --port=$((PORT + 10)) --role=crash --server-log="$ABS_OUT/local-crash-server.log" --log="$OUT/local-crash.log" > "$OUT/local-crash.out" 2>&1 &
	PIDS="$PIDS $!"
	wait $PIDS
	fail=0
	for role in launcher friend crash; do
		log="$OUT/local-$role.log"
		echo "== $role"
		[ -f "$log" ] && grep -E "^(PASS|FAIL|RESULT)" "$log"
		if [ "$(grep "^RESULT" "$log" 2>/dev/null | tail -1)" != "RESULT PASS" ]; then
			echo "FAIL $role: its last RESULT is not PASS"
			fail=1
		fi
		errs=$(grep -E "Node not found|Failed to find spawner|SCRIPT ERROR|is_inside_tree" "$OUT/local-$role.out" 2>/dev/null)
		if [ -n "$errs" ]; then
			echo "FAIL $role: errors in its output:"
			echo "$errs" | head -10
			fail=1
		fi
	done
	[ $fail = 0 ] && echo "RESULT: PASS (local)" || echo "RESULT: FAIL (local)"
	exit $fail
fi
# lobby: host, joiner A, then joiner B once the host's tag match runs (the host writes a marker file).
# Each game logs PASS/FAIL lines and RESULT; every game's output must be free of missing-node and
# script errors. Its own port, and every game started is killed on any way out.
# bots: the host's map runs bots (--bots=N); a joiner watches them (tests/headless/bot_net_check.gd).
if [ "$MODE" = bots ]; then
	PORT=27470
	N="${2:-4}"
	OUT="$OUT/bots"
	mkdir -p "$OUT"
	rm -f "$OUT"/bots-*.log "$OUT"/bots-*.out
	timeout 100 "$GODOT" --headless --path . res://tests/headless/bot_net_check.tscn -- --host --port=$PORT --bots=$N --bot-level=hard --log="$OUT/bots-host.log" > "$OUT/bots-host.out" 2>&1 &
	HOST=$!
	sleep 3
	timeout 80 "$GODOT" --headless --path . res://tests/headless/bot_net_check.tscn -- --join=127.0.0.1 --port=$PORT --log="$OUT/bots-client.log" > "$OUT/bots-client.out" 2>&1
	wait $HOST
	fail=0
	for role in host client; do
		if grep -E "SCRIPT ERROR|Node not found|Invalid (call|access|get|set)" "$OUT/bots-$role.out"; then
			echo "FAIL $role: errors in its output ($OUT/bots-$role.out)"; fail=1
		fi
	done
	"$PYTHON" -I tests/tools/compare_bots.py "$OUT/bots-host.log" "$OUT/bots-client.log" "$N" || fail=1
	exit $fail
fi
# scrapyard: two games through Main (tests/headless/scrapyard_net_check.gd). Each game's last RESULT
# line counts; its output must be free of missing-node and script errors.
if [ "$MODE" = scrapyard ]; then
	PORT=$((27450 + SLOT * 100))
	OUT="$OUT/scrapyard"
	mkdir -p "$OUT"
	PIDS=""
	cleanup() { for p in $PIDS; do kill "$p" 2>/dev/null; done; PIDS=""; }
	trap cleanup EXIT
	trap 'cleanup; exit 130' INT TERM
	rm -f "$OUT"/scrap-*.log "$OUT"/scrap-*.out
	game() {  # role, Main's connection flags...
		local role=$1; shift
		timeout 170 "$GODOT" --headless --path . res://tests/headless/scrapyard_net_check.tscn -- "$@" --port=$PORT --role=$role --log="$OUT/scrap-$role.log" > "$OUT/scrap-$role.out" 2>&1 &
		PIDS="$PIDS $!"
	}
	game host --host
	sleep 1
	game a --join=127.0.0.1
	wait $PIDS
	PIDS=""
	fail=0
	for role in host a; do
		log="$OUT/scrap-$role.log"
		echo "== $role"
		[ -f "$log" ] && grep -E "^(PASS|FAIL|RESULT)" "$log"
		if ! grep -q "^RESULT PASS" "$log" 2>/dev/null; then
			echo "FAIL $role: no RESULT PASS"
			fail=1
		fi
		errs=$(grep -E "Node not found|Failed to find spawner|SCRIPT ERROR|is_inside_tree" "$OUT/scrap-$role.out" 2>/dev/null)
		if [ -n "$errs" ]; then
			echo "FAIL $role: errors in its output:"
			echo "$errs" | head -10
			fail=1
		fi
	done
	[ $fail -eq 0 ] && echo "RESULT PASS" || echo "RESULT FAIL"
	exit $fail
fi

if [ "$MODE" = lobby ]; then
	PORT=$((27430 + SLOT * 100))
	MAP="${2:-small}"
	OUT="$OUT/lobby-$MAP"  # per-map subfolder: running small/medium/large back-to-back (every
	                       # multi-arena verification needs this) must not let the next map's run
	                       # overwrite the previous map's logs via the rm -f below.
	mkdir -p "$OUT"
	PIDS=""
	cleanup() { for p in $PIDS; do kill "$p" 2>/dev/null; done; PIDS=""; }
	trap cleanup EXIT
	trap 'cleanup; exit 130' INT TERM  # interrupted: no report
	MARKER="$OUT/lobby-tag-running"
	rm -f "$MARKER" "$OUT"/lobby-*.log "$OUT"/lobby-*.out
	game() {  # role, Main's connection flags...
		local role=$1; shift
		timeout 150 "$GODOT" --headless --path . res://tests/headless/lobby_net_check.tscn -- "$@" --port=$PORT --role=$role --log="$OUT/lobby-$role.log" --marker="$MARKER" --map=$MAP --marker-spawns > "$OUT/lobby-$role.out" 2>&1 &
		PIDS="$PIDS $!"
	}
	game host --host
	HOST=$!
	sleep 1
	game a --join=127.0.0.1
	A=$!
	for _ in $(seq 1 240); do  # up to 120 s for the tag match
		[ -f "$MARKER" ] && break
		kill -0 $HOST 2>/dev/null || break
		sleep 0.5
	done
	if [ -f "$MARKER" ]; then
		game b --join=127.0.0.1
	else
		echo "FAIL the host never started the tag match (no $MARKER); joiner B not started"
	fi
	wait $PIDS
	fail=0
	[ -f "$MARKER" ] || fail=1
	for role in host a b; do
		log="$OUT/lobby-$role.log"
		echo "== $role"
		[ -f "$log" ] && grep -E "^(PASS|FAIL|RESULT)" "$log"
		if ! grep -q "^RESULT PASS" "$log" 2>/dev/null; then
			echo "FAIL $role: no RESULT PASS"
			fail=1
		fi
		errs=$(grep -E "Node not found|Failed to find spawner|SCRIPT ERROR|is_inside_tree" "$OUT/lobby-$role.out" 2>/dev/null)
		if [ -n "$errs" ]; then
			echo "FAIL $role: errors in its output:"
			echo "$errs" | head -10
			fail=1
		fi
		noise=$(grep -c "Attempt to disconnect a nonexistent connection" "$OUT/lobby-$role.out" 2>/dev/null)
		[ "${noise:-0}" != 0 ] && echo "NOTE $role: $noise 'Attempt to disconnect a nonexistent connection' lines"
	done
	[ $fail = 0 ] && echo "RESULT: PASS (lobby, $MAP)" || echo "RESULT: FAIL (lobby, $MAP)"
	exit $fail
fi
# crowd: a host and N joiners in combat, everyone moving; each game's FRM lines go to net_smooth.py.
if [ "$MODE" = crowd ] || [ "$MODE" = crowd-lag ]; then
	N="${2:-3}"
	PORT=27305
	PIDS=""
	cleanup() { for p in $PIDS; do kill "$p" 2>/dev/null; done; PIDS=""; }
	trap cleanup EXIT
	trap 'cleanup; exit 130' INT TERM
	rm -f "$OUT"/crowd-*.log "$OUT"/crowd-*.out
	timeout 120 "$GODOT" --headless --path . res://tests/headless/net_check.tscn -- --host --port=$PORT --combat --crowd --log="$OUT/crowd-host.log" > "$OUT/crowd-host.out" 2>&1 &
	HOST=$!
	PIDS="$PIDS $HOST"
	sleep 2
	JOINERS=""
	for i in $(seq 1 "$N"); do
		JP=$PORT
		if [ "$MODE" = crowd-lag ]; then
			JP=$((PORT + i))
			"$PYTHON" -I tests/tools/lag_proxy.py --listen $JP --target $PORT --delay-ms ${LAG_DELAY:-75} --loss ${LAG_LOSS:-0.05} --seconds 100 &
			PIDS="$PIDS $!"
		fi
		timeout 90 "$GODOT" --headless --path . res://tests/headless/net_check.tscn -- --join=127.0.0.1 --port=$JP --combat --log="$OUT/crowd-$i.log" > "$OUT/crowd-$i.out" 2>&1 &
		JOINERS="$JOINERS $!"
		PIDS="$PIDS $!"
		sleep 1
	done
	wait $JOINERS
	wait $HOST
	errs=$(grep -h "SCRIPT ERROR" "$OUT"/crowd-*.out | sort | uniq -c)
	[ -n "$errs" ] && echo "$errs"
	logs="$OUT/crowd-host.log"
	for i in $(seq 1 "$N"); do logs="$logs $OUT/crowd-$i.log"; done
	"$PYTHON" -I tests/tools/net_smooth.py $logs
	exit 0
fi
# Never the game's own port (NetSession.DEFAULT_PORT): a match being played on this PC holds it, and the
# joiner here would knock on that one.
HOST_PORT=27215
JOIN_PORT=$HOST_PORT
MAX_CORR=0.05
MAX_RATE=0.5
ARGS=""
HOST_ARGS=""
COMPARE=""
JOIN_AFTER=2
CONTROL_PORT=0
case "$MODE" in
	combat) ARGS="--combat"; COMPARE="--combat --min-hit 1.0 --max-view-lag 13" ;;
	combat-dual) ARGS="--combat"; COMPARE="--combat --min-hit 1.0 --max-view-lag 13"
		# server-process prototype: the host listens on two ports at once (DualPeer); the joiner
		# comes through the second, which stands in for Steam
		JOIN_PORT=27217; HOST_ARGS="--dual-port=$JOIN_PORT" ;;
	combat-lag) ARGS="--combat"; COMPARE="--combat --min-hit 0.9 --max-view-lag 51" ;;
	dead-join) ARGS="--dead-join"; COMPARE="--dead-join" ;;
	respawn|respawn-lag) ARGS="--respawn"; COMPARE="--respawn" ;;
	respawn-lost) ARGS="--respawn"; COMPARE="--respawn"; CONTROL_PORT=27218
		HOST_ARGS="--blackout-port=$CONTROL_PORT"; LAG_LOSS=0 ;;
	tag) ARGS="--tag"; HOST_ARGS="--mode=tag"; COMPARE="--tag"; JOIN_AFTER=1 ;;
	door|door-lag) ARGS="--door"; COMPARE="--door" ;;
	bat|bat-lag) ARGS="--bat"; HOST_ARGS="--weapon=bat"; COMPARE="--bat" ;;
esac
LAGGED=0
case "$MODE" in lag|combat-lag|door-lag|respawn-lag|respawn-lost|bat-lag) LAGGED=1 ;; esac
if [ $LAGGED = 1 ]; then
	JOIN_PORT=27216
	MAX_CORR=0.25
	MAX_RATE=1.0
	"$PYTHON" -I tests/tools/lag_proxy.py --listen $JOIN_PORT --target $HOST_PORT --delay-ms ${LAG_DELAY:-75} --loss ${LAG_LOSS:-0.05} --control $CONTROL_PORT --seconds 70 &
	PROXY=$!
fi
"$GODOT" --headless --path . res://tests/headless/net_check.tscn -- --host --port=$HOST_PORT --log="$OUT/host-$MODE.log" $ARGS $HOST_ARGS > "$OUT/host-$MODE.out" 2>&1 &
HOST=$!
sleep $JOIN_AFTER
timeout 60 "$GODOT" --headless --path . res://tests/headless/net_check.tscn -- --join=127.0.0.1 --port=$JOIN_PORT --log="$OUT/client-$MODE.log" $ARGS > "$OUT/client-$MODE.out" 2>&1
wait $HOST
[ $LAGGED = 1 ] && kill $PROXY 2>/dev/null
"$PYTHON" -I tests/tools/compare_net.py "$OUT/host-$MODE.log" "$OUT/client-$MODE.log" --max-corr $MAX_CORR --max-rate $MAX_RATE $COMPARE
