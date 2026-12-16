"""Conform the two age studies to the existing mix without overwriting the film."""
from edit import OUT, shots, RATE, FPS
from assemble import cmd,inspect

study=OUT/'lookdev'
start=shots['guess']['start']
stop=shots['dirt']['start']-1  # Breath before the next line.
duration=stop-start

def compose():
    video=[]
    filters=[]
    for i,key in enumerate(('guess','red','plum')):
        shot=shots[key]
        frames=min(shot['d'],stop-shot['start'])*FPS
        if key=='red':
            video+=['-i',OUT/'cut/red.mp4']
            grade=''
        else:
            video+=['-framerate',RATE,'-start_number',1,'-i',study/key/'f%04d.png']
            grade='scale=960:540:out_color_matrix=bt709,format=yuv420p,vignette=PI/6,'
        filters.append(f'[{i}:v]{grade}fps={FPS},trim=end_frame={frames},setsar=1,setpts=PTS-STARTPTS[v{i}]')
    filters.append(f'[v0][v1][v2]concat=n=3:v=1:a=0,fade=out:st={duration-.4}:d=0.4[pic]')
    dest=study/'Prediction.mp4'
    tmp=study/'Prediction.check.mp4'
    cmd(*video,'-ss',start,'-t',duration,'-i',OUT/'stems/master.wav',
        '-filter_complex',';'.join(filters),'-map','[pic]','-map','3:a',
        '-af',f'afade=t=in:d=0.12,afade=t=out:st={duration-.4}:d=0.4',
        '-c:v','libx264','-crf',15,'-pix_fmt','yuv420p','-color_primaries','bt709',
        '-colorspace','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',tmp)
    v,a=inspect(tmp)['streams']
    assert int(v['nb_frames'])==duration*FPS
    assert float(v['duration'])==float(a['duration'])==duration
    cmd('-i',tmp,'-f','null','-')
    tmp.replace(dest)
    print(dest)

if __name__=='__main__':
    compose()
