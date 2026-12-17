"""The square, adjoining houses, seasonal ground and light. Set datum is the lid's stone."""
from math import sin,cos,pi,tau
from random import Random
import bpy
from mathutils import Vector, noise
import numpy as np
from camera import s,key,pose,end,OUT
from studio.geometry import material,aim
from detail import Surface,wood,light,plinth,append_box
from breeze import flex
from wardrobe import surface
import world as g

rng=Random(6291)
U=rng.uniform
snow=key in ('winter','frost','empty')
rain=key in ('rain','lane','broom')
blue=key in ('rain','lane','empty','frost','broom')
morning=key in ('old','shadow','stopped','tea','veranda','wind','porch','together')
floor=g.ground

def ground_mat(wet=False,white=False):
    h=Surface('Snow over earth' if white else 'Tamped clay',rough=.9)
    dust=h.noise(851,3,.56)
    pebbles=h.noise(110,4,.56)
    broad=h.noise(3.3,5,.69,distort=.21)
    bank=h.mix(.27,broad,h.noise(.55,5,.71))
    value=h.mix(.46,h.mix(.32,pebbles,dust),bank)
    earth=h.ramp(value,(.24,(.013,.009,.006)),(.365,(.052,.031,.017)),(.53,(.183,.116,.058)),
                            (.638,(.336,.229,.136)),(.731,(.449,.363,.277)))
    dark=h.ramp(value,(.28,(.016,.013,.011)),(.461,(.046,.039,.031)),
                     (.59,(.108,.093,.069)),(.69,(.212,.179,.134)))
    rough=h.ramp(dust,(.31,.54),(.61,.91))
    gran=h.mix(.38,h.mix(.46,bank,pebbles),dust)
    if white:
        layer=h.ramp(bank,(.267,.018),(.357,.961),(.443,1.))
        crystals=h.ramp(h.mix(.28,value,dust),(.274,(.37,.424,.47)),(.45,(.677,.748,.83)),(.67,(1.,.99,.958)))
        h.set('Base Color',h.mix(layer,dark,crystals))
        h.set('Roughness',rough)
        h.bump(gran,.0032,.5)
    elif wet:
        pools=h.ramp(bank,(.36,.99),(.409,.92),(.437,.013))
        h.set('Base Color',h.mix(pools,dark,(.041,.035,.027,1)))
        h.set('Roughness',h.mix(pools,h.ramp(pebbles,(.29,.21),(.66,.6)),(.106,)*3+(1,)))
        h.set('Coat Weight',h.mix(pools,(.116,)*3+(1,),(.53,.53,.53,1)))
        h.set('Coat Roughness',.094)
        h.bump(h.mix(pools,gran,(.47,.47,.47,1)),.0084,.81)
    else:
        h.set('Base Color',earth)
        h.set('Roughness',rough)
        h.bump(gran,.0046,.75)
    return h.finish()

def earth():
    m=ground_mat(rain,snow)
    pts=[]; faces=[]
    n=211
    for j in range(n):
        y=(j-(n-1)*.5)*.118
        for i in range(n):
            x=(i-(n-1)*.5)*.118
            f=min(1,max(0,(x*x+y*y-1)*.094))
            d=noise.fractal((x*.62,y*.62,.2),.88,2.02,5)
            z=floor+(.014 if snow else -.004)+(.049*f+.004)*d
            k=len(pts)
            pts.append((x,y,z))
            if i and j:faces.append((k-n-1,k-n,k,k-1))
    g.form(m,pts,faces,smooth=True)
    rock=[material('Shale',c,.79,texture=9) for c in [(.079,.061,.037),(.161,.148,.129),(.051,.048,.035),(.238,.219,.189)]]
    for i in range(925 if not snow else 173):
        a=U(0,tau)
        r=U(.17,5.7)
        x,y=r*cos(a),r*sin(a)
        h=U(.004,.047)*(.23 if abs(x)<1.29 and y<3.5 and r>.49 else 1)
        g.oval(rng.choice(rock),(x,y,floor-.004),(h,h*U(.47,1.27),h*U(.42,.78)),(U(0,.5),0,U(0,tau)),n=6)
    for j in range(3):
        pts=[];faces=[]
        for i in range(640):
            while True:
                x=U(-5.5,5.5)
                y=U(-3.5,6.5)
                if (abs(x)>1.8 or abs(y)>3.2) and abs(x-y*.24)>.9 and U(.1,1)<.642+.34*sin(x*3.4+y):break
            scale=U(.17,1.3)*(.47 if snow else 1.)
            for z in range(8):
                a=U(0,tau)
                h=U(.043,.205)*scale
                dx,dy=h*cos(a),h*sin(a)
                k=len(pts)
                pts.extend([(x-.005,y-.005,floor-.019),(x+.005,y+.004,floor-.019),
                             (x+.26*dx+.003,y+.26*dy+.003,floor+.76*h),
                             (x+.26*dx-.003,y+.26*dy-.003,floor+.76*h),
                             (x+dx,y+dy,floor+h)])
                faces.extend([(k,k+1,k+2,k+3),(k+3,k+2,k+4)])
        f=g.form(material('Sedge',[(.063,.097,.026),(.147,.18,.045),(.183,.136,.049)][j]
                    if not snow else (.102,.069,.033),.73),pts,faces)
        flex(f,.015,floor,.196,32+j*3,1.75)

