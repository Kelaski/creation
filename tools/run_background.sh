#!/usr/bin/env bash
# Starts a test copy of the game that leaves the PC usable. On Windows it runs on a separate, hidden
# desktop (tools/hidden_desktop): its window never takes focus or shows over yours, and it still
# renders on the GPU, so screenshots work. In the game, BackgroundRun (ui/main/background_run.gd)
# also keeps the mouse free and mutes it. Use this for every windowed check or screenshot run on
# keter's PC; checks that need no picture run --headless instead.
#   tools/run_background.sh res://tests/tools/arena_shots.tscn -- arena=small out=C:/some/folder
#   CREATION_BACKGROUND=onscreen tools/run_background.sh ...   # on your desktop, to watch it (takes focus)
# Everything after the scene goes to Godot as given. RUN_TIMEOUT (seconds, default 300) ends a run
# that hangs. Exits with Godot's code. `tools/run_background.sh --prepare` only builds the helper
# (scripts that start several copies at once call it first).
set -u
cd "$(dirname "$0")/.."
WIN_GODOT=$HOME/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64.exe
[ -x "$WIN_GODOT" ] && GODOT="${GODOT:-$WIN_GODOT}" || GODOT="${GODOT:-$(command -v godot4 || command -v godot)}"
[ $# -ge 1 ] || { echo "usage: tools/run_background.sh <res://scene.tscn> [godot args...]"; exit 2; }
SCENE=$1; shift
export CREATION_BACKGROUND="${CREATION_BACKGROUND:-1}"
LAUNCH=()
if [ "$CREATION_BACKGROUND" != onscreen ] && command -v powershell.exe > /dev/null && command -v cygpath > /dev/null; then
	SRC=tools/hidden_desktop/HiddenDesktop.cs
	EXE=.superpowers/bin/HiddenDesktop.exe
	if [ ! -f "$EXE" ] || [ "$SRC" -nt "$EXE" ]; then
		mkdir -p .superpowers/bin
		rm -f "$EXE"
		powershell.exe -NoProfile -ExecutionPolicy Bypass -Command \
			"Add-Type -Path '$(cygpath -w "$SRC")' -OutputAssembly '$(cygpath -w "$EXE")' -OutputType ConsoleApplication" \
			|| { echo "FAIL: could not build $EXE"; exit 3; }
	fi
	LAUNCH=("$EXE")
fi
[ "$SCENE" = --prepare ] && exit 0
exec timeout "${RUN_TIMEOUT:-300}" ${LAUNCH[@]+"${LAUNCH[@]}"} "$GODOT" --path . "$SCENE" "$@"
