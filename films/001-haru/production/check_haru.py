"""Test the evaluated pose in either full-body .blend, including attachment transforms."""
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from crossing_motion import phase, foot, SOLE, TOE, HEEL, LEG

s=bpy.context.scene
script=json.loads((here.parent/'edit/crossing.json').read_text())
rig=s.objects['Haru • walk rig']
bones=rig.pose.bones
assert len(bones) in (21,49)
assert s.frame_end==script['shots'][0]['count']
errors=[]
def check(label,error):
    if abs(error)>.00005:
        raise ValueError((s.frame_current,label,error))
    errors.append(abs(error))

for f in range(1,s.frame_end+1):
    s.frame_set(f)
    t=phase(f,script['steps'])
    for side,tag in [(-1,'.R'),(1,'.L')]:
        boot=s.objects['Foot plant '+str(side)]
        thigh,shin,ankle=[bones[name+tag] for name in ['Thigh','Shin','Foot']]
        arm,forearm,hand=[bones[name+tag] for name in ['UpperArm','Forearm','Hand']]
        for parent,child,length in [(thigh,shin,LEG),(shin,ankle,LEG),
                                    (arm,forearm,.294),(forearm,hand,.257)]:
            check(parent.name,(parent.tail-child.head).length)
            check(child.name,(parent.head-child.head).length-length)
        location,pitch,_=foot(side,t)
        check('ankle',(boot.matrix_world.translation-ankle.head).length)
        check('boot',(boot.matrix_world.translation-Vector(location)-Vector((0,0,-.82))).length)
        for y in (HEEL,TOE):
            sole=boot.matrix_world @ Vector((0,y,-SOLE))
            if sole.z<-.82005:
                raise ValueError(('ground intersection',f,sole.z))
            if side==(1 if int(t)%2==0 else -1) and y==(TOE if pitch>0 else HEEL):
                check('contact',sole.z+.82)
print('Haru:',len(errors),'measurements. Maximum deviation %.4f mm'%(max(errors)*1000))

if len(bones)==49:
    assert all(im.packed_file for im in bpy.data.images if im.source=='FILE')
    for name in ['Eye.L','Index1.R','Thumb.L']:
        bone=bones[name]
        children=[o for o in rig.children if o.parent_bone==name]
        assert children
        before=children[0].matrix_world.copy()
        original=bone.matrix_basis.copy()
        from mathutils import Matrix
        bone.matrix_basis=original @ Matrix.Rotation(.2,4,'X')
        bpy.context.view_layer.update()
        assert before!=children[0].matrix_world, name
        bone.matrix_basis=original
        bpy.context.view_layer.update()
    print('Packed images and hand and eye controls verified')
