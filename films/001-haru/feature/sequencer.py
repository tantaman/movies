"""Build a Blender editorial project with individual camera cuts and switchable stems."""
from pathlib import Path
import sys,bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from edit import OUT,shots,clock,words,voices,FPS,QUOTE_START,ANSWER_DELAY
from assemble import chapters
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.name='The Keeping'
s.render.resolution_x=960
s.render.resolution_y=540
s.render.resolution_percentage=100
s.render.fps=FPS
s.frame_end=clock*FPS
s.render.filepath='//editor-preview/frame'
s.view_settings.view_transform='Standard'
s.sync_mode='AUDIO_SYNC'
seq=s.sequence_editor_create()
for k,shot in shots.items():
    start=1+shot['start']*FPS
    strip=seq.strips.new_movie(k,str(OUT/'cut'/(k+'.mp4')),1,start)
    assert strip.frame_duration==shot['d']*FPS,(k,strip.frame_duration)
    if k in chapters:s.timeline_markers.new(chapters[k],frame=start)
for channel,name in enumerate(['master','narration','music','box','ambience'],2):
    strip=seq.strips.new_sound(name,str(OUT/'stems'/(name+'.wav')),channel,1)
    strip.mute=channel>2
    if strip.mute:strip.volume=1.18
for i,t in voices.items():
    s.timeline_markers.new('VO %02d'%(i+1),frame=round(1+t*FPS))
s.timeline_markers.new('Haru predicts red',frame=round(1+QUOTE_START*FPS))
for t,n,c in words:
    if t<shots['crossing']['start']:
        s.timeline_markers.new('Green' if n=='a' else 'Red',frame=round(1+(t+ANSWER_DELAY)*FPS))
    s.timeline_markers.new('Word '+n,frame=round(1+t*FPS))
s.frame_set(1)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.type='SEQUENCE_EDITOR'
        area.spaces.active.view_type='SEQUENCER_PREVIEW'
s.render.image_settings.file_format='PNG'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'The-Keeping.blend'),relative_remap=True)
bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'The-Keeping.blend'))
