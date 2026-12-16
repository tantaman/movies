"""The village through one lifetime. Run in Blender with run.sh."""
import sys,bpy
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent/'production'),str(here.parents[2])]
bpy.ops.wm.read_factory_settings(use_empty=True)
from camera import *
from math import sin,cos,tau,pi,radians as R,exp
from random import Random
from mathutils import noise
import world as w
from world import oval,rod,cube,cord,group,form,lathe,ground
from studio.geometry import aim, material
w.palette()
from players import actor,animate,skin,hand,robe,straw,cloth
U=Random(748).uniform
s.cycles.samples=3
s.render.resolution_x=832
s.render.resolution_y=468
cold=key in ('winter','frost','empty','book')
night=key in ('lane','rain','marriage','broom','water','book')
morning=key in ('stopped','old','shadow','hand','wind','home','veranda','hands','tea','clouds')
fields=key in ('mountains','paddy','ridge','road','clouds','water')
s.world=bpy.data.worlds.new('Weather')
s.world.use_nodes=True
tree=s.world.node_tree
bg=tree.nodes['Background']
coord=tree.nodes.new('ShaderNodeTexCoord')
split=tree.nodes.new('ShaderNodeSeparateXYZ')
tree.links.new(coord.outputs['Generated'],split.inputs[0])
ramp=tree.nodes.new('ShaderNodeValToRGB')
tree.links.new(split.outputs[2],ramp.inputs[0])
a,b=ramp.color_ramp.elements
a.position=0
a.color=(*((.25,.32,.46) if night else (1.83,1.52,1.22) if not cold else (.93,1,1.17)),1)
b.position=.64
b.color=(*((.046,.088,.205) if night else (.34,.51,.79)),1)
tree.links.new(ramp.outputs[0],bg.inputs[0])
bpy.ops.object.light_add(type='SUN',location=(-5,6,4))
sun=bpy.context.object
sun.data.energy=.8 if night else 1.4 if cold else 4.1
sun.data.color=(.53,.68,1) if night else (.82,.89,1) if cold else (1,.73,.48)
sun.data.angle=.11
aim(sun,(0,0,0))
if key in ('shadow','old'):
    pose(sun,1,r=(.94,-.12,.1))
    pose(sun,end,r=(1.11,-.38,.48))
for m in [w.paper]:
    m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.37 if night else .01
w.plaster=material('Clay',(.15,.127,.093),.86,texture=18)
w.board=material('Cedar',(.125,.068,.034),.68,texture=19)
w.timber=material('Seasoned wood',(.052,.03,.019),.68,texture=22)
w.stone=material('Gneiss',(.123,.117,.095),.81,texture=41)
w.straw=straw
w.fruit=material('Ume',(.238,.019,.027),.37,texture=11,coat=.31)
soil=material('Earth',(.097,.067,.044),.48 if night else .92,texture=182)
water=material('Water',(.031,.074,.075),.11,coat=.46)
cube(w.snow if cold else water if key in ('paddy','water') else soil,(0,0,ground-.062),(70,70,.124))

def hills():
    for n in range(4):
        pts=[]
        m=material('Mist',(.04,.071,.077),.85,glow=tuple((.34 if night else 1)*c for c in (.032+.15*n,.055+.15*n,.071+.16*n)))
        for i in range(801):
            a=tau*i/800
            r=16+5*n
            h=2+n*1.45+1.31*sin(7*a+n)+.47*cos(13*a)+.27*sin(37*a+7*n)+U(-.15,.18)
            pts.extend([(r*cos(a),r*sin(a),-1.3),(r*cos(a),r*sin(a),h)])
        form(m,pts,[(i,i+1,i+3,i+2) for i in range(0,1600,2)])
hills()

