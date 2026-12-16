"""Supporting players for the village. All local coordinates in metres, facing -Y."""
from math import sin,cos,pi,tau,radians as R,exp,sqrt
from random import Random
from mathutils import Vector
import world as w
from camera import pose,end,key
from studio.geometry import material
from world import oval,lathe,rod,cord,form,cube,group
rng=Random(809)
U=rng.uniform
skin=material('Warm skin',(.362,.173,.093),.5,texture=53)
skin.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.19
sclera=material('Sclera',(.32,.263,.206),.29)
iris=material('Iris',(.016,.007,.004),.14,coat=.47)
glint=material('Reflection',(.72,.69,.61),.11,glow=(.53,.57,.67))
lip=material('Lips',(.21,.055,.039),.48)
black=material('Indian ink',(.007,.004,.003),.37)
grey=material('Silver',(.236,.217,.18),.52)
salt=material('Salt and pepper',(.092,.081,.066),.62,texture=31)
straw=material('Braided reed',(.225,.126,.058),.74,texture=55)
robe=[material('Hemp '+str(i),c,.84,texture=83) for i,c in enumerate([
    (.027,.055,.085),(.155,.087,.043),(.096,.108,.076),(.218,.102,.074),
    (.058,.049,.044),(.22,.174,.114),(.043,.038,.055)])]
cloth=material('Cotton',(.53,.41,.29),.83,texture=68)
cordmat=material('Linen thread',(.29,.215,.13),.74)

def animate(o,keys):
    for u,x,y,z in keys: pose(o,1+round((end-1)*u),r=(R(x),R(y),R(z)))

