#!/usr/bin/env bash
# tools/stamp_studio.sh puts the studio's name in the Windows export preset, and nowhere else.
#   tests/tools/test_stamp_studio.sh
set -u
cd "$(dirname "$0")/../.." || exit 2
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
failed=0
check() { if [ "$1" = "$2" ]; then echo "PASS: $3"; else echo "FAIL: $3"; echo "  got:  $1"; echo "  want: $2"; failed=1; fi; }

cat >"$tmp/presets.cfg" <<'CFG'
[preset.0]

name="Windows Desktop"
platform="Windows Desktop"

[preset.0.options]

application/modify_resources=false
application/company_name=""
application/product_name=""
application/copyright="old"

[preset.1]

name="macOS"

[preset.1.options]

application/copyright=""
CFG
sed -e 's|^application/modify_resources=false|application/modify_resources=true|' \
	-e 's|^application/company_name=""|application/company_name="ESP Studios"|' \
	-e 's|^application/copyright="old"|application/copyright="© ESP Studios"|' "$tmp/presets.cfg" >"$tmp/want.cfg"
tools/stamp_studio.sh "$tmp/presets.cfg" >/dev/null
check "$(cat "$tmp/presets.cfg")" "$(cat "$tmp/want.cfg")" "company and copyright set on Windows, the rest untouched"
tools/stamp_studio.sh "$tmp/presets.cfg" >/dev/null
check "$(cat "$tmp/presets.cfg")" "$(cat "$tmp/want.cfg")" "a second run changes nothing"
printf '[preset.0]\n\nname="Windows Desktop"\n\n[preset.0.options]\n' >"$tmp/bare.cfg"
if tools/stamp_studio.sh "$tmp/bare.cfg" >/dev/null 2>&1; then check no-error error "a preset without the fields is an error"; else check error error "a preset without the fields is an error"; fi
[ $failed = 0 ] && echo "TEST PASS" || { echo "TEST FAIL"; exit 1; }