def branches(x,y,seed):
    rng=Random(seed)
    leaves=[]
    faces=[]
    def limb(p,d,r,n):
        q=p+d
        rod(w.timber,p,q,r,.65*r,n=8)
        if n>0:
            for i in range(3):
                a=rng.uniform(0,tau)
                e=Vector((cos(a),sin(a),rng.uniform(-.51,1.2)))
                limb(q,(e+.62*d.normalized()).normalized()*d.length*rng.uniform(.55,.91),r*.54,n-1)
        elif not cold:
            for i in range(41):
                v=q+Vector([rng.uniform(-.29,.29) for _ in range(3)])
                u=Vector([rng.uniform(-.093,.093) for _ in range(3)])
                side=u.cross(Vector((.1,.5,1)))*.46
                j=len(leaves)
                leaves.extend([v-u,v+side,v+u,v-side,v+Vector((0,0,.031))])
                faces.extend([(j+k,j+(k+1)%4,j+4) for k in range(4)])
    limb(Vector((x,y,ground)),Vector((-.17,.04,1.68)),.161,4)
    if leaves:
        leaf=form(w.leaf[1],leaves,faces)
        for i in range(9):
            pose(leaf,round(1+i*(end-1)/8),(.028*sin(i*2.2),.033*sin(i*3.4),.027*sin(i*1.3)))
if not fields:
    w.house(-.46,6,0,7)
    w.house(-6.1,.6,pi/2,6)
    w.house(6.7,1,-pi/2,6)
    w.house(6.9,9.8,-.3,5)
    branches(-2.04,2.6,142)
    branches(2.48,2.92,287)
    for i in range(275):
        x,y=U(-3,3),U(-2,4.7)
        r=U(.007,.05)
        oval(w.stone if i%4 else w.moss,(x,y,ground),(r,r*.69,r*.26),n=6)
    if key not in ('dirt','fruit','hands','book','monk','council','plum','memory','hand'):
        cube(w.stone,(-.052,0,-.465),(.658,.506,.706),.081)
        cube(w.stone,(-.052,0,-.099),(.861,.615,.19),.065)
        with bpy.data.libraries.load(str(OUT.parent/'rain/rain.blend')) as (src,dst):
            dst.collections=[c for c in src.collections if c.startswith(('01','02','06'))]
        for c in dst.collections:s.collection.children.link(c)
        if cold:cube(w.snow,(0,0,.16),(.318,.212,.014),.006)
else:
    if key!='water':
        for j in range(5):
            w.house(-9+4.8*j,9.3+U(0,3),U(-.4,.4),4)
        branches(-4.9,1.52,14)
        branches(5.93,3.04,991)
        if key=='road':cube(soil,(0,2,ground+.002),(1.89,18,.025))
        grass=material('Rice',(.103,.17,.04),.62)
        for j in range(4):
            points=[]
            faces=[]
            for i in range(2300):
                x=U(-6,6)
                if abs(x)<1.06:continue
                y=U(-3,9)
                z=ground
                h=U(.1,.56)
                a=U(0,tau)
                k=len(points)
                points.extend([(x-.018,y,z),(x+.018,y,z),(x+.05*cos(a),y+.06*sin(a),z+h*.72),(x+.16*cos(a),y+.16*sin(a),z+h)])
                faces.extend([(k,k+1,k+2),(k+2,k+1,k+3)])
            field=form(grass,points,faces)
            for i in range(7):pose(field,round(1+(end-1)*i/6),r=(0,.002*sin(i+j),.004*sin(i*1.92+j)))
        for i in range(8):
            flock=group('Swallow',(0,0,0))
            w.parent=flock
            for k in [-1,1]:
                wing=form(w.ink,[(0,0,0),(k*.26,.077,.027),(k*.08,-.045,0)],[(0,1,2)])
                for j in range(25):
                    pose(wing,round(1+j*(end-1)/24),r=(0,k*.67*sin(j*2+i),0))
            w.parent=None
            p=Vector((U(-7,-4),U(5,9),U(2,3.74)))
            pose(flock,1,p)
            pose(flock,end,p+Vector((11,2,1.24)))

