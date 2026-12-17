"""Production-scale surfaces for close lenses. All coordinates are in metres."""
import bpy
import world as g
from math import pi,sin,cos,tau
from random import Random
import numpy as np
from studio.geometry import material,aim
from mathutils import Vector

class Surface:
    def __init__(self,name,base=(.05,.03,.02),rough=.61,metal=0,coat=0):
        self.mat=material(name,base,rough,metal,coat=coat)
        self.tree=self.mat.node_tree
        self.bs=self.tree.nodes['Principled BSDF']
        self.coord=self.make('TexCoord').outputs['Object']
        self.count=0
    def make(self,t):
        n=self.tree.nodes.new('ShaderNode'+t)
        n.location=(-1250+(len(self.tree.nodes)%4)*235,250-(len(self.tree.nodes)//4)*450)
        return n
    def connect(self,obj,k,v):
        if isinstance(v,bpy.types.NodeSocket):self.tree.links.new(v,obj.inputs[k])
        else:obj.inputs[k].default_value=v
    def set(self,k,v):
        self.connect(self.bs,k,v)
    def noise(self,scale,detail=4,rough=.61,pos=None,distort=0):
        n=self.make('TexNoise')
        self.connect(n,'Vector',pos if pos is not None else self.coord)
        self.connect(n,'Scale',scale)
        self.connect(n,'Detail',detail)
        self.connect(n,'Roughness',rough)
        self.connect(n,'Distortion',distort)
        return n.outputs['Fac']
    def ramp(self,x,*colors):
        n=self.make('ValToRGB')
        self.connect(n,0,x)
        el=n.color_ramp.elements
        for i,(point,color) in enumerate(colors):
            stop=el[i] if i<2 else el.new(point)
            stop.position=point
            stop.color=(*color,1) if isinstance(color,tuple) else (color,color,color,1)
        return n.outputs[0]
    def vector(self,op,a,b):
        n=self.make('VectorMath')
        n.operation=op
        self.connect(n,0,a)
        self.connect(n,1,b)
        return n.outputs[0]
    def calc(self,op,a,b):
        n=self.make('Math')
        n.operation=op
        self.connect(n,0,a)
        self.connect(n,1,b)
        return n.outputs[0]
    def mix(self,factor,a,b,mode='MIX'):
        n=self.make('MixRGB')
        n.blend_type=mode
        for k,v in enumerate((factor,a,b)):self.connect(n,k,v)
        return n.outputs[0]
    def bump(self,x,amount,strength=.63):
        n=self.make('Bump')
        n.location=(-270,-390)
        self.connect(n,'Height',x)
        self.connect(n,'Strength',strength)
        self.connect(n,'Distance',amount)
        self.set('Normal',n.outputs[0])
    def finish(self):
        done=set()
        def visit(n,depth):
            if n in done:return
            done.add(n)
            n.location=(380-depth*281,-sum(1 for o in done if o.location.x==380-depth*281)*612)
            for link in [l for ip in n.inputs for l in ip.links]:visit(link.from_node,depth+1)
        visit(self.tree.nodes['Material Output'],0)
        return self.mat

def wood(name='Veranda boards',long=0,wet=False):
    s=Surface(name)
    v=[1,1,1]
    v[long]=.063
    p=s.vector('MULTIPLY',s.coord,v)
    warp=s.noise(7,4,.52,distort=.31)
    p=s.vector('ADD',p,s.calc('MULTIPLY',warp,.024))
    rings=s.noise(89,4,.56,p,.21)
    grain=s.noise(935,3,.57,p)
    pores=s.noise(822,2,.56)
    tone=s.mix(.34,rings,grain)
    wood=s.ramp(tone,(.23,(.017,.008,.003)),(.41,(.067,.029,.012)),(.53,(.145,.071,.032)),
                        (.63,(.217,.123,.065)),(.79,(.39,.28,.17)))
    gray=s.ramp(s.noise(6,5,.72),(.35,.018),(.69,.4))
    s.set('Base Color',s.mix(gray,wood,(.145,.119,.093,1)))
    s.set('Roughness',s.ramp(grain,(.37,.23 if wet else .5),(.62,.39 if wet else .81)))
    s.bump(s.mix(.22,s.mix(.56,rings,grain),pores),.00096)
    return s.finish()

def boards(count=15,span=3,wet=False):
    U=Random(822).uniform
    mat=wood(wet=wet)
    for i in range(count):
        g.cube(mat,(U(-.3,.3),(i-count//2)*.138,-.023+U(-.00033,.00033)),(span,.135,.046),.0022)
    gap=material('Dark below',(.004,.002,.001))
    g.cube(gap,(0,0,-.1),(span,count*.138,.06))

def ume():
    from wardrobe import surface
    s=Surface('Plum bloom',rough=.46,coat=.12)
    fleck=s.noise(1260,2)
    red=s.ramp(s.noise(24,6,.67,distort=.39),(.19,(.006,.001,.003)),(.41,(.075,.003,.013)),
                         (.56,(.23,.012,.024)),(.72,(.471,.069,.012)),(.86,(.61,.189,.029)))
    bloom=s.ramp(s.noise(107,3),(.27,.014),(.72,.18))
    s.set('Base Color',s.mix(s.ramp(fleck,(.68,0),(.763,.74)),s.mix(bloom,red,(.24,.168,.215,1)),(.46,.21,.077,1)))
    s.set('Roughness',s.ramp(fleck,(.28,.26),(.69,.56)))
    s.bump(fleck,.00019)
    a,t=np.meshgrid(np.linspace(-pi,pi,150),np.linspace(-pi/2,pi/2,114))
    r=.03*np.cos(t)*(1+.031*np.cos(2*a)-.051*np.exp(-((a+.81)/.106)**2)+.034*np.sin(t*3+.6*a))
    z=.031*np.sin(t)-.0054*np.exp(-((t-pi/2)/.28)**2)
    surface('Damson',s.finish(),r*np.sin(a),-r*np.cos(a),z)
    twig=material('Stalk',(.082,.052,.014),.73,texture=17)
    g.cord(twig,[(0,0,.024),(.0004,.0002,.031),(.004,0,.038),(.005,.002,.043)],.00108)
    tex=Surface('New leaf')
    tex.set('Base Color',tex.ramp(tex.noise(301,3),(.31,(.019,.047,.009)),(.69,(.088,.139,.018))))
    tex.bump(tex.noise(318),.00019)
    a,t=np.meshgrid(np.linspace(-1,1,22),np.linspace(0,1,93))
    w=.009*a*np.sin(t*pi)**.85*(1+.019*np.cos(t*160))
    x=.003+.041*t
    y=.002+.017*t+w
    z=.038+.019*np.sin(t*pi*.87)-.016*t+.003*a*a*np.sin(t*pi)+w*.52
    surface('Ume leaf',tex.finish(),x,y,z,True)
    g.cord(twig,list(zip(x[:,10],y[:,10],z[:,10])),.00017)

def light(name,p,target,color,power,size):
    lamp=bpy.data.lights.new(name,'AREA')
    lamp.energy=power
    lamp.color=color
    lamp.size=size
    o=g.place(bpy.data.objects.new(name,lamp),p)
    aim(o,target)
    return o

def illuminate(soft=False,warm=False):
    s=bpy.context.scene
    s.world=bpy.data.worlds.new('Porch light')
    s.world.color=(.19,.256,.32) if soft else (.26,.336,.48)
    light('Open sky',(-.62,-.5,.78),(0,0,.1),(.68,.81,1),14,.88)
    light('Edge of roof',(.46,.53,.72),(0,0,.1),(1,.71,.38),22 if soft else 37,.45 if soft else .18)
    light('Floor bounce',(.51,-.46,.24),(0,0,.1),(1,.65,.39) if warm else (.83,.91,1),4,.69)

def append_box(out,parts=('01','02','03','06')):
    with bpy.data.libraries.load(str(out.parent/'rain/rain.blend')) as (src,dst):
        dst.collections=[c for c in src.collections if c.startswith(parts)]
    for c in dst.collections:bpy.context.scene.collection.children.link(c)

def plinth():
    """Continue the open edge of the hero top into a weathered stone footing."""
    from mathutils import noise
    sheet=bpy.context.scene.objects['Fieldstone']
    nx,ny=255,181
    assert len(sheet.data.vertices)==nx*ny
    ids=[*range(nx-1),*range(nx-1,nx*(ny-1),nx),
         *range(nx*ny-1,nx*(ny-1),-1),*range(nx*(ny-1),0,-nx)]
    centre=-.053
    pts=[]
    faces=[]
    count=len(ids)
    for row,(h,size) in enumerate([(0,1),(-.151,.995),(-.198,.982),(-.227,.921),(-.249,.72),
             (-.263,.678),(-.294,.684),(-.35,.7),(-.46,.72),(-.52,.736),(-.62,.743),
             (-.68,.75),(-.717,.802),(-.74,.913),(-.764,.95),(-.86,.98)]):
        for i,idx in enumerate(ids):
            x,y,z=sheet.data.vertices[idx].co
            if row:
                n=noise.fractal((x*11,y*11,h*13),.84,2.1,4)
                scale=size+.021*n+.024*sin(i*.018)
                x=centre+(x-centre)*scale
                y*=scale
                z=min(z-.021,h+.009*n+.003*sin(i*.025))
                a=row*count+i
                b=row*count+(i+1)%count
                faces.append((a,b,b-count,a-count))
            pts.append((x,y,z))
    faces.append(tuple(reversed(range(len(pts)-count,len(pts)))))
    return g.form(sheet.active_material,pts,faces,smooth=True,name='Stone • flanks')
