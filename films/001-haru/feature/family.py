"""Age studies for the prediction. Each camera has its own editable portrait rig."""
from pathlib import Path
import runpy,sys,bpy
import numpy as np
from math import radians,pi,sin,cos,tau
from random import Random
from mathutils import Vector
here=Path(__file__).resolve().parent
prod=here.parent/'production'
sys.path[:0]=[str(here),str(prod),str(here.parents[2])]
f=runpy.run_path(str(prod/'face.py'),init_globals={'family':sys.argv[sys.argv.index('--')+1]})
from camera import s,cam,end,dolly,pose,OUT,key,args
from studio.geometry import material
import world as geo
import finishing
child=key=='guess'
out=OUT/'lookdev'/key
out.mkdir(exist_ok=True,parents=True)
U=Random(952).uniform
head=f['head']
face=s.objects['Face • forehead to mandible']
def fit(o):
    uv=o.data.uv_layers.active.data
    data=np.empty(len(uv)*2,dtype='f')
    uv.foreach_get('uv',data)
    x=data[::2]*1254-637
    y=(1-data[1::2])*1254
    # Facial landmarks in the two halves of the packed colour plate.
    if child:
        u=451+np.sign(x)*np.interp(abs(x),[0,80,154,226,320,380,457],[0,72,122,189,257,293,376])
        v=np.interp(y,[-106,145,434,532,745,888,1125],[0,90,327,410,561,663,817])
    else:
        u=1344+np.sign(x)*np.interp(abs(x),[0,80,154,226,320,380,457],[0,73,137,202,264,300,392])
        v=np.interp(y,[-106,145,434,532,745,888,1125],[0,12,263,361,548,665,837])
    # Exclude photographed eyes from the rims of the moving lids.
    mask=np.clip((97-abs(abs(x)-154))/24,0,1)
    v+=mask*np.where(y<532,-16,16)*np.clip(1-abs(y-532)/85,0,1)
    data[::2]=u/1774
    data[1::2]=1-v/887
    uv.foreach_set('uv',data)

for o in list(head.children):
    if o.type=='MESH' and o.data.uv_layers:
        fit(o)
        if child:
            co=np.empty(len(o.data.vertices)*3,dtype='f')
            o.data.vertices.foreach_get('co',co)
            x,y,z=co.reshape(-1,3).T
            low=np.clip((-z-.006)/.11,0,1)
            x*=1+.03*np.sin(low*pi)**2
            z+=.018*(low**2*(3-2*low))
            o.data.vertices.foreach_set('co',co)
            o.data.update()
    if o.name.startswith('Groom • wisps'):o.hide_render=True
    if o.name.startswith('Gaze'):
        o.location.z+=.00038
if child:
    head.scale=(.93,.91,.84)
    # Loose, uneven locks over the temples and brow.
    data=bpy.data.curves.new('Fringe','CURVE')
    data.dimensions='3D'
    data.bevel_depth=.000196
    for m in s.objects['Groom • swept hair'].data.materials:data.materials.append(m)
    geo.place(bpy.data.objects.new('Fringe',data),(0,0,0))
    t=np.linspace(0,1,22)[None,:]
    for j in range(45):
        base=U(-300,300)
        length=U(175,335)
        skew=U(-52,13)
        random=lambda a:np.array([U(-a,a) for _ in range(42)])[:,None]
        x=(base+random(23))*(.66+.34*t)+t*(skew+random(9))+sin(j)*21*np.sin(t*pi)
        y=26+t*(length+random(46))
        d=f['depth'](x,y)+7+random(6)+np.sin(t*pi)*22
        for line in zip(x,y,d):
            path=data.splines.new('POLY')
            path.points.add(21)
            path.material_index=int(U(0,3))
            for i,(p,xyz) in enumerate(zip(path.points,zip(*line))):
                p.co=(*f['xyz'](*xyz),1)
                p.radius=1.38*min(1,(22-i)/9)
