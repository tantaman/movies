#!/bin/sh
set -eu
blender="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
for scene in rain/rain face/haru; do
    "$blender" -b "renders/001-haru/$scene.blend" --python-exit-code 1 -P films/001-haru/cut/photography.py
done
