"""Appendable character performances for the square and shared veranda."""
from math import pi,sin,cos,tau,radians as rad
from types import SimpleNamespace
import bpy
import numpy as np
from mathutils import Vector as V
from camera import end,pose,OUT,key,s
from wardrobe import surface,textile,dress
from casting import atlas,parts
from studio.geometry import material
from aging import winter
import world as g

def adult(aged):
    with bpy.data.libraries.load(str(OUT.parent/'face/haru.blend')) as (src,dst):
        dst.objects=src.objects[:]
        names=src.objects[:]
    actors=dict(zip(names,dst.objects))
    head=actors['Haru • head']
    torso=g.group('Haru • torso',(0,0,0))
    head.parent=torso
    # The portrait file also contains light cards and an environment.
    for o in actors.values():
        parent=o
        while parent and parent!=head:parent=parent.parent
        if parent:
            s.collection.objects.link(o)
            if o.name.startswith('Moisture'):o.hide_render=True
    if aged:
        winter()
        # The crown remains salt and pepper where it catches the sky.
        for obj in head.children:
            if not obj.name.startswith('Groom • swept hair'):continue
            for m,val in zip(obj.data.materials,[.091,.153,.241,.299]):
                m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(val,val*.992,val*.939,1)
    g.parent=torso
    coat=dress(SimpleNamespace(coat=(.022,.035,.056),age=79 if aged else 45),'Haru')
    g.parent=None
    return head,torso,coat

def library(label):
    with bpy.data.libraries.load(str(OUT/'cast'/(label+'.blend'))) as (src,dst):
        dst.collections=['Actor • '+label]
    col=dst.collections[0]
    s.collection.children.link(col)
    bones={o['part']:o for o in col.objects if o.get('part')}
    coat=next(o.active_material for o in col.objects if o.name.startswith('Shoulders'))
    return bones['head'],bones['torso'],coat

def sleeve(coat,side,action):
    # Elliptical stations follow the turn at the elbow. Circular creases
    # collect at the weight-bearing points instead of at the shoulder.
    a,t=np.meshgrid(np.linspace(-pi,pi,76),np.linspace(0,1,96))
    xx=np.array([.138,.161,.174,.195,.219,.223,.208,.186,.163,.141])
    yy=np.array([.003,.003,.012,.023,.011,-.017,-.067,-.131,-.211,-.268])
    zz=np.array([-.166,-.181,-.211,-.25,-.338,-.404,-.461,-.482,-.501,-.485])
    if action=='carry':
        yy-=np.linspace(0,.023,10)
        zz+=np.array([0,0,0,0,.001,.019,.044,.078,.126,.161])
    elif action=='stand':
        yy*=.292
        zz-=np.linspace(0,.24,10)**2*2.37
        xx+=np.linspace(0,.046,10)
    radius=np.array([.002,.038,.059,.077,.08,.081,.087,.09,.083,.072])
    stations=np.linspace(0,1,len(xx))
    def sample(coords):return np.interp(t,stations,coords)
    angle=np.arctan2(-np.gradient(yy),-np.gradient(zz))
    slope=sample(angle)
    r=sample(radius)*(1+.041*np.sin(9*a+3*t)+.034*np.sin(13*a-4*t)+
                .046*np.sin(55*t+3*a)*np.exp(-((t-.61)/.28)**2))
    x=side*(sample(xx)+np.sin(a)*r)
    y=sample(yy)+r*np.cos(a)*np.cos(slope)
    z=sample(zz)-r*np.cos(a)*np.sin(slope)
    panel=surface('Loose sleeve',coat,x,y,z,side==-1)
    soften=panel.modifiers.new('Worn fabric','SMOOTH')
    soften.factor=.78
    soften.iterations=4
    g.cord(coat,list(zip(x[-1],y[-1],z[-1])),.0048)
    return panel