def lens(p,q,t,mm,stop=5.6,finish=None):
    dolly(p,q,t,mm,stop,None,finish)
    bpy.ops.object.light_add(type='AREA',location=(t[0]+1.1,t[1]-1.8,t[2]+1.6))
    o=bpy.context.object
    o.data.size=2.8
    o.data.energy=123 if night else 114
    o.data.color=(.63,.72,1) if night else (.86,.92,1)
    aim(o,t)
def plum(p):
    root=group('Plum',p)
    w.parent=root
    oval(w.fruit,(0,0,0),(.04,.038,.042),n=32)
    cord(w.timber,[(0,0,.031),(.004,0,.053),(.017,.002,.061)],.0025)
    oval(w.leaf[2],(.018,.003,.054),(.028,.012,.002),(0,.32,.36))
    w.parent=None
    return root

if key in ('mountains','ridge','clouds'):
    if key=='mountains': lens((-1.43,-5,4.67),(-.83,-3.8,3.81),(0,8,3.25),35,13)
    elif key=='ridge':lens((0,2,4.52),(.42,2.27,4.78),(0,22,5.15),66,16)
    else:lens((.5,-1,2.86),(.83,-.87,3.12),(0,7,4.36),40,9,finish=(0,7,5.1))
elif key=='monk':
    actor('monk',0,2,0,'chest')
    lens((-.89,-1.94,.87),(-.76,-1.72,.65),(0,1.65,.54),68,5.6,(0,-.08,.456))
elif key=='council':
    actor('monk',-.86,-.27,81,'chest')
    actor('elder',.51,-.43,-58,'speech')
    actor('father',.88,.46,-69,'rest')
    lens((-1.32,-3.64,.71),(-.74,-3.25,.62),(.25,-.31,.49),60)
elif key in ('winter','empty','rain','stopped','frost'):
    if key=='frost':lens((1.33,-1.85,.19),(.77,-1.69,.266),(0,0,.095),74,8)
    elif key=='winter':lens((-.85,-2.87,.34),(-.41,-2.14,.276),(0,0,.118),65)
    elif key=='empty':lens((-3,-4.8,1.74),(-3.71,-5.9,2.12),(0,0,.38),41,11)
    elif key=='rain':lens((3,-4.4,1.43),(2.19,-3.73,.88),(0,0,.32),42,9)
    else:lens((-.49,-1.29,.46),(-.38,-1.68,.53),(-.043,0,.087),62,5)
elif key=='porch':
    actor('mother',0,5.48,4,'nurse',-.285)
    lens((1.12,3.46,.36),(.88,3.98,.36),(0,5.26,.359),69,6)
elif key in ('ears','guess'):
    actor('child',-.68,-.33,67,'point' if key=='guess' else 'look',turn=12)
    if key=='guess':
        actor('elder',-.96,.58,23,'look',turn=-31)
        lens((.86,-1.77,.42),(.62,-1.68,.38),(-.659,-.304,.146),72,4)
    else:lens((.49,-2.15,.136),(.07,-1.69,.165),(-.377,-.16,.121),56,10)
elif key in ('plum','memory','fruit'):
    m=group('Offering',(0,0,.11))
    w.parent=m
    rod(robe[4],(0,.45,.046),(0,.134,0),.084,.065)
    rod(skin,(0,.16,0),(0,.008,0),.039,.024)
    hand((0,0,0),1)
    w.parent=None
    fruit=plum((0,-.035,.055))
    fruit.parent=m
    for u,y,z in [(0,.146,.16),(.58,0,.079),(1,-.016,.08)]:
        pose(m,round(1+(end-1)*u),(0,y,z),(.025,0,-.21*u))
    if key!='fruit':
        small=group('Child reaches',(0,-.45,.024))
        w.parent=small
        hand((0,0,0),-1)
        rod(robe[0],(0,.047,0),(0,.37,.02),.049,.062)
        small.scale=(.74,)*3
        w.parent=None
        for u,y,z in [(0,-.52,.012),(.46,-.33,.01),(1,-.122,.057)]:
            pose(small,round(1+(end-1)*u),(0,y,z),(-.13,0,pi))
    lens((.46,-.52,.43),(.418,-.404,.294),(0,-.029,.114),76,9)
