"""Depth layered particles projected into a light-only pass for the still sequences."""
import numpy as np
import subprocess
from timeline import OUT, FPS

for mode,count in [('snow',460),('rain',310),('air',62)]:
    rng=np.random.default_rng(925+count)
    x,y,z=rng.random((3,count))
    depth=.22+z**2*1.35
    sizes=(1.65 if mode=='snow' else 1.1)*depth
    fade=rng.uniform(.28,1,count)
    vx,vy={'snow':(20,83),'air':(46,11),'rain':(-63,620)}[mode]
    radius=4 if mode!='rain' else 1
    dx,dy=np.meshgrid(np.arange(-radius,radius+1),np.arange(-10 if mode=='rain' else -radius, radius+1))
    dx,dy=dx.ravel(),dy.ravel()
    with subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','gray',
        '-video_size','1280x720','-framerate','24','-i','-','-c:v','ffv1',str(OUT/(mode+'.mkv'))],stdin=subprocess.PIPE) as pipe:
        for frame in range(10*FPS):
            t=frame/FPS
            image=np.zeros((720,1280),dtype=np.uint8)
            u=(x*1280+depth*(vx*t+(11 if mode!='rain' else 0)*np.sin(2*t+y*25)))%1280
            v=(y*720+depth*(vy*t+3*np.sin(t+x*37)))%720
            px=u[:,None].astype(int)+dx
            py=v[:,None].astype(int)+dy
            if mode=='rain':
                k=18*np.exp(-((px-u[:,None]+.12*dy)**2/.49+(dy+4)**2/32))
            else:
                k=(141 if mode=='snow' else 76)*np.exp(-((px-u[:,None])**2+(py-v[:,None])**2)/sizes[:,None]**2)
            k*= (fade*(.67+.32*np.sin(3*t+x*27)))[:,None]
            np.maximum.at(image,(py%720,px%1280),k.astype(np.uint8))
            pipe.stdin.write(image.tobytes())
        pipe.stdin.close()
        if pipe.wait(): raise SystemExit('Atmosphere pass failed')
