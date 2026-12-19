#!/usr/bin/env bash
# Writes the studio's name into the Windows preset of an export_presets.cfg: what Windows shows as the
# program's company and copyright. tools/release.sh runs it on its own copy for every build, so the
# local export_presets.cfg is never changed. Linux programs have no such fields.
#   tools/stamp_studio.sh <export_presets.cfg>
set -euo pipefail
STUDIO="ESP Studios"
cfg=${1:?usage: tools/stamp_studio.sh <export_presets.cfg>}
awk -v studio="$STUDIO" '
	/^name=/ { windows = ($0 ~ /"Windows Desktop"/) }
	windows && /^application\/modify_resources=/ { print "application/modify_resources=true"; next }
	windows && /^application\/company_name=/ { print "application/company_name=\"" studio "\""; next }
	windows && /^application\/copyright=/ { print "application/copyright=\"© " studio "\""; next }
	{ print }
' "$cfg" >"$cfg.tmp" && mv "$cfg.tmp" "$cfg"
for line in "application/modify_resources=true" "application/company_name=\"$STUDIO\"" "application/copyright=\"© $STUDIO\""; do
	grep -qF "$line" "$cfg" || { echo "stamp_studio: could not set $line in $cfg" >&2; exit 1; }
done
echo "== Windows: company and copyright are $STUDIO"
