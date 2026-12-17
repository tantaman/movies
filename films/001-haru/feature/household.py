"""Staging with shared facial performances. The veranda looks north to the square."""
import bpy,sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent/'production'),str(here.parents[2])]
bpy.ops.wm.read_factory_settings(use_empty=True)
from camera import key,cam,s,end,pose,dolly,render
from math import pi,tau,sin,cos
from mathutils import Vector
import world as g
from studio.geometry import material
from company import player,infant
from village import build,floor
from detail import boards,light,wood

def veranda():
    z=floor+.543
    root=g.group('Engawa',(0,-4.731,z))
    g.parent=root
    boards(13,8)
    timber=wood('Veranda posts',2)
    lintel=wood('Eaves')
    for x in (-3.43,-1.73,1.73,3.43):
        g.cube(timber,(x,.685,1.035),(.137,.144,2.403),.009)
    g.cube(lintel,(0,.688,2.239),(7.18,.164,.168),.008)
    for i in range(-14,15):g.cube(lintel,(i*.26,.431,2.401),(.082,1.94,.149),.003)
    g.parent=None
    return z+.757

def rest(actor,side):
    """Seat the couple on the veranda. Pivot the breath about the hips."""
    import numpy as np
    from mathutils import Euler
    from wardrobe import textile,surface
    mark,head,body,coat=actor
    height=mark.location.z-floor-.543
    wife=side<0
    body.animation_data_clear()
    seat=Vector((0,0,-.563))
    for f in range(1,end+7,4):
        t=(f-1)/(end-1)
        inhale=sin(8.2*t+side*1.23)
        settle=.5-.5*cos(pi*t)
        tilt=(.074 if wife else .165)+.011*inhale+.022*settle
        lean=.042+.011*sin(5*t)+(.067*settle if wife else .019*settle)
        r=Euler((tilt,side*lean,side*(.017*sin(4*t)-.014*settle)))
        p=seat-r.to_matrix()@seat
        p.z+=.002*inhale
        pose(body,f,p,r)
    shell=next(o for o in body.children if o.name.startswith('Overrobe'))
    # Fabric gathers between the elbow and the sash, and compresses
    # on the inside where the two shoulders meet.
    xyz=np.empty((len(shell.data.vertices),3),dtype='f')
    shell.data.vertices.foreach_get('co',xyz.ravel())
    x,y,z=xyz.T
    join=side*x
    width=.141 if wife else .102
    x-=side*np.maximum(0,join-.201-width*np.tanh((join-.201)/width))
    back=np.clip(y/.112,0,1)
    crease=np.exp(-((z+.422)/.119)**2)*back
    y+=crease*(.0045*np.sin(99*z+23*x*side+2*np.sin(11*x+17*z))+.002*np.sin(162*z-48*x))
    collar=np.exp(-((z+.26)/.12)**2)*np.clip(np.abs(x)/.15,0,1)
    y+=.004*back*collar*np.sin(46*x+10*z+2*np.sin(15*x-12*z*side))**2
    shell.data.vertices.foreach_set('co',xyz.ravel())
    shell.data.update()
    # Shizu gradually leans against Haru. Let the two sleeves give
    # equally at their point of contact, keeping each cuff in place.
    shell.shape_key_add(name='At rest')
    pressure=shell.shape_key_add(name='Shoulder to shoulder',from_mix=False)
    give=np.clip((side*x-.167)/.086,0,1)
    x-=side*.009*give**2*(3-2*give)
    pressure.data.foreach_set('co',xyz.ravel())
    for f,w in [(1,.079),(9,.334),(17,.608),(25,.818),(33,.919),(39,.914),(51,.873),(60,.887)]:
        pressure.value=w
        pressure.keyframe_insert('value',frame=f)
    pooling=next(o for o in body.children if o.name.startswith('Coat pooling'))
    pooling.hide_render=pooling.hide_viewport=True
    # The hips and the cross-legged lap stay on the pillow as the
    # ribcage moves. Local +Y is towards the camera in this setup.
    g.parent=mark
    bottom=height/mark.scale.z-.035
    a,t=np.meshgrid(np.linspace(-pi,pi,171),np.linspace(0,1,61))
    wr=.026*np.sin(11*a+4*t)+.019*np.cos(7*a-2*t)+.012*np.sin(15*a-9*t)
    rib=np.exp(-((t-.771)/.256)**2)*np.sin(33*t+1.52*np.sin(4*a)+side*4*a)
    flare=np.sin(1.77*t)**1.4
    edge=1+wr+.022*rib
    x=(.145+.058*flare)*edge*np.sin(a)
    y=(.117+.088*flare)*edge*np.cos(a)-.006
    y-=.173*np.maximum(0,-np.cos(a))**2*flare
    z=-.534-(bottom-.534)*t+.005*np.sin(6*a+2*t)
    surface('Folded coat',coat,x,y,z)
    # Raised knee under a loose outer fold. The far knee is obscured
    # behind the sleeves and stays within the width of the seat.
    for knee in (-side,side):
        a,v=np.meshgrid(np.linspace(-pi,pi,141),np.linspace(-pi/2,pi/2,77))
        u=np.sin(v)
        out=knee!=side
        wave=.023*np.sin(7*a+v*4)+.018*np.cos(11*a-2*v)+.007*np.sin(26*v+3*a)
        r=np.cos(v)**.7*(1+wave)
        x=knee*((.181 if out else .116)+(.111 if out else .076)*np.sin(a)*r+.034*u)
        y=-.172-.217*u
        z=-bottom+.069+.106*r*np.cos(a)+.024*u
        surface('Knee • folded robe',coat,x,y,z,knee>0)
    g.parent=None
    # A pressed centre and a stuffed edge, with the binding turning
    # up slightly at each corner.
    linen=textile('Cushion • persimmon' if wife else 'Cushion • chestnut',
                  (.114,.056,.032) if wife else (.069,.051,.032),49)
    seam=textile('Piping',(.149,.089,.047),72)
    g.parent=g.group('Zabuton',(mark.location.x,mark.location.y-.028,floor+.543),(0,0,side*.021))
    a,t=np.meshgrid(np.linspace(-pi,pi,233),np.linspace(-pi/2,pi/2,77))
    corner=(np.cos(a)**10+np.sin(a)**10)**(-.1)
    roll=np.cos(t)**.42
    r=corner*roll*(1+.004*np.sin(19*a+side)+.003*np.sin(14*a))
    x=.218*r*np.sin(a)
    y=.254*r*np.cos(a)
    fill=(.048+.013*np.cos(4*a+pi)*roll**3)*roll
    z=.021+.031*np.sin(t)+fill*np.maximum(0,np.sin(t))**.72
    z+=.003*np.sin(a*17+2*t)*np.cos(t)**3
    surface('Zabuton • linen',linen,x,y,z,True)
    g.cord(seam,list(zip(x[38],y[38],z[38])),.0018)
    g.parent=None

