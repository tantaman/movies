"""Small practical actions that hold the story together."""
import bpy,sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent/'production'),str(here.parents[2])]
bpy.ops.wm.read_factory_settings(use_empty=True)
from camera import key,cam,s,end,pose,dolly,render,OUT,RATE
from math import sin,cos,pi,tau,exp
from random import Random
from mathutils import Vector as V
import numpy as np
from studio.geometry import material,aim
from detail import Surface,boards,light,wood,illuminate
from wardrobe import surface
import world as g

rng=Random(892)
U=rng.uniform

def linear(action):
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for pt in curve.keyframe_points:pt.interpolation='LINEAR'

def sunlight(p=(.44,.36,.39),power=4.1,width=.073):
    lamp=bpy.data.lights.new('Broken sunlight','SUN')
    lamp.energy=power
    lamp.color=(1,.747,.481)
    lamp.angle=width
    sun=g.place(bpy.data.objects.new('Sun',lamp),p)
    aim(sun,(0,0,0))
    return sun

def dapples(point,spread=.31,count=99):
    # Real leaves above the frame act as a moving flag on the sunlight.
    old=g.parent
    top=g.group('Canopy',point)
    m=material('Overhead plum',(.043,.067,.013))
    g.parent=top
    for i in range(count):
        a=U(0,tau)
        r=U(.12,spread)
        o=g.oval(m,(r*cos(a),r*sin(a),U(-.073,.084)),(.079,.033,.004),
                 (U(-.57,.53),U(-.42,.36),U(0,tau)),n=8)
        o.visible_camera=False
    for f in range(1,end+6,5):
        pose(top,f,V(point)+V((.033*sin(f*.21),.021*sin(f*.14),.016*sin(f*.19))),(.027*sin(f*.11),.029*cos(f*.19),.13*sin(f*.08)))
    g.parent=old

def dirt():
    # Times are exposure beats at 12 fps. Coordinates are millimetres in the soil.
    strokes=[
        (-1,2,14,[(-211,16),(-184,53),(-157,39),(-149,8),(-173,-14),(-184,6),(-165,10),(-162,-33),(-188,-53)]),
        (-1,16,27,[(-107,46),(-108,17),(-93,2),(-67,25),(-48,5),(-58,-24),(-88,-49),(-114,-39)]),
        (1,30,50,[(13,39),(37,73),(46,92),(54,74),(62,95),(65,67),(83,26),
                     (127,26),(153,18),(166,-7),(154,-25),(113,-30),(82,-28),(64,-21),(52,33),(33,25),(16,24),(13,39)]),
        (1,51,54,[(43,55),(47,58),(49,54),(44,52),(42,56)]),
        (1,55,60,[(72,-21),(58,-75),(47,-79),(59,-81)]),
        (1,61,64,[(84,-27),(88,-66),(79,-69)]),
        (1,65,68,[(131,-27),(124,-67),(117,-71)]),
        (1,69,72,[(153,-22),(171,-74),(159,-78)]),
        (1,73,77,[(156,15),(178,27),(192,13),(196,-6),(207,-23),(218,-16)])]
    width,height=741,443
    xs=np.linspace(-.405,.405,width)
    ys=np.linspace(-.245,.245,height)
    x,y=np.meshgrid(xs,ys)
    rnd=np.random.default_rng(991)
    z=rnd.normal(0,.00019,x.shape)
    z+=.00049*np.sin(66*x+np.sin(y*73))*np.cos(y*66)+.00034*np.sin(201*x-14*y)
    distance=np.full(x.shape,.031)
    start=np.full(x.shape,123.)
    branches={}
    for sign in (-1,1):
        twig=wood('Bark',2)
        root=g.group('Haru draws' if sign<0 else 'A horse',(0,0,0))
        g.parent=root
        tip=material('Broken end',(.306,.167,.061),.74,texture=17)
        g.rod(tip,(0,0,0),(0,0,.012),.00228,.0047)
        g.rod(twig,(0,0,.011),(.002,.004,.124),.0046,.0054,n=13)
        g.rod(twig,(.002,.004,.124),(.001,.013,.539),.0054,.0081,n=13)
        g.rod(twig,(0,.001,.06),(-.009,.002,.069),.002,.0016,n=11)
        g.rod(twig,(.002,.004,.082),(.009,.002,.094),.0027,.0012)
        g.parent=None
        branches[sign]=root
        pose(root,1,(sign*.42,.21,.113),(.302,.51*sign,.06))
    for sign,begin,finish,path in strokes:
        path=np.array(path,dtype='f')*.001
        # Round the child's corners and let the point catch on grains.
        for j in range(2):
            split=np.stack((.81*path[:-1]+.19*path[1:],.19*path[:-1]+.81*path[1:]),axis=1).reshape(-1,2)
            path=np.vstack([path[0],split,path[-1]])
        path+=rnd.normal(0,.00067,path.shape)
        lens=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
        times=begin+lens/lens[-1]*(finish-begin)
        twig=branches[sign]
        for i,(u,v) in enumerate(path):
            t=times[i]
            pose(twig,t,(u,v,-.0004),(.37*sin(t*.117)-.15,.47*sign+.066*cos(t*.241),.081*sin(t*.45)))
            if not i:continue
            a,b=path[i-1]
            yy,xx=np.s_[np.searchsorted(ys,min(b,v)-.012):np.searchsorted(ys,max(b,v)+.012),
                        np.searchsorted(xs,min(a,u)-.012):np.searchsorted(xs,max(a,u)+.012)]
            dx,dy=x[yy,xx]-a,y[yy,xx]-b
            k=np.clip(((u-a)*dx+(v-b)*dy)/((u-a)**2+(v-b)**2),0,1)
            d=np.hypot(dx-k*(u-a),dy-k*(v-b))
            nearest=d<distance[yy,xx]
            when=times[i-1]+k*(t-times[i-1])
            start[yy,xx]=np.where(nearest,when,start[yy,xx])
            distance[yy,xx]=np.minimum(distance[yy,xx],d)
        pose(twig,finish+.415,(*path[-1],.019))
        pose(twig,begin-.415,(*path[0],.018))
    pose(branches[-1],32,(-.488,-.261,.12))
    pose(branches[1],26,(.446,.304,.121))
    pose(branches[1],81,(.466,.137,.125))
    for o in branches.values():linear(o.animation_data.action)
    soil=Surface('The marks in the earth',rough=.86)
    grains=soil.noise(830,4,.73)
    grit=soil.noise(215,4,.61)
    ground=soil.mix(.28,soil.mix(.44,grains,grit),soil.noise(22,5,.663))
    pigment=soil.ramp(ground,(.257,(.037,.019,.011)),(.411,(.104,.057,.03)),(.522,(.213,.128,.066)),
                                (.61,(.343,.215,.129)),(.71,(.478,.38,.239)))
    clock=soil.make('Value')
    for f in (1,end):
        clock.outputs[0].default_value=f
        clock.outputs[0].keyframe_insert('default_value',frame=f)
    linear(soil.tree.animation_data.action)
    def attr(name):
        n=soil.make('Attribute')
        n.attribute_name=name
        return n.outputs['Fac']
    delta=soil.calc('SUBTRACT',clock.outputs[0],attr('Drawn at'))
    on=soil.calc('MINIMUM',1,soil.calc('MAXIMUM',0,soil.calc('MULTIPLY',delta,12)))
    cut=soil.calc('MULTIPLY',on,attr('Furrow'))
    lip=soil.calc('MULTIPLY',on,attr('Ridge'))
    soil.set('Base Color',soil.mix(cut,soil.mix(lip,pigment,(.369,.226,.111,1)),soil.ramp(grains,(.28,(.015,.009,.004)),(.63,(.087,.041,.019)))))
    soil.bump(soil.calc('SUBTRACT',soil.mix(.63,ground,lip),cut),.0062,.95)
    obj=surface('Fine earth',soil.finish(),x,y,z)
    dt=distance+rnd.normal(0,.00023,x.shape)
    for label,k in [('Furrow',np.clip((.0033-dt)/.00194,0,.94)),
                    ('Ridge',np.exp(-((dt-.00341)/.0011)**2)*.62),('Drawn at',start)]:
        obj.data.attributes.new(label,'FLOAT','POINT').data.foreach_set('value',k.astype('f').ravel())
    colours=[material('Clay chip',c,.91,texture=8) for c in
             ((.073,.041,.021),(.167,.118,.075),(.111,.066,.039),(.329,.276,.21))]
    for i in range(1320):
        u=U(-.36,.36)
        v=U(-.189,.189)
        r=U(.0004,.0038)
        if abs(u)<.226 and abs(v)<.089:r*=.46
        g.oval(rng.choice(colours),(u,v,0),(r,r*.78,r*.65),(U(-.52,.33),U(-.64,.89),U(0,tau)),n=6)
    illuminate(soft=True)
    sunlight((.65,.38,.49),5.29,.036)
    dapples((.56,.51,.49),.43,129)
    dolly((-.096,-.457,.737),(.038,-.382,.812),(-.047,.008,0),59,7.2,finish=(.021,0,.001))


