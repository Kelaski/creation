#!/usr/bin/env bash
# Installs headless-capable Godot 4.7.2 (official Linux x86_64 build) and imports the project, so the
# headless checks run on a Linux machine with no editor: a cloud Claude session or GitHub Actions.
#   bash tools/setup_godot_linux.sh          # then: bash tests/tools/run_headless.sh combat_check
# Installs to $GODOT_DIR (default ~/.local/godot-4.7.2) and links `godot` into ~/.local/bin.
# Safe to rerun: skips the download when the binary is already there.
set -eu
cd "$(dirname "$0")/.."
VERSION=4.7.2-stable
ZIP=Godot_v${VERSION}_linux.x86_64.zip
SHA512=9aa00f7a605200940bce3027a567b782f49bd8e940dd06ae9e987bd65aee1b1467edd56ed84fcdcbdd44354bf613bdbb4e5d2913e925850368e150c59ed54c65
GODOT_DIR="${GODOT_DIR:-$HOME/.local/godot-4.7.2}"
BIN="$GODOT_DIR/Godot_v${VERSION}_linux.x86_64"
if [ ! -x "$BIN" ]; then
	mkdir -p "$GODOT_DIR"
	tmp=$(mktemp -d)
	curl -sSLf --retry 4 -o "$tmp/$ZIP" "https://github.com/godotengine/godot/releases/download/$VERSION/$ZIP"
	echo "$SHA512  $tmp/$ZIP" | sha512sum -c --quiet
	unzip -q -o "$tmp/$ZIP" -d "$GODOT_DIR"
	rm -rf "$tmp"
	chmod +x "$BIN"
fi
mkdir -p "$HOME/.local/bin"
ln -sf "$BIN" "$HOME/.local/bin/godot"
"$BIN" --version
# The first import of a fresh clone logs netfox autoload errors (the class cache doesn't exist yet);
# the second one is clean. Both exit 0.
"$BIN" --headless --import --path . > /dev/null 2>&1 || true
"$BIN" --headless --import --path . > /dev/null 2>&1
echo "Godot ready: $BIN (also ~/.local/bin/godot; put ~/.local/bin on PATH or set GODOT=$BIN)"
