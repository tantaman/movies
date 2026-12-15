"""Frame-indexed edit, original artwork, Blender image sequences and sound master."""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from timeline import FILM, OUT, FPS, SHOTS, FRAMES, STATES, BY_KEY

def command(args):
    subprocess.run([str(a) for a in args],check=True)

def segment(s):
    name,src=s['key'],s['source']
    frames=s['end']-s['start']
    photos=OUT/'plates'
    art=FILM/'art'
    graph=[]
    inputs=[]
    def footage(path,seq=False):
        n=len(inputs)
        inputs.append(['-framerate',FPS,*(['-start_number',1] if seq else []),'-i',path])
        return f'{n}:v'
    def still(path,crop=''):
        n=footage(path)
        tag='still'+str(len(inputs))
        graph.append(f'[{n}]{crop}scale=1280:720:flags=lanczos,setsar=1,format=yuv420p,tpad=stop_mode=clone:stop={frames-1}[{tag}]')
        return tag
    if src=='black':
        graph.append(f'color=c=0x0d1112:s=1280x720:r=24:d={frames/FPS}[black]')
        base='black'
    elif src in STATES:
        base=still(photos/(src+'-dark.png'))
        for i,(at,word,level) in enumerate(s['words']):
            start=round(at*FPS)+18
            light=still(photos/(src+('-green.png' if word=='a' else '-red.png')))
            graph.append(f"[{base}][{light}]overlay=enable='between(n,{start},{start+11})'[lit{i}]")
            base=f'lit{i}'
    elif src in ('look','move'):
        folder=photos if src=='look' else OUT.parent/'rain/move'
        prefix='look' if src=='look' else ''
        n=footage(folder/(prefix+'%04d.png'),True)
        graph.append(f'[{n}]scale=1280:720:flags=lanczos,setsar=1,format=yuv420p[sequence]')
        base='sequence'
    elif src in ('wide','box','haru','reverse'):
        base=still(art/'dusk'/(src+'.png') if src!='reverse' else OUT.parent/'rain/reverse.png')
    else:
        panel=int(src[-1])-1
        source=src[:-1]
        path=art/'realism.png' if source=='realism' else art/'film'/(source+'.png')
        # A small inset on every edge removes the contact sheet gutters.
        crop=f'crop=iw/2-22:ih/2-14:iw/2*{panel%2}+11:ih/2*{panel//2}+7,'
        base=still(path,crop)
    if s['weather']:
        n=len(inputs)
        inputs.append(['-i',OUT/(s['weather']+'.mkv')])
        graph.append(f'[{n}:v]settb=1/24,setpts=N,format=yuv420p[particles]')
        graph.append(f'[{base}][particles]blend=c0_expr=min(235\\,A+max(0\\,B-16)):c1_expr=A:c2_expr=A:shortest=1[air]')
        base='air'
    if s['text']:
        n=footage(OUT/'letters'/(name+'.png'))
        intro=12 if not s['card'] else 20
        begin=9 if name!='tea' else 50
        graph.append(f'[{n}]format=rgba,tpad=stop_mode=clone:stop={frames-1},fade=in:s={begin}:n={intro}:alpha=1,fade=out:s={frames-22}:n=15:alpha=1[caption]')
        graph.append(f'[{base}][caption]overlay=format=auto[captioned]')
        base='captioned'
    end='format=yuv420p,setsar=1'
    if s['fade']=='in': end+=',fade=in:s=0:n=21'
    if s['fade']=='out': end+=f',fade=out:s={frames-28}:n=27'
    graph.append(f'[{base}]{end}[master]')
    path=OUT/'segments'/(name+'.mp4')
    command(['ffmpeg','-v','error','-y','-filter_complex_threads','2',*sum(inputs,[]),
             '-filter_complex',';'.join(graph),'-map','[master]','-frames:v',frames,
             '-r',FPS,'-c:v','libx264','-threads','3','-preset','fast','-crf','15',
             '-video_track_timescale',24000,'-color_primaries','bt709','-color_trc','bt709',
             '-colorspace','bt709',path])
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',path]))['streams'][0]
    if int(info['nb_frames'])!=frames:raise ValueError((name,frames,info['nb_frames']))
    print(name,frames,flush=True)

def stamp(f):
    t=round(1000*f/FPS)
    return f'{t//3600000:02}:{t//60000%60:02}:{t//1000%60:02},{t%1000:03}'

def assemble():
    listing=OUT/'shots.txt'
    listing.write_text(''.join("file 'segments/%s.mp4'\n"%s['key'] for s in SHOTS))
    chapter=';FFMETADATA1\ntitle=The Keeping\n'
    parts=[('title','The gift'),('ear','Two words'),('paddy','The scholar'),('summer','Half a breath'),
           ('doubt','The inheritance'),('last','Tea'),('credits','End titles')]
    for i,(key,label) in enumerate(parts):
        first=BY_KEY[key]['start']
        last=BY_KEY[parts[i+1][0]]['start'] if i+1<len(parts) else FRAMES
        chapter+=f'[CHAPTER]\nTIMEBASE=1/24\nSTART={first}\nEND={last}\ntitle={label}\n'
    (OUT/'chapters.txt').write_text(chapter)
    subs=[]
    for s in SHOTS:
        if s['text']:
            start=s['start']+(50 if s['key']=='tea' else 9)
            subs.append(f"{len(subs)+1}\n{stamp(start)} --> {stamp(s['end']-7)}\n{s['text']}\n")
    (OUT/'transcript').mkdir(exist_ok=True)
    (OUT/'transcript/The-Keeping.srt').write_text('\n'.join(subs))
    command(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',listing,
             '-i',OUT/'stems/mix.wav','-f','ffmetadata','-i',OUT/'chapters.txt',
             '-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2',
             '-c:v','copy','-af','volume=2dB','-c:a','aac','-b:a','256k','-movflags','+faststart',
             OUT/'The-Keeping.mp4'])

if __name__=='__main__':
    args=sys.argv[1:]
    selected=[s for s in SHOTS if not args or s['key'] in args]
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(segment,selected))
    if not args or '--assemble' in args:assemble()