def hem(coat,actor,action):
    obi=textile('Waist cord',(.052,.041,.024) if actor!='home' else (.102,.051,.029))
    g.lathe(obi,(0,0,0),[(-.589,.201,.144),(-.582,.202,.145),(-.536,.207,.148),
                       (-.501,.199,.15),(-.488,.197,.135)],95,.025)
    for h in (-.52,-.51,-.564):
        g.cord(obi,[(.203*sin(a),.149*cos(a),h+.007*cos(3*a)) for a in np.linspace(0,tau,70)],.004)
    if actor=='home':
        facing=textile('Folded silk',(.106,.052,.028),61)
        printwork=textile('Weft',(.24,.142,.076),91)
        for side in (-1,1):
            g.oval(facing,(.041*side,.167,-.534),(.094,.025,.053),(0,.094*side,.081*side),n=38)
            for i in range(4):
                g.cord(printwork,[(.067*side,.188,-.559+i*.014),(.09*side,.19,-.548+i*.012),
                     (.106*side,.184,-.563+i*.012),(.126*side,.178,-.541+i*.006)],.00115)
        g.cube(obi,(.001,.181,-.536),(.053,.041,.076),.012,(0,-.13,0))
    else:
        g.cube(obi,(.023,.141,-.536),(.099,.031,.074),.012,(0,.036,.022))
        g.cord(obi,[(.018,.158,-.51),(.012,.169,-.543),(.016,.163,-.561),(-.023,.154,-.614)],.012)
    a,t=np.meshgrid(np.linspace(-pi,pi,108),np.linspace(0,1,65))
    fall=.218 if action!='stand' else .589
    drape=.028*np.sin(8*a+4*t)+.022*np.sin(12*a-3*t)+.021*np.cos(16*a+4*t)
    factor=(1+.23*t**.43+drape*t)
    x=.197*factor*np.sin(a)
    y=.129*factor*np.cos(a)
    z=-.563-t*fall+.006*np.sin(6*a+3*t)
    if action!='stand':
        y-=.233*np.maximum(0,-np.cos(a))**2*t
        z+=.017*t**2*np.cos(7*a)
        bunch=np.sin(10*a+3*t)*.012+np.sin(26*a-6*t)*.004
        x+=(bunch+.056*t**3)*np.sin(a)*t**1.6
        y+=(bunch+.079*t**3)*np.cos(a)*t**1.7
        z+=.0024*np.sin(34*t+5*a)
    surface('Coat pooling',coat,x,y,z)
    pieces=[next(o for o in g.parent.children if o.name.startswith('Shoulders'))]
    pieces.extend(sleeve(coat,side,action) for side in ((-1,) if action=='comfort' else (-1,1)))
    # Close the tube ends, then relax the transition from the shoulders to
    # the sleeves. This avoids a hollow gap at the seam from behind.
    points=[];faces=[]
    for o,n in zip(pieces,[197,76,76]):
        start=len(points)
        points.extend([v.co[:] for v in o.data.vertices])
        faces.extend([[start+k for k in f.vertices] for f in o.data.polygons])
        faces.append(list(range(start,start+n-1)))
        faces.append(list(range(len(points)-1,len(points)-n,-1)))
        o.hide_render=o.hide_viewport=True
    cloth=g.form(coat,points,faces,smooth=True,name='Overrobe')
    import bmesh
    bm=bmesh.new()
    bm.from_mesh(cloth.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000042)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(cloth.data)
    bm.free()
    bpy.context.view_layer.objects.active=cloth
    cloth.select_set(True)
    cloth.data.remesh_voxel_size=.0038
    bpy.ops.object.voxel_remesh()
    cloth.select_set(False)
    cloth.data.polygons.foreach_set('use_smooth',np.ones(len(cloth.data.polygons),bool))
    smooth=cloth.modifiers.new('Cloth at rest','SMOOTH')
    smooth.factor=.922
    smooth.iterations=16
    # Bias cut along the spine.
    trim=coat
    for dx in (-.003,.003):
        g.cord(trim,[(dx,.066,-.127),(dx,.083,-.154),(dx,.114,-.192),(dx,.126,-.259),
                     (dx,.133,-.336),(dx,.134,-.425),(dx,.12,-.49)],.0011)

