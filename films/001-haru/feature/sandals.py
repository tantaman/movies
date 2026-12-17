"""Close camera replacements on the existing ankle pivots. One Blender unit is a metre."""
from math import pi,tau,sin,cos
from random import Random
import bpy
from mathutils import Vector as V
import numpy as np
import world as g
from studio.geometry import material
from wardrobe import surface
from detail import Surface

def hemp(name,tint):
    h=Surface(name,rough=.74)
    age=h.noise(27,5,.64)
    grit=h.noise(1590,2)
    twist=h.noise(561,3,.57,h.vector('MULTIPLY',h.coord,(2,.9,1)),.23)
    f=h.mix(.35,h.mix(.41,age,twist),grit)
    h.set('Base Color',h.ramp(f,*[(i,tuple(v*c for c in tint)) for i,v in [(.28,.24),(.51,.93),(.69,2.16)]]))
    h.bump(h.mix(.52,grit,twist),.00068,.59)
    h.set('Sheen Weight',.15)
    h.set('Sheen Tint',(*tint,1))
    return h.finish()

def foot(side,tabi,laces,cords):
    U=Random(290+side).uniform
    # Cloth over toes, metatarsals, heel and ankle, gathering below the ties.
    a,t=np.meshgrid(np.linspace(0,tau,133),np.linspace(0,1,130))
    phases=[0,.033,.077,.12,.166,.237,.324,.417,.522,.63,.8,1]
    radius=np.interp(t,phases,[.003,.037,.045,.049,.05,.049,.046,.043,.042,.039,.04,.042])
    front=np.interp(t,phases,[.073,.149,.163,.166,.162,.157,.136,.077,.057,.047,.045,.049])
    rear=np.interp(t,phases,[.019,.039,.045,.046,.045,.047,.048,.05,.046,.043,.044,.046])
    height=np.interp(t,phases,[-.052,-.051,-.049,-.045,-.037,-.028,-.017,.006,.024,.045,.078,.105])
    toes=np.clip((.45-t)*9,0,1)
    wrinkle=.016*np.cos(8*a+3*t)+.011*np.sin(13*a-8*t)+.021*np.cos(34*t+7*a)+.026*np.sin(46*t+4*a)
    wrinkle+=.051*np.sin(86*t+2.3*np.cos(3*a))*np.exp(-((t-.54)/.18)**2)
    width=radius*(1+wrinkle)
    x=width*np.sin(a)
    front_edge=.5*(np.cos(a)+1)
    y=rear-(front+rear)*front_edge+.0021*np.sin(a*7+t*18)
    y-=.0037*side*np.sin(a)*front_edge**4
    y+=.018*np.exp(-((x+side*.012)/.0029)**2)*front_edge**13*toes
    x+=side*.003*toes
    z=height-.003*toes*front_edge**5+.0017*np.sin(8*a+21*t)*np.sin(t*pi)
    z-=.009*np.exp(-((x+side*.012)/.0047)**2)*front_edge**11*toes
    # Gather the opening inside the trouser leg, following the bent shin.
    top=np.clip((t-.67)/.33,0,1)
    x*=1-.29*top**2
    y=y*(1-.45*top**2)-.021*top
    surface('Tabi • cloth',tabi,x,y,z)
    # A narrow flat seam where the sole meets the upper.
    for row in [13,19]:
        g.cord(laces,list(zip(x[row]*1.003,y[row]*1.003,z[row])),.00072)
    for row in range(81,111,6):
        g.cord(laces,list(zip(x[row]*1.02,y[row]*1.02,z[row])),.0014)
    for sign in (-1,1):
        a,t=np.meshgrid(np.linspace(-pi,pi,121),np.linspace(-1,1,15))
        h=.047+.018*sign*np.sin(a+.4)+t*.006
        r=.0448+.0036*np.cos(t*1.42)+.00079*np.sin(7*a+2*t)
        surface('Crossover gaiter',laces,r*np.cos(a),r*1.093*np.sin(a)-.003,h)
    def line(mat,points,r):
        data=bpy.data.curves.new('Strand','CURVE')
        data.dimensions='3D'
        data.bevel_depth=r
        data.bevel_resolution=1
        data.materials.append(mat)
        path=data.splines.new('POLY')
        path.points.add(len(points)-1)
        for v,p in zip(path.points,points):v.co=(*p,1)
        return g.place(bpy.data.objects.new('Rush',data),(0,0,0))
    def braid(pts,turns,r):
        for j,c in enumerate(cords):
            path=[]
            for i,p in enumerate(pts):
                tangent=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
                normal=tangent.cross(V((0,0,1))).normalized()
                b=tangent.cross(normal)
                a=tau*(turns*i/(len(pts)-1)+j/len(cords))
                path.append(p+(normal*cos(a)+b*sin(a))*r*U(.97,1.02))
            line(c,path,r*.749)
            for k in range(3):
                line(c,[p+(q-p)*(1.66+.11*sin(i*.21+k*2))+V((0,0,U(-.00038,.00038)))
                       for i,(p,q) in enumerate(zip(pts,path))],.00024)
    def width_at(t):
        return .0478*(1+.138*t-.108*cos(t*5.4))*max(.001,1-t**4.6 if t>=0 else 1-(-t)**3)**.49
    def bottom(x,t,z):
        return V((x,-.058-.118*t,z-.058+.004*max(0,t)**4))
    for i in range(115):
        t=(i+.5)/57.5-1
        strip=[]
        for j in range(46):
            u=j/22.5-1
            strip.append(bottom(u*width_at(t),t+U(-.007,.007),.001*cos(i*pi+j*pi*.32)))
        line(cords[i%4],strip,.0039)
    for i in range(-5,6):
        line(cords[1],[bottom(i/5*width_at(t),t,-.007) for t in np.linspace(-1,1,111)],.00447)
    for depth in [0,-.006]:
        ring=[bottom(width_at(sin(a))*(1 if cos(a)>0 else -1),sin(a),depth) for a in np.linspace(0,tau,621)]
        braid(ring,48,.0033)
    for d in (-1,1):
        pts=[]
        anchors=[(d*.047,-.015,-.061),(d*.054,-.033,-.038),(d*.047,-.058,-.015),
                 (d*.035,-.089,-.002),(-.011*side,-.133,-.009),(-.012*side,-.144,-.045)]
        for i in range(5):
            a,b=V(anchors[i]),V(anchors[i+1])
            for j in range(41):
                t=j/41
                pts.append(a.lerp(b,t)+V((0,0,.0021*sin(pi*t))))
        braid(pts,18,.0037)

def wardrobe(collection):
    tabi=hemp('Indigo footcloth',(.027,.036,.048))
    laces=hemp('Worn bindings',(.076,.072,.06))
    cords=[material('Rice straw',c,.81) for c in [
        (.131,.079,.037),(.233,.147,.078),(.088,.049,.021),(.162,.116,.073)]]
    for side in (-1,1):
        boot=collection.objects['Foot plant '+str(side)]
        for o in list(boot.children):o.hide_render=True
        g.parent=boot
        foot(side,tabi,laces,cords)
        g.parent=None
