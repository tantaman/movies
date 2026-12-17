"""Build a 48 kHz dialogue, music, ambience and box mix. Requires NumPy."""
import subprocess, wave, re
from timbre import call
import numpy as np
from edit import AUDIO,OUT,PREDICTION_BREAK,QUOTE_START,LINES,voices,words,shots,clock

R=48000
N=R*clock
rng=np.random.default_rng(1961)
out=OUT/'stems'
out.mkdir(exist_ok=True,parents=True)
def bus():return np.zeros((N,2),dtype='f')
def read(p,channels=2):
    a=subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-ar',str(R),'-ac',str(channels),'-f','f32le','-'])
    return np.frombuffer(a,dtype='<f4').reshape(-1,channels)
def save(name,x):
    if not np.all(np.isfinite(x)):raise ValueError(f'Non-finite samples in {name}')
    with wave.open(str(out/(name+'.wav')),'wb') as file:
        file.setparams((2,2,R,0,'NONE',''))
        for start in range(0,N,R*10):
            file.writeframes((np.clip(x[start:start+R*10],-.999,.999)*32767).astype('<i2').tobytes())
    print(name,'peak',np.abs(x).max(),flush=True)
def put(track,t,x,gain=1,pan=0):
    i=round(t*R)
    x=np.asarray(x,dtype='f')[:N-i]
    if x.ndim==1:x=x[:,None]
    track[i:i+len(x)]+=x*(gain*np.sqrt([1-pan,1+pan]))
def time(d):return np.arange(round(d*R))/R
def noise(t,hz):
    return np.interp(t*hz,np.arange(int(t[-1]*hz)+2),rng.standard_normal(int(t[-1]*hz)+2))
def at(k):return shots[k]['start']
def stamp(t):
    n=round(t*1000)
    return f'{n//3600000:02}:{n//60000%60:02}:{n//1000%60:02},{n%1000:03}'
