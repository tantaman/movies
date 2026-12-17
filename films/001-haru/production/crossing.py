"""Cycles shots for the summer crossing, starting from Haru's editable portrait."""
from pathlib import Path
import sys
import json
from math import sin, cos, pi, tau, sqrt, radians
import bpy
from mathutils import Vector
from random import Random

here=Path(__file__).resolve().parent
root=here.parents[2]
sys.path[:0]=[str(root),str(here)]
from haru_rig import Rig, suffix
from crossing_motion import pelvis, phase, LEG, ease
import world as g
from studio.geometry import aim, material

shot,*checks=sys.argv[sys.argv.index('--')+1:]
out=root/'renders/001-haru/crossing'
take='walk_v2' if shot=='walk' else shot
(out/take).mkdir(parents=True,exist_ok=True)
s=bpy.context.scene
s.render.resolution_x,s.render.resolution_y=960,540
s.render.resolution_percentage=100
script=json.loads((here.parent/'edit/crossing.json').read_text())
s.render.fps=script['fps']
s.render.use_persistent_data=True
s.cycles.samples=8
s.cycles.max_bounces=4
s.cycles.use_animated_seed=False
s.frame_end=script['shots'][0 if shot in ('walk','study') else -1]['count']
head=s.objects['Haru • head']
cam=s.camera
U=Random(83).uniform

def pose(o,f,p=None,r=None):
    if p is not None:
        o.location=p
        o.keyframe_insert('location',frame=f)
    if r is not None:
        o.rotation_euler=tuple(map(radians,r))
        o.keyframe_insert('rotation_euler',frame=f)

def view(f,p,target,focus):
    pose(cam,f,p)
    aim(cam,target)
    cam.keyframe_insert('rotation_euler',frame=f)
    cam.data.dof.focus_distance=(Vector(p)-Vector(focus)).length
    cam.data.dof.keyframe_insert('focus_distance',frame=f)

def blink():
    face=s.objects['Face • forehead to mandible']
    face.shape_key_add(name='Open')
    lid=face.shape_key_add(name='Blink')
    for v in lid.data:
        x,y,z=v.co
        if y>-.05 or abs(z)>.016: continue
        u=(abs(x)/.000196-154)/71
        if abs(u)>=1: continue
        base=532-7*u-(1.25 if x>0 else -1.25)
        d=530-z/.000196-base
        cap=(1-u*u)**.82
        top=d<0
        weight=max(0,1-abs(d+(15 if top else -12)*cap)/57)
        v.co.z-=.000196*(20 if top else -8)*cap*weight
        v.co.y-=.00048*weight*cap
    for f,value in [(1,0),(48,0),(51,1),(52,1),(57,.04),(76,.14),(108,.08)]:
        lid.value=value
        lid.keyframe_insert('value',frame=f)
    for o in head.children:
        if o.type=='CURVE' and o.name.startswith('Thread'):
            for f,d in [(48,0),(51,-.0036),(52,-.0036),(57,0)]:
                pose(o,f,(0,0,.0014 if d and o.active_material.name=='Tear film' else d))

def reaction():
    blink()
    chest=g.group('Breathing',(0,0,0))
    for o in list(s.objects):
        if not o.parent and o!=chest and (o==head or o.name.startswith(('Neck','Work coat','Crossed collar','Thread','Straw binding','Split cedar'))):
            o.parent=chest
    for f,h in [(1,0),(26,.004),(48,.0046),(74,-.001),(107,.002)]:
        pose(chest,f,(0,.3*h,h))
    for f,x,z in [(1,15,-4),(19,15.6,-4),(25,14,-2),(41,14.5,-2),(53,17,-4),(68,18,-6),(108,17.4,-6)]:
        pose(head,f,r=(x,1,z))
    for eye in [o for o in s.objects if o.name.startswith('Gaze')]:
        origin=eye.location.copy()
        for f,y in [(48,0),(51,.002),(52,.002),(57,0)]:
            pose(eye,f,origin+Vector((0,y,0)))
        for f,x,z in [(1,3,-3),(12,3,-3),(15,0,2),(32,0,2),(35,2,-2),(53,4,-4),(72,2,-2),(108,2,-2)]:
            pose(eye,f,r=(x,0,z))
    for f,p in [(1,(.405,-.783,.047)),(108,(.338,-.661,.025))]:
        view(f,p,(-.04,-.062,-.021),(.023,-.084,-.014))

