"""Build a Blender editorial project with individual camera cuts and switchable stems."""
from pathlib import Path
import sys,bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from edit import OUT,shots,clock,words,voices,FPS,QUOTE_START,ANSWER_DELAY,RELEASE
from assemble import chapters,timeline,SIZE
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.name='The Keeping'
s.render.resolution_x,s.render.resolution_y=SIZE
s.render.resolution_percentage=100
s.render.fps=FPS
s.frame_end=clock*FPS
s.render.filepath='//editor-preview/frame'
s.view_settings.view_transform='Standard'
s.sync_mode='AUDIO_SYNC'
seq=s.sequence_editor_create()
if RELEASE:
    seq.channels[1].name='Picture'
for k,shot in timeline.items():
    start=1+shot['start']
    strip=seq.strips.new_movie(k,str(OUT/'cut'/(k+'.mp4')),1,start)
    assert strip.frame_duration==shot['frames'],(k,strip.frame_duration)
    if k in chapters:s.timeline_markers.new(chapters[k],frame=start)
    strip['source_project']='//'+k+'/scene.blend'
stems=['master','narration','music','box','ambience']
if RELEASE:stems.append('foley')
for channel,name in enumerate(stems,2):
    strip=seq.strips.new_sound(name,str(OUT/'stems'/(name+'.wav')),channel,1)
    strip.mute=channel>2
    if strip.mute:strip.volume=1.18
    if RELEASE:
        seq.channels[channel].name='Final mix' if channel==2 else name.title()
        strip.show_waveform=True
for i,t in voices.items():
    s.timeline_markers.new('VO %02d'%(i+1),frame=round(1+t*FPS))
s.timeline_markers.new('Haru predicts red',frame=round(1+QUOTE_START*FPS))
for t,n,c in words:
    if t<shots['crossing']['start']:
        s.timeline_markers.new('Green' if n=='a' else 'Red',frame=round(1+(t+ANSWER_DELAY)*FPS))
    elif RELEASE and t<shots['lane']['start']:
        s.timeline_markers.new('No reply',frame=round(1+(t+ANSWER_DELAY)*FPS))
    s.timeline_markers.new('Word '+n,frame=round(1+t*FPS))
s.frame_set(1)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.type='SEQUENCE_EDITOR'
        area.spaces.active.view_type='SEQUENCER_PREVIEW'
        if RELEASE:
            area.spaces.active.timeline_overlay.show_strip_source=False
            area.spaces.active.show_region_channels=True
            region=next(r for r in area.regions if r.type=='WINDOW')
            with bpy.context.temp_override(area=area,region=region):
                if bpy.ops.sequencer.view_all.poll():bpy.ops.sequencer.view_all()
if RELEASE:
    # Make Render Animation immediately useful for a hand edit. Keep
    # manual renders apart from the verified MP4 and its media.
    s.render.filepath='//exports/The-Keeping-recut-'
    s.render.image_settings.media_type='VIDEO'
    s.render.image_settings.file_format='FFMPEG'
    output=s.render.ffmpeg
    output.format='MPEG4'
    output.codec='H264'
    output.constant_rate_factor='PERC_LOSSLESS'
    output.gopsize=12
    output.audio_codec='AAC'
    output.audio_channels='STEREO'
    output.audio_mixrate=48000
    output.audio_bitrate=256
    guide=bpy.data.texts.new('Read me • The Keeping')
    guide.write("""The Keeping    /    24 fps    /    1920 × 1080

Save a copy of the edit next to the original before making changes.
Each picture strip has a source_project property linking to the packed
3D scene. Its first local frame is 1. Keep the cut and stems folders.

The final mix plays on channel 2. Mute it before enabling channels 3–7.
The individual tracks precede the limiter and the opening and closing fades.
Use Render Animation to export an MP4 with sound to the exports folder.
Manual recuts need their own captions and chapters if timing changes.

The production guide is in films/001-haru/feature/README.md.
The command-line finish process regenerates the original edit.
""")
else:
    s.render.image_settings.file_format='PNG'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'The-Keeping.blend'),relative_remap=True)
bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'The-Keeping.blend'))
