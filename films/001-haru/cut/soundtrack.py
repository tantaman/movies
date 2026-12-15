"""Deterministic musical score, foley, environmental beds and voice of the box.
Run with the Python included with Blender for NumPy.
"""
import runpy
import wave
import numpy as np
from timeline import FILM, OUT, FPS, FRAMES, BY_KEY, SHOTS

RATE=48000
N=FRAMES*RATE//FPS
rng=np.random.default_rng(127)
pi2=2*np.pi
stems=OUT/'stems'
stems.mkdir(exist_ok=True,parents=True)
perceived=runpy.run_path(str(FILM/'sound/box.py'))['perceived']
def at(key):
    return BY_KEY[key]['start']/FPS

def clock(d):
    return np.arange(round(RATE*d))/RATE

def add(bus,when,x,pan=0):
    i=round(when*RATE)
    n=min(N-i,len(x))
    if n<=0:return
    bus[i:i+n,0]+=x[:n]*np.sqrt(1-pan)
    bus[i:i+n,1]+=x[:n]*np.sqrt(1+pan)

def stereo():
    return np.zeros((N,2),dtype=np.float32)

def write(name,x):
    print(name,'peak',np.max(np.abs(x)),flush=True)
    with wave.open(str(stems/(name+'.wav')),'wb') as out:
        out.setparams((2,2,RATE,0,'NONE',''))
        for i in range(0,N,RATE*5):
            data=np.clip(x[i:i+RATE*5],-.998,.998)
            out.writeframes((data*32767).astype('<i2').tobytes())

def box():
    track=stereo()
    for shot in SHOTS:
        for offset,word,contrast in shot['words']:
            tone=np.array(perceived(word,contrast))
            start=at(shot['key'])+offset
            for delay,level,pan in [(0,1,-.055),(.052,.14,.52),(.091,.08,-.63),(.138,.048,.3),(.209,.021,-.2)]:
                add(track,start+delay,tone*level,pan)
    return track

def soft_noise(t,frequency):
    return np.interp(t*frequency,np.arange(int(t[-1]*frequency)+3),
                     rng.normal(size=int(t[-1]*frequency)+3))

def foley():
    track=stereo()
    # Overlap-add nonrepeating weather, stream and insects.
    for second in range(-4,int(N/RATE)+4,4):
        t=clock(8)
        a=t+second
        shape=np.sin(np.pi*t/8)**2
        def window(k,l):
            return np.clip((a-at(k)+1.5)/2,0,1)*np.clip((at(l)-a+1)/2,0,1)
        for channel in (0,1):
            wind=.006*soft_noise(t,230)+.0023*soft_noise(t,830)
            leaves=soft_noise(t,6100)*.0019*(1+.54*np.sin(a*1.24+channel))
            water=.004*(soft_noise(t,9200)+soft_noise(t,2550))
            stream=window('weather','ear')+window('eleven','shizu')+window('company','remaining')
            rain=window('summer','sweep')
            bugs=(window('sandals','porch')+window('summer','winter')+window('boy','legacy'))
            bugs=bugs*.0018*np.sin(pi2*(3760+channel*392)*t+1.4*np.sin(35*t))*np.maximum(0,np.sin(t*3.4))**3*(1+.82*np.sin(231*t))
            air=(wind+leaves)*(.97+.25*np.sin(.71*a))+water*(stream+rain*.62)+bugs
            air*=1-.8*(window('stopped','morning')+window('winter','ghost'))
            lo=max(0,second*RATE)
            hi=min(N,(second+8)*RATE)
            if hi>lo:
                track[lo:hi,channel]+=(air*shape)[lo-second*RATE:hi-second*RATE]
    # Light footfalls, cloth movement and the bundle settling.
    for key,times in [('path',[1,1.87,2.8]),('elders',[.5,1.1,1.7,2.29]),('sandals',[.3,.54,.81,1.09,1.43]),
                      ('summer',[1.04,1.85,2.68,3.55,4.4,5.21]),('alone',[3.45,4.34,5.4])]:
        for i,o in enumerate(times):
            t=clock(.46)
            s=(.059*soft_noise(t,225)+.019*soft_noise(t,3200))*(1-np.exp(-300*t))*np.exp(-13*t)
            add(track,at(key)+o,s*(.56 if key!='summer' else 1),.5-.13*i)
    for key,times in [('knot',[.42,1.46]),('drawing',[.7,1.28,2.35,4.27]),('sweep',[.37,1.95,3.4,5.15]),
                      ('remaining',[3.5,4.85]),('keep',[.45,2.14,3.6])]:
        for o in times:
            d=.41 if key in ('knot','drawing') else .93
            t=clock(d)
            brush=(soft_noise(t,5300)+.48*soft_noise(t,12000))*np.sin(np.pi*t/d)**2
            add(track,at(key)+o,.015*brush*(.8+.2*np.sin(t*57)),.22)
    for i in range(120):
        t=clock(.15)
        f=rng.uniform(400,1270)
        drop=np.sin(pi2*f*(t+.32*t*t))*np.exp(-47*t)
        add(track,at('summer')+rng.uniform(.2,28),drop*rng.uniform(.001,.012),rng.uniform(-.98,.98))
    for key in ['path','snow','drawing','paddy','arrival','morning','wind','unheard']:
        for i in range(3):
            t=clock(.34)
            sound=np.sin(pi2*(2180*t+70*i*t+37*np.sin(9*t)+114*t*t))*np.sin(np.pi*t/.34)**3
            add(track,at(key)+1+i*.4,sound*.008,.58)
    for key,freq in [('knot',269),('stop',318),('hand',187),('tea',1104)]:
        t=clock(1.32)
        x=sum(np.sin(pi2*freq*m*t)*np.exp(-t*r) for m,r in [(1,6),(2.62,13),(4.2,27)])
        add(track,at(key)+(.96 if key!='tea' else 6.1),.017*x*(1-np.exp(-800*t)),.23)
    return track