else:
    for m in bpy.data.materials:
        if m.name.startswith(('Hair • ink','Lock','Root')):
            g=U(.09,.32)
            m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(g,g*.96,g*.91,1)
geo.parent=None
skin=material('Neck',(.23,.095,.044),.62)
geo.oval(skin,(0,.002,-.102),(.038,.043,.081),n=40)
cloth=material('Washed indigo',(.012,.023,.041) if child else (.052,.045,.036),.87,texture=97)
seam=material('Edge binding',(.078,.093,.108),.74,texture=66)
geo.oval(cloth,(0,.028,-.193),(.169 if child else .231,.112,.097),n=48)
for side in (-1,1):
    a,t=np.meshgrid(np.linspace(0,tau,90),np.linspace(0,1,80))
    x=side*(.054-.047*t+.017*np.cos(a)+.003*np.sin(12*t+3*a))
    z=-.135-.049*t+.021*np.cos(a)+.003*np.sin(11*t)
    d=-.035+.158*t+.019*np.sin(a)+.002*np.sin(10*a+t*7)
    f['surface']('Folded lapel',cloth,x/.000196,530-z/.000196,d/.000196,reverse=side>0)
    for offset in (.002,.005):
        geo.cord(seam,[(side*(.054-.047*t+offset),.015-.158*t,-.135-.049*t+.003*sin(11*t)) for t in np.linspace(0,1,30)],.00039)

geo.lathe(cloth,(0,0,.017 if child else 0),[(-.176,.105,.097),(-.15,.083,.084),(-.122,.065,.062),(-.109,.055,.051),(-.111,.047,.044)],112,.05)
smoothing=face.modifiers.new('Soften lower cheek contours','SMOOTH')
smoothing.factor=.8
smoothing.iterations=12 if child else 3
area=face.vertex_groups.new(name='Lower cheeks')
area.add([v.index for v in face.data.vertices if v.co.z<-.038 and abs(v.co.x)>.024],1,'REPLACE')
smoothing.vertex_group=area.name
face.shape_key_add(name='Rest')
lid=face.shape_key_add(name='Blink')
for v in lid.data:
    x,y,z=v.co
    a=(abs(x)/.000196-154)/71
    if y>-.05 or abs(z)>.016 or abs(a)>=1: continue
    d=530-z/.000196-(532-7*a-(1.25 if x>0 else -1.25))
    cap=(1-a*a)**.82
    w=max(0,1-abs(d+((25 if child else 19) if d<0 else -15)*cap)/57)
    v.co.z-=.000196*((28 if child else 22) if d<0 else -13)*cap*w
    v.co.y-=.0005*w*cap
finishing.expression()
keys=face.data.shape_keys.key_blocks
def action(name,values):
    for i,v in values:
        keys[name].value=v
        keys[name].keyframe_insert('value',frame=i)
blink=[(1,0),(22,0),(24,1),(27,0),(end,0)] if child else [(1,0),(12,0),(14,1),(17,0),(end,0)]
action('Blink',blink)
if not child:
    smile=face.shape_key_add(name='Laugh')
    for v in smile.data:
        x,y,z=v.co
        if y>-.04:continue
        weight=np.exp(-((abs(x)-.023)/.014)**2-((z+.07)/.018)**2)
        v.co.z+=.005*weight
        v.co.x+=.002*weight*(1 if x>0 else -1)
        v.co.z+=.0023*np.exp(-((abs(x)-.035)/.02)**2-((z+.024)/.017)**2)
    action('Laugh',[(1,0),(9,.19),(16,.89),(22,.65),(28,.97),(40,.72),(60,.5)])
