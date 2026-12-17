"""Incrementally encode completed shots and report stalls or missing renders."""
import time
from assemble import ready,compile_shot,assemble,parts,timeline,OUT
from datetime import datetime

pending=list(timeline)
last=time.monotonic()
while pending:
    for k in pending.copy():
        if (parts/(k+'.mp4')).exists():
            pending.remove(k)
        elif ready(k):
            compile_shot(k)
            pending.remove(k)
            last=time.monotonic()
    if pending:
        if time.monotonic()-last>600:
            raise SystemExit('Check render queue: '+', '.join(pending))
        print(datetime.now(),len(pending),'remaining, first:',pending[0],flush=True)
        time.sleep(24)
assemble()
