#!/bin/sh
set -eu
cd "$(dirname "$0")"
export BLENDER="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
numpy="${NUMPY_PYTHON:-$(dirname "$BLENDER")/../Resources/5.3/python/bin/python3.13}"
base=../../../renders/001-haru
mkdir -p "$base/feature"
python3 ../production/build_crossing.py
python3 ../production/build_haru.py
if [ ! -e "$base/master/snow.mkv" ] || [ ! -e "$base/master/rain.mkv" ] || [ ! -e "$base/master/air.mkv" ]; then
  mkdir -p "$base/master"
  "$numpy" ../cut/atmosphere.py
fi
"$numpy" mix.py
for k in $(python3 -c 'from assemble import shots,ready; print(" ".join(k for k in shots if not ready(k)))'); do
  sh run.sh "$k"
done
python3 assemble.py --force
"$BLENDER" -b --factory-startup --python-exit-code 1 -P sequencer.py
"$numpy" verify_lights.py
