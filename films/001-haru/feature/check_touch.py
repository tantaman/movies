"""Check the posed skin surfaces at the match cuts, in world metres."""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent/"production"),str(here.parents[2])]
from edit import OUT
from palms import reach_position, reach_rotation, reach_curl, unit, digits


def vertices(obj):
    mesh=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    xyz=np.empty((len(mesh.data.vertices),3),dtype='f')
    mesh.data.vertices.foreach_get('co',xyz.ravel())
    matrix=np.asarray(mesh.matrix_world)
    return xyz@matrix[:3,:3].T+matrix[:3,3]


def skin(hand):
    return next(o for o in hand.children if o.type=='MESH' and o.name.startswith('Hand'))


def distance(target,points):
    """Signed separation near the surface. Mirrored hands reverse the winding."""
    xyz=vertices(target)
    lo,hi=xyz.min(axis=0),xyz.max(axis=0)
    points=points[np.all((points>=lo-.003)&(points<=hi+.003),axis=1)]
    if not len(points):
        return float('inf')
    polys=[p.vertices[:] for p in target.data.polygons]
    tree=BVHTree.FromPolygons(xyz.tolist(),polys)
    sign=-1 if target.matrix_world.determinant()<0 else 1
    closest=float('inf')
    for p in points:
        point=Vector(p)
        q,n,_,d=tree.find_nearest(point)
        if sign*n.dot(point-q)<0:d=-d
        closest=min(closest,d)
    return closest


def check(key):
    bpy.ops.wm.open_mainfile(filepath=str(OUT/key/'scene.blend'))
    scene=bpy.context.scene
    get=scene.objects.__getitem__
    end=scene.frame_end
    # A millimetre or two of compression is visible on a soft fingertip.
    def contact(frame,what,gap):
        assert -.0021<gap<.00075,(key,frame,what,round(1000*gap,2),'mm')
    # On either side of the cut to the lacquer the wrist passes from
    # the skeleton to an independent insert. Check the posed parent chain.
    if key in ('old','hand'):
        scene.frame_set(end if key=='old' else 1)
        arm=get('Haru • Free hand' if key=='old' else 'Haru')
        pos,rotation,scale=arm.matrix_world.decompose()
        assert (pos-Vector(reach_position)).length<1e-5,(key,pos)
        assert (Vector(rotation.to_euler())-Vector(reach_rotation)).length<1e-5,(key,rotation)
        assert (scale-Vector((1,1,1))).length<1e-5,(key,scale)
        curl=skin(arm).data.shape_keys.key_blocks['Curl'].value
        assert abs(curl-reach_curl)<1e-5,(key,curl)
    if key=='veranda':
        haru,shizu=sorted((o for o in scene.objects if o.name.startswith('Overrobe')
                          and not o.hide_render),key=lambda o:o.parent.parent.name)
        for frame in [*range(1,end,8),end]:
            scene.frame_set(frame)
            contact(frame,'sleeves',distance(haru,vertices(shizu)[::3]))
    elif key=='together':
        arm=get('Left hand • listening')
        fingers=skin(arm)
        sleeve=get('Sleeve • embrace')
        coat=next(o for o in scene.objects if o.name.startswith('Overrobe')
                  and o.parent.parent.name.startswith('son'))
        for frame in (1,50,63,78,96,111,126,139,151,163,176,190,201,216):
            scene.frame_set(frame)
            gap=distance(coat,vertices(fingers)[::10])
            clearance=distance(coat,vertices(sleeve)[::18])
            assert clearance>-.002,(frame,'sleeve',clearance)
            assert gap>-.0035,(frame,'hand in coat',gap)
            if frame>=163:assert gap<.0012,(frame,'hand off coat',gap)
    elif key=='hand':
        lid=vertices(get('Lid'))[:,2].max()
        hand=skin(arm)
        rest=np.empty((len(hand.data.vertices),3),dtype='f')
        hand.data.vertices.foreach_get('co',rest.ravel())
        x=485+rest[:,0]/unit
        v=40-rest[:,1]/unit
        pads=[(v>b[6]-30)&(np.abs(x-a[-1])<r[6]) for b,a,r in digits]
        for frame in (1,round(end*.58),round(end*.75),end):
            scene.frame_set(frame)
            distance_to_lid=vertices(hand)[:,2]-lid
            gap=distance_to_lid.min()
            if frame==1:assert gap>.10
            else:
                contact(frame,'lacquer',gap)
                for i,pad in enumerate(pads):
                    contact(frame,'fingertip '+str(i+1),distance_to_lid[pad].min())
    elif key=='hands':
        bottom,top=[skin(get(name)) for name in ('Haru rests','Shizu reaches')]
        for frame in (1,round(end*.63),round(end*.73),round(end*.88),end):
            scene.frame_set(frame)
            gap=distance(bottom,vertices(top)[::12])
            if frame==1:assert gap>.05
            else:contact(frame,'Shizu',gap)
    elif key!='old':
        fruit=get('Damson')
        palm=skin(get('His grandfather'))
        for frame in (1,round(end*.55),end):
            scene.frame_set(frame)
            contact(frame,'palm',distance(fruit,vertices(palm)))
        if key!='fruit':
            fingers=skin(get('Haru reaches'))
            for frame in range(round(end*.81),end+1):
                scene.frame_set(frame)
                gap=distance(fruit,vertices(fingers))
                assert gap>-.0021,(key,frame,gap)
                if frame>=end*.94:contact(frame,'fingers',gap)
    print('Touch OK',key,flush=True)


if __name__=='__main__':
    selections=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for k in selections or ['giving','fruit','memory','together','old','hand','hands','veranda']:
        check(k)