def timber():
    return (wood('Cedar beams'),wood('Cedar posts',2),material('Eave shadow',(.017,.013,.01),.86),
            material('Rammed earth plaster',(.391,.324,.231),.89,texture=41))

def farmhouse(x,y,yaw,w,mats):
    beam,post,dark,lime=mats
    g.parent=g.group('House • frame and thatch',(x,y,floor),(0,0,yaw))
    lightness=(.64,.238,.081) if blue else (.316,.181,.086)
    a=material('Rice paper',(.36,.274,.19),.86,texture=25,glow=lightness)
    b=material('Rice paper in shade',(.12,.103,.068),.89,texture=22,glow=(.046,.037,.022))
    g.cube(dark,(0,1.74,1.42),(w,3.46,2.81))
    g.cube(lime,(0,1.765,2.65),(w+.03,3.567,.54))
    g.cube(beam,(0,-.56,.44),(w+.05,1.21,.095),.012)
    for j in range(10):
        g.cube(beam,(0,-1.136+.122*j,.517),(w,.119,.053),.004)
    for i in range(9):
        u=w*(i/8-.5)
        if i%2==0:
            g.cube(post,(u,-1.021,1.51),(.132,.126,2.88),.009)
            g.cube(dark,(u,-1.021,.096),(.27,.25,.191),.043)
        g.cube(post,(u,-.051,1.631),(.075,.109,2.727),.005)
        if i==8:continue
        center=u+w/16
        if i in ((0,3,7) if x>0 else (0,1,6,7)):
            for j in range(6):
                g.cube(post,(u+w/48*(j+.5),-.057,1.49),(w/48-.003,.038,1.883),.002)
            for h in (.733,1.92):g.cube(beam,(center,-.086,h),(w/8,.049,.061))
        else:
            g.cube(a if (i%3!=0 and i<6) else b,(center,-.026,1.496),(w/8-.079,.04,1.882))
            for j in range(1,7):
                g.cube(post,(u+w/56*j,-.067,1.483),(.021,.058,1.91))
            for j in range(12):g.cube(beam,(center,-.08,.611+.161*j),(w/8,.046,.019))
    for z in (.483,2.475,2.792):
        g.cube(beam,(0,-1.021,z),(w+.26,.151,.136),.012)
        g.cube(beam,(0,-.091,z),(w+.21,.145,.165),.01)
    # Eaves. A mix of staggered thatch ends, hand-hewn rafters and a bound ridge.
    straw=[material('Thatch',(.067+.012*i,.043+.008*i,.022+.005*i),.88,texture=43) for i in range(7)]
    if snow:straw+=[material('Roof snow',(.619,.69,.79),.82,texture=13)]
    for j in range(35):
        q=(j/34-.5)*(w+.91)
        g.rod(beam,(q,-1.57,2.647),(q,-.27,3.021),.057,n=7)
    for side in (-1,1):
        pts=[];faces=[];indices=[]
        for i in range(740):
            h=U(-.04,.028)+.026*sin(.061*i)
            idx=rng.randrange(7)
            for j,(v,z) in enumerate([(-.011,2.71),(0,3.053),(.29,3.671),(.81,5.233),(1,5.69)]):
                k=len(pts)
                for l in (0,1):
                    q=(i+l)/740-.5
                    pts.append((q*(w+1.55)*(1-.33*v*v),1.59+side*3.32*(1-v),z+h+.23*(2*q)**8))
                if j:
                    faces.append((k-2,k-1,k+1,k))
                    indices.append(7 if snow and j>1 else idx)
        o=g.form(straw[0],pts,faces)
        for m in straw[1:]:o.data.materials.append(m)
        o.data.polygons.foreach_set('material_index',indices)
    g.cube(beam,(0,1.589,5.754),(.73*(w+1.58),.433,.29),.026)
    for n in range(13):g.cube(post,((n/12-.5)*w*.79,1.59,5.921),(.139,.677,.102))
    g.parent=None

