"""Opening landscape study. All geometry in metres."""
import bpy,sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent/'production'),str(here.parents[2])]
bpy.ops.wm.read_factory_settings(use_empty=True)
from camera import s,cam,dolly,OUT,end,args
from studio.geometry import material,aim
from world import cube,form,rod,place,group
import world as w
from math import sin,cos,tau
from mathutils import noise
from random import Random
r=Random(771)
U=r.uniform
out=OUT/'lookdev'
out.mkdir(exist_ok=True)
s.world=bpy.data.worlds.new('Early light')
s.world.use_nodes=True
nt=s.world.node_tree
def node(kind,x,y):
    n=nt.nodes.new('ShaderNode'+kind)
    n.location=(x,y)
    return n
link=nt.links.new
dot=node('VectorMath',-800,0)
dot.operation='DOT_PRODUCT'
dot.inputs[1].default_value=(.404,.901,.151)
link(node('TexCoord',-1000,0).outputs['Generated'],dot.inputs[0])
sky=node('ValToRGB',-560,0)
link(dot.outputs['Value'],sky.inputs[0])
ramp=sky.color_ramp
ramp.elements[0].color=(.36,.5,.72,1)
for t,col in [(.76,(.65,.77,.97)),(.94,(1.62,1.63,1.58)),(.99,(4.9,3.8,2.46)),(.999,(11,7,3.7))]:
    ramp.elements.new(t).color=(*col,1)
ramp.elements[-1].color=(19,12,6,1)
link(sky.outputs[0],nt.nodes['Background'].inputs[0])
bpy.ops.object.light_add(type='SUN',location=(.78,.62,.265))
sun=bpy.context.object
aim(sun,(0,0,0))
sun.data.energy=7
sun.data.angle=.035
sun.data.color=(1,.69,.4)

def mat(label,color,scale=0,rough=.9):
    return material(label,color,rough,texture=scale)
soil=mat('Wet soil',(.076,.055,.034),130)
reed=mat('Reed',(.114,.084,.052),34)
bark=mat('Cedar',(.052,.028,.017),14)
paper=material('Paper',(.32,.25,.15),glow=(.13,.062,.024))
lime=mat('Earth plaster',(.41,.34,.22),12)
moss=mat('Bank',(.107,.135,.047),64)
pine=mat('Forest',(.023,.058,.036),5)
grass=mat('Sedge',(.16,.196,.046))
tile=mat('Ridge',(.066,.056,.048),16)
straw=[mat('Reeds '+str(i),(.057+i*.019,.04+i*.014,.026+i*.008)) for i in range(8)]
def cottage(x,y,a,size):
    w.parent=group('Farmhouse',(x,y,0),(0,0,a))
    w.parent.scale=(size,)*3
    cube(bark,(0,0,1.55),(8,5,2.6))
    cube(lime,(0,0,2.64),(8.07,5.08,.75))
    cube(bark,(0,-2.9,.53),(9,1.42,.18))
    for i in range(10):
        xx=i*.88-3.96
        cube(bark,(xx,-2.69,1.56),(.135,.13,3.14))
        if i in ((2,3,4,5,6,7,8) if x>10 else (1,2,3) if size<1 else (1,2,3,5,6,7)):
            cube(paper,(xx+.44,-2.56,1.56),(.79,.055,1.74))
            for j in range(1,6):
                cube(bark,(xx+.144*j,-2.617,1.56),(.027,.046,1.83))
            for j in range(9):
                cube(bark,(xx+.44,-2.616,.71+.215*j),(.88,.05,.031))
    # Individual bundles follow the four hips of the roof.
    corners=[(-5,-3.8),(5,-3.8),(5,3.8),(-5,3.8)]
    for i,p in enumerate(corners):
        q=corners[(i+1)%4]
        def vertex(u,t,h):
            x=p[0]+(q[0]-p[0])*u
            y=p[1]+(q[1]-p[1])*u
            return (x*(1-.46*t),y*(1-t),2.86+3.56*t+.19*t*t+.12*(x/5)**6+h)
        pts=[]; faces=[]; indices=[]
        for j in range(600):
            u=j/600
            v=u+1/600
            h=U(-.035,.035)+.038*sin(38*u)+.017*sin(75*u)
            bottom=U(-.021,.001)
            base=len(pts)
            for t,d in [(bottom,-.42),(bottom,h),(.45,h+.017),(.8,h),(1,h)]:
                pts.extend([vertex(u,t,d),vertex(v,t,d)])
            idx=r.randrange(8)
            for l in range(base,base+8,2):
                faces.append((l,l+1,l+3,l+2))
                indices.append(idx)
        obj=form(straw[0],pts,faces)
        for m in straw[1:]:obj.data.materials.append(m)
        obj.data.polygons.foreach_set('material_index',indices)
        rod(reed,vertex(0,0,0),vertex(0,1,0),.137,.11)
    cube(tile,(0,0,6.64),(6.1,.56,.34),.05)
    for j in range(15):
        cube(bark,(j*.4-2.8,0,6.84),(.105,.76,.095))
    w.parent=None
