"""Close sound and the weather beyond it. Times measured against the 3D actions."""
import json
import numpy as np
from edit import FILM, shots, words, FPS, clock
from plan import segments

RATE=48000
PI=np.pi

def start(name):
    return shots[name]['start'] if name in shots else segments[name]['start']/FPS


def axis(duration):
    return np.arange(round(duration*RATE))/RATE


def grain(rng,t,hz):
    count=int(t[-1]*hz)+2
    return np.interp(t*hz,np.arange(count),rng.standard_normal(count))


def add(track,at,x,gain=1,pan=0):
    k=round(at*RATE)
    a=max(0,-k)
    b=min(len(track)-k,len(x))
    if b<=a:return
    x=x[a:b]
    if x.ndim==1:x=x[:,None]
    track[k+a:k+b]+=x*(gain*np.sqrt([1-pan,1+pan]))


def air():
    rng=np.random.default_rng(1452)
    U=rng.uniform
    bed=np.zeros((clock*RATE,2),'f')
    # Overlapping grains of correlated low air and independent leaf hiss.
    # Unequal pulse lengths keep the wind away from the tempo of the calls.
    t=axis(8)
    window=np.sin(PI*t/8)
    for position in range(-4,clock,4):
        a=t+position
        def between(left,right,fade=2):
            return np.clip((a-start(left)+fade/2)/fade,0,1)*np.clip((start(right)-a+fade/2)/fade,0,1)
        rain=between('rain','naming',3.5)
        water=between('water','sweep',2.4)+.38*between('paddy','marriage')
        under=between('broom','test')+.67*between('veranda','clouds')
        hush=1-.72*between('last','hand',2.9)-.52*between('eyes','credits',4)
        summer=between('porch','arrival')+between('wind','eyes')
        gust=(1+.23*np.sin(a*1.21)+.17*np.sin(.451*a+1.6)+.11*np.sin(a*2.7))
        common=.00242*grain(rng,t,312)+.00126*grain(rng,t,729)
        for side in (0,1):
            leaves=(.00142*grain(rng,t,1940)+.0008*grain(rng,t,7200))*(1+.54*summer)
            wind=common+.00218*grain(rng,t,437)+leaves*(.89+.18*np.sin(a*.89+side))
            fine=grain(rng,t,13300)*.00336+grain(rng,t,5140)*.00294+grain(rng,t,1650)*.00201
            wet=fine*(rain*(.96-.53*under)+water)*(.96+.083*np.sin(1.13*a+side))
            y=window*(wet+hush*wind*gust*(1-.3*under))
            i=round(position*RATE)
            lo,hi=max(0,i),min(len(bed),i+len(y))
            bed[lo:hi,side]+=y[lo-i:hi-i]
    # Scattered, distant calls from the trees. Keep clear of the words and
    # the interval where a listener anticipates an answer.
    for at in (7.31,17.9,21.2,40.8,46.1,51.4,76.76,86.2,94.61,115.47,122.64,
               148.32,252.48,260.42,278.7,332.51,343.26,349.29,359.65,368.8):
        if any(abs(w-at)<4.8 for w,_,_ in words):continue
        pan=U(-.91,.91)
        pitch=U(1810,3250)
        for j in range(rng.integers(2,5)):
            t=axis(U(.086,.268))
            u=t/t[-1]
            hz=pitch*(U(.9,1.07)+U(-.24,.29)*u+.066*np.sin(5.1*u)+.024*grain(rng,t,28))
            p=np.cumsum(hz)*(2*PI/RATE)
            body=np.sin(p)+.15*np.sin(p*2)+.057*grain(rng,t,4600)
            voice=body*np.sin(u*PI)**1.57
            add(bed,at,voice,U(.00078,.0027),pan)
            add(bed,at+.094,voice,.0004,-pan)
            at+=t[-1]+U(.073,.374)
    # A downpour has a broad floor plus hundreds of tiny, unpitched impacts.
    # In the stream the attacks are rounded with a low, moving resonance.
    for name,length,count in [('rain',39,1985),('water',7,514),('paddy',4.92,146)]:
        for _ in range(count):
            u=U(0,length)
            wet=name!='rain'
            t=axis(U(.028,.088))
            hit=grain(rng,t,U(410,2660))+grain(rng,t,U(3300,12600))*.69
            if wet:
                f=U(370,1240)
                hit+=.87*np.sin(2*PI*f*(t+t*t*U(.66,2.9)))
            y=hit*(-np.expm1(-t/.001))*np.exp(-t/U(.004,.013))
            level=U(.00062,.0016)+U(0,1)**7*.0058
            add(bed,start(name)+u,y,level*min(1,u+.13,length-u),U(-.92,.92))
    return bed