def scenery():
    mats=timber()
    for row in [(.1,7.6,0,7.81),(6.26,8.7,-.65,4.92),(5.9,1.69,-pi/2,6.55),
                (-5.72,3.6,pi*.56,6.42),(-7.8,-3.06,1.56,5.38),(6.89,-5.87,-1.42,5.8)]:
        farmhouse(*row,mats)
    for x,y,angle,n in [(-4.22,3.93,.24,12),(1.62,5.3,-.31,9),(3.78,-3.9,1.55,8),(-3.52,-2.3,1.45,10)]:
        g.parent=g.group('Split bamboo fence',(x,y,floor),(0,0,angle))
        for i in range(n+1):
            u=i*.205
            g.rod(mats[1],(u,0,0),(u+U(-.044,.045),U(-.05,.031),U(.76,1.08)),U(.025,.044),.03,n=8)
        for h in (.32,.741):g.rod(mats[0],(-.096,-.043,h),(n*.205+.151,-.042,h-.052),.037)
        g.parent=None
    ridge=material('Valley air',(.076,.101,.132),.9,glow=(.106,.132,.163) if not blue else (.023,.031,.058))
    pts=[];faces=[]
    for i in range(601):
        a=i/600*tau
        r=37
        h=7+2.71*sin(7*a)+1.8*cos(11*a)+U(-.31,.61)
        pts.extend([(r*cos(a),r*sin(a),z) for z in (-2,h)])
        if i:faces.append((2*i-2,2*i,2*i+1,2*i-1))
    g.form(ridge,pts,faces)

def orchard():
    bark=Surface('Old bark')
    grain=bark.vector('MULTIPLY',bark.coord,(1.,1.,.237))
    scales=bark.noise(78,4,.58,grain,.27)
    val=bark.mix(.48,scales,bark.noise(16,4,.67))
    bark.set('Base Color',bark.ramp(val,(.31,(.009,.006,.004)),(.485,(.044,.025,.013)),
                       (.58,(.12,.093,.065)),(.66,(.246,.225,.163))))
    bark.bump(val,.0085)
    stem=bark.finish()
    leaves=[material('Leaf',c,.64) for c in [(.024,.048,.011),(.041,.069,.019),
                         (.053,.098,.021),(.103,.14,.031),(.148,.193,.041),(.218,.255,.064)]]
    def plant(x,y,h,seed,shrub=False):
        rng=Random(seed)
        U=rng.uniform
        root=Vector((x,y,floor-.06))
        pts=[];faces=[];tops=[]
        def limb(base,vector,r,n):
            tangent=vector.normalized()
            span=tangent.orthogonal().normalized()
            side=span.cross(tangent).normalized()
            count=11 if n>=2 else 6
            wander=span*U(-.124,.124)*vector.length+side*U(-.071,.071)*vector.length
            for i in range(6):
                t=i/5
                center=base+vector*t+wander*sin(pi*t)
                rad=r*(1-.44*t)
                p=len(pts)
                for j in range(count):
                    a=tau*j/count
                    pts.append(center+rad*(sin(a)*span+cos(a)*side)*U(.88,1.13))
                    if i:
                        u=p+j
                        v=p+(j+1)%count
                        faces.append((u-count,v-count,v,u))
            end=base+vector
            if n:
                for j in range(3 if n<3 else 4):
                    a=U(-.39,.39)+2.4*j+.6*seed+n
                    v=Vector((sin(a),cos(a),U(-.38,.73)))
                    d=(tangent*.85+v*.94).normalized()*vector.length*U(.56,.883)
                    limb(end-vector*(j/19),d,r*.586,n-1)
            else:tops.append(end)
        limb(root,Vector((h*U(-.135,.134),h*U(-.139,.115),h*.427)),h*.046,2 if shrub else 4)
        g.form(stem,pts,faces,smooth=True,name='Wild plum' if not shrub else 'Lower branches')
        if snow and not shrub:return
        pts=[];faces=[];idx=[]
        for p in tops:
            c=rng.randrange(4)
            for j in range(51 if not shrub else 119):
                a=U(0,tau)
                b=U(-1.38,1.38)
                d=U(.036,.438)*min(1,h*.58)
                q=p+d*Vector((cos(b)*sin(a),cos(b)*cos(a),.71*sin(b)))
                k=len(pts)
                u=U(0,tau)
                r=U(.041,.136)
                v=Vector((cos(u),sin(u),U(-1.2,.7)))*r
                w=Vector((-sin(u),cos(u),U(-.65,.67)))*r*.264
                mid=q+v*.51+Vector((0,0,.018))
                pts.extend([q,mid+w,mid+Vector((0,0,.006)),mid-w,q+v])
                faces.extend([(k,k+1,k+2),(k,k+2,k+3),(k+1,k+4,k+2),(k+2,k+4,k+3)])
                idx.extend([c+rng.randrange(3)]*4)
        o=g.form(leaves[0],pts,faces,name='Foliage')
        for m in leaves[1:]:o.data.materials.append(m)
        o.data.polygons.foreach_set('material_index',idx)
        flex(o,.035 if shrub else .115,floor,h,34+.9*seed,1.66)
    for i,(x,y,h) in enumerate([(-2.71,2.25,4.18),(3.29,3.68,4.26),(3.66,-2.17,4.72),(-2.22,-1.69,3.8)]):
        plant(x,y,h,17+i)
    for i,(x,y) in enumerate([(-3.01,3.37),(2.84,3.65),(3.46,3.02),(.26,5.7),(-1.7,4.66),
                                (-2.51,3.35),(3.97,.95),(-3.96,.026),(4.51,-1.28),(-3.67,-2.75)]):
        plant(x,y,U(.79,1.39),27+i,True)

