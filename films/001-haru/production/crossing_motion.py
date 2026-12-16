"""Loaded walk. Local forward is -Y. Distances are metres and angles are degrees."""
from math import pi, sin, cos, radians, sqrt

def limit(t):
    return max(0,min(t,1))

def ease(t):
    t=limit(t)
    return t*t*(3-2*t)

# One trailing foot before the first strike, then one position per sound.
plants=[3.75,3.19,2.63,2.07,1.51,.98,.63,.78]
SOLE=.071
HEEL=.069
TOE=-.173
LEG=.432

def phase(frame, contacts):
    for i,(a,b) in enumerate(zip(contacts,contacts[1:])):
        if frame<b:
            return i+limit((frame-a)/(b-a))
    return len(contacts)-1+.2*ease((frame-contacts[-1])/4)

def stride(side,t):
    """Flat-foot reference point, sole clearance, pitch. Transfer over the toe then heel."""
    i=1 if side==1 else 0
    while i+2<len(plants) and t>=i+1:
        i+=2
    u=t-i
    if u<0:
        land=min(1,(plants[i-2]-plants[i])/.88) if i>=2 else 1
        push=min(1,(plants[i]-plants[i+2])/.88) if i+2<len(plants) else 0
        return plants[i],0,-10*land*(1-ease((u+1)/.16))+7*push*ease((u+.21)/.21)
    if i+2>=len(plants):
        return plants[i],0,0
    scale=min(1,(plants[i]-plants[i+2])/.88)
    y=plants[i]+(plants[i+2]-plants[i])*ease((u-.17)/.83)
    rise=sin(pi*limit((u-.18)/.82))**2
    angle=(7+24*ease(u/.32)-41*ease((u-.31)/.55))*scale
    return y,.05*rise*sqrt(scale),angle

def foot(side,t):
    y,lift,a=stride(side,t)
    pivot=TOE if a>0 else HEEL
    c,s=cos(radians(a)),sin(radians(a))
    dy=pivot*(1-c)-SOLE*s
    z=SOLE*c-pivot*s+lift
    yaw=side*(5+8*ease((t-4.18)/.82) if side<0 else 5)
    x=1.06+side*(.061+.033*ease((t-(5.18 if side>0 else 4.18))/.82))
    return (x-dy*sin(radians(yaw)),y+dy*cos(radians(yaw)),z),a,yaw

def pelvis(t):
    # Slow the pelvis through the last two shorter strides. Counterbalance the load.
    t=min(t,6)
    y=3.47-.56*t+.091*max(0,t-3.6)**2+.047*max(0,t-4.7)**2
    weight=1-ease((t-4.87)/1.13)
    lateral=.035*sin(pi*(t-.05))*weight+.014*(1-weight)
    z=.907-.016*cos(2*pi*(t-.07))*weight+.018*(1-weight)
    yaw=-5*cos(pi*t)*weight-8*(1-weight)
    sockets={}
    for side in (-1,1):
        x=1.06+lateral+side*.087*cos(radians(yaw))
        sy=y+side*.087*sin(radians(yaw))
        dz=-side*.009*sin(pi*t)*weight
        (ax,ay,az),_,_=foot(side,t)
        # Preserve a little bend on the support leg and never stretch the femur.
        z=min(z, az-dz+sqrt((2*LEG-.004)**2-(x-ax)**2-(sy-ay)**2))
        sockets[side]=(x,sy,dz)
    return (1.06+lateral,y,z),yaw,{k:(x,sy,z+dz) for k,(x,sy,dz) in sockets.items()}
