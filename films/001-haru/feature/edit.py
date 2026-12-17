"""Editorial seconds for both cuts. The release evaluates every frame at 24 fps."""
import json, os
from pathlib import Path
HERE=Path(__file__).resolve().parent
FILM=HERE.parent
ROOT=FILM.parents[1]
RELEASE=os.environ.get('HARU_RELEASE')=='1'
OUT=ROOT/'renders'/FILM.name/('release' if RELEASE else 'feature')
SIZE=(1920,1080) if RELEASE else (960,540)
AUDIO=FILM/'sound/performance'
LINES=json.loads((HERE/'narration.json').read_text())
FPS=24
RATE=12
ANSWER_DELAY=3.5
PREDICTION_BREAK=2.5
QUOTE_START=68.25
shots={}
voices={}
words=[]
clock=0
def shot(name,d,kind='set',line=None,offset=.5):
    global clock
    if line is not None: voices[line]=clock+offset
    assert d*RATE==int(d*RATE) and name not in shots
    shots[name]=dict(start=clock,d=d,kind=kind)
    clock+=d

def box(name,d,*calls,lit=True):
    shot(name,d,'box')
    shots[name]['light']=lit
    shots[name]['calls']=calls
    for at,word,clarity in calls:
        words.append((clock-d+at,word,clarity))

shot('title',5,'card')
shot('mountains',7,line=0)
shot('monk',8)
shot('council',8)
box('gift',8,(-.5,'a',0),(3.75,'b',0))
shot('winter',6,line=1)
shot('porch',6)
shot('ears',7)
box('lesson',9,(.25,'b',.22),(4.75,'a',.49))
shot('guess',6,line=2)
box('red',3,(-2.5,'b',.62))
shot('plum',5,line=3)
shot('dirt',7)
shot('road',6)
shot('paddy',5)
shot('marriage',7)
box('knowing',8,(-.5,'b',.83),(3.75,'a',1))
shot('arrival',6,line=4)
shot('scholar',6)
shot('crowd',6)
box('argument',8,(-.5,'a',1),(3.75,'b',1))
shot('pass',5,line=5)
shot('nod',6,'portrait')
shot('ridge',7)
shot('rain',6,line=6)
shot('crossing',12,'crossing')
# Let the first expected answer fall on the dark panel.
words.extend([(shots['crossing']['start']+61/FPS,'a',.95),
              (shots['crossing']['start']+6.75,'b',.81)])
shot('lane',7,line=7)
shot('broom',8)
box('test',6,(.5,'b',.65),lit=False)
shot('naming',6,'portrait',8)
shot('book',7)
shot('empty',8)
shot('awake',7,'portrait',9)
shot('frost',7)
box('doubt',7,(.75,'a',.34),(5,'b',.13),lit=False)
shot('water',7,line=10)
shot('sweep',7)
shot('decision',6,'portrait')
shot('fruit',6,line=11)
shot('child',6)
shot('memory',6)
shot('son',7,line=12)
shot('hear',8,'portrait')
shot('together',9)
box('last',6,(.5,'a',.02),lit=False)
shot('stopped',5,line=13)
shot('old',7,line=14)
shot('hand',6)
shot('shadow',6)
shot('faith',7,'portrait',15)
shot('wind',6)
shot('home',6,line=16)
shot('hands',5)
shot('veranda',5)
shot('clouds',6,line=17)
shot('eyes',8,'portrait')
shot('tea',8,line=18,offset=1.5)
shot('credits',7,'card')
shot('black',2,'card')
if __name__=='__main__':
    print(clock,len(shots),sum(s['d'] for s in shots.values() if s['kind']=='box'))
    for i,t in voices.items():
        assert t+LINES[i]['seconds']<=voices.get(i+1,clock),(i,t)