def score():
    track=stereo()
    def note(where,midi,amp,d,held=False):
        f=440*2**((midi-69)/12)
        t=clock(d)
        if held:
            p=pi2*f*t+.116*np.sin(29.66*t)+.17*np.sin(1.4*t)
            y=sum(k*np.sin(p*j+.051*np.sin(2.5*t*j)) for j,k in enumerate([0,1,.32,.18,.11,.04,.028]))
            y*=np.sin(np.pi*t/d)**1.85*(.89+.1*np.sin(4.32*t))
        else:
            y=np.zeros_like(t)
            for j,k in enumerate([0,1,.53,.23,.11,.073,.048,.03,.016]):
                if not j:continue
                p=pi2*f*j*t*(1+.00017*j*j)
                y+=k*(np.sin(p)+.36*np.sin(1.0018*p))*np.exp(-t*(.69+.3*j)*6/d)
            y=(y+.062*rng.standard_normal(t.size)*np.exp(-80*t))*(1-np.exp(-t*230))
            y*=np.minimum(1,(d-t)*7)
        pan=rng.uniform(-.39,.39)
        for dt,g,b in [(0,1,pan),(.063,.21,-.62),(.124,.13,.8),(.183,.085,-.46),(.274,.07,.7),(.391,.037,-.85)]:
            add(track,where+dt,y*amp*g,b)
    # D, A, E form the unfinished phrase. The last high D waits until the credits.
    for key,sequence in [
      ('title',[(.65,50),(1.55,57),(3.1,64),(7.46,60),(10.6,57)]),
      ('elders',[(.12,45),(1.72,52),(4.16,59)]),
      ('snow',[(.53,62),(3.2,69),(7,64),(11.32,60)]),
      ('porch',[(.34,50),(2.27,57),(4.38,64),(7.25,67),(9.88,64),(12,60)]),
      ('plum',[(.27,62),(1.61,69),(3.66,76),(7,72),(10.1,67)]),
      ('eleven',[(.5,48),(2.12,55),(3.66,62),(7.25,57),(10.33,64)]),
      ('shizu',[(.3,60),(1.42,62),(3.42,64),(5.2,57)]),
      ('map',[(.5,47),(1.24,54),(3.65,60)]),
      ('company',[(.8,45),(2.66,52),(5.98,57)]),
      ('keep',[(1.1,50),(2.73,57),(4.31,64)]),
      ('memory',[(.28,62),(1.62,69),(3.65,76)]),
      ('decision',[(.4,48),(3.61,55),(5.12,62),(8.42,64),(11.33,57)]),
      ('hand',[(.21,50),(1.5,57),(4.63,64),(9.44,60)]),
      ('faith',[(.6,45),(2.31,52),(5.1,59)]),
      ('tea',[(5.32,50),(6.12,57),(7.56,64),(13.47,69),(15.55,62)])]:
        for offset,pitch in sequence:note(at(key)+offset,pitch,.041 if pitch<60 else .029,6.3)
    for key,pitch,duration in [('title',38,12),('snow',45,9),('porch',38,12),('eleven',41,12),
                                 ('shizu',45,6),('map',35,7),('company',38,7),('doubt',40,9),
                                 ('listening',43,11),('decision',38,12),('promise',38,9),('tea',38,12)]:
        note(at(key),pitch,.032,duration,True)
        note(at(key)+.95,pitch+19,.012,duration*.83,True)
    return track

mix=stereo()
for name,render in [('ambience',foley),('music',score),('box',box)]:
    bus=render()
    write(name,bus)
    mix+=bus
    del bus
mix[:RATE*2]*=np.linspace(0,1,RATE*2)[:,None]
mix[-RATE*4:]*=np.linspace(1,0,RATE*4)[:,None]
write('mix',np.tanh(mix*1.65))
