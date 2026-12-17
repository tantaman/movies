"""Haru at 38. Parametric head in portrait coordinates, converted to metres."""
from math import pi, tau, sin, cos, radians
from pathlib import Path
from random import Random
import sys
import numpy as np
import bpy
from mathutils import Vector

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here.parents[2]), str(here)]
bpy.ops.wm.read_factory_settings(use_empty=True)
import world as geo
from studio.geometry import material, aim
scene = bpy.context.scene
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
out = here.parents[2]/'renders/001-haru/face'
out.mkdir(parents=True, exist_ok=True)
draft = 'draft' in args
rng = Random(390)
U = rng.uniform
scale = .000196
family = globals().get('family',False)
macro = globals().get('eye_insert',False)
young = family in ('boy','youth','son','girl')
female = family in ('wife','bride')
atlas_file=globals().get('atlas_file','haru-38.png')
photo = bpy.data.images.load(str(here.parent/'art/face'/atlas_file))
photo.pack()

def xyz(x,y,d):
    return (x*scale,-d*scale,(530-y)*scale)

def surface(name, mat, x,y,d,u=None,v=None,reverse=False):
    """Structured grids for the face, ear and eyes. Rows go down the reference."""
    rows,cols=x.shape
    pts=np.stack(xyz(x,y,d),axis=-1).reshape(-1,3)
    a=np.arange((rows-1)*cols).reshape(-1,cols)[:,:-1].flatten()
    faces=np.stack((a,a+cols,a+cols+1,a+1),axis=-1)
    if reverse: faces=faces[:,::-1]
    obj=geo.form(mat,pts.tolist(),faces.tolist(),smooth=True,name=name)
    if u is not None:
        uv=obj.data.uv_layers.new(name='Portrait')
        coords=np.stack((u/1254,1-v/1254),axis=-1).reshape(-1,2)
        uv.data.foreach_set('uv',coords[faces.flatten()].astype('f').ravel())
    return obj

def shader(name, color, rough=.53, amount=.3):
    m=material(name,color,rough)
    t=m.node_tree
    s=t.nodes.get('Principled BSDF')
    s.inputs['Subsurface Weight'].default_value=amount
    s.inputs['Subsurface Scale'].default_value=.0014
    s.inputs['Specular IOR Level'].default_value=.32
    n=t.nodes.new('ShaderNodeTexNoise')
    n.location=(-600,-460)
    n.inputs['Scale'].default_value=255
    n.inputs['Detail'].default_value=3
    b=t.nodes.new('ShaderNodeBump')
    b.location=(-320,-460)
    b.inputs['Strength'].default_value=.29
    b.inputs['Distance'].default_value=.00014
    t.links.new(n.outputs['Fac'],b.inputs['Height'])
    t.links.new(b.outputs[0],s.inputs['Normal'])
    return m

