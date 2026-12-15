"""Build one locked-off insert from a small set of rendered exposures."""
import argparse
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def blender():
    mac = '/Applications/Blender.app/Contents/MacOS/Blender'
    return shutil.which(os.environ.get('BLENDER', 'blender')) or shutil.which(mac)


def timeline(shot):
    states = ['dark'] * shot['frames']
    for cue in shot['cues']:
        start = cue['frame'] - 1
        if not 0 <= start < len(states):
            raise ValueError('Cue outside shot')
        if 'reply' in cue:
            start += shot['delay']
            end = start + shot['hold']
            if not 0 <= start < end <= len(states) or cue['reply'] not in shot['states']:
                raise ValueError('Invalid light cue')
            if any(s != 'dark' for s in states[start:end]):
                raise ValueError('Overlapping lights')
            states[start:end] = [cue['reply']] * shot['hold']
    return states


def exposures(shot):
    """Map each frame to its camera and light state, sharing identical stills."""
    states = timeline(shot)
    if 'cuts' not in shot:
        return states
    cuts = shot['cuts']
    starts = [cut['frame'] for cut in cuts]
    if (not starts or starts[0] != 1 or starts != sorted(set(starts))
            or starts[-1] > len(states) or len({c['name'] for c in cuts}) != len(cuts)):
        raise ValueError('Cuts need unique cameras and increasing frames from 1')
    for cut, end in zip(cuts, starts[1:] + [len(states)+1]):
        for i in range(cut['frame']-1, end-1):
            states[i] = cut['name'] + '-' + states[i]
    return states


def edit(shot, folder):
    # Emit one PNG per frame to FFmpeg. Each exposure is read from disk once.
    images = {s: (folder/(s+'.png')).read_bytes() for s in set(exposures(shot))}
    args = ['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate',
            str(shot['fps']), '-c:v', 'png', '-i', '-', '-i', 'mix.wav',
            '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p',
            '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', 'review.mp4']
    with subprocess.Popen(args, stdin=subprocess.PIPE, cwd=folder) as proc:
        for state in exposures(shot):
            proc.stdin.write(images[state])
        proc.stdin.close()
        if proc.wait():
            raise SystemExit('FFmpeg failed')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['doctor','board','audio','scene','render','edit','review'])
    parser.add_argument('--film', default='001-haru')
    parser.add_argument('--shot', default='listening')
    args = parser.parse_args()
    if args.action == 'doctor':
        for tool, path in [('Python', sys.executable), ('Blender', blender()),
                           ('FFmpeg', shutil.which('ffmpeg')), ('FFprobe', shutil.which('ffprobe'))]:
            print(tool, path or 'missing')
        return
    film = ROOT/'films'/args.film
    spec = film/'shots'/(args.shot+'.json')
    shot = json.loads(spec.read_text())
    exposures(shot)
    folder = ROOT/'renders'/film.name/spec.stem
    if args.action == 'board':
        folder = folder/'board'
    folder.mkdir(parents=True, exist_ok=True)
    if args.action == 'board':
        subprocess.run(['swift', '-module-cache-path', str(ROOT/'.cache'/'swift'),
                        str(film/'edit'/shot['board']), str(folder)], check=True)
    if args.action in ('board','audio','review','edit'):
        runpy.run_path(str(film/'sound'/shot['sound']))['build'](shot, folder)
    if args.action in ('scene','render','review'):
        if not blender():
            raise SystemExit('Install Blender or set BLENDER to its executable path')
        subprocess.run([blender(), '-b', '--factory-startup', '--python-exit-code', '1',
                        '-P', str(ROOT/'studio'/'render.py'), '--', str(spec),
                        str(folder), args.action], check=True)
    if args.action in ('board','edit','review'):
        edit(shot, folder)
    print(folder)


if __name__ == '__main__':
    main()
