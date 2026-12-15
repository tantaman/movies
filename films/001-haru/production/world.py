"""Village, actors and practical props. Metres. The top of the plinth is Z=0."""
import bpy
from math import pi, sin, cos, tau, radians
from mathutils import Vector
from random import Random
from studio.geometry import material
from library.props import lacquer_box

scene = bpy.context.scene
ground = -.82
rng = Random(24)
cache = {}
parent = None

def place(o, p, rot=(0,0,0)):
    scene.collection.objects.link(o)
    o.parent = parent
    o.location = p
    o.rotation_euler = rot
    return o

def group(name, p, rot=(0,0,0)):
    return place(bpy.data.objects.new(name,None),p,rot)

def form(m, pts, faces, p=(0,0,0), rot=(0,0,0), smooth=False, name=''):
    mesh = bpy.data.meshes.new(name or m.name)
    mesh.from_pydata(pts,[],faces)
    mesh.materials.append(m)
    if smooth:
        for f in mesh.polygons:
            f.use_smooth=True
    return place(bpy.data.objects.new(mesh.name,mesh),p,rot)

def cube(m,p,s,bevel=0,rot=(0,0,0)):
    key = (m.name,tuple(s),bevel)
    if key not in cache:
        x,y,z = [v/2 for v in s]
        obj = form(m,[(a,b,c) for c in (-z,z) for b in (-y,y) for a in (-x,x)],
                   [(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],p,rot)
        cache[key]=obj.data
    else:
        obj = place(bpy.data.objects.new(m.name,cache[key]),p,rot)
    if bevel:
        mod = obj.modifiers.new('Round','BEVEL')
        mod.width = bevel
        mod.segments = 3
        mod.harden_normals=True
    return obj

def lathe(m,p,rings,n=24,fold=0,rot=(0,0,0),smooth=True):
    points=[]
    for z,x,y,*shift in rings:
        for j in range(n):
            a=tau*j/n
            k=1+fold*(sin(a*9)+.6*sin(a*14))
            points.append((x*cos(a)*k,(shift[0] if shift else 0)+y*sin(a)*k,z))
    faces=[tuple(reversed(range(n)))]
    for i in range(len(rings)-1):
        for j in range(n):
            a=i*n+j
            b=i*n+(j+1)%n
            faces.append((a,b,b+n,a+n))
    faces.append(tuple(range(len(points)-n,len(points))))
    return form(m,points,faces,p,rot,smooth)

def oval(m,p,s,rot=(0,0,0),n=16):
    key=(m.name,n)
    if key not in cache:
        o=lathe(m,p,[(sin(a),cos(a),cos(a)) for a in [pi*(j/n-.5) for j in range(n+1)]],n,rot=rot)
        cache[key]=o.data
    else:
        o=place(bpy.data.objects.new(m.name,cache[key]),p,rot)
    o.scale=s
    return o

def rod(m,a,b,r,end=None,n=10):
    d=Vector(b)-Vector(a)
    t=r if end is None else end
    return lathe(m,a,[(0,r,r),(d.length,t,t)],n,rot=d.to_track_quat('Z','Y').to_euler())

def cord(m,points,width):
    data=bpy.data.curves.new('Thread','CURVE')
    data.dimensions='3D'
    data.bevel_depth=width
    data.bevel_resolution=2
    data.materials.append(m)
    path=data.splines.new('BEZIER')
    path.bezier_points.add(len(points)-1)
    for v,co in zip(path.bezier_points,points):
        v.co=co
        v.handle_left_type=v.handle_right_type='AUTO'
    return place(bpy.data.objects.new('Thread',data),(0,0,0))

def palette():
    global timber,board,plaster,tile,edge,paper,ink,straw,stone,earth,cloth,red,skin,hair,grey,ivory,brass,leaf,fruit,snow,moss
    timber=material('Charred cedar',(.079,.042,.022),.64,texture=6)
    board=material('Cypress',(.32,.153,.067),.49,texture=16)
    plaster=material('Lime',(.53,.42,.28),.87,texture=13)
    tile=material('Slate',(.058,.075,.092),.62,texture=22)
    edge=material('Gutter',(.104,.116,.126),.5,texture=8)
    paper=material('Lantern',(.55,.31,.13),glow=(1.5,.56,.16))
    ink=material('Ink',(.013,.01,.009),.61)
    straw=material('Rush',(.51,.33,.13),.59,texture=42)
    stone=material('Plinth granite',(.23,.224,.205),.87,texture=78)
    earth=material('Packed earth',(.28,.187,.116),.94,texture=140)
    cloth=[material(name,col,.61,texture=65) for name,col in [
        ('Indigo',(.032,.082,.154)),('Madder',(.37,.067,.028)),('Mustard',(.58,.27,.042)),
        ('Sage',(.098,.15,.126)),('Parchment',(.55,.43,.26)),('Night',(.026,.032,.05))]]
    red=cloth[1]
    skin=material('Carved pearwood',(.64,.316,.16),.58)
    hair=material('Hair',(.02,.015,.014),.5,texture=18)
    grey=material('Silver',(.31,.298,.255),.59)
    ivory=material('Porcelain',(.68,.66,.55),.26,coat=.48)
    brass=material('Brass',(.59,.32,.09),.35,.7)
    leaf=[material('Plum canopy',(x*.64,x,x*.29),.73) for x in (.045,.1,.17,.26)]
    fruit=material('Plum',(.31,.019,.028),.29,texture=7,coat=.28)
    snow=material('Snow',(.84,.91,1),.94,texture=110)
    moss=material('Moss',(.081,.091,.023),.85,texture=21)

def house(x,y,yaw,w=6):
    global parent
    parent=group('Farmhouse',(x,y,ground),(0,0,yaw))
    cube(plaster,(0,1.85,1.64),(w,3.7,2.8))
    cube(timber,(0,1.79,.28),(w+.12,4,.56))
    for i in range(11):
        cube(board,(0,-1.1+i*.11,.51),(w,.106,.06),.005)
    for i in range(7):
        a=w*(i/6-.5)
        cube(timber,(a,-1,1.58),(.116,.12,3.1),.01)
        cube(timber,(a,-.066,1.61),(.112,.12,2.57))
        if i==6: continue
        cube(paper if i not in [0,3] else timber,(a+w/12,-.032,1.62),(w/6-.07,.05,2.05))
        for j in range(1,5):
            cube(timber,(a+w*j/30,-.078,1.62),(.023,.034,2.08))
    for j in range(11):
        cube(timber,(0,-.09,.62+j*.2),(w,.035,.026))
    for z in [.42,2.65,2.85]:
        cube(timber,(0,-1,z),(w+.19,.17,.14),.008)
    for k in (-1,1):
        pitch=-k*.485
        cube(tile,(0,1.75+k*1.57,3.56),(w+1.25,3.59,.19),rot=(pitch,0,0))
        for j in range(int((w+1.25)*6)):
            a=-(w+1.16)/2+j/6
            rod(edge,(a,1.75,4.51),(a,1.75+k*3.2,2.82),.054,n=7)
    rod(tile,(-w/2-.8,1.75,4.53),(w/2+.8,1.75,4.53),.15)
    for a in [-w/2+.44,w/2-.44]:
        rod(timber,(a,-1.25,2.82),(a,-1.25,2.28),.01)
        oval(paper,(a,-1.25,2.06),(.149,.149,.25))
        for z in (1.84,2.28):
            rod(ink,(a,-1.25,z),(a,-1.25,z+.045),.09)
    parent=None

def tree(x,y,seed,winter):
    rnd=Random(seed)
    def limb(start,vec,rad,depth):
        end=start+vec
        rod(timber,start,end,rad,rad*.61,8)
        if depth:
            for j in range(3):
                a=rnd.random()*tau
                length=vec.length*rnd.uniform(.61,.89)
                v=Vector((cos(a),sin(a),rnd.uniform(-.34,1.25)))
                limb(end,(vec.normalized()*.66+v).normalized()*length,rad*.6,depth-1)
        elif not winter:
            for j in range(4):
                p=end+Vector([rnd.uniform(-.23,.23) for _ in range(3)])
                oval(rnd.choice(leaf),p,(.41,.34,.2),(rnd.random(),rnd.random(),0),n=8)
    limb(Vector((x,y,ground)),Vector((-.23,.13,1.65)),.225,4)

def hills():
    for i in range(3):
        mat=material('Haze',(.065+i*.09,.115+i*.105,.145+i*.12),glow=(.032+i*.05,.06+i*.07,.09+i*.095))
        points=[]
        for j in range(121):
            a=tau*j/120
            z=3+i*4+1.6*sin(9*a+i)+sin(14*a)+rng.uniform(-.6,.6)
            for h in (-2,z):
                points.append(((27+i*8)*cos(a),(27+i*8)*sin(a),h))
        form(mat,points,[(k,k+1,k+3,k+2) for k in range(0,240,2)])

def village(winter=False):
    palette()
    cube(snow if winter else earth,(0,0,ground-.06),(66,66,.12))
    hills()
    house(-1,6,0,7)
    house(6.5,1,-pi/2,6)
    house(-7,0,pi/2,6)
    house(2,-8,pi,7)
    house(8,11,.32,7)
    house(-11,10,-.43,8)
    tree(-2.15,2.65,11,winter)
    tree(2.29,2.8,83,winter)
    for i in range(155):
        x,y=rng.uniform(-5,5),rng.uniform(-6,5)
        r=rng.uniform(.012,.063)
        oval(rng.choice([stone,timber,earth]),(x,y,ground),(r,r*.69,r*.4),n=7)
    cube(stone,(0,0,-.49),(.71,.58,.69),.07)
    cube(stone,(0,0,-.117),(1.12,.77,.234),.045)
    if winter:
        cube(snow,(0,0,.003),(1.09,.75,.028),.012)
    start=set(scene.objects)
    lamps=lacquer_box.build()
    global device
    device=set(scene.objects)-start
    if winter: cube(snow,(0,0,.16),(.324,.214,.017),.008)
    for l in lamps.values(): l.default_value=0
    return lamps

def actor(role,x,y,yaw,pose='rest',turn=0,level=0):
    global parent
    height,c,obi={
        'monk':(1.65,2,5),'elder':(1.55,3,5),'mother':(1.58,4,1),'girl':(.97,1,4),
        'boy':(1.03,0,2),'small':(.86,0,2),'youth':(1.29,0,2),'father':(1.67,3,4),
        'haru':(1.71,0,2),'sweep':(1.69,0,2),'old':(1.55,0,2),
        'scholar':(1.77,5,4),'shizu':(1.56,1,4),'wife':(1.48,1,4),'son':(1.08,3,2)
    }[role]
    child=height<1.4
    aged=role in ('old','wife','elder')
    female=role in ('shizu','mother','girl','wife')
    bald=role=='monk'
    clothmat=cloth[c]
    hairmat=grey if aged else hair
    seated=pose in ('sit','tea','nurse')
    scale=height/1.7
    parent=body=group(role,(x,y,ground+level),(0,0,radians(yaw)))
    body.scale=(scale,)*3
    if not seated:
        for k in (-1,1):
            oval(straw,(k*.094,-.056,.029),(.079,.143,.029))
            oval(ivory,(k*.094,-.052,.068),(.067,.124,.046))
            rod(timber,(k*.094,0,.083),(k*.094,0,.29),.06)
    else:
        oval(clothmat,(0,-.13,.11),(.35,.392,.127))
    waist=.945 if not seated else .336
    lathe(clothmat,(0,0,0),[(.12,.263,.207),(.145,.27,.214),(waist*.76,.198,.155),
          (waist,.167,.143),(waist+.22,.217,.14),(waist+.36,.218,.125),(waist+.402,.113,.088)],64,.025)
    lathe(cloth[obi],(0,0,waist),[(-.065,.181,.151),(0,.187,.154),(.057,.18,.153)],40)
    cube(cloth[obi],(0,.159,waist),(.238,.117,.137),.028)
    rod(skin,(0,0,waist+.292),(0,0,waist+.49),.074)
    for k in (-1,1):
        line=[(.083,-.076,.397),(.098,-.128,.357),(.074,-.15,.329),(0,-.16,.231)]
        if k==1: line+=[(-.075,-.153,.136),(-.143,-.122,.049)]
        verts=[(k*(x+d),y-.004*k,waist+z) for x,y,z in line for d in (-.021,.021)]
        form(cloth[4] if c!=4 else red,verts,[(j,j+1,j+3,j+2) for j in range(0,len(verts)-2,2)])
    for k in (-1,1):
        shoulder=Vector((k*.18,0,waist+.31))
        elbow=Vector((k*.249,-.084,waist+.094))
        hand=Vector((k*.056,-.215,waist+.035))
        if pose in ('point','speak','touch') and k==-1:
            hand=Vector((-.12,-.615,waist+(.12 if pose=='speak' else -.096)))
            elbow=Vector((-.21,-.311,waist+.08))
        elif pose in ('hold','nurse','book'):
            hand=Vector((k*.16,-.31,waist+.148))
        elif pose=='carry' and k==-1:
            hand=Vector((-.245,-.167,waist+.413))
        elif pose=='broom':
            hand=Vector((k*.064,-.374+.073*k,waist+.12+.176*k))
        elif pose in ('sit','tea'):
            hand=Vector((k*.155,-.31,waist-.066))
        rod(clothmat,shoulder,elbow,.092,.131,20)
        oval(clothmat,shoulder,(.092,.093,.091))
        oval(clothmat,elbow,(.136,.136,.137))
        cuff=hand.lerp(elbow,.25)
        rod(clothmat,elbow,cuff,.135,.098,22)
        rod(cloth[obi],cuff,cuff.lerp(hand,.12),.099)
        rod(skin,cuff,hand,.041)
        oval(skin,hand,(.046,.069,.039))
        oval(skin,hand+Vector((-k*.036,-.015,.025)),(.021,.04,.019))
        if pose=='point' and k==-1:
            rod(skin,hand,hand+Vector((0,-.138,.009)),.017,.011)
    if pose=='hold':
        cube(timber,(0,-.398,waist+.261),(.55,.316,.226),.028)
        cube(board,(0,-.398,waist+.36),(.561,.326,.044),.013)
        for k in (-1,1):
            cube(brass,(k*.187,-.398,waist+.264),(.025,.33,.241),.005)
    if pose=='book':
        cube(board,(0,-.375,waist+.227),(.43,.114,.208),.014)
        cube(plaster,(0,-.375,waist+.227),(.425,.115,.17))
    if pose=='nurse':
        oval(ivory,(0,-.292,waist+.211),(.328,.119,.121),(0,-.21,0))
        oval(skin,(.209,-.31,waist+.279),(.094,.083,.097))
        oval(hair,(.233,-.298,waist+.314),(.084,.08,.073))
    if pose=='carry':
        for j in range(10):
            a=j*2.4
            rod(board if j%3 else timber,(-.248+.083*cos(a),-.24,waist+.481+.064*sin(a)),
                (-.25+.086*cos(a),.57+rng.random()*.18,waist+.52+.073*sin(a)),.036,.028)
    if pose=='broom':
        rod(board,(.21,-.215,1.53),(-.33,-.68,.22),.021)
        for i in range(27):
            rod(straw,(-.33,-.68,.23),(-.48+i*.013,-.81,.015),.012,.007)
    head=group('Head',(0,-.07 if aged else -.01,waist+.55),
               (radians(16 if aged or pose in ('nurse','broom','touch') else 6),0,radians(turn)))
    parent=head
    if child: head.scale=(1.32,)*3
    oval(skin,(0,0,0),(.123,.123,.161),n=32)
    for k in (-1,1):
        oval(skin,(k*.119,.005,-.018),(.023,.019,.035))
        cord(hairmat,[(k*.021,-.116,.021),(k*.05,-.112,.029),(k*.077,-.092,.022)],.004)
        if pose in ('nurse','tea') or aged:
            cord(ink,[(k*.029,-.12,-.006),(k*.05,-.113,-.012),(k*.071,-.102,-.007)],.003)
        else:
            oval(ink,(k*.05,-.112,-.007),(.006,.006,.011))
    oval(skin,(0,-.122,-.025),(.013,.016,.022))
    cord(timber,[(-.021,-.112,-.065),(0,-.113,-.068),(.021,-.112,-.065)],.0024)
    if not bald:
        oval(hairmat,(0,.029,.069),(.131,.127,.115),n=24)
        oval(hairmat,(0,.083,.002),(.117,.076,.128))
        for k in (-1,1):
            oval(hairmat,(k*.101,-.019,.051),(.024,.069,.073),(radians(27),0,0))
        if not child or female:
            oval(hairmat,(0,.128 if female else .055,.14 if female else .179),(.087,.079,.072))
            if female: rod(brass,(-.144,.116,.121),(.164,.116,.162),.007)
        if role=='scholar':
            lathe(ink,(0,0,.111),[(0,.147,.147),(.036,.151,.151),(.055,.105,.108),(.202,.072,.093,.034)])
        if role in ['scholar','elder']:
            oval(hairmat,(0,-.086,-.131),(.073,.052,.087))
    else:
        lathe(straw,(0,0,.11),[(0,.346,.346),(.016,.347,.347),(.156,.06,.06),(.16,.011,.011)],40)
        for j in range(20):
            a=j*tau/20
            rod(board,(cos(a)*.345,sin(a)*.345,.126),(0,0,.299),.003)
    parent=None

def prop(name):
    if name=='sandals':
        for x in (.251,.396):
            oval(straw,(x,-.072,.022),(.058,.123,.022))
            for k in (-1,1):
                cord(red,[(x+k*.052,-.041,.031),(x+k*.028,-.085,.067),(x,-.144,.041)],.007)
    if name=='plum':
        oval(fruit,(-.303,-.111,.043),(.042,.04,.043),n=32)
        cord(timber,[(-.301,-.11,.077),(-.299,-.11,.09),(-.31,-.117,.11)],.0024)
        oval(leaf[1],(-.327,-.111,.093),(.033,.013,.003),(.12,.24,.11))
    if name=='marks':
        z=ground+.003
        for path in [[(-.35,0),(-.49,.16),(-.36,.23),(-.29,.15),(-.35,0)],
                     [(-.19,0),(-.18,.23),(-.08,.18),(-.14,.13)],
                     [(.1,-.1),(.11,.126),(.048,.248),(.15,.14),(.318,.145),(.35,.28),
                      (.46,.193),(.396,.172),(.322,.081),(.336,-.1)],
                     [(.111,.07),(.24,.034),(.33,.062)],[(.28,.042),(.26,-.11)],[(.15,.06),(.19,-.1)]]:
            cord(timber,[(x,y-1.16,z) for x,y in path],.008)
        rod(board,(-.6,-1.49,z),(-.2,-1.42,z),.012)
    if name=='tea':
        cube(timber,(0,4.12,-.205),(.824,.522,.096),.021)
        for x in (-.19,.19):
            lathe(ivory,(x,4.07,-.156),[(0,.05,.05),(.025,.068,.068),(.116,.079,.079),(.12,.076,.076),(.12,.07,.07),(.063,.062,.062)],48)
            rod(timber,(x,4.07,-.091),(x,4.07,-.063),.068,n=40)
            for z in [-.121,-.112]:
                rod(cloth[0],(x,4.07,z),(x,4.07,z+.004),.073,n=40)