def facing(actor):
    """Turned fabric at the nape and two small rows of running stitch."""
    if actor in ('home','marriage'):
        color=(.112,.038,.026) if actor=='marriage' else (.057,.083,.054)
    elif actor in ('Old Haru','Haru','son'):
        color=(.031,.056,.091) if actor!='son' else (.037,.066,.046)
    else:return
    trim=textile('Dyed bias binding',color,92)
    thread=textile('Running stitch',tuple(v*1.72 for v in color),94)
    shrink=.901 if actor=='son' else 1.
    a,t=np.meshgrid(np.linspace(1.08,tau-1.08,157),np.linspace(0,1,25))
    # The lower turn disappears *inside* the overrobe at shoulder height.
    r=(.063+.024*t-.046*t**6+.0011*np.sin(9*a+5*t))*shrink
    x=r*np.sin(a)*1.154
    y=-r*np.cos(a)+.012
    z=-.079-.062*t+.002*np.sin(4*a)-.055*np.maximum(0,1.061+np.cos(a))**1.47
    surface('Fold at the nape',trim,x,y,z,True)
    g.cord(trim,list(zip(x[0],y[0],z[0])),.00283)
    for i in range(17,135,4):
        u=slice(i,i+3)
        g.cord(thread,list(zip(x[6,u],y[6,u]+.0007,z[6,u])),.00066)

def player(actor,p,yaw,moves,action='sit',scale=1):
    if actor in ('Haru','Old Haru'):
        head,torso,coat=adult(actor=='Old Haru')
    else:
        head,torso,coat=library(actor)
    loc=g.group(actor+' • mark',p,(0,0,yaw))
    loc.scale=(scale,)*3
    torso.parent=loc
    torso.animation_data_clear()
    head.animation_data_clear()
    for t,pitch,roll,turn in moves:
        f=1+t*(end-1)
        pose(head,f,(0,0,.002*sin(13*t)),tuple(map(rad,(pitch,roll,turn))))
    for f in range(1,end+7,6):
        t=f/end
        b=sin(11*t+.84*p[0])
        pose(torso,f,(0,.002*b,.003*b),(.028+.013*b,.008*sin(8*t+p[1]),.017*cos(7*t+p[0])))
    g.parent=torso
    hem(coat,actor,action)
    facing(actor)
    g.parent=None
    child=actor in ('road','son','child')
    woman=actor in ('home','marriage')
    narrow=.663 if child else .756 if woman else .826
    torso.scale.x=narrow
    factor=1.189 if child else 1.084 if woman else 1.06
    head.scale.x*=factor/narrow
    head.scale.y*=factor
    head.scale.z*=factor
    if woman or actor in ('Haru','Old Haru','son'):
        braid(head,'Old' in actor or actor=='home',woman)
    return loc,head,torso,coat

def braid(head,gray,female):
    from random import Random
    U=Random(639).uniform
    g.parent=head
    hair=[material('Silver' if gray else 'Ink',(v,v*.971,v*.922),.51) for v in
            ((.081,.21,.161,.271) if gray else (.007,.015,.012,.026))]
    pos=(0,.086,.044 if female else .084)
    scale=(.059,.054,.049) if female else (.041,.041,.034)
    g.oval(hair[0],pos,scale,n=48)
    # Several hundred fine strands form a loop laid over a wrapped core.
    data=bpy.data.curves.new('Hair • loop','CURVE')
    data.dimensions='3D'
    data.bevel_depth=.00029
    data.bevel_resolution=0
    for m in hair:data.materials.append(m)
    g.place(bpy.data.objects.new('Hair • knot',data),pos)
    for j in range(470):
        a=U(0,tau)
        r=U(.932,1.089)
        path=data.splines.new('POLY')
        path.points.add(34)
        path.material_index=j%4
        for k,point in enumerate(path.points):
            b=tau*k/34
            point.co=(scale[0]*r*sin(a+b*.24)*sin(b),scale[1]*r*cos(b),
                      scale[2]*r*sin(b)*cos(a+b*.24),1)
    # A few strands escape from the tied hair. Follow the underlying
    # groom back along the scalp rather than attaching a floating fringe.
    swept=next((o for o in head.children if o.name.startswith('Groom • swept hair')),None)
    if swept:
        locks=bpy.data.curves.new('Hair • nape','CURVE')
        locks.dimensions='3D'
        locks.bevel_depth=.000146
        locks.bevel_resolution=0
        for m in hair:locks.materials.append(m)
        g.place(bpy.data.objects.new('Nape • wisps',locks),(0,0,0))
        for source in list(swept.data.splines)[::4]:
            root=V(source.points[0].co[:3])
            if root.y<-.003:continue
            path=locks.splines.new('POLY')
            path.points.add(22)
            path.material_index=int(U(0,3.999))
            phase=U(-pi,pi)
            length=U(.002,.018)
            lift=U(.002,.009)
            for j,pt in enumerate(path.points):
                t=j/22
                q=V(source.points[max(0,j-7)].co[:3])
                curl=(1-t)**2
                q.x+=.0039*sin(phase+t*11)*curl+lift*q.x/.087*sin(pi*t)
                q.y+=.004*sin(phase+t*6)*curl+.002+lift*sin(pi*t)
                q.z-=length*max(1-j/8,0)-.0017*sin(j*.44)
                pt.co=(*q,1)
                pt.radius=(.19+.81*min(1,j/5))*min(1,(24-j)*.19)
    if female:
        pin=material('Tortoiseshell',(.184,.059,.013),.32,coat=.47)
        g.rod(pin,(-.074,.086,pos[2]-.031),(.074,.08,pos[2]+.026),.0019,.0031,n=12)
        g.oval(pin,(.074,.08,pos[2]+.026),(.006,.005,.006))
    g.parent=None

