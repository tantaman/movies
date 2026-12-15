"""Rebuild the macro reference, editable Cycles files and silent motion test."""
import argparse
from pathlib import Path
import subprocess
import sys

here = Path(__file__).resolve().parent
root = here.parents[2]
sys.path.insert(0, str(root))
from studio.run import blender

out = root / 'renders' / here.parent.name / 'rain'


def build(action):
    exe = blender()
    if not exe:
        raise SystemExit('Set BLENDER to the Blender executable')
    base = [exe, '-b', '--factory-startup']
    run = ['--python-exit-code', '1', '-P']
    if action in ('draft', 'stills', 'all'):
        flags = ['draft'] if action == 'draft' else []
        subprocess.run(base + run + [str(here/'rain.py'), '--'] + flags, check=True)
    if action in ('motion', 'all'):
        if not (out/'rain.blend').exists():
            raise SystemExit('Build stills first to create rain.blend')
        subprocess.run(base + [str(out/'rain.blend')] + run +
                       [str(here/'rain_motion.py')], check=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24',
                        '-i', str(out/'move/%04d.png'), '-frames:v', '72',
                        '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p',
                        '-movflags', '+faststart', str(out/'approach.mp4')], check=True)
    print(out)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('draft','stills','motion','all'))
    build(parser.parse_args().action)
