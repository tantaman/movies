"""Independent checks on the movie as delivered, including every decoded frame."""
from fractions import Fraction
import hashlib
import json
import re
import subprocess
import wave
import numpy as np
from assemble import inspect, chapters, timeline, ms, parts, reviews, include
from grade import delivery_format
from edit import FILM, OUT, SIZE, FPS, clock, shots, words, ANSWER_DELAY, QUOTE_START
from verify_lights import measure, verify as exposures
from timbre import call

RATE=48000
MASTER=OUT/'The-Keeping.mp4'

def sha256(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024**2),b''):h.update(block)
    return h.hexdigest()

def decode(path,*args):
    return subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(path),*args,'-'])

def container(path):
    info=inspect(path)
    v,a,sub=info['streams'][:3]
    assert (v['codec_name'],v['width'],v['height'],v['pix_fmt'])==('h264',*SIZE,'yuv420p')
    assert delivery_format(v),('wrong colour tags',path.name)
    assert v['avg_frame_rate']==f'{FPS}/1' and int(v['nb_frames'])==clock*FPS
    assert float(v['duration'])==float(a['duration'])==clock
    assert float(v['start_time'])==float(a['start_time'])==0
    assert (a['codec_name'],a['channels'],int(a['sample_rate']))==('aac',2,RATE)
    assert sub['codec_name']=='mov_text' and sub['tags']['language']=='eng'
    assert sub['disposition']['default']==0
    starts=[shots[k]['start'] for k in chapters]+[clock]
    assert len(info['chapters'])==len(chapters)
    for chapter,x,y,label in zip(info['chapters'],starts,starts[1:],chapters.values()):
        assert (float(chapter['start_time']),float(chapter['end_time']),chapter['tags']['title'])==(x,y,label)
    # Verify every presentation time, including both sides of the short inserts.
    raw=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
        'packet=pts,duration','-of','csv=p=0',str(path)],text=True)
    packets=sorted(tuple(map(int,row.split(','))) for row in raw.splitlines())
    units=1/Fraction(v['time_base'])/FPS
    assert len(packets)==clock*FPS
    for i,(pts,duration) in enumerate(packets):
        assert (pts,duration)==(units*i,units),(i,pts,duration)
    return dict(size=list(SIZE),frames=len(packets),fps=FPS,seconds=clock,
                video=v['codec_name'],pixel_format=v['pix_fmt'],colour_space=v['color_space'],
                transfer=v['color_transfer'],primaries=v['color_primaries'],range=v['color_range'],
                audio=a['codec_name'],sample_rate=RATE,
                channels=a['channels'],chapters=list(chapters.values()))

def subtitle_check(path):
    text=decode(path,'-map','0:s:0','-f','srt').decode().strip()
    assert text==(OUT/'English.srt').read_text().strip()
    end=0
    signals=[]
    cues=text.split('\n\n')
    for number,cue in enumerate(cues,1):
        idx,interval,*lines=cue.splitlines()
        a,b=[ms(t) for t in interval.split(' --> ')]
        assert int(idx)==number and 0<=end<=a<b<=clock*1000
        assert 0<len(lines)<=2 and all(len(line)<=42 for line in lines)
        if 'rasp' in ' '.join(lines):signals.append(a)
        end=b
    assert signals==[round(t*1000) for t,_,_ in words]
    return len(cues)

def pcm(name):
    with wave.open(str(OUT/'stems'/(name+'.wav'))) as f:
        assert f.getparams()[:4]==(2,2,RATE,clock*RATE)
        return np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').reshape(-1,2)

def compare_audio(path, first, duration, fade_end=None):
    # Compare the encoded track with the production mix at zero lag, a
    # second at a time. This catches audio slips even when lengths match.
    rec=np.frombuffer(decode(path,'-map','0:a:0','-f','s16le'),dtype='<i2').reshape(-1,2)
    assert 0<=len(rec)-duration*RATE<1024
    src=pcm('master')[first*RATE:(first+duration)*RATE].copy()
    if fade_end is not None:
        lo,hi=round((fade_end-.5)*RATE),round(fade_end*RATE)
        src[lo:hi]=(src[lo:hi]*np.linspace(1,0,hi-lo,endpoint=False)[:,None]).astype('<i2')
        src[hi:]=0
        if hi<duration*RATE:
            assert np.max(abs(rec[hi+1024:duration*RATE].astype(float)))<6
    correlation=[]
    for sec in range(duration):
        cut=slice(sec*RATE,(sec+1)*RATE)
        a=src[cut].astype(float)
        b=rec[cut].astype(float)
        if np.square(a).mean()>1:
            correlation.append(float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum())))
    assert min(correlation)>.94,min(correlation)
    return round(min(correlation),5)

