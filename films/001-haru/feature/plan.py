"""Map editorial beats to Blender builders and required scene files."""
from edit import OUT, shots, FPS
from pathlib import Path
import sys
crossing = {'walk': ('crossing/walk_v2.blend',108), 'approach': ('rain/approach.blend',72),
            'reaction': ('crossing/reaction.blend',108)}
groups = {
    'family':'monk council ears guess plum sister road marriage scholar pass child son home',
    'touch':'giving fruit memory hand hands',
    'valley':'mountains paddy ridge clouds',
    'square':'winter rain lane empty frost stopped old shadow',
    'household':'porch arrival crowd together veranda',
    'inserts':'dirt broom book water sweep wind tea',
    'crossing_release':' '.join(crossing),
}
builders = {key:group for group,names in groups.items() for key in names.split()}
for key, config in shots.items():
    if config['kind'] in ('card','portrait','box'):
        builders[key]=config['kind']
sources={'portrait':'face/haru.blend','box':'rain/rain.blend'}
divisions={
    'crossing': [(k, count) for k, (_,count) in crossing.items()],
    'plum': [('plum',60), ('giving',60)],
    'road': [('sister',54), ('road',90)],
}
segments={}
for key, config in shots.items():
    start=config['start']*FPS
    for name, frames in divisions.get(key, [(key,config['d']*FPS)]):
        segments[name]=dict(start=start,frames=frames,beat=key,kind=builders[name])
        start+=frames
    assert start==(config['start']+config['d'])*FPS
takes={k:s['frames'] for k,s in segments.items()}
assert set(takes)==set(builders)
assert sum(takes.values())==sum(v['d']*FPS for v in shots.values())
def lookup(name):
    builder=builders[name]
    asset=crossing[name][0] if name in crossing else sources.get(builder)
    return builder, (str(OUT.parent/asset) if asset else '--factory-startup')
if __name__=='__main__':
    if len(sys.argv)==1:
        print(*takes)
    else:
        print(*lookup(sys.argv[1]),sep='\n')
