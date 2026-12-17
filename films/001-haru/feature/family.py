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
from casting import parts,atlas,remap
portrait_key=sys.argv[sys.argv.index('--')+1]
role=parts[portrait_key]
plate=atlas[role]
f=runpy.run_path(str(prod/'face.py'),init_globals={'family':role,'atlas_file':plate.name+'.png',
                                                 'eye_insert':portrait_key=='pass'})
from camera import s,cam,end,dolly,pose,OUT,key,args,RELEASE
from studio.geometry import material
import world as geo
import finishing
child=f['young']
out=OUT/'lookdev'/key
if not RELEASE:out.mkdir(exist_ok=True,parents=True)
U=Random(952).uniform
head=f['head']
face=s.objects['Face • forehead to mandible']
for o in list(head.children):
    if o.type=='MESH' and o.data.uv_layers:
        remap(o,plate)
        if child:
            co=np.empty(len(o.data.vertices)*3,dtype='f')
            o.data.vertices.foreach_get('co',co)
            x,y,z=co.reshape(-1,3).T
            low=np.clip((-z-.006)/.11,0,1)
            # Jaw width is set in the head profile before the surface is built.
            z+=.009*(low**2*(3-2*low))
            o.data.vertices.foreach_set('co',co)
            o.data.update()
    if o.name.startswith('Groom • wisps'):o.hide_render=True
    if o.name.startswith('Gaze'):
        o.location.z+=.00038
if child:
    head.scale=(.925,.92,.872) if role=='boy' else (.925,.934,.935)
elif role=='scholar':
    head.scale=(.933,1,1.04)
elif role=='monk':
    head.scale=(1.068,1,.997)
elif role=='bride':
    head.scale=(.97,.97,.968)
if role in ('boy','girl','youth','son'):
    # Loose, uneven locks over the temples and brow.
    data=bpy.data.curves.new('Fringe','CURVE')
    data.dimensions='3D'
    data.bevel_depth=.000196
    for m in s.objects['Groom • swept hair'].data.materials:data.materials.append(m)
    geo.place(bpy.data.objects.new('Fringe',data),(0,0,0))
    t=np.linspace(0,1,22)[None,:]
    for j in range(45):
        base=U(-300,300)
        length=U(138,326) if role=='boy' else U(156,296) if role in ('girl','youth') else U(49,158)
        skew=U(-54,15) if role=='boy' else 53*np.sign(base)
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
elif plate.age>=68:
    for m in bpy.data.materials:
        if m.name.startswith(('Hair • ink','Lock','Root')):
            g=U(.09,.32)
            m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(g,g*.96,g*.91,1)
geo.parent=None
from wardrobe import dress,kasa,cap,chest
coat=dress(plate,role)
if role=='monk':
    kasa(head)
    chest(coat)
if role=='scholar': cap(head)
if key in ('plum','sister','child','guess','son','marriage','monk','scholar','home'):
    from lips import mouth
    mouth(face,child)
smoothing=face.modifiers.new('Soften lower cheek contours','SMOOTH')
smoothing.factor=.8
smoothing.iterations=2 if child else 3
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
    d+=(3.04*a+1.3*cap*cap)*cap
    w=max(0,1-abs(d+((27 if child else 22 if f['female'] else 19) if d<0 else (-17 if child else -15))*cap)/57)
    v.co.z-=.000196*((31 if child else 25 if f['female'] else 22) if d<0 else (-15 if child else -13))*cap*w
    v.co.y-=.0005*w*cap
finishing.expression()
from lips import articulation
articulation(face,key,child)
keys=face.data.shape_keys.key_blocks
def action(name,values):
    for i,v in values:
        keys[name].value=v
        keys[name].keyframe_insert('value',frame=i)
from acting import beats,head_keys,looks,cameras
def frame(u): return 1+(end-1)*u
when,peak,lift,smile_at,joy=beats[key]
b=round(frame(when))
blink=[(1,0),(b-2,0),(b,1),(b+3,0),(end,0)]
if key=='plum':
    # His cheeks stay lifted as the laugh subsides.
    blink=[(1,0),(9,0),(12,.47),(13,.93),(16,.23),(20,.164),
           (23,.283),(26,.202),(30,.16)]
action('Blink',blink)
if key=='plum':
    smile=face.shape_key_add(name='Laugh')
    for v in smile.data:
        x,y,z=v.co
        if y>-.04:continue
        weight=np.exp(-((abs(x)-.023)/.014)**2-((z+.07)/.018)**2)
        v.co.z+=(.0048 if x>0 else .00435)*weight
        v.co.x+=.00435*weight*(1 if x>0 else -1)
        cheek=np.exp(-((abs(x)-.035)/.02)**2-((z+.026)/.016)**2)
        v.co.z+=.0042*cheek
        v.co.y-=.00265*cheek
        # Lift the upper lip over the incisors. The centre stays below
        # the corners, even at the crest of the laugh.
        v.co.z+=.0013*np.exp(-(x/.021)**2-((z+.068)/.014)**2)
    action('Laugh',[(1,0),(5,.17),(10,.69),(15,.97),(18,.83),(23,.92),(30,.72)])
