"""Finish checked shots, then assemble a chaptered master with optional English captions."""
from pathlib import Path
import json, subprocess, argparse, re
from edit import OUT, shots, FPS, RATE, clock, FILM, RELEASE, SIZE
from plan import segments
from grade import filters,delivery_format
timeline = segments if RELEASE else {
    k:dict(start=cfg['start']*FPS,frames=cfg['d']*FPS,beat=k,kind=cfg['kind'])
    for k,cfg in shots.items()}
width,height=SIZE

parts=OUT/'cut'
weather={'snow':['winter','frost','empty'],'rain':['rain','lane','broom','test'],
         'air':['council','road','guess','dirt','scholar','old','shadow','veranda','home','wind']}
chapters={'title':'The gift','ears':'Two words','arrival':'The scholar','rain':'No reply',
          'awake':'The long hour','fruit':'Inheritance','last':'The keeping','home':'Tea','credits':'Credits'}

def cmd(*args):
    subprocess.run(['ffmpeg','-v','error','-xerror','-y','-filter_complex_threads','2',*map(str,args)],check=True)

def inspect(path):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-of','json',path]))

def optional_captions(path):
    """Keep a single QuickTime text track selectable but initially off.

    Some mp4 muxers enable the first track of every media type even when
    given -disposition:s:0 0. Only change that flag on our generated file.
    """
    sub=next(s for s in inspect(path)['streams'] if s['codec_name']=='mov_text')
    if not sub['disposition']['default']:return
    track=int(sub['id'],0)

    def boxes(file,start,stop):
        while start+8<=stop:
            file.seek(start)
            size=int.from_bytes(file.read(4),'big')
            name=file.read(4)
            if size==1:size=int.from_bytes(file.read(8),'big')
            elif not size:size=stop-start
            end=start+size
            if not file.tell()<=end<=stop:raise ValueError('Invalid MP4 box')
            yield name,file.tell(),end
            start=end

    with path.open('r+b') as file:
        for kind,begin,end in boxes(file,0,path.stat().st_size):
            if kind!=b'moov':continue
            for kind,a,b in boxes(file,begin,end):
                if kind!=b'trak':continue
                for kind,pos,stop in boxes(file,a,b):
                    if kind!=b'tkhd':continue
                    file.seek(pos)
                    version=file.read(1)[0]
                    flags=int.from_bytes(file.read(3),'big')
                    assert version in (0,1) and stop>=pos+24
                    file.seek(pos+(20 if version else 12))
                    if int.from_bytes(file.read(4),'big')==track:
                        file.seek(pos+1)
                        file.write((flags & ~1).to_bytes(3,'big'))
                        return
    raise ValueError('No caption track header')

def inputs(k):
    if RELEASE:return [(OUT/k,'f',timeline[k]['frames'])]
    if k=='crossing':
        return [(OUT.parent/a,b,n) for a,b,n in [('crossing/walk_v2','frame',108),('rain/move','',72),('crossing/reaction','frame',108)]]
    return [(OUT/k,'f',shots[k]['d']*RATE)]

def complete_frame(path,size=None):
    # Check both the PNG header and the final chunk. Interrupted renders
    # can leave a partial PNG that looks complete to Blender's resume flag.
    try:
        with path.open('rb') as file:
            image=file.read(24)
            if image[:8]!=b'\x89PNG\r\n\x1a\n':return False
            if size:
                import struct
                if len(image)<24 or struct.unpack('>II',image[16:24])!=size:return False
            file.seek(-12,2)
            return file.read(12)==b'\0\0\0\0IEND\xaeB\x60\x82'
    except OSError:
        return False

def frames(k):
    for path,prefix,n in inputs(k):
        for i in range(1,n+1):
            yield path/f'{prefix}{i:04d}.png'

def ready(k):
    return all(complete_frame(f,SIZE if RELEASE else None) for f in frames(k))

def current(k,*,from_cuts=False):
    movie=parts/(k+'.mp4')
    if not movie.is_file():return False
    try:
        info=inspect(movie)['streams'][0]
        if info.get('avg_frame_rate')!='24/1' or 'nb_frames' not in info:return False
    except (subprocess.CalledProcessError,IndexError,KeyError):
        return False
    if (info['width'],info['height'])!=SIZE or int(info['nb_frames'])!=timeline[k]['frames']:return False
    if RELEASE and not delivery_format(info):return False
    if from_cuts:
        return info['codec_name']=='h264' and info['pix_fmt']=='yuv420p'
    timestamp=movie.stat().st_mtime_ns
    return all(f.exists() and f.stat().st_mtime_ns <= timestamp for f in frames(k))