def brush():
    """A bound broom with individual bent stems and a flexible contact edge."""
    pivot=g.group('Sweep • contact at floor',(0,0,0))
    g.parent=pivot
    bamboo=wood('Bamboo',2)
    dark=material('Binding',(.032,.018,.008),.76,texture=22)
    rope=material('Cord',(.151,.083,.028),.89,texture=41)
    g.rod(bamboo,(0,0,.226),(-.267,.38,1.54),.016,.019,n=33)
    for k in range(5):
        z=.29+k*.229
        p=V((-.203*(z-.226),.289*(z-.226),z))
        g.rod(rope,p,p+V((-.002,.0028,.009)),.018,.0185,n=33)
    straw=[material('Broomcorn',(.092+.037*i,.044+.023*i,.014+.009*i),.83)
           for i in range(7)]
    pts=[];faces=[];indices=[]
    for j in range(694):
        a=j*2.4
        v=U(-1,1)
        u=U(-1,1)
        r=U(.00062,.00151)
        length=U(.208,.291)
        c=rng.randrange(len(straw))
        tip=U(-.003,.006) if j<582 else U(.004,.094)
        x=.041*u+.006*sin(a*3)
        y=.127*v+.026*cos(a)
        for i in range(10):
            t=i/9
            h=tip*(1-t)+length*t
            k=len(pts)
            xx=x*(1-.6*t)+.0023*sin(a+t*9)-.203*max(0,h-.211)
            yy=y*(1-.76*t)+.0025*cos(a-t*5)+.289*max(0,h-.217)
            b=r*(.75+t*.48)
            for l in range(4):
                angle=l*pi*.5+a
                pts.append((xx+b*cos(angle),yy+b*sin(angle),h))
                if i:
                    p=k+l
                    q=k+(l+1)%4
                    faces.append((p-4,q-4,q,p))
                    indices.append(c)
    stems=g.form(straw[0],pts,faces,smooth=True,name='Flexible stems')
    for m in straw[1:]:stems.data.materials.append(m)
    stems.data.polygons.foreach_set('material_index',indices)
    stems.shape_key_add(name='Off floor')
    bend=stems.shape_key_add(name='Drag',from_mix=False)
    coords=np.array(pts,dtype='f')
    t=np.clip((.179-coords[:,2])/.179,0,1)**2.56
    coords[:,0]-=.062*t
    coords[:,1]+=np.sin(coords[:,1]*28)*t*.015
    bend.data.foreach_set('co',coords.ravel())
    # A double binding and contrasting knot. The loops follow the flare.
    for z,ry in [(.139,.098),(.202,.072),(.245,.061)]:
        rx=.039 if z<.16 else .031
        for i in range(-4,5):
            g.cord(dark if abs(i)<3 else rope,[(rx*cos(a)-max(0,z-.21)*.18,ry*sin(a)+max(0,z-.21)*.29,
                      z+.003*i+.002*sin(6*a)) for a in np.linspace(0,tau,52)],.00223)
        for j in range(8):
            a=j*pi/4
            g.cord(rope,[(rx*cos(a),ry*sin(a),z-.014),((rx+.002)*cos(a),(ry+.003)*sin(a),z),
                    (rx*cos(a),ry*sin(a),z+.015)],.00191)
    g.cord(rope,[(.026,-.054,.213),(.034,-.048,.18),(.046,-.052,.191),(.019,-.061,.209)],.0028)
    g.parent=None
    def stroke(u):
        t=min(1,max(0,(u-.206)/.612))
        return .5-.5*cos(t*pi)
    for f in range(0,end*2+2):
        a=(f-2)/(end*2)*6
        i=int(np.floor(a))
        u=a-i
        q=stroke(u)
        v=((u-.818)%1)/.388
        reset=min(1,v)
        back=.5-.5*cos(reset*pi)
        high=sin(reset*pi)
        travel=1-back if u<.206 or u>.818 else q
        drag=sin(q*pi)
        pos=(-.367+.741*travel,-.241+.094*(i+back-(1 if u<.818 else 0))+.028*drag,.002+.082*high)
        pose(pivot,f*.5,pos,(.003-.163*high,.32*high,-.166+.286*travel+.081*high))
        bend.value=drag**.41
        bend.keyframe_insert('value',frame=f*.5)
    return pivot

