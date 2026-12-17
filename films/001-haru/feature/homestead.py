"""Weathered farmhouses and traces of the morning fires seen across the paddies."""
from math import sin, cos
from random import Random
import world as g
from studio.geometry import material
from detail import Surface


def thatch(grade):
    s=Surface('Reed and lichen',rough=.91)
    ash=(.056+grade*.017,.041+grade*.013,.028+grade*.008)
    grain=s.noise(7,5,.71)
    flecks=s.noise(61,2)
    damp=s.ramp(s.noise(.76,5,.66),(.24,.87),(.519,.1),(.6,0))
    stain=s.ramp(s.noise(2.1,5,.65),(.377,.82),(.5,.28),(.59,0))
    bright=s.ramp(grain,(.29,tuple(.38*v for v in ash)),(.691,tuple(2*v for v in ash)))
    dry=s.mix(stain,bright,(.041,.022,.011,1))
    s.set('Base Color',s.mix(damp,dry,(.039,.051,.021,1)))
    s.bump(s.mix(.4,flecks,grain),.019)
    return s.finish()


def screens():
    return [material('Paper in shade',(.257,.211,.135),glow=(f,.43*f,.131*f))
            for f in (.012,.042,.091,.133,.204)]


def yard(x,roof,bark,reed):
    """Details are placed inside the individual house's local coordinates."""
    U=Random(344+x).uniform
    pale=material('Split wood',(.226,.132,.063),.87,texture=9)
    shed=material('Old board',(.074,.051,.029),.79,texture=5)
    # A thin ceiling closes the gaps under the hanging reed ends.
    g.cube(bark,(0,0,2.65),(9.63,7.31,.31))
    for side in (-1,1):
        for j in range(11):
            xx=-4.55+.91*j
            g.rod(bark,(xx,side*3.69,2.42),(xx,side*2.45,2.87),.069,.104)
        g.rod(reed,(-4.89,3.69*side,2.447),(4.89,3.69*side,2.447),.067)
        for j in range(10):
            g.cube(bark,(3.92*side,-2.23+j*.49,1.41),(.19,.135,2.3))
    # Ridge cap with slightly tipped ends. Some of the ties have slackened.
    for j in range(9):
        x0=j*.69-2.79
        g.rod(roof,(x0,-.355,6.49),(x0,.366,6.74),.066)
        if x in (-9,-21,3):
            g.rod(shed,(x0,-.381,6.4),(x0,.337,6.99+U(-.08,.09)),.061,.043)
            g.rod(shed,(x0,.351,6.45),(x0,-.307,6.99+U(-.08,.09)),.074,.049)
    for side in (-1,1):
        g.rod(reed,(side*2.71,0,6.709),(side*3.279,0,6.823),.121,.151)
    # A short bank of cut logs, a wash tub and a few steps up to the boards.
    edge=-3.43 if x>4 else 3.42
    for j in range(6):
        for k in range(9-j):
            u=edge+(k+.5*j-4)*.143
            h=.687+j*.121+U(-.009,.009)
            y=U(-3.56,-3.44)
            g.rod(shed,(u,-2.82,h),(u,y,h),.084,.074,n=7)
            g.rod(pale,(u,y,h),(u,y-.011,h),.068,U(.044,.068),n=8)
    g.lathe(shed,(-edge,-3.328,.604),[(0,.212,.212),(.342,.243,.243),(.342,.213,.213),(.041,.195,.195)])
    for j in range(3):
        g.cube(shed,(.79,-3.702-.24*j,.438-.173*j),(1.51,.321,.171),.016)
    # Rolled bamboo blinds, at different heights over the shaded bays.
    for i in ({-9:[1,2,7],16:[2,5,6,8],3:[2,3]}.get(x,[2])):
        u=i*.88-3.52
        depth=U(.26,1.44)
        for j in range(int(depth/.068)):
            g.cube(reed,(u,-2.833,2.394-j*.068),(.84,.038,.052))
        g.rod(pale,(u-.44,-2.841,2.423-depth),(u+.44,-2.841,2.423-depth),.043)
        for v in (-.32,.32):
            g.rod(roof,(u+v,-2.859,2.452),(u+v,-2.859,2.421-depth),.012)
    # Drying poles, cloth and a patched net. Their silhouettes help set scale.
    if x not in (-9,3,16):return
    origin={-9:(-2.,-4.7),3:(.3,-5.1),16:(-1.54,-4.88)}[x]
    g.rod(pale,(origin[0]-1.7,origin[1],2.18),(origin[0]+1.7,origin[1],2.14),.035)
    for sign in (-1,1):
        for side in (-1,1):
            v=origin[0]+sign*1.45
            g.rod(bark,(v,origin[1]+side*.49,.02),(v,origin[1]-side*.056,2.266),.056,.034)
    from breeze import flex
    fabrics=[(.127,.125,.097),(.078,.097,.123),(.306,.223,.142)]
    for i in range(3 if x<0 else 2):
        c=fabrics[(i+abs(x))%3]
        fabric=material('Cloth drying',c,.8,glow=tuple(.12*v for v in c))
        drop=U(.61,1.25)
        u0=origin[0]+.799*i-1.168
        verts=[]; faces=[]
        for row in range(16):
            t=row/15
            for col in range(18):
                u=col/17
                p=u0+.69*u
                offset=.02*cos(u*12+t)+.039*sin(21*u-t)+.053*t*t
                v=origin[1]-.06+offset
                z=2.164-t*drop+.014*sin(u*13+t)
                if row and col:
                    n=len(verts)
                    faces.append((n-19,n-18,n,n-1))
                verts.append((p,v,z))
        cloth=g.form(fabric,verts,faces,smooth=True)
        flex(cloth,.091,2.17,-drop,27.8+i,2.01)


