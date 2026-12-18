#!/usr/bin/env bash
# Builds our Godot 4.8 for Windows: the official source plus the two fixes in tools/engine/patches that a
# separate render thread needs (docs/decisions/2026-12-18-godot-4-8-render-thread.md). Takes a while.
#   tools/engine/build.sh template    # the release template tools/release.sh uses, into its engine folder
#   tools/engine/build.sh editor      # an editor with the same fixes, to time and test with
# Needs git, gh, Python 3 and 10 GB free. Everything lands in $ENGINE_BUILD (default ~/Documents/godot-build).
# It is built with LLVM MinGW, not Visual Studio: that build runs GDScript about 60% slower.
set -euo pipefail
cd "$(dirname "$0")/../.."
REPO=$(pwd)
WHAT=${1:-}
OUT=${CREATION_ENGINE:-${CREATION_RELEASE_CACHE:-$HOME/.cache/creation-release}/engine-4.8}
BUILD=${ENGINE_BUILD:-$HOME/Documents/godot-build}
TAG=4.8-stable
MINGW_TAG=20261215
MINGW=llvm-mingw-$MINGW_TAG-ucrt-x86_64
MINGW_SHA256=3a8a99a53ba23f48e8f9c41214e3170a97aeb1b0b7d9dd2eb4e2c514669a2797
case "$WHAT" in
	template) target=template_release ;;
	editor) target=editor ;;
	*) grep '^#   ' "$0" | cut -c5-; exit 2 ;;
esac
mkdir -p "$BUILD" "$OUT"
cd "$BUILD"
if [ ! -d src ]; then
	git clone -q --depth 1 --branch "$TAG" https://github.com/godotengine/godot.git src
fi
git -C src checkout -q -- servers
for p in "$REPO"/tools/engine/patches/*.patch; do git -C src apply "$p"; done
if [ ! -d "$MINGW" ]; then
	gh release download "$MINGW_TAG" -R mstorsjo/llvm-mingw -p "$MINGW.zip" --clobber
	echo "$MINGW_SHA256  $MINGW.zip" | sha256sum -c --quiet -
	unzip -oq "$MINGW.zip"
	rm "$MINGW.zip"
fi
[ -d venv ] || python -m venv venv
venv/Scripts/python -m pip install -q scons zstandard
export LOCALAPPDATA BUILD_NAME=creation
LOCALAPPDATA=$(cygpath -w "$BUILD/local")
mkdir -p local
cd src
for s in d3d12_sdk_windows accesskit angle; do
	[ -f "../local/$s.done" ] || { env -u MSYSTEM ../venv/Scripts/python "misc/scripts/install_$s.py" && touch "../local/$s.done"; }
done
export PATH="$BUILD/$MINGW/bin:$PATH"
env -u MSYSTEM nice -n 19 ../venv/Scripts/scons platform=windows "target=$target" arch=x86_64 production=yes \
	use_mingw=yes use_llvm=yes "mingw_prefix=$(cygpath -m "$BUILD/$MINGW")" d3d12=yes "-j${JOBS:-$(nproc)}"
exe=bin/godot.windows.$target.x86_64.llvm.exe
[ "$WHAT" = template ] && name=windows_release_x86_64.exe || name=godot-4.8-creation.exe
cp "$exe" "$OUT/$name"
echo "== $OUT/$name"