if key in ('porch','veranda','together'):
    z=veranda()
    y=-4.295
    if key=='porch':
        mark,head,torso,coat=player('marriage',(-.474,y,z-.024),pi+1.036,
            [(0,22,1,2),(.22,23,3,3),(.51,24,4,1),(.86,13,1,-11),(1,8,2,-17)],'carry',.964)
        infant(torso)
        dolly((-1.227,-6.146,.67),(-1.524,-5.735,.713),(-.698,y+.114,.266),55,5,
                 (-.654,y+.107,.329),(-.795,y+.166,.314))
    elif key=='together':
        father=player('Haru',(.224,y,z),pi-.09,[(0,4,2,6),(.19,8,-3,16),(.43,12,-2,23),(.63,12,1,22),(.91,3,1,3),(1,4,0,1)],'comfort')
        son=player('son',(-.212,y+.056,z-.181),pi+.067,[(0,9,0,1),(.26,4,2,-11),(.5,-3,4,-23),
                (.71,-3,0,-21),(.9,2,-1,-3),(1,4,0,0)],scale=.758)
        from shoulder import comfort
        comfort(father,son)
        dolly((-.913,-6.237,.566),(-.351,-6.18,.574),(-.015,-4.224,.329),69,6.1,(.122,-4.301,.271))
    else:
        haru=player('Old Haru',(.221,y,z),pi-.063,[(0,5,0,0),(.53,2,1,6),(1,6,1,8)])
        shizu=player('home',(-.221,y+.026,z-.058),pi+.069,[(0,8,4,-6),(.32,8,8,-17),
                (.69,7,5,-8),(1,6,4,-2)],scale=.928)
        rest(haru,1)
        rest(shizu,-1)
        dolly((.139,-7.145,.614),(-.085,-7.45,.683),(.0,-4.14,.146),55,6.1,(.015,-4.28,.196))
    mat=material('Flat floor cushions',(.09,.057,.034),.72,texture=46)
    for x in {'porch':[-.481],'together':[-.197,.209],'veranda':[]}[key]:
        pad=g.cube(mat,(x,y-.038,z-.754),(.42,.443,.083),.039)
        for i in range(3):
            g.cord(mat,[(x-.19,y-.24,z-.764+i*.005),(x,y-.266,z-.759+i*.005),(x+.19,y-.243,z-.765+i*.005)],.002)
    light('Under eaves',(-1.94,-5.81,1.7),(0,-4.32,.37),(.65,.766,1.),123,2.76)
    light('Sky at the steps',(1.59,-2.66,2.019),(0,-4.34,.36),(1,.659,.396),158,1.78)