action('Brow lift',[(1,.07),(39,.04),(47,.67),(65,.29),(72,.25)] if child else [(1,.45),(21,.14),(60,.29)])
action('Mouth corners',[(1,.02),(45,0),(65,.26)] if child else [(1,0),(20,1),(33,.75),(60,.4)])
for o in head.children:
    if o.name.startswith('Thread'):
        for i,d in blink:pose(o,i,(0,0,d*(.0024 if o.active_material.name=='Tear film' else -.0052)))
    if o.name.startswith('Gaze'):
        origin=o.location.copy()
        for i,d in blink:
            pose(o,i,origin+Vector((0,.006*d,0)))
        for i,x,z in ([(1,1,2),(42,1,2),(46,-2,-5),(68,-1,-3)] if child else [(1,1,1),(14,3,2),(60,2,1)]):
            pose(o,i,r=(radians(x),0,radians(z)))
for i,x,y,z in ([(1,3,0,10),(32,5,-1,11),(43,4,0,10),(53,-3,-3,-4),(68,-4,-2,-7),(72,-3,-2,-7)] if child else [(1,9,0,-13),(13,11,-2,-9),(22,11,1,-11),(32,14,1,-8),(60,10,0,-9)]):
    pose(head,i,(0,.002*sin(i/10),.001*sin(i/7)),tuple(map(radians,(x,y,z))))
s.world=bpy.data.worlds.new('Square')
s.world.color=(.29,.36,.45)
light=f['set_light']
light('Sky',(-.46,-.43,.57),(0,0,0),(.83,.9,1),8,.82)
light('Bounce',(.42,-.29,.18),(0,0,0),(1,.78,.61),2.1,.72)
light('Sun',(.22,.29,.41),(0,0,0),(1,.71,.39),10,.29)
light('Glint',(-.14,-.61,.1),(0,-.08,0),(1,.96,.91),1.6,.13)
# Sunlit leaves beyond the square.
f['distance_set']()
for o in s.objects:
    if o.name.startswith('Foliage'):
        o.location.z-=U(.03,.76)
        o.location.x*=.45
for m in bpy.data.materials:
    if m.name in ('Foliage','Distant hills'):
        bs=m.node_tree.nodes['Principled BSDF']
        bs.inputs['Emission Color'].default_value=(.013,.029,.016,1) if m.name=='Foliage' else (.068,.109,.12,1)
    if m.name.startswith('Sclera'):
        m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.245,.203,.17,1)
for o in head.children:
    if o.name.startswith('Gaze'):
        geo.parent=o
        geo.oval(material('Window',(.75,.86,1),glow=(3,3.4,4)),(-.0016,-.01665,.00047),(.00059,.00023,.00039),n=10)
geo.parent=None
# Backlit foliage and small gaps of sky at varying depths.
leaves=[material('Plum leaves',(.036,.05,.021),glow=(v*.88,v,v*.62)) for v in (.012,.015,.021,.043,.075,.21,.56)]
for j in range(650):
    x,y,z=U(-1,1),U(.65,1.22),U(-.39,.39)
    sz=U(.004,.026)
    geo.oval(leaves[int(U(0,1)**1.9*7)],(x,y,z),(sz,.008,.44*sz),(0,U(-2,2),0),n=6)
x=-.098 if child else .112
dolly((x,-.87,-.012 if child else -.036),(x*.75,-.782,-.015 if child else -.034),(0,-.04,-.019),77,4,(x*.13,-.078,0))
s.cycles.samples=6
s.frame_set(60 if child else 22)
s.render.filepath=str(out/'f')
s.render.use_file_extension=True
bpy.ops.wm.save_as_mainfile(filepath=str(out/'scene.blend'),compress=True)
if 'blink' in args:
    for i in range(23 if child else 13,27 if child else 17):
        s.frame_set(i)
        s.render.filepath=str(out/f'f{i:04}.png')
        bpy.ops.render.render(write_still=True)
elif 'motion' in args:
    s.frame_end=end
    bpy.ops.render.render(animation=True)
else:
    s.render.filepath=str(out/'test.png')
    bpy.ops.render.render(write_still=True)
