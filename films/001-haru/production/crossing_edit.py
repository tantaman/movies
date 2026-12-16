"""Editable Blender sequencer project with one strip per camera and sound stem."""
import bpy
import json
from pathlib import Path

film=Path(__file__).resolve().parents[1]
renders=film.parents[1]/'renders'/film.name
out=renders/'crossing'
script=json.loads((film/'edit/crossing.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.name='Crossing • dusk'
s.render.fps=script['fps']
s.render.resolution_x,s.render.resolution_y=960,540
s.render.resolution_percentage=100
s.frame_end=script['frames']
s.view_settings.view_transform='Standard'
s.render.filepath='//preview/'
seq=s.sequence_editor_create()
for cut in script['shots']:
    first=renders/(cut['path']%1)
    strip=seq.strips.new_image(cut['name'],str(first),1,cut['start'])
    for n in range(2,cut['count']+1):
        strip.elements.append(Path(cut['path']%n).name)
    strip.frame_final_duration=cut['count']
    s.timeline_markers.new(cut['name'],frame=cut['start'])
for channel,name in enumerate(['words','steps','weather'],2):
    audio=seq.strips.new_sound(name,str(out/(name+'.wav')),channel,1)
    audio.volume=10**(5/20)
for cue in script['cues']:
    s.timeline_markers.new('Word '+cue['word'],frame=cue['frame'])
    s.timeline_markers.new('No light',frame=cue['frame']+script['delay'])
s.sync_mode='AUDIO_SYNC'
s.frame_set(1)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.type='SEQUENCE_EDITOR'
        area.spaces.active.view_type='SEQUENCER_PREVIEW'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'crossing.blend'))
bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'crossing.blend'))
