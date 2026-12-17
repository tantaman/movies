"""Publish the character as an appendable collection and light a six-view model sheet."""
from pathlib import Path
from math import tau, sin, cos
import bpy
from mathutils import Vector

import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from finishing import controls, expression

s=bpy.context.scene
out=Path(bpy.data.filepath).parent
rig=s.objects['Haru • walk rig']
controls(rig)
expression()
action=rig.animation_data.action
action.use_fake_user=True
character=bpy.data.collections.new('Haru • 38 • cedar')
s.collection.children.link(character)
character.asset_mark()
character.asset_data.description='Adult Haru in work clothes with a tied bundle of cedar. Metres. 24 fps.'
attached=set(rig.children_recursive)|{rig}
for o in list(s.objects):
    if any(m.type=='ARMATURE' and m.object==rig for m in o.modifiers):
        attached.add(o)
for o in attached:
    for col in list(o.users_collection):
        col.objects.unlink(o)
    character.objects.link(o)
for o in list(s.objects):
    if o not in attached and o.type=='MESH' and o.active_material.name!='Studio floor':
        raise RuntimeError('Unattached mesh: '+o.name)
for name,frame in [('Heel',1),('Passing',8),('Call',62),('Turn',69),('Settle',90)]:
    s.timeline_markers.new(name,frame=frame)
s.frame_set(94)
p=rig.pose.bones['Pelvis'].head
character.instance_offset=(p.x,p.y,-.82)
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True)
bpy.context.view_layer.objects.active=rig
s.render.filepath='//model-preview/frame'
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA'
        area.spaces.active.overlay.show_overlays=False
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Haru-38.blend'))
# Temporary review setup. The saved file keeps the animated camera.
cam=s.camera
cam.animation_data_clear()
cam.data.type='ORTHO'
cam.data.ortho_scale=2.06
s.render.resolution_x=480
s.render.resolution_y=640
for o in s.objects:
    if o.type=='MESH' and o.active_material and o.active_material.name=='Studio floor' and o.location.x>4:
        o.hide_render=True
for i in range(6):
    if 'source-only' in sys.argv:break
    a=-i*tau/6
    target=Vector((p.x,p.y,.027))
    cam.location=target+Vector((3*sin(a),-3*cos(a),.22))
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=str(out/('view%d.png'%i))
    bpy.ops.render.render(write_still=True)