def compile_shot(k):
    parts.mkdir(parents=True,exist_ok=True)
    path=parts/(k+'.mp4')
    n=timeline[k]['frames']
    layers=inputs(k)
    args=[]
    chain=[]
    stack=[]
    for idx,(folder,prefix,count) in enumerate(layers):
        rate=FPS if RELEASE or k=='crossing' else RATE
        args+=['-framerate',rate,'-start_number',1,'-i',folder/(prefix+'%04d.png')]
        source='format=rgb24' if RELEASE else f'scale={width}:{height}:flags=lanczos:out_color_matrix=bt709,format=yuv420p'
        chain.append(f'[{idx}:v]trim=end_frame={count},setpts=PTS-STARTPTS,{source},setsar=1,fps=24[v{idx}]')
        stack.append(f'[v{idx}]')
    if len(stack)>1:
        chain.append(''.join(stack)+f'concat=n={len(stack)}:v=1:a=0[film]')
        picture='[film]'
    else:picture=stack[0]
    for mode,keys in (() if RELEASE else weather.items()):
        if k not in keys:continue
        args+=['-i',OUT.parent/'master'/(mode+'.mkv')]
        chain.append(f'[{len(layers)}:v]scale={width}:{height},settb=1/24,setpts=N,format=yuv420p[air]')
        chain.append(picture+'[air]blend=c0_expr=min(235\\,A+max(0\\,B-16)):c1_expr=A:c2_expr=A:shortest=1[weather]')
        picture='[weather]'
    grade=filters(k,timeline[k]['kind']=='card') if RELEASE else ['format=yuv420p']
    if not RELEASE and timeline[k]['kind']!='card':
        grade+=['eq=gamma=1.045:saturation=0.93','vignette=PI/6']
    if k in ('mountains','rain','old','home'):grade.append('fade=in:s=0:n=19')
    if k in ('ridge','last','tea'):grade.append(f'fade=out:s={n-29}:n=28')
    chain.append(picture+','.join(grade)+'[final]')
    tmp=path.with_suffix('.part.mp4')
    cmd(*args,'-filter_complex',';'.join(chain),'-map','[final]','-frames:v',n,
        '-c:v','libx264','-threads',3,'-preset','medium' if RELEASE else 'fast','-crf',15,'-video_track_timescale',24000,
        '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',tmp)
    stream=inspect(tmp)['streams'][0]
    if (int(stream['nb_frames'])!=n or stream['avg_frame_rate']!='24/1'
        or (stream['width'],stream['height'])!=SIZE):
        raise ValueError(k+' frame count, rate or size mismatch')
    if RELEASE and not delivery_format(stream):
        raise ValueError(k+' has inconsistent video range or colour tags')
    tmp.replace(path)
    print(k,n,flush=True)

def assemble():
    meta=';FFMETADATA1\ntitle=The Keeping\n'
    starts=[shots[k]['start'] for k in chapters]+[clock]
    for a,b,label in zip(starts,starts[1:],chapters.values()):
        meta+=f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={1000*a}\nEND={1000*b}\ntitle={label}\n'
    (OUT/'chapters.txt').write_text(meta)
    (OUT/'concat.txt').write_text(''.join(f"file 'cut/{k}.mp4'\n" for k in timeline))
    tmp=OUT/'verify.mp4'
    cmd('-f','concat','-safe','0','-i',OUT/'concat.txt','-i',OUT/'stems/master.wav',
        '-i',OUT/'English.srt','-f','ffmetadata','-i',OUT/'chapters.txt',
        '-map','0:v:0','-map','1:a:0','-map','2:s:0','-map_metadata',3,'-map_chapters',3,
        '-c:v','copy','-c:a','aac','-b:a','256k','-c:s','mov_text','-disposition:s:0','0',
        '-metadata:s:s:0','language=eng','-metadata:s:a:0','language=eng','-movflags','+faststart',tmp)
    optional_captions(tmp)
    info=inspect(tmp)
    video,audio,subs=info['streams'][:3]
    assert (video['width'],video['height'])==SIZE
    assert int(video['nb_frames'])==clock*FPS and video['avg_frame_rate']=='24/1'
    assert float(audio['duration'])==float(video['duration'])==clock
    assert len(info['chapters'])==len(chapters) and subs['codec_type']=='subtitle'
    assert not subs['disposition']['default']
    cmd('-i',tmp,'-f','null','-')
    master=tmp.replace(OUT/'The-Keeping.mp4')
    print(master)
    excerpts()