def litter(damp):
    # Each fragment begins to move on contact with the leading edge.
    colors=[material('Fallen leaf',(*c,),.48 if damp else .76,texture=8) for c in
        [(.064,.042,.016),(.127,.041,.016),(.201,.11,.029),(.112,.146,.024),(.177,.052,.014)]]
    rib=material('Dry vein',(.144,.093,.037),.77)
    for j in range(48):
        cycle=rng.randrange(6)
        y=-.304+.094*cycle+U(-.033,.031)
        x=U(-.31,.264)
        scale=U(.34,1.04) if j<24 else U(.111,.316)
        start=U(0,tau)
        a,t=np.meshgrid(np.linspace(-1,1,9),np.linspace(0,1,29))
        w=.019*a*np.sin(t*pi)**.68*(.91+.045*np.sin(45*t))
        h=.0078*np.sin(4*t-.2)+.012*t*t+.004*a*a*np.sin(pi*t)
        u=.077*(t-.5)
        o=surface('Leaf in the sweep',rng.choice(colors),u,w,h,True)
        g.parent=o
        g.cord(rib,list(zip(u[:,4],w[:,4],h[:,4]+.0003)),.00046)
        g.parent=None
        o.scale=(scale,)*3
        contact=.206+.612*np.arccos(1-2*np.clip((x+.365)/.741,0,1))/pi
        n=1+(cycle+contact)*end/6
        finish=U(.402,.609)
        side=U(-.068,.097)
        turn=U(-2.57,3.51)
        for f,d,a,b in [(1,0,0,0),(n,0,0,0),(n+1.65,.315,.024,.681),(n+4.1,.804,.011,-.45),
                        (n+5.98,.957,.009,.116),(n+8,1,.0,0)]:
            pose(o,f,(x+(finish-x)*d,y+side*d,.0026+a*scale),(.054,b,start+turn*d))

def sweep():
    dark=key=='broom'
    boards(21,5,dark)
    brush()
    litter(dark)
    from sandals import foot,hemp
    stockings=hemp('Tabi',(.019,.027,.036))
    binding=hemp('Binding',(.052,.046,.036))
    twill=hemp('Cotton',(.021,.027,.034))
    cords=[material('Rice straw',c,.82) for c in ((.165,.096,.049),(.216,.155,.075),(.109,.064,.026),(.18,.11,.04))]
    for side in (-1,1):
        g.parent=g.group('Weight on the heel',(.196*side-.056,.642+side*.095,.071),(0,0,side*.3))
        foot(side,stockings,binding,cords)
        leg=g.lathe(twill,(0,0,0),[(.043,.048,.046),(.08,.061,.054),(.112,.066,.059),
                 (.128,.057,.058),(.276,.079,.083),(.331,.074,.073),(.759,.091,.086)],68,.052)
        for n in range(6):
            for t,lean in [(0,.107),(.281,.149),(.728,-.153),(.957,.068)]:
                pose(leg,1+(n+t)*end/6,r=(.045+.169*lean,-lean,.047*lean))
        g.parent=None
    if dark:
        from stages import shoji
        shoji(-.183,1.151,.76,.037,True)
        for o in s.objects:
            if o.name.startswith('Glowing paper'):
                o.active_material.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.195
        g.cube(wood('Door sill'),(0,1.044,.033),(3.93,.092,.071),.009)
        s.world=bpy.data.worlds.new('Under the eaves')
        s.world.color=(.055,.084,.13)
        light('Evening sky',(-1.41,-1.34,1.03),(0,0,.08),(.447,.631,1.),43,1.81)
        light('Paper window',(.787,.982,.766),(0,0,.1),(1,.527,.206),42,.682)
        light('Floor reflection',(-.47,.41,.524),(0,0,.025),(.473,.677,1),8,.56)
        dolly((.194,-1.286,.234),(.064,-1.172,.198),(.034,-.148,.104),53,6,
              (.029,-.064,.065),(.013,.106,.089))
    else:
        rail=wood('Veranda edge')
        g.cube(rail,(0,1.401,.022),(5.2,.084,.063),.0037)
        g.cube(rail,(0,1.571,.21),(5.2,.146,.445),.005)
        illuminate()
        sunlight((-.38,.531,.591),4.81)
        dapples((-.441,.472,.518),.486,110)
        dolly((-.669,-.846,.809),(-.384,-.962,.599),(-.029,-.076,.039),49,6.62,
              (-.014,-.019,.06),(.085,.086,.057))


