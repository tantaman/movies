"""The summer and last-year portraits share their exact mesh and UV registration."""
from pathlib import Path
import numpy as np
import bpy

def winter():
    old=bpy.data.images.load(str(Path(__file__).resolve().parents[1]/'art/face/haru-79.png'),check_existing=True)
    if not old.packed_file:old.pack()
    for mat in bpy.data.materials:
        if not mat.node_tree:continue
        if mat.name.startswith(('Hair • ink','Lock','Root')):
            bs=mat.node_tree.nodes.get('Principled BSDF')
            if bs:
                gray=.18 if mat.name.startswith('Lock') else .12
                bs.inputs['Base Color'].default_value=(gray,gray*.996,gray*.967,1)
        for n in mat.node_tree.nodes:
            if n.type=='TEX_IMAGE' and n.image and n.image.name.startswith('haru-38'):
                n.image=old

def clean_lids(face):
    uv=face.data.uv_layers.active.data
    coords=np.empty(len(uv)*2,dtype='f')
    uv.foreach_get('uv',coords)
    x=np.abs(coords[::2]*1254-637)
    y=(1-coords[1::2])*1254
    mask=np.clip((85-abs(x-154))/20,0,1)
    y+=mask*np.where(y<532,-18,15)*np.clip(1-np.abs(y-532)/44,0,1)
    coords[1::2]=1-y/1254
    uv.foreach_set('uv',coords)


def portrait_detail(head,face,cool=False):
    """Finish a camera's copy of Haru without changing the walk asset."""
    from eyelids import margins,cornea
    from studio.geometry import material
    import world as g
    # In grazing light the sculpt's lip groove continues into the cheek.
    # Fade just the groove past the mouth corner on the portrait copy.
    ease=face.shape_key_add(name='Soft lip corners',from_mix=False)
    xyz=np.empty(len(ease.data)*3,dtype='f')
    ease.data.foreach_get('co',xyz)
    u,v,w=xyz.reshape(-1,3).T
    a=np.abs(u)/.000196
    seam=888-3*np.exp(-((a-52)/26)**2)
    blend=np.clip((a-107)/35,0,1)
    curve=np.maximum(0,1-(a/306)**2)**.25
    v-=.00196*np.exp(-(a/126)**2-((530-w/.000196-seam)/4)**2)*curve*blend**2*(3-2*blend)*(v<-.044)
    ease.data.foreach_set('co',xyz)
    ease.value=1
    margins(head,face,19,8)
    cornea(head,False,original=True)
    reflection=material('Window in the eye',(.38,.405,.459),glow=(
        (.28,.45,.72) if cool else (1.26,1.12,.83)))
    for eye in head.children:
        if eye.name.startswith('Gaze'):
            g.parent=eye
            g.oval(reflection,(-.00172,-.0166,-.00037),(.00032,.00013,.00019),n=12)
    g.parent=None
