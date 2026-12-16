#!/bin/sh
set -eu
cd "$(dirname "$0")"
"${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}" -b --factory-startup --python-exit-code 1 -P valley.py -- mountains "$@"
