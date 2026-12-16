from edit import ANSWER_DELAY
"""Measure the actual lamp exposures after encode in the centre of the photograph."""
from edit import shots,OUT,FPS
import subprocess
import numpy as np
for name,shot in shots.items():
    if shot['kind']!='box':continue
    path=OUT/'cut'/(name+'.mp4')
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-vf',
         'crop=360:200:300:170,scale=180:100','-pix_fmt','rgb24','-f','rawvideo','-'])
    rgb=np.frombuffer(raw,dtype='uint8').reshape(-1,100,180,3).astype('i')
    r,g,b=rgb.transpose(3,0,1,2)
    for word,count in [('a',((g>195)&(g-r>16)).sum((1,2))),('b',((r>208)&(r-g>26)).sum((1,2)))]:
        expected=np.zeros(len(r),bool)
        for t,w,_ in shot['calls']:
            if w==word and shot['light']:
                start=round((t+ANSWER_DELAY)*FPS)
                expected[start:start+12]=True
        print(name,word,count[expected].min() if expected.any() else '-',count[~expected].max())
        assert np.array_equal(count>100,expected), (name,word,'unexpected light')
