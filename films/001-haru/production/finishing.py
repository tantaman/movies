"""Additional posing controls for the reusable character, preserving the baked walk."""
import bpy
from mathutils import Vector, Matrix
from math import exp


def controls(rig):
    bones=rig.data.bones
    rest={b.name:b.matrix_local.copy() for b in bones}
    items=[]
    def add(name,parent,a,b,objects):
        items.append((name,parent,a,b,objects))
    for label,tag in [('Grip','.R'),('Free hand','.L')]:
        hand=bpy.data.objects[label]
        # The rest axes of each hand are aligned with the model's local axes.
        parent='Hand'+tag
        origin=rest[parent].translation
        parts=sorted((o for o in hand.children if o.type=='MESH'),key=lambda o:o.name)
        assert len(parts)==25
        for i,finger in enumerate(('Index','Middle','Ring','Little')):
            prev=parent
            for j in range(3):
                k=i*6+j*2+1
                shaft,tip=parts[k:k+2]
                name=finger+str(j+1)+tag
                add(name,prev,origin+shaft.location,origin+tip.location,[shaft,tip])
                prev=name
        thumb=next(o for o in hand.children if o.type=='CURVE')
        pts=thumb.data.splines[0].bezier_points
        add('Thumb'+tag,parent,origin+pts[0].co,origin+pts[-1].co,[thumb])
    for eye in bpy.data.objects['Haru • head'].children:
        if not eye.name.startswith('Gaze'): continue
        tag='.L' if eye.location.x>0 else '.R'
        a=rest['Head'].translation+eye.location
        add('Eye'+tag,'Head',a,a+Vector((0,-.022,0)),[eye])

    bpy.context.view_layer.objects.active=rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    edit=rig.data.edit_bones
    for name,parent,a,b,_ in items:
        bone=edit.new(name)
        bone.head=a
        bone.tail=b
        bone.parent=edit[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.context.view_layer.update()
    for name,parent,a,b,objects in items:
        for o in objects:
            world=o.matrix_world.copy()
            o.parent=rig
            o.parent_type='BONE'
            o.parent_bone=name
            bone=rig.pose.bones[name]
            tail=rig.matrix_world @ bone.matrix @ Matrix.Translation((0,bone.length,0))
            o.matrix_parent_inverse=tail.inverted() @ world @ o.matrix_basis.inverted()
    for group,prefixes in [('Fingers',('Index','Middle','Ring','Little','Thumb')),
                           ('Gaze',('Eye',)),('Carry',('Load',))]:
        col=rig.data.collections.new(group)
        for bone in bones:
            if bone.name.startswith(prefixes):
                for previous in list(bone.collections):
                    previous.unassign(bone)
                col.assign(bone)
    bpy.context.view_layer.update()


def expression():
    """Small local deformations on the portrait mesh in metres."""
    face=bpy.data.objects['Face • forehead to mandible']
    keys=[face.shape_key_add(name=name,from_mix=False)
          for name in ('Brow lift','Brow pinch','Mouth corners','Lip press')]
    for key in keys:
        key.slider_min=-.5
        key.value=0
    for i,v in enumerate(face.data.vertices):
        x,y,z=v.co
        if y>-.046 or abs(x)>.06: continue
        if .005<z<.056:
            w=exp(-((abs(x)-.029)/.021)**2-((z-.019)/.012)**2)
            w*=min(1,(z-.005)/.008)
            keys[0].data[i].co.z+=.0038*w
            w*=exp(-((abs(x)-.014)/.015)**2)
            keys[1].data[i].co.x-=.0023*w*(1 if x>0 else -1)
            keys[1].data[i].co.z-=.002*w
        if -.099<z<-.045:
            d=z+.070
            w=exp(-((abs(x)-.023)/.012)**2-(d/.013)**2)
            keys[2].data[i].co.z+=.0033*w
            keys[2].data[i].co.x+=.0016*w*(1 if x>0 else -1)
            w=exp(-(x/.021)**2-(d/.008)**2)
            keys[3].data[i].co.z-=.38*d*w
            keys[3].data[i].co.y+=.0011*w