def fire(position,extent,strength,phase):
    """Animate hearth smoke inside a 3D volume above the thatch."""
    from camera import end
    s=Surface('Hearth smoke')
    move=s.make('VectorMath')
    move.operation='ADD'
    uv=s.make('TexCoord').outputs['Generated']
    s.connect(move,0,uv)
    for f,t in [(1,0),(end,1)]:
        move.inputs[1].default_value=(phase-.49*t,.13*t,-.77*t)
        move.inputs[1].keyframe_insert('default_value',frame=f)
    advected=s.vector('MULTIPLY',move.outputs[0],(1,.67,1.36))
    curl=s.noise(3.3,5,.56,advected,.21)
    xyz=s.make('SeparateXYZ')
    s.connect(xyz,0,uv)
    x,y,z=xyz.outputs
    def mul(a,b):return s.calc('MULTIPLY',a,b)
    def add(a,b):return s.calc('ADD',a,b)
    drift=mul(s.calc('POWER',z,1.47),.531)
    dx=add(add(x,-.243),mul(-1,drift))
    dx=add(dx,mul(add(curl,-.5),.291))
    dy=mul(add(y,-.5),.72)
    radius=add(.043,mul(z,.266))
    r2=s.calc('DIVIDE',add(mul(dx,dx),mul(dy,dy)),mul(radius,radius))
    falloff=s.ramp(r2,(.011,1),(.33,.47),(.928,0))
    wisps=s.ramp(curl,(.31,.1),(.576,.78),(.75,1.9))
    density=mul(mul(falloff,wisps),s.ramp(z,(0,strength),(.3,.45*strength),(.84,0)))
    vol=s.make('VolumePrincipled')
    s.connect(vol,'Density',density)
    s.connect(vol,'Color',(.89,.872,.791,1))
    s.connect(vol,'Anisotropy',.24)
    s.connect(vol,'Emission Strength',mul(density,.46))
    s.connect(vol,'Emission Color',(.77,.807,.837,1))
    s.tree.nodes.remove(s.bs)
    s.connect(s.tree.nodes['Material Output'],'Volume',vol.outputs[0])
    body=g.cube(s.finish(),position,extent)
    body.name='Cooking fire • drifting smoke'
    body.display_type='WIRE'
