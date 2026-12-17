"""Close character performances, in portrait coordinates. Open the saved face asset."""
from pathlib import Path
import sys
from mathutils import Vector
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent/'production'),str(here.parents[2])]
from camera import *
from edit import RELEASE
from math import radians as rad, sin
import crossing, finishing
# Restore the shot clock after loading the shared lid controls.
s.frame_end=end
s.render.fps=RATE
s.cycles.samples=5
head=s.objects['Haru • head']
aged=key in ('faith','eyes')
for o in list(s.objects):
    if o.name.startswith(('Split cedar','Straw binding')) or (o.type=='CURVE' and o.parent is None and o.active_material and o.active_material.name=='Straw binding'):
        o.hide_render=True
    if key not in ('awake','naming') and o.name.startswith('Paper light'): o.hide_render=True
    if aged and o.type=='CURVE' and o.parent==head and not o.name.startswith('Thread'):
        for m in o.data.materials:
            bs=m.node_tree.nodes.get('Principled BSDF')
            if bs: bs.inputs['Base Color'].default_value=(.22,.235,.25,1)
if aged:
    for mat in bpy.data.materials:
        if mat.name.startswith(('Hair • ink','Lock','Root')):
            mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.185,.19,.191,1)
    from aging import winter
    winter()
if RELEASE:
    # The rolled pad formerly supporting the bundle belongs to the walk only.
    for o in s.objects:
        if o.name.startswith('Work coat') and -.13<o.location.x<-.071:
            o.hide_render=True
if RELEASE and key=='hear':
    # Open the seam on this camera's copy before adding the facial controls.
    # Leave the source portrait and the published walking asset untouched.
    from lips import mouth
    mouth(s.objects['Face • forehead to mandible'],False,speaking=True)
crossing.blink()
finishing.expression()
face=s.objects['Face • forehead to mandible']
keys=face.data.shape_keys.key_blocks
# Timing in fractions of shot. Angles are pitch, roll, yaw.
actions={
'nod':[(0,3,0,8),(.29,4,0,9),(.45,12,1,7),(.6,6,0,5),(1,8,-1,1)],
'naming':[(0,12,-2,-4),(.38,17,-2,-6),(.6,16,0,-4),(1,11,2,0)],
'awake':[(0,3,14,-3),(.48,2,14,-4),(1,0,12,2)],
'decision':[(0,18,0,-4),(.5,12,0,-3),(.8,10,0,1),(1,11,0,1)],
'hear':[(0,8,1,4),(.26,12,1,5),(.61,9,-3,9),(.77,14,-2,10),(1,11,-3,11)],
'faith':[(0,19,-3,-5),(.4,17,1,-4),(1,11,1,3)],
'eyes':[(0,7,1,2),(.39,4,1,3),(.69,4,1,3),(1,7,0,13)]}
def frame(u):return 1+round(u*(end-1))
def weight(name,pairs):
    k=keys[name]
    for u,v in pairs:
        k.value=v
        k.keyframe_insert('value',frame=frame(u))
for u,x,y,z in actions[key]:
    pose(head,frame(u),(0,.001*sin(10*u),.002*sin(9*u)),tuple(map(rad,(x,y,z))))
warm=key in ('nod','decision','hear','eyes','faith')
for o in s.objects:
    if o.type=='LIGHT':
        if warm:
            o.data.energy*=1.7
            if o.location.x<0: o.data.color=(1,.75,.49)
        elif key=='awake':
            o.data.energy*=.49
            o.data.color=(.23,.46,.86)
    if o.name.startswith('Gaze'):
        for u,z in [(0,-2),(.22,-2),(.255,3),(.76,3),(.81,6 if key=='eyes' else -1),(1,2)]:
            pose(o,frame(u),r=(rad(1),0,rad(z)))
weight('Brow pinch',[(0,.14),(.44,.84 if not warm else .32),(1,.15)])
weight('Brow lift',[(0,0),(.26,.42 if key in ('hear','awake') else .18),(1,.05)])
weight('Lip press',[(0,.02),(.5,.77 if key in ('naming','nod','awake') else .25),(1,.05)])
weight('Mouth corners',[(0,0),(.61,.06),(1,.56 if key in ('eyes','hear','decision') else -.19)])
# Remove photographic eye reflections from the moving eyelid margins.
from aging import clean_lids
clean_lids(face)
if RELEASE:
    from aging import portrait_detail
    from lips import articulation
    portrait_detail(head,face,key=='awake')
    articulation(face,key,False)
# Clear the reference performance, then author each blink once for the
# lids and eyes. The last shot opens on the recorded "opened his eyes".
for layer in face.data.shape_keys.animation_data.action.layers:
    for strip in layer.strips:
        for bag in strip.channelbags:
            for c in list(bag.fcurves):
                if 'Blink' in c.data_path:
                    bag.fcurves.remove(c)
if key=='eyes':
    close=[(1,0),(frame(.097),0),(frame(.166),1),(frame(.53),1),(frame(.618),0),(end,0)]
else:
    b=frame({'nod':.428,'naming':.61,'awake':.35,'decision':.414,'hear':.14,'faith':.452}[key])
    close=[(1,0),(b-2,0),(b,1),(b+1,1),(b+(8 if key=='awake' else 5),0),(end,0)]
    if key in ('hear','awake'):
        b=frame(.812)
        close[-1:-1]=[(b-2,0),(b,.98),(b+4,0)]
for i,d in close:
    keys['Blink'].value=d
    keys['Blink'].keyframe_insert('value',frame=i)
for eye in [o for o in s.objects if o.name.startswith('Gaze')]:
    origin=eye.location.copy()
    for i,d in close:
        pose(eye,i,origin+Vector((0,d*.005,0)))
if not RELEASE:
    for o in head.children:
        if o.type=='CURVE' and o.name.startswith('Thread'):
            o.animation_data_clear()
            for i,d in close:
                pose(o,i,(0,0,d*(.0014 if o.active_material.name=='Tear film' else -.0036)))
x={'nod':.42,'naming':-.275,'awake':.16,'decision':.31,'hear':-.345,'faith':.478,'eyes':.155}[key]
dolly((x,-.818,.043),(x*.77,-.677,.013),(-.022 if x>0 else .019,-.048,-.024),72,7,(.03 if x>0 else -.03,-.083,-.012))
if RELEASE:
    from stages import shoji,grove
    # Give the veranda, field and scholar reverse their own depth cues.
    for o in list(s.objects):
        if o.name.startswith(('Foliage','Eaves','Paper light','Distant hills')):
            o.hide_render=True
    if key in ('nod','awake','naming','hear','eyes'):
        shoji(.47 if x<0 else -.47,1.31,.1,-.18 if x<0 else .19,key in ('naming','awake'))
    else:
        grove('plum',1.34)
    if key=='awake':
        for o in list(s.objects):
            if o.name.startswith('Glowing paper'):
                o.active_material.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.053
s.frame_set(end//2)
render()
