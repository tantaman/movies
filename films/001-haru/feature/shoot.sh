#!/bin/sh
set -eu
cd "$(dirname "$0")"
export HARU_RELEASE=1
base=../../../renders/001-haru
out=$base/release
mkdir -p "$out/logs" "$out/preview"
for key in "$@"; do
  info=$(python3 plan.py "$key")
  kind=$(printf '%s\n' "$info" | head -1)
  file=$(printf '%s\n' "$info" | tail -1)
  echo "$(date -u)  $key  $kind"
  log="$out/logs/$key.log"
  "${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}" -b "$file" --python-exit-code 1 -P "$kind.py" -- "$key" ${MODE:-resume} > "$log" 2>&1 || { tail -18 "$log"; exit 1; }
  grep 'Saved:' "$log" | tail -1
done