def infant(torso):
    """A wrapped newborn in the crook of the mother's arms, turned towards her."""
    g.parent=torso
    bundle=g.group('Swaddled Haru',(-.012,-.241,-.298),(-.062,-.39,-.13))
    g.parent=bundle
    muslin=textile('Warm cotton',(.458,.391,.261),89)
    edge=textile('Cotton border',(.236,.173,.111))
    a,t=np.meshgrid(np.linspace(-pi,pi,98),np.linspace(-1,1,90))
    r=.108*np.maximum(0,1-t**4)**.46*(1+.021*np.sin(11*a+6*t)+.015*np.cos(21*t+7*a))
    x=.239*t
    y=r*np.cos(a)
    z=r*np.sin(a)
    surface('Blanket',muslin,x,y,z)
    for v in [-.84,-.64,-.21,-.15,.18,.39,.55]:
        a,t=np.meshgrid(np.linspace(-pi,pi,81),np.linspace(-1,1,16))
        u=v+t*.119+.088*np.sin(a)
        r=(.108+.008*np.cos(t*1.49))*np.maximum(0,1-u**4)**.46
        surface('Swaddle folds',edge if v==-.15 else muslin,.239*u,r*np.cos(a),r*np.sin(a))
    skin=material('Ear',(.311,.126,.058),.61)
    hair=material('Newborn hair',(.027,.018,.013),.71,texture=36)
    g.oval(skin,(.195,-.009,.093),(.076,.081,.081),n=46)
    g.oval(hair,(.211,-.016,.108),(.063,.062,.065),n=58)
    a,t=np.meshgrid(np.linspace(-pi,pi,115),np.linspace(0,pi*.812,57))
    r=.09*(1+.029*np.cos(11*a+4*t)+.017*np.sin(a*6-2*t))
    x=.205+r*np.sin(t)*np.cos(a)
    y=-.006-r*np.cos(t)
    z=.094+r*np.sin(t)*np.sin(a)
    surface('Cotton hood',muslin,x,y,z)
    # The hood opens toward the mother. A dipped edge catches the light
    # on the far side. Two lines of thread describe the seam of the bonnet.
    facing=textile('Faded indigo thread',(.047,.084,.091),105)
    for k in (45,47):
        a=np.arange(3,55)
        sx=.205+(x[a,k]-.205)*1.018
        sy=-.006+(y[a,k]+.006)*1.018
        sz=.094+(z[a,k]-.094)*1.018
        g.cord(edge,list(zip(sx,sy,sz)),.00151)
        for v in range(1,len(a)-2,5):
            g.cord(facing,list(zip(sx[v:v+3],sy[v:v+3]-.001,sz[v:v+3])),.00077)
    for row in [-1,-3,-5]:
        g.cord(edge,list(zip(x[row],y[row],z[row])),.00141)
    g.oval(skin,(.254,.008,.099),(.017,.013,.026),(.021,.198,.3),n=36)
    # A thin folded band closes the blanket at the child's neck.
    g.cord(edge,[(.128,-.049,.054),(.183,-.091,.046),(.256,-.034,.056),(.27,.031,.061)],.0043)
    for f in range(1,end+7,4):
        t=f/end
        pose(bundle,f,(-.012+.016*sin(8*t),-.239,-.329+.007*cos(11*t)),(-.062,-.286+.052*cos(7*t),-.094))
    g.parent=None
    from palms import hand
    from mathutils import Euler
    rest,curl=hand('Supporting the swaddle',-1,.867,None)
    orientation=(Euler((-1.42,1.31,.09)).to_matrix() @ Euler((0,pi,0)).to_matrix()).to_euler()
    rest.parent=torso
    for f in range(1,end+7,6):
        t=f/end
        pose(rest,f,(.111+.016*sin(8*t),-.329,-.316+.006*cos(11*t)),orientation)
    curl.value=.93
    robe=next(o for o in torso.children if o.name.startswith('Overrobe'))
    xyz=np.empty(3*len(robe.data.vertices),dtype='f')
    robe.data.vertices.foreach_get('co',xyz)
    xyz=xyz.reshape(-1,3)
    weight=np.clip((-xyz[:,1]-.114)/.166,0,1)**1.46
    robe.shape_key_add(name='Drape')
    for j,offset in enumerate([(.016,0,0),(0,0,.007)]):
        shape=robe.shape_key_add(name=['Rock','Lift'][j],from_mix=False)
        shape.slider_min=-1
        moved=xyz+weight[:,None]*np.asarray(offset,dtype='f')
        shape.data.foreach_set('co',moved.ravel())
        for f in range(1,end+6,4):
            t=f/end
            shape.value=cos(11*t) if j else sin(8*t)
            shape.keyframe_insert('value',frame=f)

