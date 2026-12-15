"""Dimensions in metres, front faces -Y, base at the origin."""
from studio.geometry import block, disc, material


def build():
    lacquer = material('Ox-blood lacquer', (.086,.014,.007), .31, texture=7, coat=.48)
    brass = material('Smoked brass', (.42,.225,.07), .38, .85, 32)
    black = material('Blackened bronze', (.028,.022,.016), .35,.65,25)
    block('Foot', (0,0,.007), (.303,.193,.014), black, .004)
    block('Coffer', (0,0,.068), (.32,.21,.114), lacquer,.008)
    block('Lid seam', (0,0,.125), (.315,.205,.003), black,.001)
    block('Lacquer lid', (0,0,.141), (.324,.214,.03), lacquer,.007)
    for z, w, d in [(.019,.3204,.2104),(.132,.3244,.2144),(.135,.3244,.2144)]:
        block('Inlaid wire', (0,0,z), (w,d,.001), brass,.0004)
    block('Escutcheon', (0,-.105,.073), (.113,.004,.048), brass,.002)
    block('Enamel', (0,-.107,.073), (.109,.002,.044), black,.001)
    lamps = {}
    for x, key, color in [(-.024,'green',(.035,1,.29)),(.024,'red',(1,.032,.009))]:
        disc('Bezel', (x,-.109,.073), .013,.004,brass)
        disc('Seat', (x,-.111,.073), .0108,.002,black)
        glass = material(key, (.011,.009,.007), .2, coat=.7, glow=color)
        disc(key, (x,-.112,.073), .009,.003,glass)
        lamps[key] = glass.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength']
        for z in (.058,.088):
            disc('Pin', (2*x,-.108,z), .0015,.001,brass)
    return lamps
