"""Check each lamp and the absence of a reply, in decoded picture space."""
import subprocess
import sys
import numpy as np
from edit import shots, OUT, FPS, ANSWER_DELAY, RELEASE

def measure(name,shot,master=None):
    source=master or (OUT/'cut'/(name+'.mp4'))
    seek=['-ss',str(shot['start']),'-t',str(shot['d'])] if master else []
    raw=subprocess.check_output(['ffmpeg','-v','error','-xerror',*seek,'-i',str(source),
        '-vf','scale=960:540:flags=lanczos,crop=360:200:300:170,scale=180:100',
        '-pix_fmt','rgb24','-f','rawvideo','-'])
    rgb=np.frombuffer(raw,dtype='uint8').reshape(-1,100,180,3).astype('i')
    assert len(rgb)==shot['d']*FPS,name
    r,g,b=rgb.transpose(3,0,1,2)
    results={}
    for word,count in [('a',((g>195)&(g-r>16)).sum((1,2))),('b',((r>208)&(r-g>26)).sum((1,2)))]:
        expected=np.zeros(len(r),bool)
        for t,w,_ in shot['calls']:
            if w==word and shot['light']:
                start=round((t+ANSWER_DELAY)*FPS)
                expected[start:start+12]=True
        mismatch=np.flatnonzero((count>100)!=expected)
        if len(mismatch):
            raise ValueError((name,word,'unexpected exposure at frame',(mismatch+1).tolist()))
        results['green' if word=='a' else 'red']=int(expected.sum())
    return results

def verify(master=None,names=()):
    cameras={key:entry for key,entry in shots.items() if entry['kind']=='box'}
    if RELEASE:
        # The first missing reply happens while the camera is still pushing
        # towards the panel. Check the entire three seconds of this move.
        from plan import segments
        entry=segments['approach']
        cameras['approach']=dict(start=entry['start']/FPS,d=entry['frames']/FPS,
                                 calls=[],light=False)
    if set(names)-set(cameras):raise ValueError('Unknown panel shot')
    return {key:measure(key,entry,master) for key,entry in cameras.items()
            if not names or key in names}

if __name__=='__main__':
    for key,counts in verify(names=sys.argv[1:]).items():
        print(key,counts)
