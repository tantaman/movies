#!/bin/sh
set -eu
cd "$(dirname "$0")"
root=../../../renders/001-haru
mkdir -p "$root/feature"
for key in "$@"; do
 kind=$(python3 -c "from edit import shots; print(shots['$key']['kind'])")
 case $kind in
   box) file="$root/rain/rain.blend";;
   portrait) file="$root/face/haru.blend";;
   set|card) file="--factory-startup";;
   *) continue;;
 esac
 "${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}" -b "$file" --python-exit-code 1 -P "$kind.py" -- "$key" ${MODE:-} > "$root/feature/$key.log" 2>&1 || { tail -15 "$root/feature/$key.log"; exit 1; }
done
