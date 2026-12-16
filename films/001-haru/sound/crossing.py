"""Stereo summer night. The footsteps and the unheard replies share the picture clock."""
from array import array
from math import exp, sin, tau, sqrt
from pathlib import Path
from random import Random
import runpy
import wave

box=runpy.run_path(str(Path(__file__).with_name('box.py')))
rate=box['RATE']

def build(script,out):
    rng=Random(781)
    per=rate//script['fps']
    frames=script['frames']*per
    def empty():
        return array('f',[0])*(frames*2)
    def add(track,start,tone,gain,pan):
        left,right=gain*sqrt(1-pan),gain*sqrt(1+pan)
        for i,x in enumerate(tone):
            index=2*(start+i)
            if 0<=index<len(track):
                track[index]+=x*left
                track[index+1]+=x*right
    def save(name,track):
        data=array('h',(round(x*32767) for x in track))
        with wave.open(str(out/(name+'.wav')),'wb') as wav:
            wav.setparams((2,2,rate,frames,'NONE',''))
            wav.writeframes(data.tobytes())
    voice,air,feet=empty(),empty(),empty()
    for cue in script['cues']:
        word=box['perceived'](cue['word'],cue['contrast'])
        for lag,gain,pan in [(0,.82,-.19),(.049,.127,.47),(.096,.066,-.64),(.172,.027,.21)]:
            add(voice,(cue['frame']-1)*per+round(lag*rate),word,gain,pan)
    for j,f in enumerate(script['steps']):
        foot=array('f')
        mud=rustle=phase=0
        pitch=rng.uniform(61,83)
        for i in range(rate//2):
            t=i/rate
            mud=.952*mud+.048*rng.uniform(-1,1)
            rustle=.7*rustle+.3*rng.uniform(-1,1)
            phase+=tau*(pitch+57*exp(-49*t))/rate
            heel=(.53*sin(phase)+2*mud)*exp(-23*t)
            toe=rustle*exp(-135*(t-.124)**2)
            foot.append((heel+toe)*(1-exp(-254*t)))
        add(feet,(f-1)*per,foot,[.044,.069,.083,.097,.094,.072,.043][j],.14+j*.038)
    for f,gain in [(67,.021),(82,.038),(85,.018),(89,.012),(234,.011)]:
        tone=(sin(tau*hz/ rate*i)*exp(-39*i/rate)*(1-exp(-340*i/rate))
              for hz in [rng.uniform(320,620)] for i in range(rate//4))
        add(feet,(f-1)*per,tone,gain,.22)
    for channel in range(2):
        low=mid=0
        for i in range(frames):
            t=i/rate
            low=.985*low+.015*rng.uniform(-1,1)
            mid=.82*mid+.18*rng.uniform(-1,1)
            cricket=.003*sin(tau*(3720+channel*510)*t)*max(0,sin(2.83*t+channel))**4*(1+sin(169*t))
            air[2*i+channel]=.069*low*(.72+.28*sin(t*1.48))+.016*mid+cricket
    for j in range(127):
        hz=rng.uniform(550,2080)
        drop=(sin(tau*hz*(i/rate+1.2*(i/rate)**2))*exp(-64*i/rate) for i in range(rate//7))
        add(air,rng.randrange(frames),drop,rng.uniform(.003,.025),rng.uniform(-.92,.92))
    for name,track in [('words',voice),('steps',feet),('weather',air)]:
        for i in range(frames):
            fade=min(1,i/(rate*.09),(frames-i)/(rate*.62))
            track[i*2]*=fade
            track[i*2+1]*=fade
        save(name,track)
    save('mix',(x+y+z for x,y,z in zip(voice,feet,air)))
