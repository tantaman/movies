"""Dusk macro set. All models are in metres. No external textures or backplates."""
from pathlib import Path
from math import pi, tau, sin, cos, sqrt
from random import Random
import sys
import bpy
from mathutils import Vector, noise

here = Path(__file__).resolve().parent
root = here.parents[2]
sys.path[:0] = [str(root), str(here)]
from studio.geometry import aim, material, block, disc
bpy.ops.wm.read_factory_settings(use_empty=True)
import world as geo

args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
out = root/'renders/001-haru/rain'
out.mkdir(parents=True,exist_ok=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 8 if 'draft' in args else 48
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 7
scene.cycles.transmission_bounces = 5
scene.cycles.sample_clamp_indirect = 5
scene.render.resolution_x,scene.render.resolution_y = (960,540) if 'draft' in args else (1920,1080)
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.render.image_settings.color_mode='RGB'
rng = Random(812)
U = rng.uniform

class Shader:
    def __init__(self, name, base, rough, metal=0, coat=0):
        self.mat=material(name,base,rough,metal,coat=coat)
        self.tree=self.mat.node_tree
        self.surface=self.tree.nodes.get('Principled BSDF')
        self.inputs=self.surface.inputs
        self.pos=self.new('ShaderNodeNewGeometry').outputs['Position']

    def new(self,kind):
        return self.tree.nodes.new(kind)

    def set(self,socket,value):
        if isinstance(value,bpy.types.NodeSocket):
            self.tree.links.new(value,socket)
        else:
            socket.default_value=value

    def texture(self,scale,detail=5,rough=.65,coord=None):
        node=self.new('ShaderNodeTexNoise')
        self.set(node.inputs[0],self.pos if coord is None else coord)
        for key,v in [('Scale',scale),('Detail',detail),('Roughness',rough)]:
            node.inputs[key].default_value=v
        return node.outputs['Fac']

    def math(self,op,a,b):
        node=self.new('ShaderNodeMath')
        node.operation=op
        self.set(node.inputs[0],a)
        self.set(node.inputs[1],b)
        return node.outputs[0]

    def ramp(self,val,*stops):
        node=self.new('ShaderNodeValToRGB')
        self.set(node.inputs[0],val)
        r=node.color_ramp.elements
        for i,(p,c) in enumerate(stops):
            el=r[i] if i<2 else r.new(p)
            el.position=p
            el.color=(*(c if isinstance(c,tuple) else (c,c,c)),1)
        return node.outputs[0]

    def bump(self,val,distance,strength=.5):
        node=self.new('ShaderNodeBump')
        self.set(node.inputs['Height'],val)
        node.inputs['Distance'].default_value=distance
        node.inputs['Strength'].default_value=strength
        self.set(self.inputs['Normal'],node.outputs[0])
        self.set(self.inputs['Coat Normal'],node.outputs[0])

    def finish(self):
        # Lay the procedural network out by distance from the surface shader.
        groups={}
        def walk(node,i):
            if groups.get(node,-1)>=i: return
            groups[node]=i
            for inp in node.inputs:
                for link in inp.links: walk(link.from_node,i+1)
        walk(self.surface,0)
        heights={}
        for node,i in groups.items():
            node.location=(-260*i,heights.get(i,300))
            heights[i]=node.location.y-380
        return self.mat

def lacquer():
    s=Shader('Urushi • burnished oxblood',(.055,.006,.003),.31,coat=.42)
    # Bevels expose the ochre ground layer where the varnish has chipped.
    n=s.new('ShaderNodeVectorMath')
    n.operation='ABSOLUTE'
    s.set(n.inputs[0],s.pos.node.outputs['Normal'])
    split=s.new('ShaderNodeSeparateXYZ')
    s.set(split.inputs[0],n.outputs[0])
    x,y,z=split.outputs
    edge=s.math('SUBTRACT',1,s.math('MAXIMUM',s.math('MAXIMUM',x,y),z))
    wear=s.ramp(edge,(.001,0),(.105,.165),(.29,.247))
    micro=s.texture(390,3)
    damage=s.math('ADD',wear,s.math('ADD',s.math('MULTIPLY',s.texture(83),.68),
                                     s.math('MULTIPLY',micro,.32)))
    mottle=s.math('ADD',s.math('MULTIPLY',s.texture(16),.75),s.math('MULTIPLY',micro,.25))
    red=s.ramp(mottle,(.29,(.009,.001,.0006)),(.49,(.052,.006,.003)),(.68,(.12,.023,.011)))
    wood=s.ramp(micro,(.3,(.13,.046,.017)),(.69,(.39,.22,.09)))
    mix=s.new('ShaderNodeMixRGB')
    chips=s.ramp(damage,(.727,0),(.751,1))
    for ip,v in zip(mix.inputs,[chips,red,wood]): s.set(ip,v)
    s.set(s.inputs['Base Color'],mix.outputs[0])
    s.set(s.inputs['Coat Roughness'],s.ramp(s.texture(51),(.27,.055),(.75,.196)))
    s.set(s.inputs['Coat Weight'],s.ramp(damage,(.715,.62),(.748,.03)))
    s.bump(s.math('SUBTRACT',s.math('ADD',s.texture(39),s.math('MULTIPLY',micro,.14)),chips),.00032,.43)
    return s.finish()

def metal(name,base,high):
    s=Shader(name,base,.38,.88)
    tex=s.texture(145)
    s.set(s.inputs['Base Color'],s.ramp(tex,(.35,base),(.59,high),(.69,base)))
    s.set(s.inputs['Roughness'],s.ramp(tex,(.3,.54),(.67,.22)))
    s.bump(s.texture(600),.00014,.53)
    return s.finish()

def case():
    varnish=lacquer()
    brass=metal('Worn brass',(.066,.03,.009),(.57,.32,.113))
    iron=metal('Patinated bronze',(.03,.026,.022),(.135,.128,.113))
    gap=material('Shadow',(.002,.001,.001),.7)
    block('Body',(0,0,.062),(.32,.204,.124),varnish,.012)
    block('Seam',(0,0,.122),(.31,.194,.005),gap,.002)
    block('Lid',(0,0,.139),(.32,.204,.032),varnish,.011)
    # A wrapped brass band follows the lid radius, including the four corners.
    pts=[]
    for cx,cy,angle in [(.148,.09,0),(-.148,.09,pi/2),(-.148,-.09,pi),(.148,-.09,3*pi/2)]:
        for i in range(13):
            a=angle+pi*i/24
            for radius,h in [(.006,.119),(.0119,.119),(.0123,.1195),(.0123,.1234),(.0119,.124),(.006,.124)]:
                pts.append((cx+radius*cos(a),cy+radius*sin(a),h))
    geo.form(brass,pts,[(i+j,(i+6+j)%len(pts),(i+7+j)%len(pts),i+j+1)
                       for i in range(0,len(pts),6) for j in range(5)],smooth=True,name='Band')
    block('Panel',(0,-.102,.065),(.076,.004,.044),iron,.0019)
    for k in (-1,1):
        x=.016*k
        disc('Recess',(x,-.1045,.065),.0138,.002,gap)
        glass=material('Green lens' if k<0 else 'Red lens',(.0014,.0017,.0015),.097,
                       glow=(.06,1,.21) if k<0 else (1,.042,.01))
        surf=glass.node_tree.nodes.get('Principled BSDF')
        surf.inputs['Emission Strength'].default_value=0
        surf.inputs['IOR'].default_value=1.56
        geo.oval(glass,(x,-.1041,.065),(.0125,.0086,.0125),n=56)
        for z in (.048,.082):
            geo.oval(brass,(.033*k,-.104,z),(.0021,.001,.0021),n=16)
            block('Slot',(.033*k,-.105,z),(.0029,.00022,.00036),gap,.00009).rotation_euler.y=U(-2,2)

def granite():
    s=Shader('Granite • lichen and wet quartz',(.1,.1,.1),.43)
    pore=s.texture(540,3)
    rock=s.math('ADD',s.math('MULTIPLY',s.texture(30,7,.74),.63),s.math('MULTIPLY',pore,.37))
    color=s.ramp(rock,(.31,(.012,.013,.015)),(.49,(.065,.06,.053)),(.62,(.18,.17,.15)),(.69,(.47,.44,.37)))
    moss=s.math('ADD',s.math('MULTIPLY',s.texture(19,6,.71),.8),s.math('MULTIPLY',pore,.2))
    patches=s.ramp(moss,(.536,0),(.547,1),(.60,1),(.65,.2))
    green=s.ramp(pore,(.33,(.036,.044,.018)),(.56,(.135,.15,.07)),(.63,(.39,.395,.295)))
    mix=s.new('ShaderNodeMixRGB')
    for ip,v in zip(mix.inputs,[patches,color,green]): s.set(ip,v)
    s.set(s.inputs['Base Color'],mix.outputs[0])
    s.set(s.inputs['Roughness'],s.ramp(s.texture(27),(.38,.13),(.64,.48)))
    s.bump(s.math('ADD',rock,s.math('MULTIPLY',patches,.19)),.003,.8)
    return s.finish()

def stone():
    pts=[]
    faces=[]
    nx,ny=255,181
    for j in range(ny):
        y=(j/(ny-1)-.5)*.66
        for i in range(nx):
            x=(i/(nx-1)-.56)*.93
            u=x/.465+.12
            v=y/.33
            xx=x*(1-.14*v**4)
            yy=y*(1-.17*u**4)
            p=Vector((xx,yy,.123))
            h=noise.fractal(p*12,1,2,5)*.016+noise.fractal(p*95,.86,2,4)*.003
            factor=max(0,min(1,max((abs(xx)-.145)*15,(abs(yy)-.09)*21)))
            z=h*(.12+.88*factor)-.001-.086*(u**12+v**12)
            pts.append((xx,yy,z))
            if i*j:
                a=len(pts)-1
                faces.append((a-nx-1,a-nx,a,a-1))
    geo.form(granite(),pts,faces,smooth=True,name='Fieldstone')
    from mathutils.bvhtree import BVHTree
    global rock
    rock=BVHTree.FromPolygons(pts,faces)

def lighting():
    rng.seed(12)
    scene.world=bpy.data.worlds.new('Blue hour')
    if not scene.world.use_nodes: scene.world.use_nodes=True
    sky=scene.world.node_tree
    bg=sky.nodes.get('Background')
    tex=sky.nodes.new('ShaderNodeTexCoord')
    split=sky.nodes.new('ShaderNodeSeparateXYZ')
    sky.links.new(tex.outputs['Generated'],split.inputs[0])
    palette=sky.nodes.new('ShaderNodeValToRGB')
    stops=palette.color_ramp.elements
    for i,(h,c) in enumerate([(.0,(.12,.155,.21)),(.19,(.46,.62,.91)),(.33,(.78,1.11,2.04)),(.78,(.28,.39,.63))]):
        e=stops[i] if i<2 else stops.new(h)
        e.position=h
        e.color=(*c,1)
    sky.links.new(split.outputs['Z'],palette.inputs[0])
    sky.links.new(palette.outputs[0],bg.inputs[0])
    for name,pos,col,size,power in [
        ('Open sky',(-.16,.92,1.17),(.44,.62,1),1.15,7),
        ('Window',(1.3,-.44,.32),(1,.73,.49),.47,4),
        ('Lane',(-1.1,-1.5,.39),(.73,.83,1),1.23,15)]:
        bpy.ops.object.light_add(type='AREA',location=pos)
        l=bpy.context.object
        l.name=name
        l.data.size=size
        l.data.color=col
        l.data.energy=power
        aim(l,(0,0,.11))
        l.visible_glossy=False
    # A patch of visible sky above the lane breaks up the horizon reflection.
    skyspot=material('Sky break',(.33,.45,.71),glow=(3,4,6))
    geo.oval(skyspot,(1.66,-2.96,2.1),(.27,.12,.14))
    # A cool break in the cloud cover and low paper windows reflect in the lane.
    wet=Shader('Soaked earth',(.044,.057,.069),.26)
    wet.set(wet.inputs['Roughness'],wet.ramp(wet.texture(4),(.43,.074),(.56,.22)))
    wet.bump(wet.texture(7),.012,.63)
    geo.cube(wet.finish(),(0,3,-.66),(16,14,.1))
    cedar=material('Black cedar',(.035,.019,.011),.78)
    light=material('Paper',(.42,.23,.11),glow=(2.5,1.35,.61))
    for x in (3.13,4.61):
        geo.cube(cedar,(x,5,1.0),(1.45,.2,3.2))
        for i in range(4):
            for j in range(5):
                geo.cube(light,(x-.31+i*.208,4.88,j*.24+.51),(.127,.018,.175))
    for k in range(40):
        x=U(-2,4)
        geo.oval(cedar,(x,4.06,-.15),(U(.1,.39),.45,U(.25,1.05)),n=8)
    # Low, broken reflections in puddles beyond the stone.
    glint=material('Sill reflection',(.1,.063,.032),glow=(5.75,3.42,1.81))
    for x,y,z in [(1.52,2.91,-.487),(1.17,2.58,-.355),(.56,2.82,-.135),(-.9,3.86,-.44)]:
        for i in range(2):
            for j in range(2):
                glintobj=geo.oval(glint,(x+i*.045,y,z+.061*j),(.019,.009,.029),n=10)
                glintobj.visible_camera=False
    # Broken silhouette of the canopy across the wet lacquer.
    for i in range(85):
        x,y=U(-.3,1.43),U(1.3,2.25)
        z=.51+.35*sin(6*x)+.11*cos(11*x)+U(-.11,.12)
        geo.oval(cedar,(x,y,z),(U(.06,.145),.127,U(.055,.135)),n=8)
    # Silhouettes give the lenses something to reflect at grazing angles.
    for i in range(140):
        a=U(-pi,-.16)
        x,y=cos(a)*3.6,sin(a)*3.6
        geo.oval(cedar,(x,y,-.29),(U(.07,.26),.48,U(.34,1.77)),n=8)

def lichen():
    rnd=Random(514)
    for index,c in enumerate([(.27,.285,.237),(.33,.34,.28),(.12,.137,.053)]):
        mat=material('Leaf lichen',c,.69,texture=85)
        verts=[]
        faces=[]
        for _ in range(100):
            x,y=rnd.uniform(-.4,.38),rnd.uniform(-.28,.23)
            if -.31<x<.16 and -.11<y<.11: continue
            for _ in range(rnd.randrange(7,27)):
                px,py=x+rnd.gauss(0,.006),y+rnd.gauss(0,.006)
                z=elevation(px,py)
                if z<-.04: continue
                a=rnd.random()*tau
                r=rnd.uniform(.0008,.0035)
                base=len(verts)
                verts.append((px,py,z+.00036))
                for k in range(9):
                    angle=a+tau*k/9
                    t=r*rnd.uniform(.61,1.3)
                    xx,yy=px+t*cos(angle),py+t*sin(angle)
                    verts.append((xx,yy,elevation(xx,yy)+rnd.uniform(.00015,.0011)))
                    faces.append((base,base+1+k,base+1+(k+1)%9))
        geo.form(mat,verts,faces,smooth=True)

def shoot():
    for name,pos,target,lens,fstop in [
        ('insert',(-.351,-1.19,.453),(-.009,0,.067),85,11),
        ('reverse',(.52,-1.06,.261),(.016,-.065,.073),81,8.5)]:
        bpy.ops.object.camera_add(location=pos)
        cam=bpy.context.object
        cam.name=name
        cam.data.lens=lens
        cam.data.dof.use_dof=True
        cam.data.dof.focus_distance=(Vector(pos)-Vector((0,-.089,.084))).length
        cam.data.dof.aperture_fstop=fstop
        cam.data.dof.aperture_blades=9
        aim(cam,target)
    scene.camera=bpy.data.objects['insert']
    scene.render.fps=24
    for area in bpy.context.screen.areas if bpy.context.screen else []:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA'
            area.spaces.active.clip_start=.001
            area.spaces.active.overlay.show_overlays=False
    if 'draft' not in args:
        scene.render.filepath=str(out/'insert.png')
        bpy.ops.wm.save_as_mainfile(filepath=str(out/'rain.blend'))
    if 'source-only' in args:return
    for name in ('insert','reverse'):
        if 'single' in args and name!='insert': continue
        scene.camera=bpy.data.objects[name]
        scene.render.filepath=str(out/(name+('-draft' if 'draft' in args else '')+'.png'))
        bpy.ops.render.render(write_still=True)

def elevation(x,y):
    hit=rock.ray_cast((x,y,.3),(0,0,-1))[0]
    return hit.z if hit else -.05

def rain():
    rng.seed(123)
    s=Shader('Water • meniscus',(.97,.99,1),.038)
    s.inputs['Transmission Weight'].default_value=1
    s.inputs['IOR'].default_value=1.333
    water=s.finish()
    # Separate islands in one mesh keep thousands of beads inexpensive.
    verts=[]
    faces=[]
    def bead(pos,r,stretch=1,face='top'):
        n=16 if r>.0017 else 9
        offset=len(verts)
        angle=U(0,tau)
        rise=U(.26,.6)
        for t,z in [(1,-.03),(.97,.16),(.82,.47),(.56,.79),(.27,.95),(.05,1)]:
            for i in range(n):
                a=tau*i/n
                radius=t*r*(1+.065*sin(a*3+angle)+.06*cos(a*5+angle))
                u,v,h=radius*cos(a),stretch*radius*sin(a),rise*r*z
                if face=='front':
                    d=(u*(1-.21*sin(a)), -h, v)
                elif face=='side':
                    d=(-h,-u,v)
                else:
                    d=(u,v,h)
                verts.append(tuple(p+q for p,q in zip(pos,d)))
        for j in range(5):
            for i in range(n):
                a=offset+j*n+i
                b=offset+j*n+(i+1)%n
                faces.append((a,b,b+n,a+n))
        faces.append(tuple(range(len(verts)-n,len(verts))))
        faces.append(tuple(reversed(range(offset,offset+n))))
    for i in range(3700):
        x,y=U(-.149,.149),U(-.091,.091)
        r=.00022+.004*rng.random()**15
        bead((x,y,.155),r,U(.78,1.25))
    for i in range(2770):
        z=U(.011,.142)
        if .113<z<.134: continue
        r=.00016+.00085*rng.random()**9
        if i%5==0:
            bead((-.16,U(-.09,.09),z),r,U(.9,1.45),'side')
        else:
            x=U(-.147,.147)
            if abs(x)<.04 and .041<z<.09: continue
            bead((x,-.102,z),r,U(1,1.6),'front')
    for x,z in [(-.087,.105),(-.037,.135),(.112,.03),(.135,.11),(-.069,.099)]:
        bead((x,-.102,z),U(.0014,.0026),1.62,'front')
    geo.form(water,verts,faces,smooth=True,name='Raindrops')
    return water

def straw_sandals():
    rng.seed(304)
    yarn=[material('Rush strand',c,.42,texture=4) for c in
          [(.18,.12,.065),(.108,.072,.049),(.198,.143,.081),(.072,.046,.025)]]
    def weave(m,points,r):
        data=bpy.data.curves.new('Straw','CURVE')
        data.dimensions='3D'
        data.bevel_depth=r
        data.bevel_resolution=1
        data.resolution_u=1
        data.materials.append(m)
        strand=data.splines.new('POLY')
        strand.points.add(len(points)-1)
        for i,p in enumerate(points):
            strand.points[i].co=(*p,1)
        return geo.place(bpy.data.objects.new('Weft',data),(0,0,0))
    for dx,dy,angle in [(-.226,-.065,.29),(-.321,-.047,.18)]:
        def path(u,v,z):
            x=dx+u*cos(angle)-v*sin(angle)
            y=dy+u*sin(angle)+v*cos(angle)
            return Vector((x,y,z+.012+.002*(v/.10)**2))
        def width(t):
            return .045*max(0,1-t**4)**.46*(1-.1*t+.06*cos(t*5))
        base=[]
        for i in range(481):
            a=tau*i/480
            v=sin(a)
            base.append(path(width(v)*(1 if cos(a)>0 else -1),v*.103,0))
        for i in range(86):
            v=(i+.5)/43-1
            row=[]
            for j in range(34):
                u=j/16.5-1
                row.append(path(u*width(v),v*.103+U(-.0005,.0005),
                            .0011*sin(j*pi/3+i*pi)+U(-.00033,.00033)))
            weave(rng.choice(yarn),row,U(.00123,.00175))
        for k in range(-3,4):
            weave(yarn[1],[path(k*.011,(i-24)*.0039,-.0018) for i in range(49)],.0022)
        def braid(line,cycles,r):
            for j in range(4):
                pts=[]
                for i,p in enumerate(line):
                    tangent=(line[min(i+1,len(line)-1)]-line[max(i-1,0)]).normalized()
                    across=tangent.cross(Vector((0,0,1))).normalized()
                    other=tangent.cross(across)
                    a=tau*(cycles*i/(len(line)-1)+j/4)+U(-.13,.13)
                    pts.append(p+r*(sin(a)*across+cos(a)*other))
                weave(yarn[j],pts,r*.67)
                for k in range(3):
                    loose=[q+(q-p)*(.61+.19*sin(i*.5+k))+Vector((U(-.00038,.00038),U(-.00032,.00032),U(-.00032,.00032)))
                           for i,(p,q) in enumerate(zip(line,pts))]
                    weave(rng.choice(yarn),loose,.00031)
        braid(base,54,.00335)
        for k in (-1,1):
            line=[]
            for i in range(181):
                t=i/180
                line.append(path(k*(.039*(1-t)+.013*sin(pi*t)),.03-.096*t,.044*sin(t*pi)**.75+.003))
            braid(line,15,.0034)
        for i in range(60):
            p=rng.choice(base)
            weave(rng.choice(yarn),[p,p+Vector((.004,-.004,.006)),p+Vector((U(-.009,.009),-.009,.005))],.00015)

def canopy(water):
    rng.seed(43)
    before=set(scene.objects)
    # A twig overhangs the stone, outside the focal plane.
    bark=material('Wet bark',(.026,.018,.011),.36,texture=23)
    leaves=[material('Green leaf',(.026*v,.059*v,.011*v),.36,texture=4) for v in (.65,1,1.3)]
    def leaf(origin,direction,width):
        axis=direction.normalized().cross(Vector((0,-1,.41))).normalized()
        pts=[]
        faces=[]
        for j in range(15):
            t=j/14
            center=origin+t*direction+Vector((0,-.017,.018))*sin(pi*t)
            for k in (-1,0,1):
                pts.append(center+axis*(k*width*sin(pi*t)**.82)+Vector((0,.005*abs(k),0)))
            if j:
                a=3*j
                faces.extend([(a-3,a-2,a+1,a),(a-2,a-1,a+2,a+1)])
        geo.form(rng.choice(leaves),pts,faces,smooth=True)
    geo.rod(bark,(-.64,.22,.08),(-.332,.177,.204),.012,.003)
    for j in range(32):
        t=rng.random()
        origin=Vector((-.59+.25*t,.19,.107+.1*t))
        leaf(origin,Vector((U(-.05,.09),U(-.049,.064),U(-.10,.06))),U(.019,.039))
    start=Vector((-.368,.192,.206))
    end=Vector((-.264,.154,.148))
    leaf(start,end-start,.021)
    geo.oval(water,end-Vector((0,0,.003)),(.0034,.0034,.0048))
    for item in set(scene.objects)-before:
        item.location+=Vector((.12,0,.013))


def assemble(label,build,*params):
    collection=bpy.data.collections.new(label)
    scene.collection.children.link(collection)
    before=set(scene.objects)
    result=build(*params)
    for obj in set(scene.objects)-before:
        for old in list(obj.users_collection):
            old.objects.unlink(obj)
        collection.objects.link(obj)
    return result

assemble('01 • Lacquer box',case)
assemble('02 • Fieldstone',stone)
assemble('03 • Lichen',lichen)
assemble('04 • Light and reflection scenery',lighting)
water=assemble('05 • Rain',rain)
assemble('06 • Rush sandals',straw_sandals)
assemble('07 • Plum branch',canopy,water)
shoot()