def book():
    """A blank folio turns in a draft. Integrate the tangent along the sheet."""
    boards()
    cover=material('Indigo book cloth',(.023,.033,.041),.72,texture=128)
    thread=material('Sewn binding',(.257,.148,.061),.64,texture=41)
    h=Surface('Mulberry fibres',rough=.88)
    rough=h.noise(1004,3,.54)
    laid=h.noise(683,2,.61,h.vector('MULTIPLY',h.coord,(.093,1,1)),.21)
    tint=h.mix(.39,h.noise(26,5,.81),h.mix(.48,rough,laid))
    h.set('Base Color',h.ramp(tint,(.229,(.276,.182,.101)),(.45,(.549,.452,.307)),(.721,(.891,.804,.653))))
    h.bump(h.mix(.41,rough,laid),.00031,.69)
    paper=h.finish()
    edge=[material('Cut edge',(.316+.072*i,.24+.063*i,.167+.056*i),.84,texture=78) for i in range(5)]
    g.cube(cover,(0,0,.003),(.345,.232,.005),.0021)
    height=.0234
    for side in (-1,1):
        for i in range(48):
            width=.165+U(-.00082,.00076)
            g.cube(rng.choice(edge),((width*.5+.0015)*side,U(-.00036,.00039),.0053+.00037*i),
                   (width,.222+U(-.0007,.0008),.000344),.000071,(0,0,U(-.0018,.003)))
    u,v=np.meshgrid(np.linspace(0,1,121),np.linspace(-1,1,73))
    def leaf(q,extra):
        # The trailing corner lags behind. Arc length stays constant.
        part=q*pi
        angle=part+sin(part)*(.83-1.71*u-.36*v+.23*np.cos(4*u))
        angle=np.clip(angle,.0,pi)
        x=-np.cumsum(np.cos(angle),axis=1)*.165/120
        x-=x[:,:1]
        y=v*.112+.0039*np.sin(u*pi)*sin(part)+.00023*np.cos(u*23+v*.2)
        z=height+extra+.011*np.sin(pi*u**.56)**2*np.exp(-3*u)
        z+=np.cumsum(np.sin(angle),axis=1)*.165/120
        z-=np.sin(angle[:,:1])*.165/120
        z+=.00038*np.cos(9*u+v*3)+.00011*np.sin(68*u-7*v)
        z+=.0013*np.maximum(0,v)**3*u**2
        return x,y,z
    for q in (0,1):
        static=surface('Washi',paper,*leaf(q,0),q==0)
        m=static.modifiers.new('Leaf edge','SOLIDIFY')
        m.thickness=.00034
    sheet=surface('A blank leaf',paper,*leaf(0,.0011),True)
    sheet.shape_key_add(name='Start')
    mod=sheet.modifiers.new('Paper weight','SOLIDIFY')
    mod.thickness=.00024
    for i in range(1,34):
        q=i/33
        progress=q*q*(3-2*q)
        shape=sheet.shape_key_add(name='Breeze %02d'%i,from_mix=False)
        d=np.stack(leaf(progress,.0011),axis=-1).astype('f')
        shape.data.foreach_set('co',d.ravel())
        for f,w in [(i-1,0),(i,1),(i+1,0)]:
            if f>33:continue
            shape.value=w
            shape.keyframe_insert('value',frame=24+f*1.081)
    linear(sheet.data.shape_keys.animation_data.action)
    for v in [-.104,-.046,.043,.103]:
        g.cord(thread,[(-.004,v,.022),(-.0019,v+.00041,.0251),(.002,v+.00067,.0259),
                       (.004,v+.0004,.023)],.00062)
    for i in range(3):
        g.cord(thread,[(-.003+.003*i,-.114,.003),(-.003+.003*i,-.116,.021),
                       (-.002+.002*i,-.112,.024),(-.002+.002*i,-.103,.024)],.00043)
    # Brush, rest and stone leave the open spread entirely unmarked.
    ink=material('Polished inkstone',(.013,.013,.015),.28,texture=73,coat=.24)
    dry=material('Ink',(.004,.003,.004),.18,coat=.48)
    handle=wood('Bamboo brush',0)
    g.cube(ink,(.177,.174,.016),(.101,.124,.034),.012)
    g.oval(dry,(.175,.166,.032),(.037,.041,.002),n=58)
    g.cube(ink,(-.124,.134,.014),(.025,.026,.027),.006)
    a=V((-.206,.141,.031))
    d=V((.99,.065,-.13)).normalized()
    g.rod(handle,a,a+.242*d,.0064,.0058,n=32)
    g.rod(cover,a+.006*d,a+.028*d,.0069,n=32)
    g.rod(ink,a-.006*d,a+.008*d,.0074,n=32)
    g.rod(dry,a-.006*d,a-.033*d,.0062,.0001,n=38)
    illuminate(True)
    s.world.color=(.101,.127,.196)
    light('Window break',(.362,.149,.287),(0,0,0),(1,.628,.287),11,.27)
    # Keep the window rail above the highest possible point on the moving
    # page. Even an object hidden from the lens can block light inside it.
    slat=g.cube(cover,(.293,.228,.227),(.677,.051,.013),rot=(0,.0,.42))
    slat.name='Window rail'
    slat.visible_camera=False
    clearance=slat.location.z-.013/2
    assert all(max(v.co.z for v in shape.data)<clearance-.015
               for shape in sheet.data.shape_keys.key_blocks)
    dolly((-.29,-.611,.433),(-.108,-.564,.542),(.004,.004,.043),49,6,(.021,-.018,.039))



