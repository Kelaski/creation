#!/usr/bin/env bash
# Runs one headless check scene; fails if it doesn't print TEST PASS or any script error appears.
#   tests/tools/run_headless.sh movement_check
set -u
cd "$(dirname "$0")/../.."
GODOT="${GODOT:-$HOME/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64.exe}"
out=$(timeout 180 "$GODOT" --headless --path . "res://tests/headless/$1.tscn" 2>&1)
code=$?
echo "$out" | grep -E "^(PASS|FAIL|TEST)|SCRIPT ERROR"
if [ $code -ne 0 ] || ! echo "$out" | grep -q "^TEST PASS" || echo "$out" | grep -q "SCRIPT ERROR"; then
	echo "RESULT: FAIL ($1)"
	exit 1
fi
echo "RESULT: PASS ($1)"