def audio(path):
    match=compare_audio(path,0,clock)
    meter=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(path),'-map','0:a:0',
        '-af','ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,
        text=True,check=True).stderr
    loudness=float(re.search(r'I:\s+(-?[\d.]+) LUFS',meter)[1])
    peak=float(re.search(r'Peak:\s+(-?[\d.]+) dBFS',meter)[1])
    assert -21<loudness<-13 and peak<0,(loudness,peak)
    return dict(min_correlation=match,lufs=loudness,true_peak_db=peak)

def listening():
    voice=pcm('narration')[:,0]
    box=pcm('box')
    cursor=0
    audible=[]
    for t,w,c in words:
        sample=round(t*RATE)
        expected=call(w,c,RATE)
        assert not np.any(box[cursor:sample]),t
        cursor=sample+len(expected)
        assert not np.any(voice[sample:cursor]),t
        target=expected[:,None]*np.sqrt([1.06,.94])*32767
        assert np.max(abs(box[sample:cursor]-target))<1.1,t
        audible.append(dict(at=round(t,5),voice=w,clarity=c))
    assert not np.any(box[cursor:])
    before=[x['clarity'] for x in audible if x['at']<shots['crossing']['start']]
    after=[x['clarity'] for x in audible if x['at']>=shots['crossing']['start']]
    assert before==sorted(before) and before[0]==0 and before[-1]==1
    assert after==sorted(after,reverse=True) and after[-1]<.05
    answer=shots['red']['start']+shots['red']['calls'][0][0]+ANSWER_DELAY
    spoken=np.flatnonzero(abs(voice[round(QUOTE_START*RATE):round(answer*RATE)].astype('i'))>160)
    assert len(spoken)>0
    finish=QUOTE_START+spoken[-1]/RATE
    assert finish<=answer-.4
    return dict(calls=audible,response_delay=ANSWER_DELAY,prediction_end=round(float(finish),3),
                red=answer,margin=round(float(answer-finish),3),silent_from=cursor/RATE)

def contrast(path):
    """Measure the changing distinction in the encoded movie, ambience included."""
    track=np.frombuffer(decode(path,'-map','0:a:0','-ac','1','-f','s16le'),dtype='<i2')
    duration=len(call('a',0,RATE))
    f=np.fft.rfftfreq(duration,1/RATE)
    def balance(at):
        first=round(at*RATE)
        power=abs(np.fft.rfft(track[first:first+duration]))**2
        edge=power[(f>450)&(f<1600)].sum()
        body=power[(f>90)&(f<390)].sum()
        assert edge>0 and body>0
        return float(10*np.log10(edge/body))
    values=[balance(t) for t,_,_ in words]
    pairs={'gift':(0,1),'lesson':(2,3),'knowing':(5,6),
           'scholar':(7,8),'crossing':(9,10),'winter':(12,13)}
    spread={}
    for name,(i,j) in pairs.items():
        assert words[i][1]!=words[j][1]
        spread[name]=round(abs(values[i]-values[j]),2)
    assert spread['gift']<.6
    assert 3<spread['lesson']<spread['knowing']<spread['scholar']
    assert spread['scholar']>12 and spread['scholar']>spread['crossing']>spread['winter']
    assert spread['winter']<spread['lesson']
    last=abs(values[-1]-(values[0]+values[1])*.5)
    assert last<1
    return dict(high_hz=[450,1600],low_hz=[90,390],high_to_low_db=[round(x,2) for x in values],
                separation_db=spread,last_vs_opening_db=round(last,2))

def layers():
    """Check that the five editable tracks really reproduce the delivered mix."""
    components=['narration','music','box','ambience','foley']
    stems=[pcm(name) for name in components]
    reference=pcm('master')
    worst=0
    for second in range(clock):
        region=slice(second*RATE,(second+1)*RATE)
        mix=sum(s[region].astype('i4') for s in stems)/32767.
        if second==0:mix*=np.linspace(0,1,RATE)[:,None]
        if second>=clock-3:
            position=np.arange(RATE)+(second-clock+3)*RATE
            mix*=1-position[:,None]/(3*RATE-1)
        error=np.max(abs(32767*np.tanh(mix*1.27)-reference[region]))
        worst=max(worst,float(error))
    # Each floating-point stem was independently rounded to 16-bit PCM.
    assert worst<8,worst
    crossing=json.loads((FILM/'edit/crossing.json').read_text())
    assert crossing['fps']==FPS and len(crossing['steps'])==7
    effects=stems[-1]
    for frame in crossing['steps']:
        i=round((shots['crossing']['start']+(frame-1)/FPS)*RATE)
        before=np.max(abs(effects[i-2400:i]))
        impact=np.max(abs(effects[i:i+2400]))
        assert impact>max(before*1.5,400),(frame,before,impact)
    return dict(stems=components,max_pcm_error=round(worst,3),contacts=crossing['steps'])