def stream():
    from mathutils import noise
    s.world=bpy.data.worlds.new('A break in the trees')
    s.world.color=(.551,.776,1.18)
    s.cycles.max_bounces=5
    s.cycles.transmission_bounces=3
    from stages import grove
    grove('ears',1.49)
    light('Sun through the leaves',(-.44,.763,.801),(0,0,0),(1,.82,.61),39,.271)
    sunlight((-.79,.631,.693),3.37,.072)
    light('North sky',(.437,-.572,.533),(0,0,0),(.639,.755,.954),7.5,.94)
    dapples((-.71,.58,.718),.56,118)
    # A stream bed below the refracting surface.
    bed=material('Silt',(.024,.029,.019),.94,texture=164)
    g.cube(bed,(0,0,-.167),(4.3,4.3,.121))
    shale=[]
    for k,color in enumerate([(.105,.082,.063),(.127,.135,.111),(.041,.047,.038),(.087,.078,.062)]):
        h=Surface('Slate %d'%k,rough=.31,coat=.21)
        patches=h.noise(27,5,.668)
        freckles=h.noise(641,3,.577)
        mineral=h.mix(.436,patches,freckles)
        h.set('Base Color',h.ramp(mineral,*[(v,tuple(c*i for c in color)) for v,i in
                                 [(.24,.041),(.47,.6),(.565,1.1),(.71,2.761)]]))
        h.set('Roughness',h.ramp(patches,(.316,.145),(.622,.486)))
        h.bump(mineral,.0038,.88)
        shale.append(h.finish())
    # Each pebble is a different superellipsoid worn away by the current.
    # Use the geometric normal to keep the silica veins continuous in world units.
    pts=[];faces=[];indices=[]
    for j in range(745):
        x,y=U(-.875,.971),U(-.68,1.173)
        off=abs(x)>.463 or abs(y)>.35
        r=U(.021,.116) if off else U(.01,.052)
        h=-.062 if off else -.068
        q=U(.34,.76)
        ratio=U(.41,1.28)
        stretch=U(.684,1.621)
        angle=U(-1.1,.83)
        scale=U(.56,1.)
        seed=U(-9,9)
        c=rng.randrange(4)
        for n in range(11):
            b=(n/10-.5)*pi
            for l in range(15):
                a=l*tau/15
                def pow(v):return np.sign(v)*abs(v)**scale
                xx=pow(cos(a))*pow(cos(b))
                yy=pow(sin(a))*pow(cos(b))
                zz=pow(sin(b))
                rough=noise.fractal((xx*2+seed,yy*2,zz*2),.91,2.04,4)
                size=r*(1+.195*rough)
                v=len(pts)
                pts.append((x+size*(xx*stretch*cos(angle)-yy*ratio*sin(angle)),
                            y+size*(xx*stretch*sin(angle)+yy*ratio*cos(angle)),h+size*(zz*q+.236*xx)))
                if n:
                    w=v+1 if l<14 else v-14
                    faces.append((v-15,w-15,w,v))
                    indices.append(c)
    o=g.form(shale[0],pts,faces,smooth=True,name='Water-worn pebbles')
    for mat in shale[1:]:o.data.materials.append(mat)
    o.data.polygons.foreach_set('material_index',indices)
    def stone(k,x,y,r,shape):
        h=Surface('First stone' if not k else 'Second stone',rough=.294,coat=.18)
        chip=h.noise(817,2)
        grain=h.noise(226,4)
        plate=h.noise(14,7,.65,distort=.36)
        detail=h.mix(.46,grain,chip)
        tone=h.mix(.45,plate,detail)
        quartz=h.noise(17,5,.62,h.vector('MULTIPLY',h.coord,(.4,.7,3)),.31)
        rock=h.ramp(tone,(.183,(.004,.006,.006)),(.381,(.018,.019,.021)),(.538,(.051,.056,.052)),
                    (.647,(.162,.167,.148)),(.75,(.364,.351,.307)))
        seam=h.ramp(quartz,(.588,0),(.637,.229),(.662,.714),(.671,.197),(.685,0))
        h.set('Base Color',h.mix(seam,rock,(.285,.264,.225,1)))
        h.set('Roughness',h.ramp(plate,(.38,.133),(.533,.36),(.7,.591)))
        h.bump(h.mix(.39,tone,detail),.00239,.76)
        a,v=np.meshgrid(np.linspace(0,tau,141),np.linspace(-pi/2,pi/2,93))
        u=np.maximum(np.cos(v),0)**.718
        xx=u*np.sign(np.cos(a))*np.abs(np.cos(a))**.87
        yy=u*np.sign(np.sin(a))*np.abs(np.sin(a))**.87
        zz=np.sin(v)
        rough=np.array([noise.fractal((ax*1.87+2*k,ay*1.87,az*1.87),.971,2.08,6)
                        for ax,ay,az in zip(xx.flat,yy.flat,zz.flat)]).reshape(v.shape)
        radius=r*(1+.119*rough+.06*np.sin(3*a+1)*np.cos(v)*np.cos(v))
        surface('Stone in the current',h.finish(),x+radius*xx,y+shape*radius*yy,
                -.014+radius*(zz*(.917 if k else .641)+.123*xx-.09*yy))
    stones=[(-.168,.079,.116,.738),(.142,-.061,.145,.864)]
    for i,props in enumerate(stones):stone(i,*props)
    water=Surface('Water',(.224,.348,.36),rough=.042)
    water.set('Transmission Weight',.882)
    water.set('IOR',1.333)
    flow=water.make('VectorMath')
    flow.operation='ADD'
    water.connect(flow,0,water.coord)
    for f in [1,end]:
        flow.inputs[1].default_value=(-.549*f/end,.051*f/end,0)
        flow.inputs[1].keyframe_insert('default_value',frame=f)
    linear(water.tree.animation_data.action)
    v=water.vector('MULTIPLY',flow.outputs[0],(.38,1,1))
    ripple=water.mix(.146,water.noise(29,3,.54,v,.33),water.noise(117,3,.55,v))
    water.bump(ripple,.00234,.41)
    X,Y=np.meshgrid(np.linspace(-.99,1.373,409),np.linspace(-.72,1.51,362))
    depth=np.zeros_like(X)
    phase=X*49+Y*7
    wave=(.00068+.00062*np.sin(32*Y+4*X)**2)
    for x,y,r,shape in stones:
        dx,dy=X-x,(Y-y)/shape
        d=np.sqrt(dx*dx+dy*dy)
        coast=d-r
        up=np.clip(-dx/r,0,1)
        depth+=np.exp(-(coast/.021)**2)*(.0018+.0093*up)
        phase+=np.exp(-(coast/.151)**2)*dx/np.maximum(d,.048)*3.7
        # A small backwash below the rock and a narrow standing wave upstream.
        long=dx*.29
        wake=np.exp(-((abs(dy)-r-long)/.047)**2)*np.clip(dx/r,0,1)*np.exp(-np.maximum(dx,0)*2.3)
        depth+=.0047*wake*np.sin(167*(abs(dy)-long)+X*9)
        wave+=wake*.0048+np.exp(-(coast/.029)**2)*.0038
    river=surface('Moving stream',water.finish(),X,Y,depth)
    river.shape_key_add(name='Standing waves')
    for j,ang in enumerate((phase,1.9*phase+Y*90,phase*.39-Y*64+1.2*np.sin(29*X))):
        for i in range(2):
            shape=river.shape_key_add(name='Current %d %d'%(j,i),from_mix=False)
            shape.slider_min=-1
            coords=np.stack((X,Y,depth+wave*np.sin(ang+i*pi*.5)*[1,.37,.54][j]),axis=-1)
            shape.data.foreach_set('co',coords.astype('f').ravel())
            for f in range(0,end+3,2):
                shape.value=cos(f*[.317,.591,.198][j]-i*pi*.5)
                shape.keyframe_insert('value',frame=f)
    # One fallen plum leaf traces the channel between both rocks.
    h=Surface('Afloat',rough=.427)
    spot=h.mix(.27,h.noise(133,4),h.noise(370,4))
    h.set('Base Color',h.ramp(spot,(.269,(.035,.012,.004)),(.461,(.133,.041,.012)),(.71,(.537,.219,.034))))
    h.bump(spot,.00061)
    leaf=h.finish()
    u,v=np.meshgrid(np.linspace(-1,1,14),np.linspace(0,1,37))
    curled=.0021*np.sin(pi*v)*u*u+.0015*np.cos(v*tau)
    drift=surface('Floating leaf',leaf,.068*(v-.5),.014*u*np.sin(pi*v)**.71,curled,True)
    g.parent=drift
    g.cord(leaf,[(-.047,0,.002),(-.031,0,.002),(0,0,-.0007),(.032,0,.002)],.00042)
    g.parent=None
    for i,(x,y) in enumerate([(-.515,-.142),(-.364,-.111),(-.253,-.096),(-.18,-.077),(-.084,-.054),
                               (-.034,.025),(.009,.102),(.111,.141),(.221,.131),(.397,.084),(.55,.061)]):
        f=1+i*(end-1)/10
        pose(drift,f,(x,y,.0033+.0007*sin(i*3)),(.061*sin(i*2),.03*sin(i*3),.38+.53*sin(i*2)))
    dolly((-.472,-.851,.534),(-.174,-.816,.571),(.003,.023,.026),51,5.1,(-.02,.031,.021))


