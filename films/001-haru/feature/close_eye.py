"""Extra detail for the scholar's five-second eye insert."""
from random import Random
import bpy
import numpy as np
import world as geo
from studio.geometry import material

def lashes(head,portrait):
    # Taper the existing lashes, then interleave small clusters. The roots
    # get the same lid-linked deformation as the upper and lower waterline.
    uniform=Random(937).uniform
    def taper(lash):
        points=lash.data.splines[0].bezier_points
        for p,q in zip(points,(.94,.82,.086)):
            p.radius=q
    for o in head.children:
        if o.name.startswith('Thread') and len(o.data.splines[0].bezier_points)==3:
            taper(o)
        elif o.name.startswith('Thread'):
            pts=o.data.splines[0].bezier_points
            for i,point in enumerate(pts):
                point.radius=min(1,.093+.23*min(i,len(pts)-1-i))
    geo.parent=head
    xyz=portrait['xyz']
    tissue=material('Inner corner',(.216,.065,.048),.236,coat=.37,glow=(.027,.0041,.0041))
    for side in (-1,1):
        # A thin rose fold occupies the little interval between the
        # globe and the inner end of each lid.
        from wardrobe import surface
        geo.oval(tissue,xyz(side*87,537,366),(.0031,.0039,.0029),n=37)
        u,v=np.meshgrid(np.linspace(79,105,65),np.linspace(-.24,1.18,31))
        top,bottom,_=portrait['lidbounds'](side*u)
        depth=3.4*(1-smooth((u-83)/11))
        y=top-depth+v*(bottom-top+.34+2*depth)
        dx=u-154
        z=335+np.sqrt(np.maximum(0,80**2-dx**2-(y-525)**2))-.18*dx
        z+=3.53+1.82*np.sin(3.8*v)-14*smooth((u-90+3*v)/11)
        surface('Caruncle',tissue,side*u*.000196,-z*.000196,(530-y)*.000196,side>0)
        for lower in (False,True):
            for base in np.linspace(103,215,18 if lower else 23):
                length=uniform(6,13) if lower else uniform(19,31)
                turn=uniform(3,11)
                for j in range(2 if lower else 3):
                    u=(base+uniform(-1.4,1.4))*side
                    top,bottom,cap=portrait['lidbounds'](u)
                    v=bottom if lower else top
                    dx=abs(u)-154
                    z=343.92+np.sqrt(max(0,80**2-dx**2-(v-525)**2))-.18*dx
                    l=length*uniform(.67,1.14)
                    lift=uniform(2,9) if lower else uniform(-12,-3)
                    depth=l*(.67 if lower else .95)
                    path=[xyz(u,v,z),xyz(u+side*turn*.32,v+(1.8 if lower else .8),z+.61*depth),
                          xyz(u+side*(turn+uniform(-1.9,1.9)),v+lift,z+depth)]
                    hair=geo.cord(portrait['black'],path,uniform(.000031,.000054))
                    hair['lower_lash']=lower
                    taper(hair)
    geo.parent=None


def smooth(q):
    r=np.clip(q,0,1)
    return r*r*(3-2*r)


def white(u,z):
    # A small wash of pink near each commissure, darker at the inner corner.
    edge=smooth((abs(u)-35)/37)
    nose=smooth((-u-44)/22)
    shade=(1-.42*smooth((z+1)/23))*(1-.33*edge)
    base=np.array([.341,.306,.276])+np.stack((.049*edge,-.058*edge,-.05*edge),axis=1)
    base+=nose[:,None]*np.array([.066,-.082,-.039])
    # Fine branching capillaries run in from the two corners. Their
    # opacity falls off before the clear cornea.
    vessel=np.zeros_like(u)
    uniform=Random(972).uniform
    for side in (-1,1):
        for root in (-14,-7,2,8,14):
            f=uniform(0,6.28)
            depth=side*u
            drift=root+.065*(depth-50)*np.sin(f)+1.47*np.sin(.172*depth+f)+.25*np.cos(.93*depth-f)
            d=z-drift
            fade=smooth((depth-uniform(24,43))/14)
            vessel+=fade*(np.exp(-(d/.32)**2)+.28*np.exp(-(d/1.13)**2))
            fork=d-.34*(depth-47)*np.cos(f)
            vessel+=.49*fade*np.exp(-(fork/.25)**2)*smooth((49-depth)/4)
    base-=np.minimum(vessel,1)[:,None]*np.array([.023,.081,.062])
    base*=shade[:,None]
    return base


