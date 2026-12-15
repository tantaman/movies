"""Cycles photography for the cut. Run from a saved rain or portrait scene."""
from pathlib import Path
import bpy
from mathutils import Vector
from math import radians

s=bpy.context.scene
out=Path(__file__).resolve().parents[3]/'renders/001-haru/master/plates'
out.mkdir(exist_ok=True,parents=True)
s.render.resolution_percentage=100
s.render.resolution_x=1280
s.render.resolution_y=720
s.render.use_persistent_data=True
s.cycles.samples=14
s.cycles.use_animated_seed=False

def photo(name):
    s.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)

if s.camera.name=='insert':
    for collection in bpy.data.collections:
        if collection.name.startswith(('05','06','07')):
            collection.hide_render=True
    key=bpy.data.objects['Open sky']
    key.data.energy=29
    key.data.color=(1,.86,.67)
    bpy.data.objects['Lane'].data.energy=24
    bpy.data.objects['Lane'].data.color=(1,.87,.67)
    for name,loc,look,lens in [
        ('gift',(-.57,-1.1,.38),(0,-.03,.075),71),
        ('child',(.21,-.94,.106),(-.026,-.095,.069),76),
        ('proof',(-.026,-.691,.147),(0,-.104,.069),92)]:
        c=s.camera
        c.location=loc
        c.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
        c.data.dof.focus_distance=(Vector(loc)-Vector(look)).length
        c.data.lens=lens
        for state in ('dark','green','red'):
            for color in ('Green','Red'):
                bs=bpy.data.materials[color+' lens'].node_tree.nodes['Principled BSDF']
                bs.inputs['Emission Strength'].default_value=3.5 if state==color.lower() else 0
            photo(name+'-'+state)
elif s.camera.name=='dusk':
    # Hold the bundle steady as Haru looks down. Let his eyes lead the head by a few frames.
    head=bpy.data.objects['Haru • head']
    cam=s.camera
    s.render.resolution_x=960
    s.render.resolution_y=540
    s.cycles.samples=5
    s.frame_end=84
    for f,tilt,yaw in [(1,6,6),(13,6,6),(33,14,0),(50,14.7,-1),(84,13.8,-1)]:
        head.rotation_euler=(radians(tilt),0,radians(yaw))
        head.keyframe_insert('rotation_euler',frame=f)
    for eye in [o for o in s.objects if o.name.startswith('Gaze')]:
        for f,tilt,yaw in [(1,-1,2),(8,-1,2),(14,2,-2),(32,0,0),(84,0,0)]:
            eye.rotation_euler=(radians(tilt),0,radians(yaw))
            eye.keyframe_insert('rotation_euler',frame=f)
    for f,pos in [(1,(.458,-.749,.049)),(84,(.437,-.69,.071))]:
        cam.location=pos
        cam.rotation_euler=(Vector((-.045,-.048,-.025))-Vector(pos)).to_track_quat('-Z','Y').to_euler()
        cam.data.dof.focus_distance=(Vector(pos)-Vector((.031,-.085,-.021))).length
        cam.keyframe_insert('location',frame=f)
        cam.keyframe_insert('rotation_euler',frame=f)
        cam.data.dof.keyframe_insert('focus_distance',frame=f)
    s.render.filepath=str(out/'look/')
    s.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(out.parent/'look.blend'))
    bpy.ops.render.render(animation=True)
else:
    raise ValueError('Expected rain.blend or haru.blend')