def shoot():
    s.frame_set(1)
    s.render.filepath=str(out/take/'frame')
    if checks and checks!=['source-only']:
        for f in checks:
            s.frame_set(int(f))
            s.render.filepath=str(out/(shot+f+'.png'))
            bpy.ops.render.render(write_still=True)
    else:
        bpy.ops.wm.save_as_mainfile(filepath=str(out/(take+'.blend')))
        if not checks:bpy.ops.render.render(animation=True)

if shot=='reaction':
    reaction()
    shoot()

rings=[(0,.09),(.22,.095),(.47,.096),(.68,.091),(.83,.082),
       (.92,.088),(.97,.079),(1,.084),(1.06,.087),(1.11,.078),
       (1.15,.081),(1.32,.081),(1.44,.078),(1.53,.081),(1.56,.073),
       (1.59,.076),(1.62,.053),(1.66,.061),(1.69,.055),(1.73,.044),(2.04,.037)]
def body():
    chest=g.group('Haru • shoulders',(0,0,0))
    # Keep the original head, clothes, neck and cord. Replace the temporary bundle.
    remove=[]
    for o in list(s.objects):
        if o.parent or o==chest or o==cam: continue
        if o==head or o.name.startswith(('Neck','Work coat','Crossed collar','Thread','Straw binding')):
            o.parent=chest
        else: remove.append(o)
    bpy.data.batch_remove(ids=remove)
    rig=Rig()
    rig.attach(chest,'Chest',(0,0,.31))
    rig.attach(head,'Head')
    blink()
    g.parent=chest
    coat=bpy.data.materials['Work coat • indigo']
    hem=bpy.data.materials['Worn hem']
    pants=material('Hemp',(.045,.053,.072),.78,texture=62)
    belt=material('Sash',(.08,.054,.036),.66,texture=55)
    hand=material('Hands',(.265,.121,.071),.55,texture=20)
    straw=material('Sandal',(.21,.131,.069),.78,texture=56)
    g.parent=None
    skirt=g.lathe(coat,(0,0,0),[(-.142,.227,.182,-.012),(-.134,.229,.183,-.012),
          (-.105,.228,.181,-.01),(-.058,.225,.17),(-.013,.214,.152),(.043,.189,.144),
          (.078,.164,.119),(.115,.153,.112)],96,.026)
    weights=[]
    for v in skirt.data.vertices:
        x,y,z=v.co
        side=ease((x+.054)/.108)
        w=.36*ease((.055-z)/.18)
        v.co.z+=.01*sin(v.index%96*tau/96*5)*w
        weights.append({'Pelvis':1-w,'Thigh.L':w*side,'Thigh.R':w*(1-side)})
    rig.skin(skirt,weights)
    g.parent=chest
    g.lathe(coat,(0,0,0),[(-.608,.154,.117,.06),(-.56,.155,.115,.048),(-.532,.169,.127,.05),
          (-.47,.16,.126,.04),(-.3,.194,.136,.015),(-.21,.192,.115),(-.168,.09,.08)],76,.027)
    g.lathe(belt,(0,0,0),[(-.641,.189,.147,.027),(-.61,.19,.15,.025),
          (-.55,.176,.143,.035),(-.54,.169,.135,.037)],60,.015)
    g.cord(hem,[(-.043,-.104,-.24),(.045,-.12,-.37),(.13,-.045,-.535)],.012)
    g.cord(hem,[(.043,-.104,-.24),(0,-.125,-.31)],.011)
    load=g.group('Cedar • inertia',(0,.207,-.17))
    rig.attach(load,'Load')
    g.parent=load
    wood=bpy.data.materials['Split cedar']
    for j in range(34):
        a=2.4*j
        r=.024*sqrt(j)
        y,z=r*cos(a),r*sin(a)
        radius=U(.013,.025)
        start=(-U(.245,.32),y,z)
        end=(U(.25,.33),y+.02*sin(j),z+.02*cos(j))
        g.rod(wood,start,end,radius,radius*.87,8)
        for p in (start,end):
            g.rod(straw,p,Vector(p)+Vector((.002 if p==end else -.002,0,0)),radius*.81,n=8)
    for x in (-.19,.17):
        for k in range(4):
            g.cord(straw,[(x+k*.006,.151*cos(i*tau/24),.151*sin(i*tau/24)) for i in range(25)],.0037)
    g.parent=chest
    for side in (-1,1):
        g.cord(straw,[(side*x,y,z) for x,y,z in [(.176,.207,-.074),(.127,.031,-.108),
              (.117,-.082,-.18),(.112,-.145,-.34),(.148,-.103,-.52),(.182,.226,-.265)]],.011)
    for side in (-1,1):
        g.parent=None
        tag=suffix(side)
        rig.fabric(pants,'Trousers',side*.087,0,(LEG,LEG),rings,('Thigh','Shin'))
        boot=g.group('Foot plant '+str(side),(0,0,0))
        rig.attach(boot,'Foot'+tag)
        g.parent=boot
        # Low flat base with a welt, raised heel and crossed ties.
        g.cube(straw,(0,-.052,-.060),(.098,.242,.022),.010)
        g.oval(pants,(0,-.049,-.026),(.052,.12,.038))
        g.oval(pants,(0,.003,-.002),(.043,.06,.048))
        for x in (-.05,.05):
            g.cord(straw,[(x,-.057,-.05),(x*.72,-.073,0),(0,-.133,-.011)],.005)
        for z in (.019,.034,.048):
            g.cord(hem,[(.044*cos(i*tau/24),.052*sin(i*tau/24),z+.008*sin(i*tau/24)) for i in range(25)],.004)
        g.parent=None
        sleeve=[(-.19,.04),(-.11,.068),(0,.081),(.22,.085),(.58,.092),
                (.74,.096),(.87,.09),(.96,.094),(1,.09),(1.13,.096),
                (1.26,.083),(1.43,.079),(1.48,.071),(1.55,.078),(1.65,.06),
                (1.72,.066),(1.76,.051),(1.94,.047),(2,.05),(2.02,.044)]
        rig.fabric(coat,'Sleeve',side*.197,.46,(.294,.257),sleeve,('UpperArm','Forearm'))
        palm=g.group('Grip' if side<0 else 'Free hand',(0,0,0))
        rig.attach(palm,'Hand'+tag)
        g.parent=palm
        g.oval(hand,(0,0,-.041),(.023,.045,.059),n=24)
        for i,length in enumerate([.076,.085,.079,.062]):
            y=(i-1.5)*.019
            point=Vector((0,y,-.076))
            for j,fraction in enumerate((.46,.32,.22)):
                a=radians(([20,83,151] if side<0 else [8,32,55])[j]+i*3)
                tip=point+Vector((-side*sin(a),.026*(i-1.5),-cos(a)))*length*fraction
                r=.0102-j*.001
                g.rod(hand,point,tip,r,r-.0006,n=14)
                g.oval(hand,tip,(r,r,r))
                point=tip
        g.cord(hand,[(0,-.022,-.02),(-.017*side,-.044,-.042),
                     (-.034*side,-.044,-.068),(-.039*side,-.031,-.083)],.012)
    g.parent=None
    rig.animate(script,s.frame_end)

