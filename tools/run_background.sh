#!/usr/bin/env bash
# Starts a test copy of the game that leaves the PC usable: it never captures the mouse, its window
# opens off screen, and it is muted (BackgroundRun, ui/main/background_run.gd). Use it for every
# windowed check or screenshot run on keter's PC; checks that need no picture run --headless instead.
#   tools/run_background.sh res://tests/tools/arena_shots.tscn -- arena=small out=C:/some/folder
#   CREATION_BACKGROUND=onscreen tools/run_background.sh ...   # same, but the window stays visible
# Everything after the scene goes to Godot as given. RUN_TIMEOUT (seconds, default 300) ends a run
# that hangs. Exits with Godot's code.
set -u
cd "$(dirname "$0")/.."
WIN_GODOT=$HOME/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64.exe
[ -x "$WIN_GODOT" ] && GODOT="${GODOT:-$WIN_GODOT}" || GODOT="${GODOT:-$(command -v godot4 || command -v godot)}"
[ $# -ge 1 ] || { echo "usage: tools/run_background.sh <res://scene.tscn> [godot args...]"; exit 2; }
SCENE=$1; shift
export CREATION_BACKGROUND="${CREATION_BACKGROUND:-1}"
exec timeout "${RUN_TIMEOUT:-300}" "$GODOT" --path . "$SCENE" "$@"