def iris(x,z):
    # Stroma under fine curved fibres, shading down at pupil and limbus.
    a=np.arctan2(z,x)
    r=np.hypot(x,z)/(26*1.14)
    c=.63+.031*np.cos(11*a-1.6)+.024*np.cos(24*a)+.014*np.sin(41*a)
    t=a+.033*np.sin(4*a+6*r)+.011*np.sin(19*a-5*r)+.0025*np.sin(43*a+12*r)
    fan=.11*np.sin(89*t-2*r)+.088*np.cos(37*t+2*r)+.135*np.cos(151*t+1.61*np.sin(3*r))
    flecks=np.cos(55*t-1.4*np.sin(28*r+5*a))*np.sin(18*r)
    amber=np.exp(-((r-c)/.065)**2)*(.61+.27*flecks+.14*np.sin(t*16))
    shade=(.88-.42*np.sin(a))*(.48+.52*smooth((r-.425)/.11))
    shade*=.32+.68*smooth((1.02-r)/.27)
    depth=(.93+fan+.12*flecks+.13*np.cos(13*a+5*r)+.23*amber)*shade
    rgb=depth[:,None]*np.array([.086,.032,.013])
    rgb+=amber[:,None]*np.array([.017,.008,.001])
    transition=smooth((r-.985)/.133)[:,None]
    border=white(x,z)
    return rgb*(1-transition)+border*transition


def reflection(head,illuminate):
    # Catch a strip of sky between the eaves in the glossy surface. It
    # travels over the cornea as the eye turns past the light.
    for eye in head.children:
        if not eye.name.startswith('Gaze'):continue
        side=1 if eye.location.x>0 else -1
        for obj in eye.children:
            name=obj.name
            if not name.startswith(('Sclera','Iris','Pupil')):continue
            tree=obj.active_material.node_tree
            bs=tree.nodes['Principled BSDF']
            bs.inputs['Coat IOR'].default_value=1.36
            bs.inputs['Coat Weight'].default_value=.82
            bs.inputs['Coat Roughness'].default_value=.041
            bs.inputs['Roughness'].default_value=.19
            bs.inputs['Specular IOR Level'].default_value=.31
            if name.startswith('Pupil'):continue
            xyz=np.empty(len(obj.data.vertices)*3,dtype='f')
            obj.data.vertices.foreach_get('co',xyz)
            x,y,z=xyz.reshape(-1,3).T/.000196
            if name.startswith('Sclera'):
                rgb=white(x*side,z)
                bs.inputs['Subsurface Weight'].default_value=.134
                bs.inputs['Subsurface Scale'].default_value=.00048
            else:
                rgb=iris(x-side*2+2,z)
            attr=obj.data.color_attributes.new(name='Stroma',type='FLOAT_COLOR',domain='POINT')
            attr.data.foreach_set('color',np.c_[rgb,np.ones_like(x)].astype('f').ravel())
            if not tree.nodes.get('Stroma'):
                node=tree.nodes.new('ShaderNodeVertexColor')
                node.name='Stroma'
                node.layer_name=attr.name
                node.location=(-336,284)
                tree.links.new(node.outputs['Color'],bs.inputs['Base Color'])
    bpy.data.objects['Glint'].data.energy=.12
    for i,x in enumerate((-.273,-.203,-.133)):
        light=illuminate('Sky between posts',(x,-.748,-.044),(-.03,-.081,0),
                         (.799,.91,1),(.21,.67,.339)[i],.063)
        light.data.shape='RECTANGLE'
        light.data.size_y=.067