def stride(torso):
    """Shoulder counter-rotation pulls the loose sleeves a beat before the hem."""
    from camera import RATE
    for obj in torso.children:
        hem=obj.name.startswith('Coat pooling')
        if not (obj.name.startswith('Overrobe') or hem):
            continue
        xyz=np.empty(len(obj.data.vertices)*3,dtype='f')
        obj.data.vertices.foreach_get('co',xyz)
        x,y,z=xyz.reshape(-1,3).T
        obj.shape_key_add(name='Fall')
        key=obj.shape_key_add(name='Step',from_mix=False)
        key.slider_min=-1
        posed=xyz.copy().reshape(-1,3)
        if hem:
            weight=np.clip((-z-.606)/.53,0,1)**1.8
            posed[:,1]+=.137*weight*np.tanh(x/.089)
            posed[:,2]+=.035*weight*np.tanh(x/.089)
            posed[:,0]+=.014*weight
        else:
            weight=np.clip((-z-.237)/.451,0,1)
            weight*=np.clip((np.abs(x)-.118)/.109,0,1)
            posed[:,1]-=.091*weight*np.sign(x)
            posed[:,0]+=.012*weight
            posed[:,2]+=.014*weight*np.sign(x)
        key.data.foreach_set('co',posed.ravel())
        for f in range(1,end+3,2):
            u=min(1,(f-1)/(3.36*RATE))
            key.value=min(1,(1-u)*5)*sin(4*pi*u-(.36 if hem else .17))
            key.keyframe_insert('value',frame=f)
    for obj in torso.children:
        if obj.type!='CURVE' or not obj.name.startswith('Thread'):continue
        points=obj.data.splines[0].bezier_points
        if len(points)!=76 or points[0].co.z>-.606:continue
        sign=1 if points[0].co.x>0 else -1
        for f in range(1,end+3,2):
            u=min(1,(f-1)/(3.36*RATE))
            swing=min(1,(1-u)*5)*sin(4*pi*u-.17)
            pose(obj,f,(.009*swing,-.067*sign*swing,.009*sign*swing))
