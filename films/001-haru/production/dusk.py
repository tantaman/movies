"""Offline editorial study. Pass --stage to also build the editable Blender layout."""
import argparse
import json
from pathlib import Path
import runpy
import subprocess
import sys

film = Path(__file__).resolve().parents[1]
root = film.parents[1]
sys.path.insert(0, str(root))
from studio.run import blender

out = root/'renders'/film.name/'dusk'
out.mkdir(exist_ok=True, parents=True)
shot = json.loads((film/'edit/dusk.json').read_text())
parser = argparse.ArgumentParser()
parser.add_argument('--stage', action='store_true')
args = parser.parse_args()
runpy.run_path(str(film/'sound/box.py'))['build'](shot, out)

# Hold each still for the specified number of frames, without interpolating motion.
cuts = shot['cuts']
starts = [c['frame'] for c in cuts] + [shot['frames']+1]
if starts[0] != 1 or starts != sorted(set(starts)):
    raise ValueError('Invalid cut order')
cmd = ['ffmpeg','-v','error','-y']
filters = []
for i, cut in enumerate(cuts):
    n = starts[i+1]-starts[i]
    cmd += ['-framerate',str(shot['fps']),'-i',str(film/'art/dusk'/(cut['name']+'.png'))]
    filters.append(f'[{i}:v]pad=ceil(iw/2)*2:ceil(ih/2)*2,format=yuv420p,loop=loop={n-1}:size=1:start=0[v{i}]')
filters.append(''.join(f'[v{i}]' for i in range(len(cuts))) +
               f"concat=n={len(cuts)}:v=1:a=0,setpts=N/({shot['fps']}*TB)[video]")
subprocess.run(cmd+['-i',str(out/'mix.wav'),'-filter_complex',';'.join(filters),
                    '-map','[video]','-map',f'{len(cuts)}:a','-c:v','libx264','-crf','15',
                    '-c:a','aac','-b:a','192k','-af','volume=6dB','-movflags','+faststart',
                    str(out/'review.mp4')],check=True)
if args.stage:
    subprocess.run([blender(),'-b','--factory-startup','--python-exit-code','1',
                    '-P',str(film/'production/shoot.py'),'--','dusk','blocking'],check=True)
print(out)