def plum_branch():
    """A branch of the tree above the veranda. Veins, stems and moving leaf blades."""
    from detail import ume
    from stages import grove
    s.world=bpy.data.worlds.new('Summer afternoon')
    s.world.color=(.347,.417,.491)
    grove('plum',1.31)
    light('Leaf light',(.243,.481,.342),(0,0,.04),(1,.69,.355),28,.137)
    light('Blue sky',(-.31,-.391,.24),(0,0,0),(.747,.847,1),3.81,.45)
    sunlight((.273,.669,.831),4.1,.085)
    h=Surface('Plum • bark',rough=.81)
    n=h.noise(253,5,.62)
    h.set('Base Color',h.ramp(h.mix(.34,n,h.noise(78,4)),(.314,(.019,.008,.004)),
                             (.467,(.062,.038,.019)),(.566,(.17,.115,.071)),(.697,(.389,.319,.173))))
    h.bump(n,.0014,.75)
    bark=h.finish()
    leaves=[]
    for j in range(5):
        leaf=Surface('Plum leaf %d'%j,rough=.437,coat=.079)
        grain=leaf.noise(782,3,.47)
        colour=leaf.mix(.29,leaf.noise(78,4,.71,distort=.42),grain)
        speed=.57+.19*j
        ramp=leaf.ramp(colour,(.243,(.008,.018,.001)),
                       (.46,(.027*speed,.063*speed,.009)),(.66,(.133*speed,.179*speed,.018)),
                       (.85,(.347,.339,.057)))
        leaf.set('Base Color',ramp)
        leaf.bump(grain,.000076)
        # A thin real blade scatters low sun through its underside.
        trans=leaf.make('BsdfTranslucent')
        leaf.connect(trans,0,ramp)
        mix=leaf.make('MixShader')
        for k,value in enumerate((.29,leaf.bs.outputs[0],trans.outputs[0])):leaf.connect(mix,k,value)
        leaf.tree.links.new(mix.outputs[0],leaf.tree.nodes['Material Output'].inputs[0])
        leaves.append(leaf.finish())
    vein=material('Silken vein',(.11,.153,.027),.74)
    def blade(origin,direction):
        parent=g.parent
        group=g.group('Petiole',origin)
        g.parent=group
        mat=rng.choice(leaves)
        length=U(.046,.089)
        w=length*U(.19,.26)
        twist=U(-.92,.94)
        def shape(a,t):
            width=w*np.sin(pi*t)**.863*(.82+.39*t)*(.987+.022*np.sin(t*168+sin(twist)*17))
            x=length*t+.009
            y=width*a
            angle=twist*(t-.31)
            z=.013*np.sin(t*3.61)+.0052*np.abs(a)*np.sin(t*pi)-.021*t*t+.0013*np.sin(11*t)*a
            return x,y*np.cos(angle)-z*np.sin(angle),z*np.cos(angle)+y*np.sin(angle)
        a,t=np.meshgrid(np.linspace(-1,1,14),np.linspace(0,1,77))
        surface('Plum leaf • blade',mat,*shape(a,t),True)
        xx,yy,zz=shape(np.zeros(33),np.linspace(0,1,33))
        g.cord(vein,[(0,0,0),*zip(xx,yy,zz+.00019)],.00031)
        for j in range(6):
            for side in (-1,1):
                v=np.linspace(0,1,8)
                xx,yy,zz=shape(v*side*.77,.118+j*.11+v*.082+v*v*.043)
                g.cord(vein,list(zip(xx,yy,zz+.00012)),.000093)
        g.parent=parent
        phase=U(0,tau)
        bias=U(-.78,.57)
        pitch=U(-.16,.59)
        for f in range(0,end+5,3):
            wind=sin(.17*f)+.44*cos(.283*f+phase)
            gust=sin(.091*f+.35)
            pose(group,f,r=(bias+.28*wind+.13*gust,pitch+.25*wind,direction+.24*gust+.12*sin(.37*f+phase)))
    root=g.group('Plum • in wind',(-.386,.067,.109))
    g.parent=root
    controls=[(0,0,0),(.133,-.035,-.06),(.251,-.043,-.056),(.365,-.052,-.079),
              (.479,-.073,-.062),(.587,-.088,-.041),(.721,-.091,-.081)]
    # Loft one continuous weathered limb. The bark crosses the knuckles.
    from mathutils import noise
    pts=[];faces=[]
    points=list(map(V,controls))
    for i in range(541):
        u=i/90
        idx=min(int(u),len(points)-2)
        v=u-idx
        p=points[max(0,idx-1)]
        a,b=points[idx:idx+2]
        c=points[min(idx+2,len(points)-1)]
        centre=a.lerp(b,v)+(v*(1-v)**2*(b-p)-v*v*(1-v)*(c-a))*.14
        radius=(.01271-.00153*u)*(1+.135*exp(-((v-.676)/.133)**2)+.049*cos(17*u))
        for j in range(49):
            angle=tau*j/49
            off=V((0,cos(angle),sin(angle)))
            h=noise.fractal(69*centre+off*.87,.95,2.07,5)
            rr=radius*(1+.113*h+.035*cos(angle*7+1.83*u))
            k=len(pts)
            pts.append(centre+rr*off+V((0,.00085*sin(8*u),.0011*sin(13*u))))
            if i:
                n=k+1 if j<48 else k-48
                faces.append((k-49,n-49,n,k))
    g.form(bark,pts,faces,smooth=True,name='Old wood • spurs')
    for i in range(len(controls)-1):
        a,b=V(controls[i]),V(controls[i+1])
        for side in (-1,1):
            p=a.lerp(b,U(.39,.99))
            q=p+V((U(.037,.087),side*U(.026,.056),side*U(.026,.066)))
            if i==3 and side<0:continue
            g.rod(bark,p,q,.0023,.00076)
            g.oval(bark,q,(.00157,.00176,.00154),n=13)
            for j in range(4):
                blade(p.lerp(q,.33+.22*j),.41+side*j*1.57+U(-.41,.48))
    for p in [( .416,-.066,-.073),(.212,-.039,-.061)]:
        hanging=g.group('Ume',p)
        g.parent=hanging
        g.parent=g.group('Fruit',(-.005,-.002,-.043))
        ume()
        for f in range(0,end+9,5):
            pose(hanging,f,r=(.092*sin(.23*f),.15*sin(.171*f+.31),.119*cos(.17*f)))
        g.parent=root
    g.parent=None
    for f in range(0,end+6,4):
        pose(root,f,r=(.084*sin(.112*f),.034*sin(.171*f-.32),.024*sin(.13*f)))
    dolly((-.123,-.76,.012),(.069,-.713,-.041),(-.042,.002,.019),74,6.4,(.021,-.01,.014),(.021,.009,.009))
    cam.data.dof.aperture_fstop=3.11
    for o in s.objects:
        if o.name.startswith('Ume') and o.location.x>.39:
            cam.data.dof.focus_object=next(o for o in o.children if o.name.startswith('Fruit'))
            break


