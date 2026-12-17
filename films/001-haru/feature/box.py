from pathlib import Path
import sys
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent/'production'),str(here.parents[2])]
from camera import *
from edit import ANSWER_DELAY

def lamp(glass,green):
    """A warm centre, a secondary internal reflection and a dark glass rim.

    Build the pattern in the local space of the curved lens. The environment
    remains reflected in the surface, even while the core is illuminated.
    """
    tree=glass.node_tree
    surface=tree.nodes['Principled BSDF']
    def node(kind,x,y,label):
        n=tree.nodes.new('ShaderNode'+kind)
        n.location=(x,y)
        n.label=label
        return n
    link=tree.links.new
    origin=node('TexCoord',-1590,-260,'Local lens')
    projection=node('VectorMath',-1350,-170,'Face of the glass')
    projection.operation='MULTIPLY'
    projection.inputs[1].default_value=(1,0,1)
    link(origin.outputs['Object'],projection.inputs[0])
    radial=node('VectorMath',-1120,-170,'Distance from wick')
    radial.operation='LENGTH'
    link(projection.outputs[0],radial.inputs[0])
    grain=node('TexNoise',-1350,-530,'Poured glass')
    grain.inputs['Scale'].default_value=12
    grain.inputs['Detail'].default_value=3.4
    link(origin.outputs['Object'],grain.inputs['Vector'])
    offset=node('Math',-1090,-530,'Irregularities')
    offset.operation='MULTIPLY_ADD'
    link(grain.outputs['Fac'],offset.inputs[0])
    offset.inputs[1].default_value=.097
    offset.inputs[2].default_value=-.0485
    radius=node('Math',-860,-170,'Light through glass')
    radius.operation='ADD'
    link(radial.outputs['Value'],radius.inputs[0])
    link(offset.outputs[0],radius.inputs[1])
    diffuser=node('ValToRGB',-615,-170,'Green glass' if green else 'Ruby glass')
    link(radius.outputs[0],diffuser.inputs[0])
    ramp=diffuser.color_ramp
    ramp.interpolation='EASE'
    for i,(radius,ruby,jade) in enumerate([
        (0.,(3.4,1.1,.41),(1.2,3.4,.87)),
        (.22,(1.54,.185,.044),(.169,1.55,.242)),
        (.50,(.87,.029,.005),(.025,.82,.112)),
        (.73,(.33,.006,.002),(.009,.31,.042)),
        (.813,(.52,.017,.005),(.03,.49,.09)),
        (.945,(.114,.001,.0002),(.004,.093,.014)),
        (1.,(.004,0,0),(0,.006,0)),
    ]):
        stop=ramp.elements[i] if i<2 else ramp.elements.new(radius)
        stop.position=radius
        stop.color=(*(jade if green else ruby),1.)
    link(diffuser.outputs[0],surface.inputs['Emission Color'])
    # A small pool of bounce off the inside of the housing gives the
    # adjacent brass and lacquer a readable glint at low sample counts.
    data=bpy.data.lights.new(glass.name+' spill','POINT')
    data.energy=0
    data.color=(.12,1,.32) if green else (1,.061,.027)
    data.shadow_soft_size=.0055
    data.specular_factor=.35
    bulb=bpy.data.objects.new(data.name,data)
    s.collection.objects.link(bulb)
    bulb.location=(-.016 if green else .016,-.121,.065)
    return data

if cfg['light']:
    for col in bpy.data.collections:
        if col.name.startswith(('05','07')): col.hide_render=True
    for name,energy,color in [('Open sky',31,(1,.86,.7)),('Lane',27,(1,.81,.61))]:
        light=s.objects[name].data
        light.energy=energy
        light.color=color
    for word,color in zip('ab',('Green','Red')):
        glass=bpy.data.materials[color+' lens']
        spill=lamp(glass,word=='a') if RELEASE else None
        power=glass.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
        for at,w,_ in cfg['calls']:
            if w==word:
                first=round((at+ANSWER_DELAY)*RATE)+1
                pulse=[(0,2.42),(1,3.5),(5,1.94)] if RELEASE else [(0,3.5),(5,3.5)]
                for offset,value in [(-1,0),*pulse,(6,0)]:
                    f=first+offset
                    power.default_value=value
                    power.keyframe_insert('default_value',frame=f)
                    if spill:
                        spill.energy=.001*value
                        spill.keyframe_insert('energy',frame=f)
views={
 'gift':((-.54,-1.23,.44),(-.38,-1.1,.35),71),
 'lesson':((.29,-.97,.118),(.08,-.88,.128),74),
 'red':((.05,-.71,.138),(.025,-.66,.123),87),
 'knowing':((-.29,-.92,.22),(-.095,-.84,.198),72),
 'argument':((.145,-.795,.102),(-.025,-.735,.11),98),
 'test':((.31,-1.09,.265),(.14,-.96,.21),77),
 'doubt':((-.18,-.78,.16),(-.03,-.66,.108),91),
 'last':((.14,-.95,.13),(.39,-1.35,.33),83)}
if RELEASE and key=='test':
    from breeze import precipitate,drip
    precipitate()
    drip(1.79)
elif RELEASE and key=='doubt':
    from village import fallen_snow
    from breeze import precipitate
    for c in bpy.data.collections:
        if c.name.startswith(('05','06','07')):c.hide_render=True
    fallen_snow()
    precipitate(snow=True,blue=True)
elif RELEASE and key=='last':
    from stages import shoji
    for c in bpy.data.collections:
        if c.name.startswith(('05','07')):c.hide_render=True
    shoji(-.34,1.73,.1,.211,False)
    for name,power,color in [('Open sky',11,(.86,.77,.64)),('Lane',19,(1,.78,.519))]:
        light=s.objects[name].data
        light.color=color
        light.energy=power
p,q,lens=views[key]
dolly(p,q,(0,-.068,.075),lens,9,(0,-.108,.069))
render()
