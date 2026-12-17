"""Offline 1080p render, edit and QC. Run with Python 3 from any directory."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import wave

os.environ['HARU_RELEASE']='1'
from edit import HERE, OUT, SIZE, FPS, AUDIO, clock
from plan import takes
from assemble import (frames, ready, complete_frame, current, compile_shot,
                      include, reviews, excerpts, assemble)

CAST='council scholar marriage son child home road'.split()
STEMS=('narration','music','ambience','box','foley','master')
RIG='crossing/Haru-38.blend'
PRIORITY=list(dict.fromkeys(include(*reviews['Prediction'])+include(*reviews['Opening'])+list(takes)))
BLENDER=os.getenv('BLENDER') or shutil.which('blender') or '/Applications/Blender.app/Contents/MacOS/Blender'
NUMPY=os.getenv('NUMPY_PYTHON') or str(Path(BLENDER).parent.parent/'Resources/5.3/python/bin/python3.13')

def run(*cmd,mode=None):
    env=dict(os.environ,BLENDER=BLENDER)
    if mode:env['MODE']=mode
    subprocess.run([str(a) for a in cmd],check=True,cwd=HERE,env=env)

def count(key):
    return sum(complete_frame(p,SIZE) for p in frames(key))

def retake(key):
    return OUT/key/'replacement.pending'

def status():
    done=shots=projects=encoded=0
    for key,n in takes.items():
        f=count(key)
        scene=OUT/key/'scene.blend'
        done+=f
        projects+=scene.is_file()
        if retake(key).exists():
            print(f'  {key}  replacement in progress')
        else:
            shots+=f==n
            encoded+=current(key)
            if 0<f<n:print(f'  {key}  {f} / {n}')
    print(f'{done:,} / {clock*FPS:,} full-size frames   {shots} / {len(takes)} shots   '
          f'{projects} projects   {encoded} current encodes',flush=True)

def has_mix():
    if not (OUT/'English.srt').is_file():
        return False
    for name in STEMS:
        try:
            with wave.open(str(OUT/'stems'/(name+'.wav'))) as f:
                if f.getparams()[:4]!=(2,2,48000,clock*48000):
                    return False
        except (OSError,wave.Error,EOFError):
            return False
    return True

def sources():
    """Build missing 3D source files without rendering the earlier studies."""
    parent=OUT.parent
    face='face/haru.blend'
    rain='rain/rain.blend'
    def build(output,program,source=None,*args):
        if (parent/output).is_file():return
        initial=parent/source if source else '--factory-startup'
        run(BLENDER,'-b',initial,'--python-exit-code','1','-P','../production/'+program+'.py',
            '--',*args,'source-only')
        if not (parent/output).is_file():
            raise FileNotFoundError(parent/output)
    build(face,'face')
    build(rain,'rain')
    build('rain/approach.blend','rain_motion',rain)
    build('crossing/walk_v2.blend','crossing',face,'walk')
    build('crossing/reaction.blend','crossing',face,'reaction')
    if not (parent/RIG).is_file():
        build('crossing/study.blend','crossing',face,'study')
        build(RIG,'haru_asset','crossing/study.blend')
        run(BLENDER,'-b',parent/RIG,'--python-exit-code','1','-P','../production/check_haru.py')

def prepare(recast=False,remix=False,build_assets=True):
    """Build absent source libraries. All voices and music are checked in."""
    for program in (BLENDER,NUMPY,'ffmpeg','ffprobe'):
        if not shutil.which(program):
            raise SystemExit('Missing executable: '+program)
    for i in range(21):
        with (AUDIO/f'{i}.ogg').open('rb') as f:
            if f.read(4)!=b'OggS':raise ValueError(f'Invalid performance {i}')
    (OUT/'logs').mkdir(parents=True,exist_ok=True)
    if build_assets or recast:
        sources()
        missing=[key for key in CAST if recast or not (OUT/'cast'/(key+'.blend')).is_file()]
        if missing:run('sh','shoot.sh',*missing,mode='cast')
    if remix or not has_mix():run(NUMPY,'mix.py')
    if not has_mix():raise RuntimeError('Incomplete audio export')

def repair(key):
    """Quarantine interrupted PNGs before letting Blender skip existing files."""
    for p in frames(key):
        if p.is_file() and not complete_frame(p,SIZE):
            target=p.with_suffix(f'.{time.time_ns()}.incomplete')
            print(f'Incomplete frame saved as {target}',flush=True)
            p.rename(target)

def render(key,replace=False,saved=False):
    scene=OUT/key/'scene.blend'
    # An interrupted retake can leave a seemingly complete sequence made
    # up of two performances. Never publish that mixture or regenerate a
    # manually edited camera when recovering a retake.
    marker=retake(key)
    if marker.exists() and not replace:
        saved=saved or marker.read_text().strip()=='saved'
        replace=True
        print('Restarting interrupted replacement for',key,flush=True)
    if saved and not scene.is_file():
        raise SystemExit('No project for '+key)
    if replace:
        marker.parent.mkdir(parents=True,exist_ok=True)
        marker.write_text('saved' if saved else 'generated')
    if replace or not ready(key):
        repair(key)
        if saved:
            # Do not save over the manual scene. Reuse its camera and timing.
            run(BLENDER,'-b',scene,'--python-exit-code','1','--python-expr',
                'import bpy; bpy.context.scene.render.use_overwrite='+str(replace),
                '-F','PNG','-o',OUT/key/'f','-s',1,'-e',takes[key],'-a')
        else:
            run('sh','shoot.sh',key,mode='render' if replace else 'resume')
    elif not scene.is_file():
        run('sh','shoot.sh',key,mode='build')
    if not ready(key):raise RuntimeError('Incomplete sequence for '+key)
    if replace or not current(key):compile_shot(key)
    if replace:marker.unlink()

def finish(from_cuts=False):
    for key in takes:
        if retake(key).exists():raise SystemExit('Restart the incomplete retake of '+key+' with release.py')
        if not (OUT/key/'scene.blend').is_file():raise SystemExit('Missing project for '+key)
        if from_cuts:
            if not current(key,from_cuts=True):raise SystemExit('Missing or invalid graded cut for '+key)
        else:
            if not ready(key):raise SystemExit('Missing or incomplete frames for '+key)
            if not current(key):compile_shot(key)
    run(BLENDER,'-b','--factory-startup','--python-exit-code','1','-P','check_projects.py')
    run(BLENDER,'-b','--factory-startup','--python-exit-code','1','-P','check_touch.py')
    run(BLENDER,'-b',OUT/'walk/scene.blend','--python-exit-code','1','-P','../production/check_haru.py')
    run(NUMPY,'verify_lights.py')
    assemble()
    run(BLENDER,'-b','--factory-startup','--python-exit-code','1','-P','sequencer.py')
    run(BLENDER,'-b',OUT/'The-Keeping.blend','--python-exit-code','1','-P','check_edit.py')
    run(NUMPY,'verify.py')
    run(sys.executable,'review.py')
    run(sys.executable,'archive.py')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--status',action='store_true',help='Show verified PNG and cut counts')
    mode.add_argument('--prepare',action='store_true',help='Build missing assets and audio only')
    mode.add_argument('--only',nargs='+',choices=list(takes),metavar='SHOT',help='Render selected shots only')
    mode.add_argument('--finish',action='store_true',help='Compile and verify a complete frame set')
    mode.add_argument('--from-cuts',action='store_true',help='Rebuild and verify the edit from graded clips without raw PNGs')
    parser.add_argument('--recast',action='store_true',help='Rebuild the shared actor collections')
    parser.add_argument('--remix',action='store_true',help='Recreate captions and sound from local performances')
    parser.add_argument('--replace',action='store_true',help='Re-render every frame of --only shots')
    parser.add_argument('--saved',action='store_true',help='Render a manually edited scene.blend')
    args=parser.parse_args()
    if args.status:
        status()
        return
    if (args.replace or args.saved) and not args.only:
        parser.error('Use --only SHOT ... with --replace or --saved')
    prepare(args.recast,args.remix,build_assets=not (args.saved or args.from_cuts))
    if args.prepare:return
    if not (args.finish or args.from_cuts):
        for key in args.only or PRIORITY:
            render(key,args.replace,args.saved)
            if any(key in include(*interval) for interval in reviews.values()):
                excerpts()
        if args.only:
            status()
            return
    finish(from_cuts=args.from_cuts)

if __name__=='__main__':
    main()