def study():
    # Keep the complete walk in frame, with soft floor shadows for contact review.
    floor=material('Studio floor',(.112,.14,.155),.72)
    g.cube(floor,(0,0,g.ground-.04),(60,60,.08))
    s.world.color=(.18,.22,.27)
    g.cube(floor,(5,2,3),(.16,50,12))
    for p,power,color in [((-2,-2,4),480,(1,.86,.74)),((3,4,3),430,(.63,.8,1)),((1,0,4),180,(.81,.89,1))]:
        light=bpy.data.lights.new('Silk','AREA')
        light.energy=power
        light.size=3
        light.color=color
        o=g.place(bpy.data.objects.new('Silk',light),p)
        aim(o,(1,2,.1))
    cam.data.dof.use_dof=False
    cam.data.lens=62
    s.render.resolution_x=640
    s.render.resolution_y=720
    s.cycles.samples=5
    for f in range(1,s.frame_end+1):
        y=pelvis(phase(f,script['steps']))[0][1]
        view(f,(-1.73,y-2.20,.26),(1.06,y-.06,.018),(1.06,y,0))

def square():
    g.palette()
    g.house(5.9,1.8,-pi/2,6)
    g.house(.1,7.6,0,6.8)
    g.house(6,8,-.65,5)
    g.hills()
    # Unlit rooms break the repeating shoji pattern.
    dark=material('Unlit paper',(.068,.066,.057),.93,texture=12)
    for o in list(s.objects):
        if o.type=='MESH' and o.active_material==g.paper and o.location.y>-.2:
            if (o.location.x< -2 or o.location.x>0 or o.parent.location.y>7.8):
                o.data=o.data.copy()
                o.data.materials[0]=dark
    for x,y in [(-1.5,4),(3,4.4),(3.4,1.4),(.1,5.1),(2.34,5.2)]:
        pts=[]
        faces=[]
        for j in range(1300):
            a=U(0,tau)
            r=U(.08,.89)
            p=Vector((x+r*cos(a),y+r*sin(a),g.ground+U(.25,1.1)*(1-r*r)))
            u=Vector((U(-.08,.08),U(-.08,.08),U(-.08,.08)))
            w=u.cross(Vector((.5,-.4,.6)))*.44
            i=len(pts)
            pts.extend([p-u,p-w,p+u,p+w,p+Vector((0,0,.016))])
            faces.extend([(i+k,i+(k+1)%4,i+4) for k in range(4)])
        g.form(g.leaf[1],pts,faces)
    for m in (g.paper,):
        m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.065
    soil=material('Wet lane',(.045,.042,.04),.42,texture=255,coat=.09)
    g.cube(soil,(0,0,g.ground-.05),(25,25,.1))
    for i in range(640):
        x,y=U(-2,4),U(-1.5,5)
        r=U(.007,.052)
        if .83<x<1.32: r*=.35
        g.oval([g.stone,g.moss,soil][i%3],(x,y,g.ground),(r,r*.77,.44*r),n=6)
    for x,y in [(-1.45,3.9),(5.03,3.5),(3.85,-1.5)]:
        g.tree(x,y,int(300+x*31),True)
    for i in range(2):
        pts=[]
        faces=[]
        for j in range(3800):
            x,y=U(-2,4),U(-1,5)
            if .25<x<2 and y<4: continue
            h=U(.015,.117)
            z=g.ground
            a=U(0,tau)
            p=len(pts)
            pts.extend([(x-.007,y,z),(x+.007,y,z),(x+h*cos(a),y+h*sin(a),z+h)])
            faces.append((p,p+1,p+2))
        g.form(g.leaf[i],pts,faces)
    with bpy.data.libraries.load(str(out.parent/'rain/rain.blend')) as (src,dst):
        dst.collections=[c for c in src.collections if c.startswith(('01','02','03','06'))]
    for c in dst.collections: s.collection.children.link(c)
    g.cube(g.stone,(-.053,0,-.49),(.65,.48,.71),.109)
    g.cube(g.stone,(-.053,0,-.138),(.788,.542,.173),.078)
    for name,pos,target,w,size,color in [
        ('Evening',(-2,-1,5),(1,1,.5),470,4,(.44,.64,1)),
        ('Lantern spill',(3.92,1.1,.8),(1,1,.25),62,2,(1,.48,.22)),
        ('Sky',(1,4.9,3),(1,1,.4),330,3,(.37,.56,1))]:
        light=bpy.data.lights.new(name,'AREA')
        light.energy=w
        light.size=size
        light.color=color
        o=g.place(bpy.data.objects.new(name,light),pos)
        aim(o,target)
    cam.data.lens=50
    cam.data.dof.aperture_fstop=3.2
    for f in range(1,s.frame_end+1):
        a=(f-1)/(s.frame_end-1)
        y=3.4-2.6*(1-(1-min(1,a*1.23))**1.33)
        view(f,(-.12-a*.89,-3.45+a*.93,.58-.37*a),
             (.58-.18*a,y-.18,.054+.193*a),(1.04,y,.47))

if shot in ('walk','study'):
    body()
    (square if shot=='walk' else study)()
    shoot()
