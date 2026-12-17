"""Sewn profiles and practical props in the portrait rig's local coordinates."""
from math import pi,tau,sin,cos
from random import Random
import numpy as np
from mathutils import Vector
import world as g
from studio.geometry import material

def surface(name,mat,x,y,z,flip=False):
    x,y,z=np.broadcast_arrays(x,y,z)
    rows,cols=x.shape
    a=np.arange((rows-1)*cols).reshape(-1,cols)[:,:-1].ravel()
    faces=np.stack([a,a+1,a+cols+1,a+cols],axis=1)
    if flip:faces=faces[:,::-1]
    return g.form(mat,np.stack([x,y,z],axis=-1).reshape(-1,3).tolist(),faces.tolist(),smooth=True,name=name)

def textile(name,color,scale=63):
    m=material(name,color,.84,texture=scale)
    bs=m.node_tree.nodes['Principled BSDF']
    bs.inputs['Sheen Weight'].default_value=.22
    bs.inputs['Sheen Roughness'].default_value=.65
    bs.inputs['Sheen Tint'].default_value=(*(min(.75,c*3) for c in color),1)
    for n in m.node_tree.nodes:
        if n.type=='BUMP':
            n.inputs['Distance'].default_value=.00036
            n.inputs['Strength'].default_value=.47
    return m

def dress(plate,role):
    child=plate.age<16
    small=.78 if child else .94 if role in ('wife','bride') else 1
    # Softer planes at the throat, tucked underneath a lined collar.
    from detail import Surface
    neck=Surface('Throat',rough=.63)
    pores=neck.noise(1044,2,.63)
    hue=neck.mix(.54,neck.noise(45,5),pores)
    neck.set('Base Color',neck.ramp(hue,(.28,(.139,.061,.037)),(.48,(.24,.115,.071)),(.69,(.343,.165,.103))))
    neck.set('Subsurface Weight',.246)
    neck.set('Subsurface Scale',.00136)
    neck.bump(pores,.00013,.29)
    size=.823 if child else .962 if role in ('bride','wife') else 1
    g.lathe(neck.finish(),(0,.008,0),
            [(z,w*size,d*size) for z,w,d in [(-.199,.069,.059),(-.174,.053,.051),(-.138,.046,.046),
                    (-.112,.043,.043),(-.086,.042,.047),(-.061,.043,.052),(-.03,.039,.044)]],79)
    coat=textile('Plant dyed hemp',plate.coat)
    hem=textile('Folded facing',tuple(.009+c*1.35 for c in plate.coat))
    lining=textile('Undyed linen',(.186,.155,.099) if role!='scholar' else (.31,.29,.25))
    thread=textile('Faded stitches',tuple(.024+c*1.9 for c in plate.coat))
    # The front opening dips at the throat. The back rises to meet the nape.
    a,t=np.meshgrid(np.linspace(-pi,pi,197),np.linspace(0,1,89))
    rx=np.interp(t,[0,.074,.16,.255,.45,1],[.056,.131,.203,.224,.208,.19])
    ry=np.interp(t,[0,.075,.17,.29,.52,1],[.058,.084,.107,.12,.132,.121])
    k=(.014*np.cos(17*a+5*t)+.01*np.sin(11*a-10*t)+.01*np.sin(26*a-6*t))*np.minimum(t*24,1)
    x=rx*np.sin(a)*small*(1+k)
    y=-ry*np.cos(a)*small*(1+k)+.009
    z=-.109-.49*t+.016*np.cos(a*2+.2)*np.exp(-6*t)-.052*np.maximum(0,np.cos(a))**6*np.exp(-7*t)
    z-=.007*np.sin(a*5+4*t)*np.exp(-13*t)
    surface('Shoulders',coat,x,y,z,True)
    # Double layer at the back of the neck. The sloped top follows the
    # neckline and closes the gap between the facing and the main garment.
    a,t=np.meshgrid(np.linspace(-pi,pi,112),np.linspace(0,1,31))
    front=np.maximum(0,np.cos(a))
    w=(.047+.036*t+.002*np.sin(11*a+6*t))*(.91 if child else 1)
    y=-w*np.cos(a)+.005
    x=w*np.sin(a)
    z=-.086-.044*front**3-.103*t+.002*np.sin(4*a)
    surface('Lined collar',hem,x,y,z,True)
    g.cord(lining,list(zip(x[0],y[0]-.002,z[0]+.00039)),.00151)
    a,t=np.meshgrid(np.linspace(-pi,pi,122),np.linspace(0,1,35))
    r=(.047+.023*t)*(.888 if child else 1)
    y=-r*np.cos(a)+.005
    x=r*np.sin(a)
    z=-.093-.037*np.maximum(0,np.cos(a))**3-.075*t
    surface('Turned neckline',lining,x,y,z,True)
    # A pair of flat bias-cut bands cross diagonally over the chest. Their
    # outer edges roll inwards. Both bands run round to the nape.
    for side in (-1,1):
        v,t=np.meshgrid(np.linspace(-1,1,30),np.linspace(0,1,127))
        def edge(u,v):
            a=np.interp(u,[0,.23,.46,.61,.8,1],[2.95,1.53,.68,.14,-.41,-.89])
            a+=.018*np.sin(22*u)
            front=np.maximum(0,np.cos(a))
            h=np.interp(u,[0,.2,.36,.5,.63,.8,1],[.09,.108,.138,.163,.207,.29,.41])
            h+=.002*np.sin(14*u+1.6*v)
            w=np.interp(u,[0,.25,.42,.5,.66,1],[.049,.051,.075,.099,.117,.145])
            w=w*(.87 if child else 1)+.003+.0025*np.cos(18*u+v)
            gutter=.013+.007*front
            x=side*(w*np.sin(a)+gutter*v*np.cos(a))
            y=-w*np.cos(a)+.005+v*.009*np.sin(a)-.011*np.sqrt(np.maximum(0,1-v*v))
            y-=.004*front*(side+1)
            z=-h+.018*v+.003*cos(side)
            return x,y,z
        x,y,z=edge(t,v)
        surface('Crossed lapel',hem,x,y,z,side==1)
        x,y,z=edge(t,.8+.46*v)
        surface('Inner collar',lining,x,y+.004,z-.002,side==1)
        for i in (-.93,-.72,.76):
            xx,yy,zz=edge(np.linspace(0,1,61),i)
            g.cord(thread,list(zip(xx,yy-.0006,zz)),.00038)
    return coat

