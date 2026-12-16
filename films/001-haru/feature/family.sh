#!/bin/sh
set -eu
cd "$(dirname "$0")"
for shot in guess plum; do
 "${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}" -b --factory-startup --python-exit-code 1 -P family.py -- "$shot" "$@"
done
if [ "${1:-}" = motion ]; then
    python3 family_edit.py
fi