elif key=='dirt':
    w.prop('marks')
    for i,o in enumerate([ob for ob in s.objects if ob.type=='CURVE' and ob.active_material==w.timber]):
        if o.location.length>0:continue
        o.data.bevel_factor_end=0
        o.data.keyframe_insert('bevel_factor_end',frame=1+i*10)
        o.data.bevel_factor_end=1
        o.data.keyframe_insert('bevel_factor_end',frame=17+i*10)
    lens((-.21,-1.84,1.1),(.07,-1.55,.92),(0,-1.036,ground),54,8)
elif key in ('road','paddy'):
    if key=='road':
        actor('youth',0,1.83,167,'rest',turn=9)
        lens((.71,-.89,.38),(.54,-1.94,.61),(0,1.97,.29),57,6)
    else:
        actor('adult',-.17,.29,103,'sweep')
        lens((1.74,-3.13,.36),(1.42,-2.96,.26),(-.16,.33,.128),43,5)
elif key in ('marriage','veranda','tea','home','together','son'):
    child=key in ('son','together')
    wife='son' if child else 'shizu' if key=='marriage' else 'wife'
    actor(wife,-.39,5.37,49,'talk' if child else 'sit',-.282,turn=11)
    actor('adult' if child or key=='marriage' else 'old',.395,5.37,-55,'listen',-.282,turn=-9)
    if key in ('veranda','tea'):w.prop('tea')
    if key=='son':lens((.495,4.344,.28),(.39,4.56,.283),(-.346,5.31,.313),58,5)
    elif key=='home':lens((.434,4.02,.507),(.295,4.34,.44),(-.339,5.31,.484),69)
    elif key=='tea':
        for side in (-1,1):
            for j in range(4):
                steam=cord(material('Vapour',(.6,.62,.62),.9),[(side*.19+.008*sin(i+j),4.07+.007*cos(j+i),-.044+.017*i) for i in range(7)],.00057)
                bs=steam.active_material.node_tree.nodes['Principled BSDF']
                bs.inputs['Alpha'].default_value=.093
                for i in range(7): pose(steam,round(1+(end-1)*i/6),(.022*sin(i+j),0,.018*sin(2*i+j)))
        lens((-.17,3.11,.17),(-.04,3.19,.139),(0,4.08,-.065),55,8)
    else:lens((-.16,2.39,.382),(.05,2.29,.264),(0,5.27,.35),48,8)
elif key in ('arrival','scholar','crowd','pass'):
    actor('scholar',-.81,.48,50,'speech' if key!='arrival' else 'book',turn=6)
    actor('father',.8,.64,-50,turn=-11)
    actor('elder',1.12,1.12,-53,turn=-5)
    actor('mother',-.1,1.74,-20,turn=-10)
    actor('adult',.56,2.08,-29,turn=-6)
    if key=='arrival':lens((-1.69,-3.68,.911),(-1.35,-3.16,.76),(0,.61,.39),51)
    elif key=='scholar':lens((.41,-1.06,.71),(.27,-.97,.69),(-.8,.44,.651),79,5)
    elif key=='crowd':lens((-.77,-1.6,.68),(-.54,-1.43,.611),(.77,.76,.56),58,6)
    else:lens((.31,-1.52,.19),(.17,-1.29,.13),(-.47,.32,.372),43,15)