cube(soil,(0,33,-.53),(155,78,1.06))
for a in [(-9,3,.57,1.06),(3,10,-.61,.84),(16,5,-.43,1.08),(-1,24,.46,1.2),(-21,12,.59,.9),(24,17,.22,.8)]:
    cottage(*a)

def height(x,y):
    v=noise.fractal((x*.013,y*.013,.27),.84,2.1,7)
    return max(0,(y-21)*.10)*(1+.57*v+.55*sin(x*.031+y*.018))-.7
pts=[];faces=[]
for j in range(221):
    y=15+1.85*j
    for i in range(321):
        x=(i-160)*1.8
        k=len(pts)
        pts.append((x,y,height(x,y)))
        if i*j:faces.append((k-322,k-321,k,k-1))
form(pine,pts,faces,smooth=True)
def cedar():
    pts=[];faces=[]
    for j in range(180):
        z=.13+j*.0048
        radius=(1-z)**.83*U(.075,.235)
        a=j*2.4
        dx,dy=cos(a),sin(a)
        for i in range(24):
            f=U(.24,1.06)
            u=radius*f
            v=U(-.04,.04)*(1-f*.75)*(1-z)**.46
            x,y=u*dx-v*dy,u*dy+v*dx
            h=z-.36*u+U(-.013,.013)
            k=len(pts)
            b=.011*(1-z)**.5
            pts.extend([(x-b,y,h),(x+b,y,h),(x+dx*b,y+dy*b,h+.019)])
            faces.append((k,k+1,k+2))
            k+=3
            pts.extend([(x,y-b,h),(x,y+b,h),(x+dx*b,y+dy*b,h+.014)])
            faces.append((k,k+1,k+2))
        k=len(pts)
        pts.extend([(0,0,z-.009),(0,0,z+.006),(dx*radius,dy*radius,z-.36*radius)])
        faces.append((k,k+1,k+2))
    return form(pine,pts,faces,(0,0,-3)).data
trees=[cedar() for i in range(5)]
for i in range(2400):
    y=U(23,65) if i<450 else U(60,300)
    x=U(-.59,.59)*(y+44)
    h=U(3,10)*(1+.34*sin(x*.18+y*.09))
    o=place(bpy.data.objects.new('Sugi',r.choice(trees)),(x,y,height(x,y)),(0,0,U(0,tau)))
    o.scale=(h,h,h)
for x,y,h in [(-16,3,13),(-14,2,10),(10,7,12),(16,9,14),(-4,14,11),(9,10,9),(-18,4,12)]:
    rod(bark,(x,y,0),(x,y,h),.22,.024)
    o=place(bpy.data.objects.new('Cedar',r.choice(trees)),(x,y,0))
    o.scale=(h,h,h)
pool=mat('Flooded fields',(.028,.039,.027),18,.095)
cube(pool,(0,-23,-.24),(85,36,.1))
def bank(x,y,length,a):
    w.parent=group('Field boundary',(x,y,-.17),(0,0,a))
    cube(soil,(0,0,0),(length,.72,.36),.11)
    cube(moss,(0,0,.13),(length,.68,.17),.075)
    pts=[]; faces=[]
    for i in range(int(length*194)):
        x=U(-length/2,length/2)
        y=U(-.39,.39)
        h=U(.06,.35)*(.8+.3*sin(x*2.7))
        k=len(pts)
        pts.extend([(x-.024,y,.14),(x+.024,y,.14),(x+U(-.13,.13),y+U(-.09,.09),.14+h)])
        faces.append((k,k+1,k+2))
    form(grass,pts,faces)
    w.parent=None
for y in (-5.68,-15,-27,-37):bank(0,y,55,.047)
bank(-4,-10.3,10,1.82)
bank(7.6,-21,12.8,1.33)
bank(-7,-32.5,13,1.67)
pts=[]; faces=[]
for j in range(66):
    y=-34+.43*j
    for i in range(96):
        x=(i-48)*.43+.05*y
        for l in range(6):
            k=len(pts)
            pts.extend([(x-.012,y,-.2),(x+.012,y,-.2),(x+U(-.11,.11),y+U(-.12,.12),U(-.13,.035))])
            faces.append((k,k+1,k+2))
form(grass,pts,faces)

