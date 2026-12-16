"""Publish the full-body model, 24 fps walk review and a six-angle contact sheet."""
import argparse
import subprocess
from build_crossing import blender, here, out, renders, script, complete

def build(reshoot):
    exe=blender()
    if not exe:
        raise SystemExit('Set BLENDER to the Blender executable')

    def run(scene,filename,*params):
        subprocess.run([exe,'-b',scene or '--factory-startup','--python-exit-code','1',
                        '-P',here/filename,'--',*params],check=True)

    base=renders/'face/haru.blend'
    if not base.exists():
        run(None,'face.py','single')
    model=out/'study.blend'
    source='crossing/study/frame%04d.png'
    if reshoot or not model.exists() or not complete(dict(script['shots'][0],path=source)):
        run(base,'crossing.py','study')
    run(model,'check_haru.py')
    run(model,'haru_asset.py')
    run(out/'Haru-38.blend','check_haru.py')
    subprocess.run(['ffmpeg','-v','error','-y','-framerate',str(script['fps']),
                    '-start_number','1','-i',renders/source,'-frames:v',str(script['shots'][0]['count']),
                    '-c:v','libx264','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',
                    out/'Haru.mp4'],check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-start_number','0','-i',out/'view%d.png',
                    '-vf','tile=3x2','-frames:v','1',out/'Haru-views.png'],check=True)
    print(out/'Haru-38.blend')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reshoot',action='store_true',help='Rebuild the rig and all study frames')
    build(parser.parse_args().reshoot)