action('Brow lift',[(1,.07),(frame(max(.02,peak-.12)),.04),(frame(peak),lift),
                    (frame(min(.97,peak+.29)),.16),(end,.12)])
action('Mouth corners',[(1,.05),(frame(smile_at-.14),0),(frame(smile_at),joy),
                       (frame(min(.94,smile_at+.23)),joy*.77),(end,joy*.54)])
from eyelids import margins,cornea
if key=='pass':
    from close_eye import lashes
    lashes(head,f)
margins(head,face,30 if child else 24 if f['female'] else 21,14 if child else 13)
for o in head.children:
    if o.name.startswith('Gaze'):
        origin=o.location.copy()
        for i,d in blink:
            pose(o,i,origin+Vector((0,.006*d,0)))
        # Both eyes settle on one mark. Small corrections occur between
        # the larger gaze changes, independently of the breathing cycle.
        target=1.87 if key in ('guess','sister','son','child','plum','home') else 1.23
        vergence=-target*(1 if origin.x>0 else -1)
        def aim_eye(t,tilt,yaw):
            pose(o,frame(t),r=(radians(tilt),0,radians(yaw+vergence)))
        glances=looks[key]
        for idx,(u,x,z) in enumerate(glances):
            aim_eye(u,x,z)
            if idx+1<len(glances):
                v,q,w=glances[idx+1]
                if v-u>.285 and abs(z-w)<2.5:
                    sign=1 if idx%2 else -1
                    aim_eye(u+.38*(v-u),x,z)
                    aim_eye(u+.38*(v-u)+.014,x+.52*sign,z-.91*sign)
                    aim_eye(u+.66*(v-u),x+.5*sign,z-.86*sign)
for u,x,y,z in head_keys[key]:
    i=frame(u)
    pose(head,i,(0,.002*sin(i/10),.001*sin(i/7)),tuple(map(radians,(x,y,z))))
# The whole figure breathes. The coffer moves with the monk's stride.
torso=geo.group('Chest and shoulders',(0,0,0))
for o in list(s.objects):
    if not o.parent and o not in (torso,cam):
        o.parent=torso
if key=='monk':
    # One vertical cycle per recorded footfall. The weight settles
    # just before the last beat, giving the coffer a moment of stillness.
    for i in range(65):
        t=i/64
        progress=min(1,t/.84)
        phase=progress*8*pi
        strength=min(1,(1-progress)*8)
        pose(torso,frame(t),(.018*sin(phase)*strength,.193*(1-progress),.012*cos(phase*2)*strength),
             (.021+.008*strength*sin(phase*2-.4),.017*sin(phase)*strength,.034*cos(phase)*strength))
else:
    for i in range(7):
        pose(torso,frame(i/6),(0,.001*sin(1.73*i),.002*sin(i*1.72)),(.008*sin(i*1.74),0,.005*sin(i*1.2)))
from stages import stage
stage(key,f['set_light'])
for m in bpy.data.materials:
    if m.name.startswith('Sclera'):
        bs=m.node_tree.nodes['Principled BSDF']
        bs.inputs['Base Color'].default_value=(.274,.232,.192,1)
        bs.inputs['Roughness'].default_value=.325
        bs.inputs['Emission Color'].default_value=(.012,.009,.007,1)
        bs.inputs['Emission Strength'].default_value=1
    if m.name.startswith('Dark brown'):
        bs=m.node_tree.nodes['Principled BSDF']
        bs.inputs['Base Color'].default_value=(.077,.032,.016,1)
        bs.inputs['Roughness'].default_value=.214
    if m.name.startswith('Tear film'):
        bs=m.node_tree.nodes['Principled BSDF']
        bs.inputs['Base Color'].default_value=(.173,.081,.065,1)
        bs.inputs['Coat Weight'].default_value=.79
if key=='pass':
    from close_eye import reflection
    reflection(head,f['set_light'])
else:
    for o in head.children:
        if o.name.startswith('Gaze'):
            geo.parent=o
            geo.oval(material('Window',(.75,.86,1),glow=(3,3.4,4)),(-.0016,-.01665,.00047),(.00039,.00019,.00025),n=10)
    geo.parent=None
    cornea(head,child)
x,y,z,tx,tz,mm,stop=cameras[key]
focus_x=-.03 if x<0 else .03
dolly((x,y,z),(x*.77,y*(.93 if key!='road' else 1.21),z*.94),(tx,-.04,tz),mm,stop,(focus_x,-.076,0))
if 'cast' in args:
    folder=OUT/'cast'
    folder.mkdir(exist_ok=True,parents=True)
    collection=bpy.data.collections.new('Actor • '+key)
    collection.asset_mark()
    torso['part']='torso'
    head['part']='head'
    for o in [torso,*torso.children_recursive]:
        collection.objects.link(o)
    bpy.data.libraries.write(str(folder/(key+'.blend')),{collection},fake_user=True,compress=True)
    print('Actor saved',key,len(collection.objects))
elif RELEASE:
    from exposure import expose
    expose(key,args)
else:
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