# Hand split bamboo fences and drying racks.
for x,y,n in [(-20,-2,16),(-11,-2.8,15),(2,1,11),(12,-1,22)]:
    for j in range(n):
        a=x+.39*j
        rod(bark,(a,y,0),(a+U(-.064,.064),y,U(.71,1.04)),.039,.032,n=6)
    for h in (.29,.68):
        rod(reed,(x-.22,y-.04,h),(x+.39*n,y-.04,h+.05),.046)
for i in range(12):
    x=-4.2+i*.41
    cube(bark,(x,5,.71),(.4,1,.19+U(0,.24)),.026)
# Clusters of broad leaves on irregular limbs.
greens=[mat('Canopy '+str(j),col) for j,col in enumerate([
    (.066,.106,.034),(.124,.178,.046),(.192,.21,.071),(.074,.137,.066)])]
def tuft(m):
    pts=[]; faces=[]
    for j in range(1300):
        a=U(0,tau)
        b=U(-1.4,1.4)
        d=U(.21,1)
        x=d*cos(b)*sin(a)
        y=d*cos(b)*cos(a)
        z=d*sin(b)*.74
        k=len(pts)
        t=U(0,tau)
        h=U(-.083,.099)
        pts.extend([(x,y,z),(x+.08*cos(t)-.042*sin(t),y+.08*sin(t)+.042*cos(t),z+h*.63),
                    (x+.16*cos(t),y+.16*sin(t),z+h),(x+.08*cos(t)+.042*sin(t),y+.08*sin(t)-.042*cos(t),z+h*.4)])
        faces.extend([(k,k+1,k+2),(k,k+2,k+3)])
    return form(m,pts,faces,(0,0,-5)).data
shrubs=list(map(tuft,greens))
def cluster(x,y,z,d):
    o=place(bpy.data.objects.new('Leaves',r.choice(shrubs)),(x,y,z),(0,U(-.5,.5),U(0,tau)))
    o.scale=(d,d,d)
for i in range(365):
    x=U(-28,28)
    y=U(-4.3,-2)
    if abs(x+2)<2.6:continue
    d=U(.17,.81)*(.94+.4*cos(1.13*x))
    cluster(x,y,.36*d,d)
for x,y,h in [(-16,-1,7),(-4,2,5.4),(10,0,4.9),(21,0,8),(-18,15,11),(-7,14,9),(7,16,9),(-15,-23,10)]:
    rod(bark,(x,y,0),(x+.29,y,h*.74),h*.032,h*.013)
    for j in range(24):
        a=2.4*j
        d=h*U(.11,.46)
        z=U(.65,1.02)*h-d*.44
        p=(x+d*cos(a),y+d*sin(a),z)
        rod(bark,(x+.18,y,h*U(.23,.59)),p,h*.01,.025,n=7)
        for l in range(4):
            cluster(p[0]+U(-.75,.75),p[1]+U(-.71,.71),p[2]+U(-.51,.51),h*U(.09,.18))
for j in range(2):
    pts=[];faces=[]
    for i in range(720):
        x=i-530
        h=88+30*j+37*sin(.016*x+1.4*j)+15*sin(.03*x)+20*noise.fractal((x*.022,1.6,j+.35),.77,2.1,7)
        pts.extend([(x,440+j*50,-1),(x,440+j*50,h)])
        if i:faces.append((2*i-2,2*i,2*i+1,2*i-1))
    form(pine,pts,faces)

for m in list(bpy.data.materials):
    if not m.use_nodes:continue
    nt=m.node_tree
    link=nt.links.new
    dist=node('CameraData',-900,-520)
    ramp=node('ValToRGB',-430,-520)
    div=node('Math',-640,-690)
    div.operation='DIVIDE'
    div.inputs[1].default_value=530
    link(dist.outputs['View Distance'],div.inputs[0])
    link(div.outputs[0],ramp.inputs[0])
    ramp.color_ramp.interpolation='EASE'
    for f,g in [(.08,.023),(.16,.17),(.3,.49),(.77,.69),(.999,.88)]:
        ramp.color_ramp.elements.new(f).color=(g,g,g,1)
    haze=node('Emission',320,-330)
    haze.inputs[0].default_value=(.72,.84,.98,1)
    mix=node('MixShader',580,0)
    link(ramp.outputs[0],mix.inputs[0])
    link(nt.nodes['Principled BSDF'].outputs[0],mix.inputs[1])
    link(haze.outputs[0],mix.inputs[2])
    link(mix.outputs[0],nt.nodes['Material Output'].inputs[0])
dolly((-6,-43,3.6),(-4,-40,3.3),(0,3,5.4),33,8)
cam.data.clip_end=700
s.cycles.samples=32
s.render.resolution_x=1920
s.render.resolution_y=1080
s.frame_set(end//2)
s.render.filepath=str(out/'Valley.png')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Valley.blend'),compress=True)
bpy.ops.render.render(write_still=True)