def closing():
    from stages import grove
    illuminate(True,True)
    grove('plum',2.143)
    boards(7,3)
    # Two small feet and a shallow rim distinguish the wooden saucers from the boards.
    elm=wood('Polished elm')
    shade=material('Shaded edge',(.029,.014,.007),.461,texture=26)
    g.cube(wood('Doorpost',2),(-.482,.044,.308),(.081,.093,1.201),.009)
    g.cube(shade,(.671,1.413,.736),(.183,.142,2.082))
    g.cube(shade,(0,.36,-.083),(3.,.078,.112),.006)
    warmth=light('Light through the boughs',(.419,.461,.24),(0,0,.039),(1.,.763,.435),19,.191)
    light('Paper screen',(-.517,-.24,.081),(-.03,0,.05),(1,.83,.634),4,.343)
    sunlight((.463,.628,.67),4.86,.076)
    dapples((.573,.63,.697),.328,119)
    # Clay, ash glaze, dark speckle and the fine crackle of a fired surface.
    def glaze(pale):
        h=Surface('Rice straw glaze' if pale else 'Celadon',rough=.33,coat=.37)
        pores=h.noise(1064,2,.629)
        loose=h.noise(496,4,.613)
        reduction=h.noise(39,5,.671,distort=.246)
        patches=h.mix(.39,reduction,loose)
        shades=((.061,.043,.031),(.316,.242,.168),(.608,.541,.417),(.838,.794,.676)) if pale else (
            (.006,.014,.017),(.034,.068,.059),(.124,.213,.206),(.372,.423,.384))
        paint=h.ramp(patches,*zip((.21,.371,.526,.762),shades))
        chips=h.ramp(loose,(.661,0),(.718,.767),(.806,.98))
        vor=h.make('TexVoronoi')
        vor.feature='DISTANCE_TO_EDGE'
        h.connect(vor,'Scale',137)
        h.connect(vor,'Vector',h.vector('ADD',h.coord,h.calc('MULTIPLY',h.noise(187),.00273)))
        cracks=h.ramp(vor.outputs['Distance'],(.007,.33 if pale else .134),(.018,0))
        iron=h.mix(h.calc('MAXIMUM',chips,cracks),paint,(.062,.039,.019,1))
        h.set('Base Color',iron)
        h.set('Roughness',h.ramp(reduction,(.293,.181),(.684,.337)))
        h.set('Coat Roughness',.168)
        h.bump(h.mix(.23,h.mix(.21,reduction,loose),pores),.00024,.52)
        return h.finish()
    foot=material('Unglazed clay',(.147,.066,.029),.886,texture=63)
    edge=material('Iron oxide',(.072,.038,.016),.217,texture=25,coat=.437)
    infusion=Surface('Infusion',(.066,.048,.006),rough=.063,coat=.54)
    infusion.set('IOR',1.33)
    infusion.set('Coat IOR',1.33)
    infusion.set('Base Color',infusion.ramp(infusion.noise(31,3),(.32,(.029,.017,.001)),(.59,(.156,.116,.009))))
    infusion.set('Coat Roughness',.031)
    infusion.bump(infusion.noise(71,3),.000033,.372)
    beverage=infusion.finish()
    for j,(x,y,r,h) in enumerate([(-.081,.043,.041,.074),(.079,-.037,.0485,.063)]):
        profile=[(0,.036),(.001,.049),(.003,.064),(.007,.073),(.0086,.0724),
                 (.0093,.071),(.0064,.061),(.0052,.044),(.0053,.001)]
        g.lathe(elm,(x,y,.00076),[(z,w,w) for z,w in profile],139)
        for w in (.043,.045,.068,.071):
            g.cord(shade,[(x+w*cos(t),y+w*sin(t),.0065 if w<.06 else .00839) for t in np.linspace(0,tau,152)],.00053)
        clay=glaze(j)
        profile=[(.0,.222),(.0,.486),(.031,.503),(.093,.491),(.12,.567),(.15,.707),
            (.204,.817),(.337,.904),(.46,.937),(.58,.946),(.686,.951),(.79,.969),
            (.93,.99),(.978,1.0),(.994,.99),(1.,.958),(.991,.918),(.952,.911),
            (.86,.901),(.66,.88),(.41,.843),(.266,.742),(.207,.578),(.191,.02)]
        coords=np.array(profile)
        rings=np.linspace(0,len(profile)-1,172)
        def curve(seq,t):
            # Cubic interpolation on the potter's profile.
            i=np.floor(t).astype(int)
            v=t-i
            A,B,C,D=[seq[np.clip(i+k,0,len(seq)-1)] for k in (-1,0,1,2)]
            return B+.5*v*((C-A)+v*(2*A-5*B+4*C-D+v*(-A+3*B-3*C+D)))
        a,t=np.meshgrid(np.linspace(0,tau,213),rings)
        u=curve(coords[:,0],t)
        w=curve(coords[:,1],t)
        wheel=.0062*np.sin(69*u+np.cos(a))+.0039*np.sin(121*u+np.cos(3*a))
        wobble=.012*np.sin(3*a+3*u+j)+.0067*np.cos(7*a-.981*u)+.0033*np.sin(11*a-2*u)
        rad=r*w*(1+wobble+wheel)
        z=h*u+.0064+u**2*(.00068*np.sin(4*a+j)+.00047*np.cos(9*a))
        cup=surface('Yunomi',clay,x+rad*np.cos(a),y+rad*np.sin(a),z)
        cup.data.materials.append(foot)
        cup.data.materials.append(edge)
        phase=rings[:-1,None]+np.zeros_like(t[:-1,:-1])
        cut=np.where(phase<4.5+.35*np.cos(a[:-1,:-1]*3),1,
                    np.where(abs(phase-14.54)<.619,2,0))
        cup.data.polygons.foreach_set('material_index',cut.astype('i').ravel())
        level=.0064+h*.813
        g.lathe(beverage,(x,y,level),[(-.004,r*.943,r*.943),(.0009,r*.926,r*.926),
                (.00013,r*.892,r*.892),(0,r*.787,r*.787),(0,.0001,.0001)],143)
        steam(x,y,level,r,j)
    dolly((-.109,-.611,.207),(.019,-.697,.188),(.0,.0,.072),64,6.7,(.032,-.011,.05),
          (.006,.0,.079))

