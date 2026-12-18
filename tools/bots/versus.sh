#!/usr/bin/env bash
# Plays N mirrored bot matches at once (same tactics on both sides unless files are given) and
# prints each result line. Usage: tools/bots/versus.sh <focus weapon or -> <N> [seconds] [candidate.json]
G="${GODOT:-$HOME/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64_console.exe}"
FOCUS="$1"; N="${2:-4}"; SECS="${3:-100}"; CAND="${4:-}"
OUT="${VERSUS_OUT:-.superpowers/versus}"; mkdir -p "$OUT/appdata"
for i in $(seq 1 "$N"); do
	args=(--port=$((28200 + i)) --seconds="$SECS" --seed=$((RANDOM + i)) --swap=$((i % 2)) --out="$OUT/v_$i.json")
	[ "$FOCUS" != "-" ] && args+=(--focus="$FOCUS")
	[ -n "$CAND" ] && args+=(--candidate="$CAND")
	APPDATA="$(cygpath -w "$PWD/$OUT/appdata" 2>/dev/null || echo "$PWD/$OUT/appdata")" timeout $((SECS + 150)) "$G" --headless --path . res://tools/bots/train_match.tscn -- "${args[@]}" >/dev/null 2>&1 &
done
wait
cat "$OUT"/v_*.json | tr '}' '\n' | grep -o '"focus.*\|"kills.*' | head -0
for i in $(seq 1 "$N"); do cat "$OUT/v_$i.json"; echo; done
