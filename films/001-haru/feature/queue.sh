#!/bin/sh
set -eu
cd "$(dirname "$0")"
for shot in $(python3 -c 'from edit import shots; print(" ".join(k for k,v in shots.items() if v["kind"]=="set"))'); do
  if python3 -c "from edit import shots,OUT,RATE; import sys; sys.exit(int(len(list((OUT/'$shot').glob('f*.png')))!=shots['$shot']['d']*RATE))"; then continue; fi
  sh run.sh "$shot"
done
