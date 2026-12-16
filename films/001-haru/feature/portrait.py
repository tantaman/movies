"""Close character performances, in portrait coordinates. Open the saved face asset."""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent/'production'),str(here.parents[2])]
from camera import *
from math import radians as rad, sin, exp
import crossing, finishing
from studio.geometry import material
import world as g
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
    wrinkle=material('Smile lines',(.119,.048,.024),.72)
    import numpy as np
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    skin=s.objects['Face • forehead to mandible']
    tree=BVHTree.FromPolygons([v.co for v in skin.data.vertices],[p.vertices[:] for p in skin.data.polygons])
    g.parent=head
    for side in (-1,1):
        for i in range(4):
            pts=[]
            for x in np.linspace(.041,.061,25):
                z=-.001-(x-.041)*(.23*i-.24)-.001*i+.00039*sin(x*279)
                p=tree.ray_cast(Vector((x*side,-.15,z)),Vector((0,1,0)))[0]
                if p: pts.append(p)
            if len(pts)>2:g.cord(wrinkle,pts,.00013)
    g.parent=None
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
            o.data.energy*=.32
            o.data.color=(.23,.46,.86)
    if o.name.startswith('Gaze'):
        for u,z in [(0,-2),(.22,-2),(.255,3),(.76,3),(.81,6 if key=='eyes' else -1),(1,2)]:
            pose(o,frame(u),r=(rad(1),0,rad(z)))
weight('Brow pinch',[(0,.14),(.44,.84 if not warm else .32),(1,.15)])
weight('Brow lift',[(0,0),(.26,.42 if key in ('hear','awake') else .18),(1,.05)])
weight('Lip press',[(0,.02),(.5,.77 if key in ('naming','nod','awake') else .25),(1,.05)])
weight('Mouth corners',[(0,0),(.61,.06),(1,.56 if key in ('eyes','hear','decision') else -.19)])
if key=='eyes':
    # Extend clean eyelid texture over painted eye highlights at the rim.
    uv=face.data.uv_layers.active.data
    coords=np.empty(len(uv)*2,dtype='f')
    uv.foreach_get('uv',coords)
    x=np.abs(coords[::2]*1254-637)
    y=(1-coords[1::2])*1254
    mask=np.clip((85-abs(x-154))/20,0,1)
    y+=mask*np.where(y<532,-18,15)*np.clip(1-np.abs(y-532)/37,0,1)
    coords[1::2]=1-y/1254
    uv.foreach_set('uv',coords)
    # Let the eyes stay closed until the last line.
    weight('Blink',[(0,0),(.13,0),(.19,1),(.48,1),(.51,1),(.52,1),(.54,1),(.57,1),(.6,1),(.67,1),(.72,1),(.79,0),(1,0)])
    for o in head.children:
        if o.type=='CURVE' and o.name.startswith('Thread'):
            o.animation_data_clear()
            for u,d in [(0,0),(.13,0),(.19,1),(.72,1),(.79,0),(1,0)]:
                pose(o,frame(u),(0,0,d*(.0014 if o.active_material.name=='Tear film' else -.0036)))
    for eye in [o for o in s.objects if o.name.startswith('Gaze')]:
        origin=eye.location.copy()
        for u,d in [(0,0),(.13,0),(.19,.007),(.72,.007),(.79,0),(1,0)]:
            pose(eye,frame(u),origin+Vector((0,d,0)))
    # Remove the inherited blink keys between the long close and release.
    for layer in face.data.shape_keys.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for c in bag.fcurves:
                    if 'Blink' in c.data_path:
                        for pt in c.keyframe_points:
                            if frame(.19)<=pt.co.x<=frame(.72):pt.co.y=1
                        c.update()
x={'nod':.42,'naming':-.275,'awake':.16,'decision':.31,'hear':-.345,'faith':.478,'eyes':.155}[key]
dolly((x,-.818,.043),(x*.77,-.677,.013),(-.022 if x>0 else .019,-.048,-.024),72,7,(.03 if x>0 else -.03,-.083,-.012))
s.frame_set(end//2)
render()
