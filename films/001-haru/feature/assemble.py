"""Finish checked shots, then assemble a chaptered master with optional English captions."""
from pathlib import Path
import json, subprocess, argparse
from edit import OUT, shots, FPS, RATE, clock, FILM

parts=OUT/'cut'
weather={'snow':['winter','frost','empty'],'rain':['rain','lane','broom','test'],
         'air':['council','road','guess','dirt','scholar','old','shadow','veranda','home','wind']}
chapters={'title':'The gift','ears':'Two words','arrival':'The scholar','rain':'No reply',
          'awake':'The long hour','fruit':'Inheritance','last':'The keeping','home':'Tea','credits':'Credits'}

def cmd(*args):
    subprocess.run(['ffmpeg','-v','error','-xerror','-y','-filter_complex_threads','2',*map(str,args)],check=True)

def inspect(path):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-of','json',path]))

def inputs(k):
    if k=='crossing':
        return [(OUT.parent/a,b,n) for a,b,n in [('crossing/walk_v2','frame',108),('rain/move','',72),('crossing/reaction','frame',108)]]
    return [(OUT/k,'f',shots[k]['d']*RATE)]

def ready(k):
    for path,prefix,n in inputs(k):
        for i in range(1,n+1):
            f=path/f'{prefix}{i:04d}.png'
            if not f.exists() or f.stat().st_size<32:return False
            with f.open('rb') as file:
                file.seek(-8,2)
                if file.read(4)!=b'IEND':return False
    return True

def compile_shot(k):
    parts.mkdir(parents=True,exist_ok=True)
    path=parts/(k+'.mp4')
    n=shots[k]['d']*FPS
    layers=inputs(k)
    args=[]
    chain=[]
    stack=[]
    for idx,(folder,prefix,count) in enumerate(layers):
        rate=FPS if k=='crossing' else RATE
        args+=['-framerate',rate,'-start_number',1,'-i',folder/(prefix+'%04d.png')]
        chain.append(f'[{idx}:v]trim=end_frame={count},setpts=PTS-STARTPTS,scale=960:540:flags=lanczos:out_color_matrix=bt709,setsar=1,format=yuv420p,fps=24[v{idx}]')
        stack.append(f'[v{idx}]')
    if len(stack)>1:
        chain.append(''.join(stack)+f'concat=n={len(stack)}:v=1:a=0[film]')
        picture='[film]'
    else:picture=stack[0]
    for mode,keys in weather.items():
        if k not in keys:continue
        args+=['-i',OUT.parent/'master'/(mode+'.mkv')]
        chain.append(f'[{len(layers)}:v]scale=960:540,settb=1/24,setpts=N,format=yuv420p[air]')
        chain.append(picture+'[air]blend=c0_expr=min(235\\,A+max(0\\,B-16)):c1_expr=A:c2_expr=A:shortest=1[weather]')
        picture='[weather]'
    grade=['format=yuv420p']
    if shots[k]['kind']!='card':
        grade+=['eq=gamma=1.045:saturation=0.93','vignette=PI/6']
    if k in ('mountains','rain','old','home'):grade.append('fade=in:s=0:n=19')
    if k in ('ridge','last','tea'):grade.append(f'fade=out:s={n-29}:n=28')
    chain.append(picture+','.join(grade)+'[final]')
    tmp=path.with_suffix('.part.mp4')
    cmd(*args,'-filter_complex',';'.join(chain),'-map','[final]','-frames:v',n,
        '-c:v','libx264','-threads',3,'-preset','fast','-crf',15,'-video_track_timescale',24000,
        '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',tmp)
    if int(inspect(tmp)['streams'][0]['nb_frames'])!=n:raise ValueError(k+' truncated')
    tmp.replace(path)
    print(k,n,flush=True)

def assemble():
    meta=';FFMETADATA1\ntitle=The Keeping\n'
    starts=[shots[k]['start'] for k in chapters]+[clock]
    for a,b,label in zip(starts,starts[1:],chapters.values()):
        meta+=f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={1000*a}\nEND={1000*b}\ntitle={label}\n'
    (OUT/'chapters.txt').write_text(meta)
    (OUT/'concat.txt').write_text(''.join(f"file 'cut/{k}.mp4'\n" for k in shots))
    tmp=OUT/'verify.mp4'
    cmd('-f','concat','-safe','0','-i',OUT/'concat.txt','-i',OUT/'stems/master.wav',
        '-i',OUT/'English.srt','-f','ffmetadata','-i',OUT/'chapters.txt',
        '-map','0:v:0','-map','1:a:0','-map','2:s:0','-map_metadata',3,'-map_chapters',3,
        '-c:v','copy','-c:a','aac','-b:a','256k','-c:s','mov_text','-disposition:s:0','0',
        '-metadata:s:s:0','language=eng','-metadata:s:a:0','language=eng','-movflags','+faststart',tmp)
    info=inspect(tmp)
    video,audio,subs=info['streams'][:3]
    assert int(video['nb_frames'])==clock*FPS and video['avg_frame_rate']=='24/1'
    assert float(audio['duration'])==float(video['duration'])==clock
    assert len(info['chapters'])==len(chapters) and subs['codec_type']=='subtitle'
    cmd('-i',tmp,'-f','null','-')
    master=tmp.replace(OUT/'The-Keeping.mp4')
    print(master)
    cmd('-i',master,'-t',85,'-map','0:v','-map','0:a','-map','0:s','-map_chapters','-1',
        '-c','copy','-movflags','+faststart',OUT/'Opening.mp4')
    start=shots['lesson']['start']-1
    cmd('-ss',start,'-i',master,'-t',shots['dirt']['start']-1-start,
        '-map','0:v','-map','0:a','-map_chapters','-1','-c:v','libx264','-crf',15,
        '-af','afade=t=out:st=22.6:d=0.4','-c:a','aac','-b:a','256k','-movflags','+faststart',OUT/'Prediction.mp4')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--ready',action='store_true',help='Encode available shots only')
    parser.add_argument('--force',action='store_true')
    args=parser.parse_args()
    for k in shots:
        if not args.force and (parts/(k+'.mp4')).is_file():continue
        if ready(k):compile_shot(k)
        elif not args.ready:raise SystemExit('Missing frames for '+k)
    if not args.ready:assemble()
