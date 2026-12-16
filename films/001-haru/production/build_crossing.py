"""Render and verify the three-camera crossing. Reuse completed sequences by default."""
import argparse
import json
from pathlib import Path
import runpy
import subprocess
import sys

here=Path(__file__).resolve().parent
film=here.parent
root=film.parents[1]
sys.path.insert(0,str(root))
from studio.run import blender

renders=root/'renders'/film.name
out=renders/'crossing'
script=json.loads((film/'edit/crossing.json').read_text())

def source(cut):
    return str(renders/cut['path'])

def complete(cut):
    for i in range(1,cut['count']+1):
        p=Path(source(cut)%i)
        if not p.exists() or p.stat().st_size<32:
            return False
        with p.open('rb') as image:
            image.seek(-8,2)
            if image.read(4)!=b'IEND':
                return False
    return True

def render(args):
    exe=blender()
    if not exe:
        raise SystemExit('Set BLENDER to the Blender executable')
    def run(file,scene=None,*params):
        cmd=[exe,'-b',str(scene) if scene else '--factory-startup',
             '--python-exit-code','1','-P',str(here/file),'--',*params]
        subprocess.run(cmd,check=True)
    walk,box,close=script['shots']
    portrait=renders/'face/haru.blend'
    if not args.edit_only:
        if not portrait.exists():
            run('face.py',None,'single')
        if not (renders/'rain/rain.blend').exists() or not complete(box):
            subprocess.run([sys.executable,here/'build_rain.py','all'],check=True)
        for label,cut in [('walk',walk),('reaction',close)]:
            if args.reshoot or not complete(cut):
                run('crossing.py',portrait,label)
    for cut in script['shots']:
        if not complete(cut):
            raise SystemExit('Incomplete image sequence for '+cut['name'])
    runpy.run_path(str(film/'sound/crossing.py'))['build'](script,out)
    run('crossing_edit.py')
    encode()

def encode():
    fps=script['fps']
    cmd=['ffmpeg','-v','error','-xerror','-y']
    filters=[]
    names=[]
    for i,cut in enumerate(script['shots']):
        cmd+=['-framerate',str(fps),'-start_number','1','-i',source(cut)]
        name=f'[shot{i}]'
        filters.append(f"[{i}:v]trim=end_frame={cut['count']},setpts=PTS-STARTPTS,format=yuv420p"+name)
        names.append(name)
    filters.append(''.join(names)+f'concat=n={len(names)}:v=1:a=0[v]')
    temp=out/'checking.mp4'
    cmd+=['-i',str(out/'mix.wav'),'-filter_complex',';'.join(filters),
          '-map','[v]','-map',f'{len(names)}:a','-c:v','libx264','-crf','15',
          '-af','volume=5dB','-c:a','aac','-b:a','256k','-movflags','+faststart',str(temp)]
    subprocess.run(cmd,check=True)
    streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams',
                                                '-of','json',temp]))['streams']
    video,audio=streams
    expected=script['frames']
    if (int(video['nb_frames'])!=expected or audio['channels']!=2 or
            any(abs(float(st['duration'])-expected/fps)>.001 for st in streams)):
        raise ValueError('Picture or audio length mismatch')
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',temp,'-f','null','-'],check=True)
    print(temp.replace(out/'Crossing.mp4'))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--reshoot',action='store_true',help='Replace walk and reaction renders')
    mode.add_argument('--edit-only',action='store_true',help='Require existing image sequences')
    render(parser.parse_args())
