"""Blender background entry point. Save an editable timeline and sample distinct states."""
import json
from pathlib import Path
import runpy
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from studio.run import timeline, exposures
from studio.geometry import aim

spec, output, action = sys.argv[sys.argv.index('--')+1:]
folder = Path(output)
spec = Path(spec)
shot = json.loads(spec.read_text())
states = timeline(shot)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = shot['samples']
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 5
scene.render.resolution_x, scene.render.resolution_y = shot['size']
scene.render.resolution_percentage = 100
scene.render.fps = shot['fps']
scene.frame_end = len(states)
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.view_settings.view_transform = 'AgX'
scene.render.filepath = str(folder/'frames'/'frame_')
lamps = runpy.run_path(str(spec.parent/shot['scene']))['build'](scene)
plates = exposures(shot)
base = scene.camera
for cut in shot.get('cuts', []):
    camera = base.copy()
    camera.data = base.data.copy()
    scene.collection.objects.link(camera)
    camera.name = cut['name']
    camera.location = cut['position']
    aim(camera, cut['target'])
    camera.data.lens = cut['lens']
    camera.data.dof.aperture_fstop = cut['stop']
    if 'focus' in cut:
        focus = bpy.data.objects[cut['focus']].location
        camera.data.dof.focus_distance = (camera.location - focus).length
    marker = scene.timeline_markers.new(camera.name, frame=cut['frame'])
    marker.camera = camera

for frame, state in enumerate(states, 1):
    if frame == 1 or states[frame-2] != state:
        for name, socket in lamps.items():
            if frame > 1:
                socket.keyframe_insert('default_value', frame=frame-1)
            socket.default_value = 3.0 if state == name else 0.0
            socket.keyframe_insert('default_value', frame=frame)
for cue in shot['cues']:
    scene.timeline_markers.new(cue['word'], frame=cue['frame'])
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(folder/(spec.stem+'.blend')))
if action != 'scene':
    for state in dict.fromkeys(plates):
        scene.frame_set(plates.index(state)+1)
        scene.render.filepath = str(folder/(state+'.png'))
        bpy.ops.render.render(write_still=True)
