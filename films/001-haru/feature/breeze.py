"""Subtle motion in still air. Keys are authored at half the delivery frame rate."""
from math import pi,sin,cos
from random import Random
from mathutils import Vector
import numpy as np
import world as g
import bpy
from studio.geometry import material

def flex(obj, strength, base, length, period=35, frequency=.43):
    from camera import end
    # Propagating gust with anchored roots. Two quadrature shapes can travel
    # continuously, with no per-frame mesh rebuilding or animation handlers.
    obj.shape_key_add(name='At rest')
    coords=np.empty(3*len(obj.data.vertices),dtype='f')
    obj.data.vertices.foreach_get('co',coords)
    x,y,z=coords.reshape(-1,3).T
    height=np.clip((z-base)/length,0,1.2)**1.6
    a=(x+y*.43)*frequency
    for i in range(2):
        key=obj.shape_key_add(name='Breeze '+str(1+i),from_mix=False)
        key.slider_min=-1
        move=np.sin(a+i*pi/2)*height*strength
        bent=np.column_stack((x+move,y+.061*move,z-.008*move))
        key.data.foreach_set('co',bent.ravel())
        for f in range(1,end+9,4):
            key.value=sin(f*2*pi/period+i*pi/2)*(.74+.21*sin(f*.2))
            key.keyframe_insert('value',frame=f)

def birds(start,finish,number=5,scale=1):
    from camera import end,pose
    fleck=material('Distant wings',(.041,.047,.051),.92)
    U=Random(770).uniform
    for j in range(number):
        offset=Vector((-j*1.43,U(-2,4),U(-1.74,1.25)))
        root=g.group('Crow',start)
        root.scale=(scale,)*3
        g.parent=root
        g.oval(fleck,(0,0,0),(.17,.058,.059))
        g.oval(fleck,(.129,0,.038),(.072,.052,.049))
        g.rod(fleck,(.173,0,.032),(.264,0,.021),.028,.001)
        g.form(fleck,[(-.08,-.031,0),(-.09,.031,0),(-.285,.085,.012),(-.31,0,.018),(-.285,-.085,.012)],[(0,1,2,3,4)])
        phase=U(0,pi*2)
        for side in (-1,1):
            wing=g.form(fleck,[(-.092,0,0),(.099,0,0),(.12,.211*side,.048),
                         (-.044,.49*side,-.013),(-.102,.437*side,-.014),(-.105,.193*side,.021)],
                         [(0,1,2,5),(2,3,4,5)])
            for i in range(-2,4):
                plume=g.rod(fleck,(-.02,.328*side,0),(-.08+i*.027,side*(.514-.014*i*i),-.031),.014,.002)
                plume.parent=wing
            for f in range(1,end+2):
                glide=max(.0,min(1,1.15*sin(f*.15+phase)+.6))
                pose(wing,f,r=(side*(.14+glide*.88*cos(f*1.61+phase)),0,0))
        g.parent=None
        for f in range(1,end+10,4):
            t=(f-1)/(end-1)
            pos=Vector(start).lerp(Vector(finish),t)+offset
            pos.z+=.24*sin(t*7+phase)+.59*sin(t*4)
            pose(root,f,pos,(.28*sin(t*5+phase),.107*sin(t*5),.21*cos(t*4)))

def precipitate(snow=False,wide=False,blue=False,amount=1,origin=(0,0,0)):
    """Small unshadowed flakes or rain streaks in real space with linear falls."""
    scene=bpy.context.scene
    end=scene.frame_end
    RATE=scene.render.fps
    U=Random(952 if snow else 819).uniform
    for level in range(5):
        if snow:
            v=(.102 if blue else .304)+level*.118
            color=(v*.79,v*.89,v) if blue else (v,v,v)
            fall=.27+U(.011,.23)
            angle=U(.061,.22)
        else:
            v=.036+level*.035
            color=(v*.77,v*.88,v)
            fall=U(2.867,4.18)
            angle=-.102
        m=material(('Snow' if snow else 'Rain')+' in the air',(.007,.008,.009),.7,glow=color)
        pts=[];faces=[]
        distance=fall*end/RATE
        hh=distance+(5.5 if wide else 2.9)
        area=6.8 if wide else 1.78
        density=(9 if wide else 43) if snow else (4 if wide else 19)
        for j in range(round(area**2*hh*density*amount/5)):
            z=U(-1.01,hh-1)
            y=U(-.81*area,.49*area)
            x=U(-.59*area,.54*area)-angle*z
            rad=U(.0022,.0063) if snow else U(.00051,.00129)
            if not wide:rad*=.67
            extent=rad*U(.62,1.08) if snow else fall*U(.0031,.0081)
            n=len(pts)
            pts.extend([(x-rad,y,z),(x-angle*extent,y,z+extent),(x+rad,y,z),
                        (x+angle*extent,y,z-extent),(x,y-rad*.56,z)])
            faces.extend([(n,n+1,n+4),(n+1,n+2,n+4),(n+2,n+3,n+4),(n+3,n,n+4)])
        o=g.form(m,pts,faces,name='Snow flurry' if snow else 'Summer shower')
        o.visible_shadow=False
        o.visible_diffuse=False
        o.visible_glossy=False
        for f in range(-1,end+6,4):
            t=(f-1)/end
            wave=sin(f*.156+level*4)*(.041 if snow else .0076)
            o.location=Vector(origin)+Vector((t*angle*distance+wave,wave*.21,-t*distance))
            o.keyframe_insert('location',frame=f)
        for layer in o.animation_data.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for curve in bag.fcurves:
                        for pt in curve.keyframe_points:pt.interpolation='LINEAR'

def drip(release_seconds):
    """A bead stretches away from the leaf and falls under gravity."""
    scene=bpy.context.scene
    branch=next(c for c in bpy.data.collections if c.name.startswith('07 •'))
    bead=next(o for o in branch.objects if o.name.startswith('Water • meniscus'))
    fps=scene.render.fps
    first=round(release_seconds*fps)+1
    rest=bead.location.copy()
    scale=bead.scale.copy()
    def wind(t):
        return Vector((.002*sin(t*3.8),.001*sin(t*4.2),.0027*cos(t*4.6)))
    for o in branch.objects:
        if o==bead:continue
        start=o.location.copy()
        for f in range(1,scene.frame_end+6,3):
            o.location=start+wind((f-1)/fps)
            o.keyframe_insert('location',frame=f)
    def key(f,p,ratio,length):
        bead.location=p
        bead.keyframe_insert('location',frame=f)
        bead.scale=(scale.x*ratio,scale.y*ratio,scale.z*length)
        bead.keyframe_insert('scale',frame=f)
    for f in range(1,first,2):
        w=f/first
        key(f,rest+wind((f-1)/fps)+Vector((0,0,.0013-.003*w)),.54+.46*w,.56+.57*w)
    start=rest+wind((first-1)/fps)-Vector((0,0,.0027))
    key(first,start,.914,1.46)
    for f in range(first+1,first+fps//2+2):
        dt=(f-first)/fps
        key(f,start+Vector((.029*dt,-.004*dt,-.038*dt-4.905*dt*dt)),1,.83+.19*sin(dt*49))