def fallen_snow():
    # Uneven mantle over the lid, melting at the wet lacquered edges.
    powder=Surface('A night of snow')
    crystals=powder.noise(730,4)
    powder.set('Base Color',powder.ramp(powder.mix(.41,crystals,powder.noise(62,3)),
                     (.31,(.476,.539,.608)),(.66,(.92,.946,.98))))
    powder.bump(crystals,.00098,.67)
    m=powder.finish()
    a,t=np.meshgrid(np.linspace(-pi,pi,227),np.linspace(0,1,76))
    px,py=np.cos(a),np.sin(a)
    radius=(np.abs(px)**13+np.abs(py)**13)**(-1/13)
    x=.157*px*radius*t
    y=.099*py*radius*t
    z=.155+.018*np.maximum(0,1-t**10)**.56+.0026*np.sin(88*x+np.cos(109*y))+.001*np.sin(y*241+x*78)
    z+=np.random.default_rng(763).uniform(-.0008,.0008,z.shape)
    z-=.008*np.exp(-53*(1-t))
    surface('Powder along lid',m,x,y,z,True)
    # Copy just the upward facing stone surface. Keep the lens pair legible.
    stone=s.objects['Fieldstone']
    mesh=stone.data.copy()
    mesh.materials.clear()
    mesh.materials.append(m)
    for v in mesh.vertices:
        x,y,z=v.co
        if z<-.035:
            # Tuck the buried edge of this second surface into the solid rock.
            inset=min(1,(-z-.035)*28)
            v.co.x+=(-.053-x)*.09*inset
            v.co.y-=y*.09*inset
        v.co.z+=.017+.013*noise.fractal((x*11,y*11,.62),.91,2.,5)-.025*min(1,max(0,-z*16))
    g.place(bpy.data.objects.new('Drift on granite',mesh),(0,0,0))

def stone():
    parts=['01','02','03']
    if not snow:parts.append('06')
    if rain:parts.append('05')
    append_box(OUT,tuple(parts))
    plinth()
    if snow:fallen_snow()

def day():
    s.world=bpy.data.worlds.new('Sky above the square')
    s.world.color=((.071,.114,.197) if blue else (.376,.453,.585) if snow else (.333,.422,.565))
    if key=='empty':s.world.color=(.113,.169,.281)
    lamp=bpy.data.lights.new('Sun','SUN')
    sun=g.place(bpy.data.objects.new('Sun',lamp),(0,0,5))
    lamp.energy=.51 if blue else 1.76 if snow else 6.31
    lamp.color=(.491,.656,1) if blue else (1,.851,.644) if snow else (1,.739,.456)
    lamp.angle=.37 if blue else .175 if snow else .044
    sun.location=(3.4,2.18,4.61)
    aim(sun,(0,0,0))
    if key=='shadow':
        lamp.angle=.03
        for f,x in [(1,5.4),(end,1.61)]:
            sun.location=(x,2.81,4.12)
            aim(sun,(0,0,0))
            sun.keyframe_insert('rotation_euler',frame=f)
    if blue:
        light('Spill through screens',(3.76,.93,.8),(0,0,.04),(1,.428,.217),68,2.7)
        light('Blue hour',(-1.1,-2.58,4.41),(0,0,0),(.41,.63,1.),321,4.12)
        light('Break in clouds',(-.35,4.29,3.16),(0,0,0),(.65,.76,1),237,3)
    else:
        light('Open sky',(-1.91,-2.87,4.36),(0,0,.2),(.65,.812,1.),397,4)
        if morning:light('Low sun',(-3.5,2.6,2.3),(0,0,.2),(1,.632,.322),341,1.05)
    if key=='rain':
        light('Wet reflection',(-.44,-1.88,.85),(0,0,.1),(.879,.673,.537),23,1.04)
    return sun

def build(with_box=True):
    if with_box:stone()
    earth()
    scenery()
    orchard()
    return day()
