#!/bin/sh
# Run from the repository root. Set RESHOOT=1 to replace all Blender photography.
set -eu
film=films/001-haru
cut=$film/cut
renders=renders/001-haru
out=$renders/master
export BLENDER="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
numpy="${NUMPY_PYTHON:-$(dirname "$BLENDER")/../Resources/5.3/python/bin/python3.13}"
mkdir -p "$out/letters" "$out/segments" .cache/swift
reshoot=${RESHOOT:-0}
for file in rain/rain.blend rain/reverse.png rain/move/0072.png; do
    if [ "$reshoot" = 1 ] || [ ! -s "$renders/$file" ]; then
        python3 "$film/production/build_rain.py" all
        reshoot=1
        break
    fi
done
if [ "$reshoot" = 1 ] || [ ! -s "$renders/face/haru.blend" ]; then
    "$BLENDER" -b --factory-startup --python-exit-code 1 -P "$film/production/face.py" --
    reshoot=1
fi
if [ "$reshoot" = 1 ] || [ ! -s "$out/plates/look0084.png" ] || [ ! -s "$out/plates/proof-red.png" ]; then
    sh "$cut/shoot.sh"
fi
(cd "$cut" && python3 -c 'import json, timeline as t; (t.OUT/"timeline.json").write_text(json.dumps(t.SHOTS))')
swift -module-cache-path "$PWD/.cache/swift" "$cut/lettering.swift" "$out"
"$numpy" "$cut/atmosphere.py"
"$numpy" "$cut/soundtrack.py"
python3 "$cut/edit.py"
ffmpeg -v error -xerror -i "$out/The-Keeping.mp4" -f null -
