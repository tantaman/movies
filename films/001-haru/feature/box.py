from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from camera import *
from edit import ANSWER_DELAY
if cfg['light']:
    for col in bpy.data.collections:
        if col.name.startswith(('05','07')): col.hide_render=True
    for name,energy,color in [('Open sky',31,(1,.86,.7)),('Lane',27,(1,.81,.61))]:
        light=s.objects[name].data
        light.energy=energy
        light.color=color
    for word,color in zip('ab',('Green','Red')):
        power=bpy.data.materials[color+' lens'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
        for at,w,_ in cfg['calls']:
            if w==word:
                first=round((at+ANSWER_DELAY)*RATE)+1
                for f,value in [(first-1,0),(first,3.5),(first+5,3.5),(first+6,0)]:
                    power.default_value=value
                    power.keyframe_insert('default_value',frame=f)
views={
 'gift':((-.54,-1.23,.44),(-.38,-1.1,.35),71),
 'lesson':((.29,-.97,.118),(.08,-.88,.128),74),
 'red':((.05,-.71,.138),(.025,-.66,.123),87),
 'knowing':((-.29,-.92,.22),(-.095,-.84,.198),72),
 'argument':((.145,-.795,.102),(-.025,-.735,.11),98),
 'test':((.31,-1.09,.265),(.14,-.96,.21),77),
 'doubt':((-.18,-.78,.16),(-.03,-.66,.108),91),
 'last':((.14,-.95,.13),(.39,-1.35,.33),83)}
p,q,lens=views[key]
dolly(p,q,(0,-.068,.075),lens,9,(0,-.108,.069))
render()