def stamp(ms):
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'

def ms(stamp):
    h,m,s,f=map(int,re.split('[:,]',stamp))
    return ((h*60+m)*60+s)*1000+f

def window(text,begin,end):
    """Clamp caption events to a cut, preserving only words heard in that cut."""
    cues=[]
    index=0
    for block in text.strip().split('\n\n'):
        _,timing,*lines=block.splitlines()
        a,b=map(ms,timing.split(' --> '))
        if a>=end or b<=begin:continue
        # Avoid dangling, sub-frame flashes at an excerpt boundary.
        if min(b,end)-max(a,begin)<300:continue
        index+=1
        cues.extend([str(index),
                     stamp(max(a-begin,0))+' --> '+stamp(min(b,end)-begin),*lines,''])
    return '\n'.join(cues)

reviews={
    'Prediction':(shots['lesson']['start']-1,shots['dirt']['start']),
    'Opening':(0,shots['paddy']['start']),
}
if RELEASE:
    reviews['Crossing']=(shots['rain']['start'],shots['naming']['start'])

def include(first,stop):
    return [key for key,entry in timeline.items() if
            entry['start']<stop*FPS and entry['start']+entry['frames']>first*FPS]

def excerpts(force=False):
    """Short dailies share the graded footage and the original PCM master."""
    for name,(first,stop) in reviews.items():
        keys=include(first,stop)
        sources=[parts/(key+'.mp4') for key in keys]+[OUT/'stems/master.wav',OUT/'English.srt']
        if not all(p.is_file() for p in sources):continue
        dest=OUT/(name+'.mp4')
        length=stop-first
        # Finish the reach in silence. The next sentence starts just
        # before the drawing cut and belongs only in the longer editions.
        audio_out=length-(.75 if name=='Prediction' else 0)
        if (not force and dest.exists() and dest.with_suffix('.srt').exists()
                and dest.stat().st_mtime_ns>max(p.stat().st_mtime_ns for p in sources)
                and int(inspect(dest)['streams'][0]['nb_frames'])==round(length*FPS)):
            optional_captions(dest)
            continue
        base=timeline[keys[0]]['start']/FPS
        playlist=OUT/(name+'.txt')
        playlist.write_text(''.join(f"file 'cut/{key}.mp4'\n" for key in keys))
        sub=OUT/(name+'.srt')
        sub.write_text(window((OUT/'English.srt').read_text(),round(first*1000),round((first+audio_out)*1000)))
        tmp=dest.with_suffix('.part.mp4')
        # Trim in decoded frame space. Seeking with concat in stream-copy
        # mode could put a partial GOP ahead of the first hands or face.
        cmd('-f','concat','-safe','0','-i',playlist,
            '-ss',first,'-t',length,'-i',OUT/'stems/master.wav','-i',sub,
            '-map','0:v:0','-map','1:a:0','-map','2:s:0',
            '-vf',f'trim=start_frame={round((first-base)*FPS)}:end_frame={round((stop-base)*FPS)},setpts=PTS-STARTPTS',
            '-af',f'afade=t=out:st={audio_out-.5}:d=0.5',
            '-c:v','libx264','-threads',4,'-crf',15,'-pix_fmt','yuv420p',
            '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
            '-c:a','aac','-b:a','256k','-c:s','mov_text','-disposition:s:0','0',
            '-metadata:s:s:0','language=eng','-metadata:s:a:0','language=eng',
            '-metadata','title=The Keeping • '+name,'-movflags','+faststart',tmp)
        optional_captions(tmp)
        v,a,c=inspect(tmp)['streams'][:3]
        assert not c['disposition']['default']
        assert int(v['nb_frames'])==round(length*FPS) and float(a['duration'])==length
        assert c['codec_name']=='mov_text' and float(c['duration'])<=length+.001
        cmd('-i',tmp,'-f','null','-')
        print(tmp.replace(dest),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--ready',action='store_true',help='Encode available shots only')
    parser.add_argument('--force',action='store_true')
    args=parser.parse_args()
    for k in timeline:
        if not args.force and current(k):continue
        if ready(k):compile_shot(k)
        elif not args.ready:raise SystemExit('Missing frames for '+k)
    if args.ready:
        excerpts(args.force)
    else:
        assemble()
