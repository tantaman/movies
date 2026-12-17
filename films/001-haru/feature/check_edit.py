"""Open the published edit in Blender and validate its media and strip timing."""
from pathlib import Path
import json
import sys
import tempfile
import wave
import bpy
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from edit import OUT,SIZE,FPS,clock,words,shots,QUOTE_START,ANSWER_DELAY
from assemble import chapters,timeline,inspect
from verify import decode,sha256

scene=bpy.context.scene
assert (scene.render.resolution_x,scene.render.resolution_y)==SIZE
assert (scene.frame_start,scene.frame_end,scene.render.fps)==(1,clock*FPS,FPS)
assert scene.render.fps_base==1.0 and scene.render.resolution_percentage==100
assert scene.render.filepath=='//exports/The-Keeping-recut-'
assert scene.render.image_settings.media_type=='VIDEO'
encoding=scene.render.ffmpeg
assert (encoding.format,encoding.codec,encoding.audio_codec)==('MPEG4','H264','AAC')
assert (encoding.audio_channels,encoding.audio_mixrate)==('STEREO',48000)
editor=scene.sequence_editor
films={strip.name:strip for strip in editor.strips if strip.type=='MOVIE'}
sound={strip.name:strip for strip in editor.strips if strip.type=='SOUND'}
assert len(editor.strips)==len(timeline)+6
assert set(films)==set(timeline)
assert set(sound)=={'master','narration','box','music','ambience','foley'}

def link(name,uri):
    file=Path(bpy.path.abspath(uri)).resolve()
    assert uri.startswith('//') and file.is_file(),(name,uri,file)
    return file

for key,item in timeline.items():
    cut=films[key]
    assert cut.channel==1 and not cut.mute
    assert (cut.frame_final_start,cut.frame_final_end)==(item['start']+1,item['start']+1+item['frames']),key
    assert link(key,cut.filepath)==(OUT/'cut'/(key+'.mp4')).resolve()
    assert link(key,cut['source_project'])==(OUT/key/'scene.blend').resolve()
for key,strip in sound.items():
    assert strip.mute==(key!='master')
    assert strip.show_waveform
    assert editor.channels[strip.channel].name==('Final mix' if key=='master' else key.title())
    assert strip.frame_final_start==1 and strip.frame_final_end==scene.frame_end+1,(key,strip.frame_final_end)
    assert link(key,strip.sound.filepath)==(OUT/'stems'/(key+'.wav')).resolve()
marks={(m.name,m.frame) for m in scene.timeline_markers}
for key,label in chapters.items():
    if key in timeline:assert (label,timeline[key]['start']+1) in marks
for t,n,c in words:
    assert ('Word '+n,round(1+t*FPS)) in marks
    if t<shots['crossing']['start']:
        assert ('Green' if n=='a' else 'Red',round(1+(t+ANSWER_DELAY)*FPS)) in marks
    elif t<shots['lane']['start']:
        assert ('No reply',round(1+(t+ANSWER_DELAY)*FPS)) in marks
assert ('Haru predicts red',round(1+QUOTE_START*FPS)) in marks

def recut_check(folder):
    """Exercise Render Animation from the saved timeline, including sound."""
    split=timeline['red']['start']
    start=split-3*FPS
    end=split+2*FPS
    scene.frame_start=start+1
    scene.frame_end=end
    scene.render.filepath=str(folder/'recut-')
    bpy.ops.render.render(animation=True)
    movie,=folder.glob('*.mp4')
    video,audio=inspect(movie)['streams'][:2]
    assert (video['width'],video['height'],video['codec_name'])==(*SIZE,'h264')
    assert int(video['nb_frames'])==end-start
    assert (audio['codec_name'],int(audio['sample_rate']),audio['channels'])==('aac',48000,2)
    def rgb(clip):
        data=decode(clip,'-map','0:v:0','-vf','scale=160:90:flags=area,format=rgb24','-f','rawvideo')
        return np.frombuffer(data,'u1').reshape(-1,90,160,3).astype('i2')
    expected=np.concatenate([rgb(OUT/'cut/guess.mp4')[-3*FPS:],rgb(OUT/'cut/red.mp4')[:2*FPS]])
    error=float(abs(expected-rgb(movie)).mean(axis=(1,2,3)).max())
    assert error<2,('Sequencer picture error',error)
    with wave.open(str(OUT/'stems/master.wav'),'rb') as music:
        music.setpos(start*48000//FPS)
        pcm=np.frombuffer(music.readframes((end-start)*48000//FPS),'<i2')
    actual=np.frombuffer(decode(movie,'-map','0:a:0','-f','s16le'),'<i2')
    assert 0<=len(actual)-len(pcm)<2048
    score=float(np.corrcoef(actual[:len(pcm)],pcm)[0,1])
    assert score>.99,('Sequencer sound error',score)
    return dict(sha256=sha256(OUT/'The-Keeping.blend'),clips=len(films),audio_tracks=len(sound),
                markers=len(marks),in_frame=start+1,out_frame=end,frames=end-start,
                worst_mean_rgb_error=round(error,4),audio_correlation=round(score,6))

# The image is decoded through the saved Blender edit. Keeping a proof
# also makes a missing movie decoder apparent even when file paths work.
(OUT/'preview').mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as temp:
    check=recut_check(Path(temp))
scene.frame_start=1
scene.frame_end=clock*FPS
scene.frame_set(timeline['red']['start']+FPS+3)
scene.render.image_settings.media_type='IMAGE'
scene.render.image_settings.file_format='PNG'
scene.render.filepath=str(OUT/'preview'/'editor.png')
bpy.ops.render.render(write_still=True)
(OUT/'preview/edit.json').write_text(json.dumps(check,indent=2)+'\n')
print('Blender edit checked:',len(films),'cuts,',len(sound),'audio strips,',len(marks),'markers')