def face(age,female,hat,bald,beard):
    hair=grey if age>68 else salt if age>51 else black
    # Continuous profile with a raised nose, eye sockets, cheek and chin.
    profile=[(-.115,.013,.021,-.049),(-.108,.034,.037,-.04),(-.085,.054,.056,-.027),
       (-.054,.066,.073,-.011),(-.03,.074,.085,0),(.01,.075,.093,.004),
       (.048,.077,.097,.007),(.077,.068,.085,.011),(.106,.044,.058,.011),(.118,.005,.007,.01)]
    pts=[]
    faces=[]
    count=92
    for j in range(81):
        z=-.115+.233*j/80
        a,b=next((a,b) for a,b in zip(profile,profile[1:]) if z<=b[0]+.00001)
        rx,ry,dy=[v+(m-v)*(z-a[0])/(b[0]-a[0]) for v,m in zip(a[1:],b[1:])]
        for i in range(count):
            phi=tau*i/count
            x=rx*sin(phi)
            q=abs(x)
            y=dy-ry*cos(phi)
            if cos(phi)>0:
                def bump(cx,cz,sx,sz):
                    return exp(-((q-cx)/sx)**2-((z-cz)/sz)**2)
                y-=.018*bump(0,-.033,.011,.012)+.012*bump(0,-.014,.009,.034)
                y-=.007*bump(.032,-.029,.023,.019)+.005*bump(.032,.014,.019,.008)
                y+=.005*bump(.032,0,.021,.012)
                y-=.005*bump(.006,-.065,.021,.012)
            pts.append((x,y,z))
            if j:
                k=j*count+i
                l=j*count+(i+1)%count
                faces.append((k-count,l-count,l,k))
    form(skin,pts,faces,smooth=True,name='Profile')
    for side in (-1,1):
        oval(skin,(side*.074,.004,-.024),(.011,.015,.026),n=16)
        oval(lip,(side*.081,-.001,-.022),(.004,.009,.013))
        oval(skin,(side*.009,-.09,-.037),(.007,.01,.006))
        oval(black,(side*.008,-.097,-.0418),(.003,.002,.0012))
        brow=[(side*x,y,z) for x,y,z in [(.013,-.092,.014),(.026,-.089,.017),(.043,-.079,.018),(.056,-.065,.013)]]
        for n in range(4):
            cord(hair,[(x,y,z+n*.00075) for x,y,z in brow],.00065)
        # Almond-shaped eye opening on the curved face. Cover it with an animated upper lid.
        eye=group('Eyes',(side*.031,-.081,-.003),(0,0,.425*side))
        w.parent=eye
        oval(sclera,(0,0,0),(.0144,.0038,.0041),n=24)
        oval(iris,(0,-.0033,0),(.005,.0016,.0049),n=20)
        oval(glint,(-.0016,-.0048,.0014),(.0009,.0006,.00083))
        cord(black,[(-.014,0,0),(-.007,-.003,.0036),(0,-.004,.0041),(.008,-.003,.003),(.014,0,0)],.00093)
        cord(lip,[(-.014,0,0),(0,-.003,-.0043),(.014,0,0)],.00061)
        wink=.18+(age%13)*.043
        for t,hgt in [(0,1),(wink,1),(wink+.032,.075),(wink+.078,1),(1,1)]:
            eye.scale.z=hgt
            eye.keyframe_insert('scale',frame=round(1+t*(end-1)))
        w.parent=eye.parent
        if age>45:
            for h in (-.016,-.019):
                cord(lip,[(side*.034,-.083,h),(side*.044,-.076,h+.001),(side*.052,-.069,h+.003)],.00047)
    cord(lip,[(-.021,-.085,-.063),(0,-.092,-.065),(.021,-.085,-.063)],.0023)
    cord(black,[(-.02,-.085,-.063),(0,-.094,-.064),(.02,-.085,-.063)],.0006)
    if not bald:
        oval(hair,(0,.018,.045),(.084,.106,.088),n=36)
        oval(hair,(0,-.014,.079),(.079,.081,.056),n=32)
        if age>=14:
            for j in range(85):
                x=U(-.069,.069)
                base=-.094+x*x*8
                cord(hair if j%5 else salt,[(x,base+.005,.069+U(-.006,.004)),(x,base-.001,.081),
                        (x*.79,-.044,.12),(x*.58,.029,.133),(x*.31,.11,.096)],U(.00063,.00178))
        if age<14:
            for j in range(63):
                x=U(-.064,.064)
                base=-.095+x*x*6.9
                cord(hair,[(x*.68,-.046,.119),(x,base+.003,.072),(x+.005,base,.034+U(-.013,.018))],U(.0018,.0043))
        oval(hair,(0,.069,-.004),(.079,.062,.093),n=24)
        for side in (-1,1):
            oval(hair,(side*.067,-.019,.042),(.017,.049,.053),(.23,0,0),n=20)
            for j in range(45):
                t=U(0,1)
                cord(hair if j%7 else salt,[(side*.068*t,-.073+.019*t,.069-.027*t),
                        (side*.08*t,-.038,.107-.076*t*t),(side*.084*t,.041,.134-.094*t*t),
                        (side*.037*t,.124,.08-.008*t)],U(.00055,.00134))
        if age>13:
            oval(hair,(0,.121,.054 if female else .107),(.057,.059,.05),n=26)
            if female:
                rod(w.brass,(-.091,.143,.068),(.079,.143,.093),.003)
            else:
                rod(robe[4],(0,.104,.085),(0,.115,.091),.033)
        if female:
            oval(hair,(0,.09,-.053),(.072,.042,.077),n=20)
    if beard:
        for i in range(85):
            x=U(-.041,.041)
            z=-.085+.022*abs(x/.04)
            cord(hair,[(x,-.078+abs(x)*.22,z),(x*.94,-.08,z-.025),(x*.62,-.081,z-U(.038,.08))],.0019)
    if hat=='scholar':
        lathe(robe[4],(0,0,0),[(.049,.089,.108),(.071,.094,.117),(.083,.085,.096),(.203,.059,.078,.033),(.219,.035,.055,.04)],48,.023)
    if hat=='monk':
        lathe(straw,(0,0,0),[(.008,.304,.307),(.016,.308,.309),(.17,.057,.056),(.177,.01,.01)],72,.003)
        for i in range(88):
            a=i*tau/88
            rod(straw,(.304*cos(a),.304*sin(a),.017),(.04*cos(a),.04*sin(a),.178),.0016,n=5)

