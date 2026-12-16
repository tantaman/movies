"""Bring the approved full-body Haru back to the stone for the final morning."""
from math import radians
from mathutils import Vector,Matrix
from camera import *

def return_home():
    with bpy.data.libraries.load(str(OUT.parent/'crossing/Haru-38.blend')) as (src,dst):
        dst.collections=['Haru • 38 • cedar']
    cast=dst.collections[0]
    s.collection.children.link(cast)
    rig=next(o for o in cast.objects if o.type=='ARMATURE')
    s.frame_set(94)
    mats={p.name:p.matrix_basis.copy() for p in rig.pose.bones}
    rig.animation_data_clear()
    for p in rig.pose.bones:p.matrix_basis=mats[p.name]
    for o in cast.objects:
        if o.name.startswith('Cedar • inertia') or (o.parent and o.parent.name.startswith('Cedar • inertia')):
            o.hide_render=True
        if o.type in ('MESH','CURVE') and o.active_material:
            if o.active_material.name.startswith(('Straw binding','Sandal')) and o.type=='CURVE' and o.parent and o.parent.name.startswith('Haru • shoulders'):
                o.hide_render=True
            if o.name.startswith('Face •'):
                o.data.shape_keys.animation_data_clear()
                o.data.shape_keys.key_blocks['Blink'].value=.16
            for mat in o.data.materials:
                if mat.name.startswith(('Root','Lock','Hair • ink')):
                    mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.225,.212,.195,1)
    centre=rig.pose.bones['Pelvis'].head
    place=bpy.data.objects.new('Stand beside the stone',None)
    for o in cast.objects:
        if o.parent is None:o.parent=place
    s.collection.objects.link(place)
    place.rotation_euler.z=radians(-56)
    place.scale=(.97,)*3
    place.location=Vector((.688,-.19,-.82))-place.rotation_euler.to_matrix() @ Vector((centre.x,centre.y,-.82))*.97
    for name,axis,values in [('Head','X',[0,6,8,6]),('Chest','X',[0,1,4,6]),('Forearm.R','X',[0,-8,-14,-24])]:
        p=rig.pose.bones[name]
        for i,value in enumerate(values):
            p.matrix_basis=mats[name] @ Matrix.Rotation(radians(value),4,axis)
            p.keyframe_insert('rotation_quaternion',frame=round(1+i*(end-1)/3))
    s.frame_set(1)