def motion(path):
    """Find black frames and still holds away from intended cards and fades."""
    w,h=160,90
    process=subprocess.Popen(['ffmpeg','-v','error','-xerror','-i',str(path),'-map','0:v:0',
        '-vf',f'scale={w}:{h}:flags=area,format=gray','-fps_mode','passthrough',
        '-f','rawvideo','-'],stdout=subprocess.PIPE)
    summary={}
    try:
        for k,item in timeline.items():
            n=item['frames']
            data=process.stdout.read(n*h*w)
            assert len(data)==n*h*w,k
            gray=np.frombuffer(data,dtype='uint8').reshape(n,h,w)
            changes=np.abs(np.diff(gray.astype('i2'),axis=0)).mean(axis=(1,2))
            moving=np.flatnonzero(changes>0)
            avg=gray.mean((1,2))
            span=float(gray[::4].std(0).mean())
            # Titles and the last two seconds of black have their own timing.
            if item['kind']!='card':
                head=20 if k in ('mountains','rain','old','home') else 0
                tail=n-31 if k in ('ridge','last','tea') else n
                assert np.min(avg[head:tail])>2,('blank',k,float(avg.min()))
                assert len(moving)>n*.85 and span>.14,('still',k,len(moving),span)
            summary[k]=dict(first=item['start']+1,frames=n,changed_pairs=len(moving),
                            avg_luma=round(float(avg.mean()),2),temporal_sd=round(span,2),
                            max_change=round(float(changes.max()),3))
        assert process.stdout.read(1)==b''
        assert process.wait()==0
    finally:
        process.stdout.close()
        if process.poll() is None:
            process.terminate()
            process.wait()
    return summary

def daily(name):
    """Check the review cut against the film clock, including the end of the reach."""
    first,stop=reviews[name]
    path=OUT/(name+'.mp4')
    video,sound,text=inspect(path)['streams'][:3]
    assert delivery_format(video),('wrong colour tags',name)
    assert float(video['duration'])==float(sound['duration'])==stop-first
    assert int(video['nb_frames'])==(stop-first)*FPS
    assert (video['width'],video['height'])==SIZE and not text['disposition']['default']
    assert decode(path,'-map','0:s:0','-f','srt').decode().strip()==path.with_suffix('.srt').read_text().strip()
    fade_end=stop-first-(.75 if name=='Prediction' else 0)
    match=compare_audio(path,first,stop-first,fade_end)
    lamps={}
    for k in include(first,stop):
        d=shots[timeline[k]['beat']]
        if d['kind']=='box':
            lamps[k]=measure(k,dict(d,start=d['start']-first),path)
        elif k=='approach':
            item=timeline[k]
            lamps[k]=measure(k,dict(start=item['start']/FPS-first,d=item['frames']/FPS,
                                    calls=[],light=False),path)
    return dict(seconds=stop-first,frames=int(video['nb_frames']),min_correlation=match,lamps=lamps)

def conform(path,keys):
    """Match every decoded YUV frame to its graded source at the expected cut."""
    def hashes(file):
        raw=decode(file,'-map','0:v:0','-fps_mode','passthrough','-f','framemd5')
        return [row.rsplit(b',',1)[1].strip() for row in raw.splitlines() if row and row[:1]!=b'#']
    cut=hashes(path)
    index=0
    for key in keys:
        source=parts/(key+'.mp4')
        assert delivery_format(inspect(source)['streams'][0]),('wrong colour tags',key)
        reference=hashes(source)
        assert len(reference)==timeline[key]['frames'],key
        for frame,value in enumerate(reference,1):
            assert index<len(cut) and cut[index]==value,('wrong picture',index+1,key,frame)
            index+=1
    assert index==len(cut)
    return dict(shots=len(keys),matched_frames=index)

def verify():
    print('Inspecting final timeline and audio',flush=True)
    report=dict(filename=MASTER.name,sha256=sha256(MASTER),format=container(MASTER),
                captions=subtitle_check(MASTER),mix=audio(MASTER),listening=listening(),layers=layers())
    report['listening']['encoded']=contrast(MASTER)
    print('Verifying cut points, lamp colours and motion',flush=True)
    report['lamp_frames']=exposures(MASTER)
    report['pictures']=motion(MASTER)
    report['excerpts']={name:daily(name) for name in reviews}
    print('Matching decoded frames to graded shots',flush=True)
    report['conform']=conform(MASTER,timeline)
    from archive import project_files
    report['project_files']={p.relative_to(OUT).as_posix():sha256(p) for p in project_files()}
    report['blender_edit']=json.loads((OUT/'preview/edit.json').read_text())
    assert report['blender_edit']['sha256']==report['project_files']['The-Keeping.blend']
    assert report['blender_edit']['clips']==len(timeline)
    output=OUT/'verification.json'
    output.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    print(report['format'],report['mix'],output,sep='\n')

if __name__=='__main__':
    verify()