elif key=='arrival':
    loc,head,torso,coat=player('scholar',(.92,-2.69,.792),pi+.114,[(0,7,2,0),(.44,9,0,3),
                 (.65,20,1,16),(.851,25,4,19),(1,22,2,21)],'stand')
    from company import stride
    stride(torso)
    for i in range(49):
        t=i/48
        u=min(t/.56,1)
        phase=u*4*pi
        progress=u+u*u-u**3
        gain=min(1,(1-u)*6)
        pose(loc,1+t*(end-1),(.977-.344*progress+.022*sin(phase)*gain,-2.68+2.11*progress,.802+.016*cos(phase*2)*gain),
             (.046,.025*sin(phase)*gain,pi+.149+.069*sin(phase+.4)*gain+.31*t))
    g.parent=torso
    ties=material('Book bag',(.077,.043,.023),.79,texture=34)
    g.cord(ties,[(.16,-.053,-.193),(.158,.017,-.142),(.143,.098,-.184),
                 (-.115,.156,-.533),(-.164,.144,-.642)],.012)
    bag=g.group('Writing case',(-.145,.13,-.654))
    g.parent=bag
    case=material('Dyed paper',(.116,.063,.022),.764,texture=29)
    fastener=material('Stud',(.285,.147,.052),.38,.81,texture=18)
    g.cube(ties,(0,0,0),(.334,.12,.26),.018)
    g.cube(case,(0,.065,.052),(.329,.021,.145),.009)
    g.cube(case,(0,0,.13),(.331,.133,.019),.008)
    g.cube(ties,(0,.079,-.018),(.039,.011,.111),.005)
    for h in (-.042,.059):
        g.oval(fastener,(0,.089,h),(.011,.005,.011),n=24)
    for side in (-1,1):
        g.cord(ties,[(side*.141,.066,-.126),(side*.141,.078,-.024),(side*.141,.078,.128),
                     (side*.135,.051,.146),(side*.126,-.058,.143)],.006)
    for f in range(1,end+3,3):
        u=min(1,(f-1)/(.56*end))
        swing=.116*sin(4*pi*u-.7)*min(1,(1-u)*6)
        pose(bag,f,(-.145+swing*.26,.128+abs(swing)*.19,-.654+.178*swing),(.025+swing,-.021+swing,-.123))
    g.parent=None
    dolly((-.221,-4.78,.936),(-.494,-3.79,.883),(.694,-2.11,.637),52,6,(.745,-1.41,.74),(.374,-.51,.396))
elif key=='crowd':
    from listeners import costume,listen
    elder=player('council',(-.23,1.126,.743),.239,[(0,4,1,0),(.31,7,2,4),(.62,5,1,3),(.74,13,1,2),(.91,6,0,5),(1,7,0,5)],'stand')
    wife=player('marriage',(.196,1.474,.684),-.132,[(0,7,2,7),(.37,3,1,4),(.49,12,-2,3),(.69,5,-2,5),(.96,6,0,7),(1,7,0,7)],'stand',.935)
    boy=player('road',(-.50,1.61,.559),.39,[(0,1,0,1),(.18,-4,2,-2),(.46,-6,-5,0),(.78,-3,-7,2),(.89,4,-3,-3),(1,1,-2,1)],'stand',.871)
    # Haru listens from the back. Hold his gaze while the others nod.
    haru=player('Haru',(-.021,2.025,.837),.048,
        [(0,6,-1,1),(.34,3,-1,-2),(.73,3,1,1),(.904,4,1,2),(1,7,1,1)],'stand')
    # The boy leans out from behind the nearer shoulder to see.
    for f,x,z,r in [(1,-.498,.559,.03),(11,-.502,.562,.024),(29,-.556,.574,-.091),
                    (52,-.567,.569,-.096),(68,-.548,.558,-.048),(end,-.55,.559,-.05)]:
        pose(boy[0],f,(x,1.61,z),(.014,r,.39))
    elder[0].rotation_euler.y=.042
    costume(elder,'elder')
    costume(boy,'boy')
    listen(elder,[22,54],[(1,-2,-1),(27,-2,-1),(30,2,2),(48,2,1),(52,-2,-4),(72,-2,-3)],-.12)
    listen(wife,[37],[(1,-2,4),(35,-2,4),(39,0,-1),(69,0,-1)],.15)
    listen(boy,[15,62],[(1,-3,-2),(17,-3,-3),(21,-6,3),(50,-6,3),(57,-4,-1)],.074)
    listen(haru,[],[(1,1,2),(32,1,2),(34,-1,1),(64,-1,1),(66,5,0),(72,5,1)])
    player('scholar',(.129,-.218,.733),pi+.36,[(0,4,0,1),(.41,8,2,6),(.78,2,0,9),(1,1,0,7)],'stand')
    dolly((-.324,-1.472,.753),(-.11,-1.27,.762),(-.104,1.14,.66),67,3.7,(-.214,1.07,.726))
    # Transfer attention to the single onlooker who has not nodded.
    for frame,depth in [(1,2.55),(42,2.42),(59,3.33),(end,3.3)]:
        cam.data.dof.focus_distance=depth
        cam.data.dof.keyframe_insert('focus_distance',frame=frame)
    bounce=light('Square reflection',(-1.42,-.6,1.27),(0,1,.78),(1,.855,.686),81,1.82)
    bounce.visible_glossy=False
    light('Edge of an open screen',(.51,1.14,1.57),(-.021,2.025,.837),(.724,.814,1),8.7,.87)
    light('Window catchlight',(-.47,-1.27,1.59),(0,1,.68),(1,.887,.749),6.1,.28)
else:raise ValueError(key)
build()
render()