def hand(p,side,mat=skin,grip=False):
    oval(mat,p,(.037,.046,.021),n=20)
    for j in range(4):
        a=Vector(p)+Vector(((j-1.5)*.016,-.024,0))
        b=a+Vector((0,-.039+.003*abs(j-2),-.006))
        c=b+Vector((0,-.006 if grip else -.028,-.026 if grip else -.008))
        rod(mat,a,b,.009,.0078)
        rod(mat,b,c,.008,.0067)
        oval(mat,c,(.0067,.008,.0067))
    rod(mat,Vector(p)+Vector((-side*.021,0,0)),Vector(p)+Vector((-side*.046,-.044,-.012)),.011,.008)

def actor(role,x,y,angle,act='rest',floor=-.82,turn=0):
    age,index,height={'monk':(54,1,1.68),'elder':(74,4,1.61),'mother':(27,3,1.56),
        'child':(5,0,1.09),'girl':(8,3,1.21),'boy':(8,0,1.24),'youth':(12,0,1.45),
        'adult':(33,0,1.71),'father':(42,2,1.67),'scholar':(55,6,1.69),
        'shizu':(30,3,1.57),'old':(79,0,1.63),'wife':(75,2,1.5),'son':(8,2,1.19)}[role]
    female=role in ('mother','shizu','girl','wife')
    sitting=act in ('sit','nurse','tea','listen','talk','close')
    m=robe[index]
    w.parent=None
    body=group(role,(x,y,floor),(0,0,R(angle)))
    body.scale=(height/1.7,)*3
    w.parent=body
    hip=.31 if sitting else .96
    if sitting: oval(m,(0,-.153,.129),(.277,.364,.13),n=28)
    else:
        for side in (-1,1):
            oval(straw,(side*.085,-.054,.019),(.055,.124,.021))
            oval(robe[4],(side*.085,-.049,.07),(.046,.101,.063))
            rod(robe[4],(side*.085,0,.066),(side*.085,0,.265),.049)
    lathe(m,(0,0,0),[(.1,.244,.191),(.12,.246,.193),(.12+hip*.42,.21,.168),
            (hip,.167,.13),(hip+.209,.18,.13),(hip+.365,.215,.109),(hip+.407,.146,.087),(hip+.428,.081,.075)],72,.027)
    lathe(robe[5 if female else 1],(0,0,hip),[(-.05,.18,.146),(-.038,.183,.148),(.072,.18,.145),(.08,.178,.145)],56,.018)
    for side in (-1,1):
        line=[(side*.078,-.045,hip+.44),(side*.073,-.105,hip+.36),(0,-.142,hip+.246),(-side*.112,-.103,hip+.086)]
        cord(robe[4],line,.024)
        cord(robe[5],[(a,b-.022,c) for a,b,c in line],.004)
    rod(skin,(0,0,hip+.375),(0,-.022,hip+.555),.053,.049)
    h=group('Head • '+role,(0,-.022,hip+.58))
    w.parent=h
    if age<14: h.scale=(1.24,)*3
    face(age,female,role,role=='monk',role in ('elder','scholar'))
    tilt=16 if age>60 or sitting else 6
    if act in ('point','look'):tilt=13
    if role in ('child','son'):tilt=-3 if act!='point' else 5
    delta=-12 if act in ('speech','talk','point') else 6
    animate(h,[(0,tilt,0,turn),(.29,tilt+3,2,turn+delta),(.55,tilt-3,1,turn+delta*.7),
               (.75,tilt+5,-2,turn-3),(1,tilt+1,0,turn-4)])
    w.parent=body
    frame=group('Arms • '+role,(0,0,hip+.32))
    w.parent=frame
    if act=='sweep':animate(frame,[(i/6,0,0,(-1)**i*29) for i in range(7)])
    elif act=='nurse':animate(frame,[(i/4,(-1)**i*4,(-1)**i*4,0) for i in range(5)])
    else:animate(frame,[(0,0,0,0),(.45,-2,1,-1),(1,1,0,0)])
    for side in (-1,1):
        w.parent=frame
        arm=group('Sleeve',(side*.18,0,0))
        w.parent=arm
        elbow=Vector((side*.046,-.061,-.272))
        wrist=Vector((-side*.10,-.218,-.29))
        if act in ('chest','nurse','book'):
            wrist=Vector((-side*.022,-.326,-.163))
        if act=='sweep':
            wrist=Vector((-side*.174,-.32+.059*side,-.204+.14*side))
        if act in ('sit','tea','close','listen','talk'):
            wrist=Vector((-side*.047,-.301,-.372))
        if act in ('rest','look') and side==1:
            elbow=Vector((.048,.025,-.246))
            wrist=Vector((.036,-.04,-.495))
        if act in ('point','speech','offer','talk') and side==-1:
            elbow=Vector((-.041,-.24,-.124))
            wrist=Vector((.082,-.484,-.071 if act in ('speech','talk') else -.221))
            animate(arm,[(0,27,0,0),(.32,-11,0,6),(.6,-3,0,3),(1,15,0,0)])
        cuff=wrist.lerp(elbow,.24)
        rod(m,(0,0,0),elbow,.087,.104,26)
        oval(m,(0,0,0),(.085,.091,.074),n=20)
        oval(m,elbow,(.103,.102,.108),n=22)
        rod(m,elbow,cuff,.106,.076,26)
        rod(robe[4],cuff,cuff.lerp(wrist,.13),.078,n=22)
        rod(skin,cuff,wrist,.032,.024)
        if act in ('rest','look') and side==1:
            w.parent=group('Relaxed hand',wrist,(R(79),R(4),0))
            hand((0,0,0),side)
        else:
            hand(wrist,side,grip=act in ('sweep','chest'))
        if act=='offer' and side==-1:
            oval(w.fruit,wrist+Vector((0,-.041,.048)),(.036,.036,.036))
    w.parent=frame
    if act=='chest':
        cube(robe[4],(0,-.374,-.038),(.425,.222,.212),.015)
        cube(w.timber,(0,-.374,.05),(.435,.231,.057),.012)
        for k in (-1,1):cube(w.brass,(k*.134,-.374,-.026),(.021,.236,.219),.005)
    if act=='nurse':
        oval(cloth,(0,-.305,-.109),(.246,.09,.088),(0,-.2,0),n=32)
        oval(skin,(.176,-.309,-.045),(.071,.075,.075),n=24)
        oval(black,(.189,-.302,-.017),(.064,.072,.061),n=24)
    if act=='sweep':
        rod(w.board,(0,-.12,.25),(0,-.7,-1.05),.015)
        for j in range(68):
            rod(straw,(0,-.702,-1.031),((j-34)*.004,U(-.93,-.84),-1.268+U(-.01,.01)),.006,.003,n=6)
    if act=='book':
        cube(w.board,(0,-.356,-.09),(.346,.127,.229),.014)
        cube(cloth,(0,-.369,-.09),(.332,.126,.209),.008)
    w.parent=None
    if act=='chest' and key=='monk':
        for i in range(17):
            u=i/16
            pose(body,round(1+u*(end-1)),(x+.032*sin(4*pi*u),y-1.87*u,floor+.025*sin(8*pi*u)),(R(4),R(2*sin(4*pi*u)),R(angle)))
    return body