def portrait(name,rough=.49,sss=.32):
    m=shader(name,(.32,.139,.079),rough,sss)
    t=m.node_tree
    image=t.nodes.new('ShaderNodeTexImage')
    image.image=photo
    image.extension='EXTEND'
    image.location=(-540,250)
    t.links.new(image.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color'])
    return m

skin=portrait('Haru • portrait complexion',.48,.41)
flesh=shader('Haru • neck',(.32,.15,.083))
dark=material('Hair • ink',(.008,.007,.007),.64)
black=material('Root',(.003,.002,.002),.51)
head=geo.group('Haru • head',(0,0,0))
geo.parent=head

def profile(t,keys):
    """Cubic interpolation with monotone slopes at local extrema."""
    xs,ys=np.array(keys,dtype=float).T
    slopes=np.diff(ys)/np.diff(xs)
    m=np.r_[slopes[0],np.where(slopes[:-1]*slopes[1:]>0,
                 2*slopes[:-1]*slopes[1:]/(slopes[:-1]+slopes[1:]+1.e-15),0),slopes[-1]]
    i=np.clip(np.searchsorted(xs,t)-1,0,len(xs)-2)
    span=xs[i+1]-xs[i]
    v=np.clip((t-xs[i])/span,0,1)
    return ys[i]+(ys[i+1]-ys[i])*v*v*(3-2*v)+span*v*(1-v)*((1-v)*m[i]-v*m[i+1])

def width(y):
    if female and not young:
        return profile(y,[(-106,2),(-91,110),(-46,217),(33,311),(150,367),
            (320,395),(444,387),(570,372),(680,356),(799,320),
            (920,270),(1015,200),(1080,127),(1113,67),(1125,2)])
    if young:
        # One uninterrupted cheek-to-chin arc. The adult profile has a separate
        # angular masseter and a hollow under the cheekbone.
        cranium=profile(y,[(-106,2),(-91,110),(-46,217),(33,311),(150,367),
                           (320,392),(444,386),(510,381),(560,380)])
        t=np.clip((y-560)/565,0,1)
        jaw=2+378*np.sqrt(np.maximum(0,1-t**2.34))
        return np.where(y<560,cranium,jaw)
    return profile(y,[(-106,2),(-91,110),(-46,217),(33,311),(150,367),
        (320,395),(444,391),(550,380),(630,368),(760,331),(868,314),
        (922,294),(990,243),(1053,175),(1095,118),(1115,74),(1125,2)])

def plane(y):
    if young:
        return profile(y,[(-106,-39),(-60,142),(24,253),(170,365),(285,411),
            (396,431),(452,433),(515,421),(620,432),(724,439),(847,438),
            (943,425),(1010,412),(1068,392),(1107,357),(1125,327)])
    return profile(y,[(-106,-39),(-60,142),(24,253),(170,365),(285,411),
        (396,432),(451,435),(510,417),(590,427),(661,435),(740,441),
        (807,455),(854,462),(890,461),(945,447),(970,440),(1040,459),
        (1088,432),(1114,387),(1125,327)])

def gauss(x,w):
    return np.exp(-(x/w)**2)

def relief(x,y):
    a=np.abs(x)
    # Zygomatic arch, orbit, lower rim, brow and glabella.
    d=24*gauss(a-217,101)*gauss(y-633,93)
    d-=17*gauss(a-254,72)*gauss(y-775,98)
    d-=17*gauss(a-156,91)*gauss(y-523,56)
    d+=8*gauss(a-145,113)*gauss(y-444,43)
    d+=8*gauss(a-115,84)*gauss(y-557,13)
    d-=6*gauss(a-150,76)*gauss(y-577,9)
    d-=6*gauss(a-31,6)*gauss(y-431,39)
    # Paired nasal bones, tip, alar wings, nostril sill, philtrum.
    bridge=profile(y,[(366,0),(444,19),(500,50),(587,88),(649,114),
                      (699,140),(720,137),(741,106),(765,33),(777,0)])
    d+=bridge*gauss(a,profile(y,[(420,60),(560,42),(654,47),(729,62),(775,24)]))
    d+=57*gauss(a-68,29)*gauss(y-732,32)
    d-=16*gauss(a-55,17)*gauss(y-747,8)
    d-=11*gauss(a-96,11)*gauss(y-741,33)
    d+=8*gauss(a-17,10)*gauss(y-811,32)
    d-=4*gauss(a,12)*gauss(y-811,26)
    d-=8*gauss(a-96-.43*(y-767),12)*gauss(y-817,71)
    # Maxilla and masseter; the corners of the mouth turn away from camera.
    d+=8*gauss(a-69,68)*gauss(y-826,72)
    d-=13*gauss(a-166,64)*gauss(y-914,122)
    d+=12*gauss(a-231,63)*gauss(y-869,83)
    seam=888-3*gauss(a-52,26)
    d+=14*gauss(a,108)*gauss(y-seam+20,15)
    d+=18*gauss(a,100)*gauss(y-seam-19,19)
    d-=10*gauss(a,126)*gauss(y-seam,4)
    d-=10*gauss(a-122,15)*gauss(y-892,17)
    d+=9*gauss(a,94)*gauss(y-1038,55)
    if female:
        d*=.62
        d+=12*gauss(a-201,130)*gauss(y-682,122)
        d+=8*gauss(a,66)*gauss(y-702,48)
        if family=='wife':
            d-=7*gauss(a-91-.56*(y-760),12)*gauss(y-850,96)
    if young:
        # Keep the lip detail on the muzzle. Extending its horizontal seam
        # over the full facial plane makes a ridge when the boy turns.
        d=19*gauss(a-179,141)*gauss(y-722,169)
        d-=13*gauss(a-155,102)*gauss(y-519,55)
        d+=5*gauss(a-143,120)*gauss(y-435,51)
        d+=5*gauss(a-150,78)*gauss(y-562,16)
        d+=.50*bridge*gauss(a,54)+10*gauss(a,58)*gauss(y-702,37)
        d+=30*gauss(a-63,33)*gauss(y-731,30)
        d-=12*gauss(a-51,18)*gauss(y-749,10)
        d+=4*gauss(a-17,12)*gauss(y-812,35)
        d+=13*gauss(a,104)*gauss(y-880,84)
        lips=10*gauss(y-seam+17,17)+13*gauss(y-seam-19,20)-5*gauss(y-seam,5)
        d+=lips*np.exp(-(a/86)**4)
        d-=4*gauss(a-101,14)*gauss(y-896,19)
        d+=13*gauss(a,124)*gauss(y-1030,64)
    return d

def depth(x,y):
    # Flatten the facial plane towards the cheekbones, turning steeply at temples.
    u=np.minimum(np.abs(x)/width(y),1)
    curve=np.sqrt(np.maximum(0,1-u*u))
    center=profile(y,[(-106,-39),(738,-34),(897,24),(1008,150),(1100,279),(1125,327)])
    return center+(plane(y)-center)*curve*(1+.27*u*u)+relief(x,y)*curve**.5

def lidbounds(x):
    a=np.abs(x)
    t=np.clip((a-154)/71,-1,1)
    cap=np.maximum(0,1-t*t)**.82
    base=532-7*t-np.sign(x)*1.25
    if family:
        lift=(27 if young else 22 if female else 19)*cap
        # A slight difference in slope between the two lids. Round the
        # openings toward the nasal canthi without widening either eye.
        base-=(3.04*t+1.3*cap*cap)*cap
        return base-lift,base+(17 if young else 15)*cap,cap
    return base-15*cap,base+12*cap,cap

def sculpt():
    # Split the two eyelid boundaries onto adjacent rows in the head grid.
    angles=np.linspace(-pi/2,pi/2,441)
    y0=np.r_[np.arange(-106,450,3),np.arange(450,598,1),np.arange(598,1125,2),1125]
    ang,y=np.meshgrid(angles,y0.astype(float))
    x=width(y)*np.sin(ang)
    top,bot,cap=lidbounds(x)
    above=y<=529
    blend=np.clip(1-np.abs(y-529.5)/62,0,1)
    y+=np.where(above,top-529,bot-530)*blend
    x=width(y)*np.sin(ang)
    d=depth(x,y)
    # Convex lid surfaces surround the opening and meet the eye at both corners.
    top,bot,cap=lidbounds(x)
    dx=np.abs(x)-154
    rr=80**2-dx**2-(y-525)**2
    # At macro scale the slope at a clipped sphere's edge reads as a
    # second lid. Blend into the orbit before the tangent goes vertical.
    arc=np.sqrt(.5*(rr+np.hypot(rr,287))) if macro else np.sqrt(np.maximum(0,rr))
    rim=335+arc-.18*dx
    off=np.maximum(0,np.maximum(top-y,y-bot))
    weight=gauss(off,23)*np.maximum(0,np.minimum(1,(81-abs(dx))/14))
    if macro:
        blend=np.clip((84-abs(dx))/23,0,1)
        weight=gauss(off,23)*blend**2*(3-2*blend)
    d=d*(1-weight)+(rim+6)*weight
    # Smoothly fit the eyelids over the upper and lower halves of the globe.
    radius=(dx/79)**2+((y-525)/43)**2
    shell=rim+7-140*np.maximum(0,radius-.78)**2
    d=np.where(radius<1.89,.5*(d+shell+np.sqrt((d-shell)**2+5)),d)
    if family:
        # Fold following the upper lid, with a narrow ridge along the
        # lower waterline. Let both subside before the temples.
        taper=gauss(dx,63)*np.maximum(0,1-(dx/85)**6)
        high=top-y
        low=y-bot
        d+=taper*(2.33*gauss(high-8,8)-3.11*gauss(high-16,3.1)
                  +1.81*gauss(low-4.3,4)-1.03*gauss(low-9,4))
    uv=637+x
    uv-=np.sign(x)*np.maximum(0,np.abs(x)-308)*np.clip((y-710)/82,0,1)*.46
    obj=surface('Face • forehead to mandible',skin,x,y,d,uv,y)
    import bmesh
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    bm.faces.ensure_lookup_table()
    seam=int(np.where(y0==529)[0][0])
    holes=[bm.faces[seam*(len(angles)-1)+i] for i in range(len(angles)-1)
           if 83<abs(x[seam,i:i+2].mean())<225]
    bmesh.ops.delete(bm,geom=holes,context='FACES_ONLY')
    bm.to_mesh(obj.data)
    bm.free()
    # Close the rear cranium, narrowing to the nape below the ears.
    b,y=np.meshgrid(np.linspace(pi/2,3*pi/2,121),y0.astype(float))
    center=profile(y,[(-106,-39),(738,-34),(897,24),(1008,150),(1100,279),(1125,327)])
    back=profile(y,[(-106,0),(32,360),(390,467),(648,422),(792,341),(1010,181),(1125,0)])
    xx=width(y)*np.sin(b)
    surface('Occiput',skin,xx,y,center+back*np.cos(b),637+np.sign(xx)*np.minimum(331,width(y)*.92)+np.cos(b)*np.sign(xx)*115,y)

def eyes():
    sclera=shader('Sclera',(.103,.085,.079),.28,.11)
    iris=material('Dark brown',(.048,.022,.009),.16,texture=5)
    edge=material('Limbus',(.008,.004,.003),.23)
    pupil=material('Pupil',(.001,.0006,.0004),.095)
    for side in [-1,1]:
        eye=geo.group('Gaze • '+str(side),xyz(154*side,525,335))
        geo.parent=eye
        # Shallow anterior cap with scleral margins extending behind the lids.
        u,v=np.meshgrid(np.linspace(-75,75,471 if macro else 96),np.linspace(-36,36,221 if macro else 49))
        z=np.sqrt(np.maximum(0,80**2-u*u-v*v))-.18*u*side
        z-=160*np.maximum(0,(u/79)**2+(v/43)**2-.78)**2
        surface('Sclera',sclera,u,530+v,z)
        for name,mat,rad,offset in [('Iris rim',edge,29,.42),('Iris',iris,26,.77),('Pupil',pupil,12,1.2)]:
            r,a=np.meshgrid(np.linspace(.05,rad,112 if macro else 34 if family else 14),
                            np.linspace(0,tau,769 if macro else 321 if family else 65))
            if family: r*=1.211 if young else 1.158 if female else 1.14
            x=r*np.cos(a)+side*2-2
            y=r*np.sin(a)+(0 if family else 5)
            z=np.sqrt(80**2-x*x-y*y)-.18*x*side+offset+3*gauss(r,25)-160*np.maximum(0,(x/79)**2+(y/43)**2-.78)**2
            surface(name,mat,x,530+y,z,reverse=True)
        geo.parent=head

def ears():
    for sign in [-1,1]:
        a,t=np.meshgrid(np.linspace(0,tau,97),np.linspace(.002,1,51))
        y=628-140*t*np.cos(a)
        w=59+15*np.cos(a)
        x=sign*(386+17*np.cos(a)+w*t*np.sin(a))
        z=6+35*gauss(t-.84,.14)+24*gauss(t-.49,.18)+22*gauss(y-738,35)-32*t*np.sin(a)
        surface('Auricle',skin,x,y,z,635+x*.984,628+(y-628)*.91,reverse=sign>0)

def groom():
    # Sweep the roots around the skull, then gather the lengths at the nape.
    def scalp(a,t):
        line=profile(np.abs(a),[(0,145),(.29,121),(.53,137),(.74,194),(.89,318),
                                (1.12,403),(1.28,523),(1.49,491),(1.69,521),(2.08,746),(pi,853)])
        y=line-(line+106)*np.sin(t*pi*.5)
        x=width(y)*np.sin(a)
        center=profile(y,[(-106,-39),(738,-34),(897,24)])
        b=profile(y,[(-106,0),(32,360),(390,467),(648,422),(792,341),(1010,181)])
        d=np.where(abs(a)<pi/2,depth(x,y),center+b*np.cos(a))
        return x,y,d

    a,t=np.meshgrid(np.linspace(-pi,pi,151),np.linspace(0,1,102))
    x,y,d=scalp(a,t)
    lift=np.minimum(t*6,1)
    surface('Tied hair • foundation',dark,x*(1+.052*lift),y-22*t,d*(1+.049*lift),reverse=True)
    geo.oval(dark,xyz(0,96,-389),(.039,.035,.032),n=32)
    geo.oval(black,xyz(0,130,-344),(.036,.027,.019),n=32)
    colors=[material('Lock',col,.43) for col in [
        (.007,.005,.005),(.015,.011,.008),(.023,.017,.014),(.039,.032,.027)]]
    def strands(label):
        data=bpy.data.curves.new(label,'CURVE')
        data.dimensions='3D'
        data.bevel_depth=scale
        data.bevel_resolution=0
        data.resolution_u=2
        for m in colors: data.materials.append(m)
        geo.place(bpy.data.objects.new(label,data),(0,0,0))
        return data
    def thread(data,line,r,idx):
        path=data.splines.new('POLY')
        path.points.add(len(line)-1)
        path.material_index=idx
        for j,(p,coord) in enumerate(zip(path.points,line)):
            p.co=(*xyz(*coord),1)
            p.radius=r*min(1,.08+(len(line)-j-1)*.22,.18+j*.43)
    data=strands('Groom • swept hair')
    n=3950
    start=np.array([U(-pi,pi) for _ in range(n)])[:,None]
    phase=np.array([U(0,tau) for _ in range(n)])[:,None]
    t=np.linspace(0,1,43)[None,:]
    a=start+np.sin(start)*t*(.92+.14*np.sin(phase))+.051*np.sin(phase+6*t)+.31*np.sin(t*pi)
    x,y,d=scalp(a,t)
    w=np.sin(pi*t)
    k=1+(.121+.045*np.sin(phase)+.028*np.sin(10*start+4*t))*np.minimum(6*t,1)
    xx=x*k
    yy=y-43*t+10*np.cos(phase+5*t)-8*w*np.cos(a*10)
    dd=d*k
    # Pull strands over the back of the head, away from a polar singularity.
    blend=np.maximum(0,(t-.54)/.46)**2
    xx=xx*(1-.58*blend)
    yy=yy+230*blend**2
    dd=dd*(1-blend)-395*blend
    for i in range(n):
        thread(data,list(zip(xx[i],yy[i],dd[i])),U(.56,1.74),rng.choice([0,0,0,1,1,2,3]))
    for j in range(0 if young else 380):
        phi=U(0,tau)
        radius=U(156,212)
        line=[]
        for a in np.linspace(0,tau,51):
            line.append((radius*cos(a),90+radius*.82*sin(a)*cos(phi),-390+radius*.92*sin(a)*sin(phi)))
        thread(data,line,U(.7,2.1),rng.choice([0,1,2]))
    for j in range(110):
        sign=rng.choice([-1,1])
        u=U(.005,.99)
        i=int(u*(n-1))
        line=[]
        for k,(a,b,c) in enumerate(zip(xx[i],yy[i],dd[i])):
            h=sin(k*pi/42)
            line.append((a*(1+.095*h)+sign*h*11,b-22*h,c*(1+.074*h)))
        thread(data,line,U(.33,.96),rng.choice([0,0,1]))
    loose=strands('Groom • wisps')
    for sign in (-1,1):
        for base in (253,278,312,349):
            for j in range(10):
                angle=U(0,pi)
                height=U(340,665) if j<4 else U(160,425)
                line=[]
                for t in np.linspace(0,1,40):
                    x=sign*(base+sin(t*7+angle)*26+28*t)
                    y=168+height*t
                    z=(390-(base-255)*1.65)-t*78+sin(9*t+angle)*18
                    line.append((x,y,z))
                thread(loose,line,U(.29,1.04),rng.choice([0,0,1]))
    for sign in (-1,1):
        for j in range(36):
            a=U(-.5,.6)
            root=U(192,253)
            line=[]
            length=U(435,591)
            for t in np.linspace(0,1,50):
                x=sign*(root+63*t+37*sin(6*t+a))
                y=66+t*length
                z=279+118*sin(t*pi*1.12)+18*cos(9*t+a)+U(-1,1)
                line.append((x,y,z))
            thread(loose,line,U(.25,.79),rng.choice([0,0,1,2]))
    # A few stray hairs break the swept silhouette.
    for i in range(65):
        sign=rng.choice([-1,1])
        angle=U(.1,1.25)
        line=[]
        for j in range(23):
            t=j/22
            line.append((sign*(226+130*t+33*sin(6*t+angle)),112-194*sin(t*pi)+t*162,
                         256-202*t+58*cos(t*3+angle)))
        thread(loose,line,U(.21,.57),0)
    if family and family!='scholar': return
    beard=strands('Groom • facial hair')
    for kind,n in [('chin',790),('lip',590),('brow',610)]:
        x=np.array([U(-1,1) for _ in range(n)])
        if kind=='chin':
            x*=151
            y=U(0,1)+np.array([U(1039,1103) for _ in range(n)])-.0017*x*x
        elif kind=='lip':
            x=np.sign(x)*(abs(x)*125+12)
            y=np.array([U(776,812) for _ in range(n)])+.0038*x*x
        else:
            x=np.sign(x)*(abs(x)*210+60)
            y=np.array([U(421,456) for _ in range(n)])+.002*(abs(x)-170)**2
        d=depth(x,y)
        for u,v,z in zip(x,y,d):
            side=1 if u>0 else -1
            dx=U(8,33)*side if kind!='chin' else U(-5,5)
            dy=U(-26,-6) if kind=='brow' else U(10,33)
            if family=='scholar' and kind=='chin':
                dy*=3.8
                dx-=u*.21
            line=[(u,v,z-2),(u+dx*.46,v+dy*.38,z+3),(u+dx,v+dy,z+U(1,7))]
            thread(beard,line,U(.27,.73),rng.choice([0,0,1,2]))

def set_light(name,pos,target,col,power,size):
    bpy.ops.object.light_add(type='AREA',location=pos)
    light=bpy.context.object
    light.name=name
    light.data.energy=power
    light.data.size=size
    light.data.color=col
    aim(light,target)
    return light

def lashes():
    # A fine wet lower margin catches the sky below each iris.
    rim=material('Tear film',(.099,.043,.028),.18,coat=.32)
    for side in (-1,1):
        x=np.linspace(93,216,41)*side
        top,bot,cap=lidbounds(x)
        for y in [top,bot]:
            dx=abs(x)-154
            d=341+np.sqrt(np.maximum(0,80**2-dx**2-(y-525)**2))-.18*dx
            if family:
                d+=1.44 if y is top else 1.89
            geo.cord(rim if y is bot else black,[xyz(*p) for p in zip(x,y,d)],.00017)
            if y is top:
                for u,v,z in zip(x,y,d):
                    if family:
                        # Side-swept lashes. At the outside corner they turn up.
                        length=U(11,22)*min(1,(abs(u)-77)/55)
                        geo.cord(black,[xyz(u,v,z),xyz(u+side*3,v+2,z+length*.77),
                            xyz(u+side*U(5,11),v-U(.4,8),z+length)],U(.000032,.000073))
                    else:
                        geo.cord(black,[xyz(u,v,z),xyz(u+side*2,v+3,z+7),xyz(u+side*U(3,7),v+1,z+U(9,16))],.000037)

def jacket():
    cloth=material('Work coat • indigo',(.019,.034,.058),.65,texture=42)
    edge=material('Worn hem',(.064,.078,.088),.67,texture=76)
    geo.oval(cloth,(0,.012,-.22),(.222,.124,.086),n=48)
    for side in [-1,1]:
        a,t=np.meshgrid(np.linspace(0,tau,101),np.linspace(0,1,66))
        # A folded standing collar flaring out over the shoulder.
        x=side*(335-158*t+86*np.cos(a)+10*np.sin(8*t+2*a))
        y=1000+438*t+56*np.cos(a)+13*np.sin(7*t)
        d=-216+701*t+95*np.sin(a)+11*np.sin(a*9+6*t)
        surface('Crossed collar',cloth,x,y,d,reverse=side>0)
        for offset in [0,10,25,84]:
            geo.cord(edge,[xyz(side*(337-158*s+offset+10*sin(8*s)),1000+438*s+offset*.58+13*sin(7*s),-216+701*s+97)
                      for s in np.linspace(0,1,20)],.00055)
    wood=material('Split cedar',(.125,.058,.029),.71,texture=12)
    twine=material('Straw binding',(.28,.176,.094),.62,texture=30)
    for j in range(19):
        ang=j*2.4
        r=.013*(j**.5)
        center=Vector((.047+r*cos(ang),.126+r*sin(ang),-.069+r*cos(ang)))
        axis=Vector((.92,.21,.35))
        geo.rod(wood,center-axis*U(.13,.155),center+axis*U(.106,.153),U(.009,.016),U(.008,.014),n=7)
    geo.oval(cloth,(-.083,.021,-.15),(.079,.086,.054),(0,.24,0),n=48)
    for j in range(36):
        r=U(-.009,.009)
        omega=j*tau/36
        geo.cord(twine,[(x+r+.003*sin(i*2.1+omega),y+.002*cos(i*1.9+omega),z+.002*sin(i+omega))
                      for i,(x,y,z) in enumerate([(-.024,.133,-.065),(-.059,.083,-.069),
                      (-.077,.042,-.091),(-.083,.008,-.091),(-.086,-.022,-.099),
                      (-.084,-.055,-.119),(-.081,-.084,-.15),(-.078,-.104,-.205)])],U(.00052,.00132))

def distance_set():
    backdrop=material('Distant hills',(.021,.043,.076),.9,glow=(.012,.024,.045))
    geo.cube(backdrop,(0,4,0),(26,.12,6))
    roof=material('Eaves',(.016,.021,.028),.89,glow=(.005,.009,.015))
    warm=material('Paper light',(.13,.057,.022),glow=(1.25,.61,.24))
    geo.cube(roof,(-2.56,2.8,-.85),(2,.25,1.72))
    geo.cube(roof,(-2.83,2.6,.11),(1.25,.64,.071),rot=(0,-.49,0))
    geo.cube(roof,(-1.79,2.6,.11),(1.25,.64,.071),rot=(0,.49,0))
    for i in range(3):
        for j in range(4):
            geo.cube(warm,(-2.96+.115*i,2.47,-1.06+.15*j),(.068,.012,.089))
    canopy=material('Foliage',(.036,.064,.053),.72,glow=(.007,.015,.021))
    for j in range(240):
        geo.oval(canopy,(U(-3,.7),U(1.22,1.68),U(.09,.48)),(U(.04,.16),.13,U(.06,.16)),n=6)

def setup():
    # Fine beads left by the rain. Bind these to the head in portrait coordinates.
    drop=material('Moisture',(.94,.98,1),.085)
    bsdf=drop.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Transmission Weight'].default_value=1
    bsdf.inputs['IOR'].default_value=1.333
    x=np.array([U(-235,235) for _ in range(168)])
    y=np.array([U(182,382) if i<119 else U(598,715) for i in range(len(x))])
    for a,b,d in zip(x,y,depth(x,y)):
        r=U(.33,1.86)*scale
        geo.oval(drop,xyz(a,b,d-.13),(r,.73*r,r*U(1,1.6)),n=8)
    geo.parent=None
    a,y=np.meshgrid(np.linspace(-pi,pi,121),np.linspace(622,1410,93))
    w=profile(y,[(622,220),(900,252),(1085,260),(1210,306),(1410,461)])
    d=302*np.cos(a)-62+14*np.cos(y*.014+a)*np.sin(a)**2
    surface('Neck',skin,w*np.sin(a),y,d,637+np.sin(a)*242,1144+(y-1060)*.24)
    jacket()
    scene.world=bpy.data.worlds.new('Sky')
    head.rotation_euler.x=radians(14)
    scene.world.color=(.18,.25,.37)
    set_light('Dusk',(-.42,-.56,.55),(0,0,0),(.54,.72,1),6.8,.66)
    set_light('Fill',(.39,-.37,.24),(0,0,0),(.72,.82,1),2.24,.69)
    set_light('Sky rim',(.11,.39,.4),(0,0,0),(.38,.61,1),3.7,.44)
    set_light('Eye light',(-.17,-.49,.145),(0,-.087,0),(.92,.94,1),.81,.072)
    softbox=material('Eye reflection',(.7,.79,1),glow=(12,15,19))
    card=geo.cube(softbox,(-.167,-.39,-.088),(.083,.001,.044))
    card.visible_camera=card.visible_shadow=card.visible_diffuse=False
    distance_set()
    scene.render.engine='CYCLES'
    scene.cycles.samples=6 if draft else 36
    scene.cycles.max_bounces=5
    scene.cycles.use_denoising=True
    scene.render.resolution_x=1600
    scene.render.resolution_y=1000
    scene.render.resolution_percentage=50 if draft else 100
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    for name,pos in [('front',(0,-.87,.006)),('dusk',(.444,-.682,.081)),('profile',(.69,-.483,.023))]:
        bpy.ops.object.camera_add(location=pos)
        camera=bpy.context.object
        camera.name=name
        camera.data.lens=66
        if name=='dusk':
            camera.data.lens=76
            aim(camera,(-.047,-.048,-.036))
        else:
            aim(camera,(0,-.034,-.012))
        camera.data.dof.use_dof=True
        camera.data.dof.focus_distance=(Vector(pos)-Vector((.031,-.086,0))).length
        camera.data.dof.aperture_fstop=5.6 if name=="dusk" else 11
    scene.camera=bpy.data.objects['dusk']
    scene.render.filepath='//portrait.png'
    scene.render.fps=24
    for area in bpy.context.screen.areas if bpy.context.screen else []:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA'
            area.spaces.active.clip_start=.001
            area.spaces.active.overlay.show_overlays=False
    if not draft:
        bpy.ops.wm.save_as_mainfile(filepath=str(out/'haru.blend'))
    if 'source-only' in args:return
    for name in ['front','dusk','profile']:
        if 'single' in args and name!='dusk': continue
        scene.camera=bpy.data.objects[name]
        scene.render.filepath=str(out/(name+('-draft' if draft else '')+'.png'))
        bpy.ops.render.render(write_still=True)

sculpt()
eyes()
lashes()
ears()
if family!='monk': groom()
if not family: setup()
