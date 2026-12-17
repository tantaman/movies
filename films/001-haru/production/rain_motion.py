"""A short 3D camera test using the saved Cycles set. Run inside Blender."""
from pathlib import Path
import sys
from mathutils import Vector
import bpy

scene=bpy.context.scene
out=Path(bpy.data.filepath).parent
assert scene.camera.name=='insert'
scene.frame_end=72
scene.render.resolution_percentage=50
scene.render.use_persistent_data=True
scene.cycles.samples=6
scene.render.filepath='//move/'
scene.cycles.use_animated_seed=False
camera=scene.camera.copy()
camera.data=scene.camera.data.copy()
scene.collection.objects.link(camera)
camera.name='Approach'
scene.camera=camera
# Ease toward the unlit panel. Keep focus on the front as the angle changes.
for frame, pos, target in [(1,(-.351,-1.19,.453),(-.009,0,.067)),
                           (72,(-.128,-.946,.282),(-.002,-.03,.075))]:
    camera.location=pos
    camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.dof.focus_distance=(Vector(pos)-Vector((0,-.089,.084))).length
    camera.keyframe_insert('location',frame=frame)
    camera.keyframe_insert('rotation_euler',frame=frame)
    camera.data.dof.keyframe_insert('focus_distance',frame=frame)
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'approach.blend'))
if 'source-only' not in sys.argv:
    bpy.ops.render.render(animation=True)