def captions(i,x,line):
    # Estimate line breaks from text length, snap to a nearby breath.
    phrases=re.split(r'(?<=[.!?]) |(?<=[.!?]”) ',line)
    chunks=[]
    for p in phrases:
        while len(p)>67:
            ideal=min(len(p)/2,55)
            cuts=[j for j,c in enumerate(p) if c==' ' and 21<=j<=65 and len(p)-j>13]
            best=min(cuts,key=lambda j: abs(j-ideal)-(14 if p[j-1] in ',.' else 0))
            chunks.append(p[:best])
            p=p[best+1:]
        chunks.append(p)
    weights=np.array([sum(max(2,len(w)) for w in p.split())+2 for p in chunks])
    energy=(x[:len(x)//480*480].reshape(-1,480)**2).mean(1)
    smooth=np.convolve(energy,np.ones(11)/11,'same')
    bounds=[0]
    for n in np.cumsum(weights)[:-1]:
        target=round(n/weights.sum()*len(energy))
        indices=np.arange(max(bounds[-1]+32,target-75),min(len(energy),target+75))
        j=indices[np.argmin(np.log(smooth[indices]+.0000001)+((indices-target)/41)**2)] if len(indices) else target
        bounds.append(int(j))
    bounds.append(len(energy))
    def balance(txt):
        if len(txt)<=36:return txt
        idx=min((i for i,c in enumerate(txt) if c==' '),key=lambda i:abs(i-len(txt)/2)-(3 if txt[i-1]==',' else 0))
        return txt[:idx]+'\n'+txt[idx+1:]
    return [(voices[i]+a/100,voices[i]+b/100,balance(txt))
            for a,b,txt in zip(bounds,bounds[1:],chunks)]
def speech():
    track=bus()
    subs=[]
    for i,start in voices.items():
        x=read(AUDIO/f'{i}.ogg',1)[:,0]
        assert abs(len(x)/R-LINES[i]['seconds'])<.03
        line=LINES[i]['line']
        if i==1:
            # Cut “Half a breath later” between two recorded pauses.
            x=np.concatenate([x[:round(1.96*R)],x[round(3.48*R):]])
            line=line.replace('Half a breath later, a little','A little')
        if i==2:
            cut=round(PREDICTION_BREAK*R)
            gap=round((QUOTE_START-start)*R)-cut
            x=np.concatenate([x[:cut],np.zeros(gap,dtype=x.dtype),x[cut:]])
            intro,quote=line.split(' “')
            subs.extend([(start,start+PREDICTION_BREAK,intro),
                         (QUOTE_START+.25,start+len(x)/R,'“'+quote)])
        else:
            subs.extend(captions(i,x,line))
        # Match active speech RMS, keeping the breaths.
        energy=(x[:len(x)//4800*4800].reshape(-1,4800)**2).mean(1)
        rms=np.sqrt(energy[energy>.00034].mean())
        put(track,start,x,.091/rms)
    for t,_,_ in words:
        subs.append((t,t+.72,'[The box sounds]'))
    subs.sort()
    from edit import RELEASE
    if RELEASE:
        from captions import finish
        subs=finish(subs)
    (OUT/'English.srt').write_text('\n'.join(f'{i+1}\n{stamp(a)} --> {stamp(b)}\n{s}\n' for i,(a,b,s) in enumerate(subs)))
    return track

def signal():
    track=bus()
    for t,w,c in words:
        put(track,t,call(w,c,R),pan=-.06)
    assert not np.any(track[at('stopped')*R:])
    return track

def score():
    track=bus()
    # The plum phrase comes back at the memory of his grandfather.
    for i,t,offset,d,level in [(19,0,0,28,.22),(20,73,0,29.5,.255),
             (19,138,30,17,.18),(20,236,28,19.8,.215),
             (20,256,0,17,.178),(19,277,11,20,.19),
             (19,314,0,29,.18),(20,375,35,13,.27)]:
        music=read(AUDIO/f'{i}.ogg')
        y=music[round(offset*R):round((offset+d)*R)]
        clockline=np.arange(len(y))/R
        gain=np.clip(np.minimum(clockline/1.85,(d-clockline)/2.88),0,1)
        put(track,t,y*gain[:,None],level)
    return track

def foley():
    track=bus()
    for start in range(-3,N//R,3):
        t=time(6)
        a=t+start
        def season(i,j):
            return np.clip((a-at(i)+1)/2,0,1)*np.clip((at(j)-a+.6)/1.5,0,1)
        wet=season('rain','naming')+.7*season('water','decision')+.45*season('paddy','marriage')
        birds=season('monk','winter')+season('porch','knowing')+season('wind','eyes')
        summer=season('rain','naming')+season('marriage','arrival')
        air=1-.76*season('last','hand')-.5*season('eyes','credits')
        for side in (0,1):
            wind=.005*noise(t,220)+.002*noise(t,1180)+.001*noise(t,5600)
            water=.004*(noise(t,14000)+noise(t,3200))
            bugs=.0016*np.sin(2*np.pi*(3400+side*394)*t)*np.maximum(0,np.sin(2.6*a))**3*(1+np.sin(210*t))
            bird=.0025*np.sin(2*np.pi*(1800*t-320*t*t+73*t**3))*np.exp(-43*(t-2.1-side)**2)
            y=(wind*(.77+.29*np.sin(.88*a))+water*wet+bugs*summer+bird*birds)*air
            y*=np.sin(np.pi*t/6)**2
            lo,hi=max(0,start*R),min(N,(start+6)*R)
            track[lo:hi,side]+=y[lo-start*R:hi-start*R]
    put(track,at('crossing'),read(OUT.parent/'crossing/steps.wav'))
    for k in ['monk','arrival','lane','old']:
        for j in range(4 if k!='monk' else 8):
            t=time(.42)
            y=(.072*noise(t,208)+.026*noise(t,2860))*(1-np.exp(-290*t))*np.exp(-17*t)
            put(track,at(k)+.42+j*.84,y,.67,.38-j*.11)
    for k,n in [('broom',6),('sweep',6),('dirt',5),('book',1),('hands',1),('hand',1)]:
        for j in range(n):
            t=time(.85 if n==6 else .53)
            y=noise(t,4500)*np.sin(np.pi*t/t[-1])**2*(.88+.12*np.sin(t*82))
            put(track,at(k)+(j+.22)*shots[k]['d']/n if n>1 else at(k)+3.38,y,.014 if n>1 else .009,.16)
    for j in range(173):
        t=time(.114)
        y=np.sin(2*np.pi*rng.uniform(670,1930)*(t+.31*t*t))*np.exp(-55*t)
        put(track,at('rain')+rng.uniform(.12,31),y,rng.uniform(.001,.017),rng.uniform(-.93,.93))
    return track
if __name__=='__main__':
    mix=bus()
    from edit import RELEASE
    stems=[('narration',speech),('music',score),('box',signal)]
    if RELEASE:
        import weather_sound
        stems.extend([('ambience',weather_sound.air),('foley',weather_sound.foley)])
    else:
        stems.append(('ambience',foley))
    for name,fn in stems:
        stem=fn()
        save(name,stem)
        mix+=stem
        del stem
    mix[:R]*=np.linspace(0,1,R)[:,None]
    mix[-R*3:]*=np.linspace(1,0,R*3)[:,None]
    save('master',np.tanh(mix*1.27))