def steam(x,y,z,r,index):
    """Volumetric plumes in separate air columns, with buoyant, advected density."""
    h=Surface('Steam • '+str(index))
    output=h.tree.nodes['Material Output']
    for link in list(output.inputs['Surface'].links):h.tree.links.remove(link)
    p=h.coord
    position=h.vector('ADD',p,(0,0,.083))
    split=h.make('SeparateXYZ')
    h.connect(split,0,position)
    height=split.outputs[2]
    drift=h.make('VectorMath')
    drift.operation='ADD'
    h.connect(drift,0,position)
    for f in [1,end]:
        drift.inputs[1].default_value=(.11*f/end,index*1.23,-.351*f/end)
        drift.inputs[1].keyframe_insert('default_value',frame=f)
    linear(h.tree.animation_data.action)
    velocity=h.vector('MULTIPLY',drift.outputs[0],(1.,1.,.52))
    broad=h.noise(29,4,.547,velocity,.51)
    small=h.noise(77,2,.51,velocity,.413)
    puff=h.ramp(h.mix(.29,broad,small),(.415,0),(.557,.24),(.697,1))
    wander=h.vector('MULTIPLY',h.calc('SUBTRACT',broad,.5),(.058,.014,.0))
    mask=h.vector('MULTIPLY',h.vector('ADD',position,wander),(1.,1.,0.))
    length=h.make('VectorMath')
    length.operation='LENGTH'
    h.connect(length,0,mask)
    fade=h.ramp(length.outputs['Value'],(.008,.85),(.023,.47),(.045,.0))
    vertical=h.ramp(height,(0,.0),(.018,1),(.089,.41),(.161,0))
    density=h.calc('MULTIPLY',h.calc('MULTIPLY',puff,fade),vertical)
    volume=h.make('VolumePrincipled')
    h.connect(volume,'Color',(.874,.784,.613,1))
    h.connect(volume,'Density',h.calc('MULTIPLY',density,4.7))
    h.connect(volume,'Anisotropy',.411)
    h.connect(volume,'Emission Strength',h.calc('MULTIPLY',density,3.14))
    h.connect(volume,'Emission Color',(1,.787,.483,1))
    h.tree.links.new(volume.outputs[0],output.inputs['Volume'])
    g.cube(h.finish(),(x,y,z+.083),(.134,.14,.166))


if key=='dirt':dirt()
elif key=='tea':closing()
elif key=='wind':plum_branch()
elif key=='water':stream()
elif key=='book':book()
elif key in ('broom','sweep'):sweep()
else:raise ValueError(key)
render()