elif key in ('broom','sweep','lane'):
    if key=='lane': lens((-1.42,-2.55,.28),(-1.013,-2.24,.16),(0,.1,.16),56,6)
    else:
        actor('adult',0,5.53,3,'sweep',-.28)
        if key=='broom':lens((1.35,3.53,.212),(1.11,3.83,.134),(0,4.88,-.02),62)
        else:lens((-.97,2.15,.57),(-1.35,1.66,.57),(0,5.31,.56),48)
elif key=='book':
    cube(w.timber,(0,0,-.11),(2,2,.21))
    cube(robe[6],(0,0,.024),(.41,.292,.046),.009)
    cube(cloth,(0,0,.049),(.4,.28,.016),.004)
    paper=group('Blank leaf',(0,0,.06))
    w.parent=paper
    cube(cloth,(.097,0,0),(.195,.281,.001))
    w.parent=None
    animate(paper,[(0,0,0,0),(.28,0,-12,0),(.66,0,-169,0),(1,0,-180,0)])
    lens((-.32,-.58,.438),(-.14,-.49,.481),(0,0,.06),56,7)
elif key=='water':
    for i in range(32):
        x,y=U(-.8,.8),U(-.5,.7)
        if abs(x)<.38 and abs(y)<.24: continue
        oval(w.stone,(x,y,ground),(.094,.097,.083),n=12)
    for x,y,r in [(-.143,.023,.123),(.134,-.028,.156)]:
        oval(w.stone,(x,y,ground),(r,r*.72,r*.63),(.31,.17,.42),n=32)
    for j in range(6):
        ripple=group('Ripple',(-.143,.016,ground+.001+j*.0004))
        w.parent=ripple
        cord(w.edge,[(.15*cos(a*.157),.125*sin(a*.157),0) for a in range(41)],.00071)
        w.parent=None
        for i in range(4):
            v=.42+i*.38+j*.095
            ripple.scale=(v,v,1)
            ripple.keyframe_insert('scale',frame=round(1+(end-1)*i/3))
    lens((-.43,-.78,.042),(-.14,-.614,-.031),(0,0,ground),63,9)
elif key in ('child','old','shadow'):
    if key=='child':
        actor('girl',-.48,-.63,87,'point')
        actor('adult',.47,-.76,-64,'rest')
        lens((-.79,-3.52,.57),(-.54,-3.25,.417),(0,-.83,.3),47)
    else:
        from elder import return_home; return_home()
        if key=='old':lens((-1.54,-3.14,.69),(-1.12,-2.88,.51),(.29,-.13,.263),55)
        else:lens((.27,-1.29,-.412),(.473,-1.071,-.482),(.65,-.19,-.747),59)
elif key in ('hand','hands'):
    if key=='hand':
        with bpy.data.libraries.load(str(OUT.parent/'rain/rain.blend')) as (src,dst):
            dst.collections=[c for c in src.collections if c.startswith(('01','02'))]
        for c in dst.collections:s.collection.children.link(c)
    else:
        for i in range(12):cube(w.board,(0,(i-6)*.126,-.033),(1.35,.122,.054),.003)
    for side in ([1] if key=='hand' else [-1,1]):
        wrist=group('Touch',(0,0,0))
        w.parent=wrist
        hand((0,0,0),side)
        rod(skin,(0,.026,0),(0,.17,0),.026,.041)
        rod(robe[0 if side==1 else 2],(0,.108,0),(0,.44,0),.058,.092)
        w.parent=None
        h=.201 if key=='hand' else (.079 if side==1 else .034)
        for u,x,z in [(0,.34,.21),(.3,.133,.098),(.67,.066,.013),(1,.058,0)]:
            if side<0:x,z=.053,0
            pose(wrist,round(1+u*(end-1)),(x*side,0,h+z),(.19,0,-side*pi/2))
    lens((-.209,-.726,.578),(-.05,-.612,.438),(0,0,.167 if key=='hand' else .049),71,7)
elif key=='wind':lens((-.34,1.41,.61),(.156,1.63,.83),(-2,2.58,1.81),44)
else:raise ValueError(key)
render()