def kasa(head):
    """Bound woven sedge hat."""
    g.parent=head
    u=Random(91).uniform
    colors=[material('Sedge',(.134+.023*j,.079+.014*j,.036+.009*j),.8,texture=63) for j in range(7)]
    under=material('Shaded underside',(.133,.081,.036),.72,texture=43)
    g.lathe(under,(0,0,0),[(.037,.254,.254),(.04,.258,.258),(.18,.02,.02),(.18,.001,.001)],96)
    pts=[];faces=[];indices=[]
    for i in range(810):
        a=i*tau/810
        j=len(pts)
        c=int(u(0,7))
        r=u(.256,.262)
        delta=u(-.0004,.0006)
        for n in range(13):
            t=n/12
            q=t*(.02-r)+r
            for v in (-.004,.004):
                pts.append((q*cos(a+v),q*sin(a+v),.042+.14*t+delta+.00033*(-1)**(i+n)))
            if n:
                faces.append((j+2*n-2,j+2*n-1,j+2*n+1,j+2*n))
                indices.append(c)
    crown=g.form(colors[0],pts,faces,name='Individual rushes')
    for m in colors[1:]:crown.data.materials.append(m)
    crown.data.polygons.foreach_set('material_index',indices)
    for h in (0,.017,.029,.086,.138):
        r=.258-h*1.7
        g.cord(colors[2],[(r*cos(tau*i/128),r*sin(tau*i/128),.042+h) for i in range(129)],.0021 if h==0 else .001)
    for side in (-1,1):
        g.cord(colors[2],[(.112*side,.005,.046),(.078*side,-.021,-.017),(.053*side,-.064,-.083),(.002*side,-.057,-.123)],.0017)
    g.parent=None

def cap(head):
    g.parent=head
    black=textile('Gauze',(.01,.009,.012))
    silk=material('Band',(.031,.022,.019),.52)
    g.lathe(black,(0,0,0),[(.038,.087,.103),(.05,.093,.114),(.093,.084,.118,.015),
             (.153,.071,.094,.026),(.188,.048,.075,.035),(.201,.033,.055,.036),
             (.204,.008,.015,.036)],96,.02)
    g.lathe(silk,(0,0,0),[(.039,.088,.106),(.043,.091,.111),(.056,.095,.117),(.059,.093,.115)],96,.014)
    for a in np.linspace(0,tau,23):
        g.cord(black,[(.094*sin(a),.117*cos(a),.061),(.086*sin(a),.122*cos(a)+.016,.092),
                      (.067*sin(a),.093*cos(a)+.026,.152),(.045*sin(a),.074*cos(a)+.033,.188)],.00079)
    g.parent=None

def chest(coat):
    # The smaller answering device travels inside this larger strapped coffer.
    m=material('Chest lacquer',(.048,.009,.004),.32,texture=33,coat=.59)
    brass=material('Corner plates',(.312,.148,.045),.33,.78,texture=18)
    webbing=textile('Coffer ties',(.137,.072,.031))
    g.cube(m,(0,-.265,-.327),(.419,.265,.202),.012)
    g.cube(m,(0,-.265,-.203),(.432,.274,.055),.013)
    g.cube(brass,(0,-.265,-.231),(.422,.27,.005),.002)
    g.cube(brass,(0,-.404,-.234),(.049,.005,.072),.003)
    g.oval(brass,(0,-.41,-.238),(.013,.009,.013),n=22)
    for side in (-1,1):
        g.cube(webbing,(side*.132,-.265,-.301),(.021,.284,.266),.008)
        for j in (-1,0,1):
            g.cord(webbing,[(side*.132+j*.005,-.408,-.419),(side*.132+j*.005,-.408,-.189),
                          (side*.132+j*.005,-.397,-.167),(side*.132+j*.005,-.195,-.167)],.0016)
        g.cube(brass,(side*.185,-.399,-.4),(.049,.004,.046),.002)
        for z in (-.415,-.384):
            g.oval(brass,(side*.177,-.404,z),(.003,.002,.003),n=10)
        g.oval(coat,(side*.204,-.091,-.323),(.081,.097,.182),(-.44,0,.18*side),n=48)
        g.oval(coat,(side*.176,-.206,-.47),(.092,.158,.082),(.25,0,-.22*side),n=48)