def foley():
    rng=np.random.default_rng(6448)
    U=rng.uniform
    track=np.zeros((clock*RATE,2),'f')

    def fabric(t,hz):
        return (.32*grain(rng,t,hz*.28)+.62*grain(rng,t,hz)+.31*grain(rng,t,hz*2.4))

    def swipe(at,seconds,gain,hz,pan,width=0):
        t=axis(seconds)
        u=t/t[-1]
        bend=1+.118*grain(rng,t,21)+.14*grain(rng,t,105)+.036*np.sin(U(50,79)*t)
        y=np.sin(PI*u)**1.41*fabric(t,hz)*bend
        add(track,at,np.column_stack((y*(1-width*(u-.5)),y*(1+width*(u-.5)))),gain,pan)

    def step(at,gain,pan,wet=False):
        # A sandal rolls from the heel, then loads the wet toe. The transient
        # stays attached to the rig even as the stride becomes shorter.
        t=axis(.32)
        hertz=U(81,112)
        heel=np.sin(2*PI*(t*hertz+.32*(1-np.exp(-71*t))))*.33
        heel+=grain(rng,t,U(351,484))*.756+.31*grain(rng,t,1384)
        heel*=(-np.expm1(-t/.0031))*np.exp(-t/.037)
        add(track,at,heel,gain,pan)
        add(track,at+.064,heel,.094*gain,-pan)
        for j in range(2):
            impact=grain(rng,t,U(410,820))+.39*fabric(t,U(1260,2510))
            y=impact*np.exp(-t/.031)*(-np.expm1(-t/.003))
            add(track,at+U(.067,.117)+j*.023,y,gain*U(.28,.47),pan)
        for j in range(rng.integers(9,20) if wet else rng.integers(4,12)):
            b=axis(U(.018,.052))
            y=fabric(b,U(2440,6810))*np.sin(PI*(b/b[-1]))**1.9
            add(track,at+U(.011,.208),y,gain*U(.022,.107),pan+U(-.14,.14))
        swipe(at-.14,U(.24,.39),gain*.058,1620,pan)

    crossing=json.loads((FILM/'edit/crossing.json').read_text())
    assert crossing['fps']==FPS
    gains=(.026,.043,.054,.068,.055,.042,.029)
    assert len(crossing['steps'])==len(gains)
    for j,(frame,gain) in enumerate(zip(crossing['steps'],gains)):
        step(start('crossing')+(frame-1)/FPS,gain,.14+.038*j,True)
    for name,amount,level in [('monk',8,.023),('arrival',4,.025),('lane',5,.016)]:
        for i in range(amount):
            step(start(name)+.42+i*.84,level*U(.84,1.18),.36-.085*i,name=='lane')
    # The poles settling against one another as he comes to a stop.
    for f in [67,82,85,89,234]:
        t=axis(.16)
        tap=grain(rng,t,2075)+.54*np.sin(2*PI*t*U(323,463))
        y=tap*(-np.expm1(-t/.0018))*np.exp(-t/.017)
        add(track,start('crossing')+(f-1)/FPS,y,U(.005,.012),.27)
    for name in ('broom','sweep'):
        period=shots[name]['d']/6
        for i in range(6):
            onset=start(name)+(i+.206)*period
            swipe(onset,.612*period,U(.0089,.0134),2850,.04,.84)
            swipe(onset+.036,.579*period,U(.003,.007),702,.04,.74)
            for _ in range(rng.integers(3,10)):
                swipe(onset+period*U(.133,.49),U(.023,.091),U(.0014,.0067),7162,.21)
    # Match the stick lifts and the changing width of the strokes in the earth.
    for a,b in [(2,14),(16,27),(30,50),(51,54),(55,60),(61,64),(65,68),(69,72),(73,77)]:
        pos=start('dirt')+(a-1)/12
        pan=-.34 if a<29 else .29
        swipe(pos,(b-a)/12,U(.007,.011),1630,pan)
        for j in range(b-a):
            swipe(pos+U(0,(b-a-.4)/12),U(.016,.079),U(.003,.007),U(3123,6273),pan)
    for name,offset,length,gain,hz in [
            ('book',2.33,2.21,.0051,3546),('book',4.4,.29,.011,2387),
            ('together',3.15,1.62,.0027,1734),('together',5.47,.97,.0032,1462),
            ('old',4.25,2.44,.0032,1512),('hand',2.76,.98,.0041,1599),
            ('hands',2.75,.72,.0043,1680),('giving',1.44,.762,.0034,1900)]:
        swipe(start(name)+offset,length,gain,hz,-.09)
    # The palm makes a single soft, unvoiced contact on the lacquer.
    t=axis(.24)
    sound=grain(rng,t,604)*(-np.expm1(-t/.008))*np.exp(-t/.041)
    add(track,start('hand')+3.4,sound,.013)
    return track
