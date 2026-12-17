"""Small practical backgrounds and spill light for the portrait lenses."""
from math import pi,sin,cos,tau
from random import Random
import bpy
from mathutils import Vector
import world as g
from studio.geometry import material,aim
from camera import end,pose

def shoji(x,y,z,angle,warm):
    wood=material('Posts',(.054,.026,.012),.7,texture=33)
    light=(.69,.293,.111) if warm else (.245,.189,.121)
    parchment=material('Glowing paper',(.337,.255,.156),glow=light)
    edge=material('Interior shade',(.015,.011,.008),glow=(.012,.008,.006))
    g.parent=g.group('Gallery',(x,y,z),(0,0,angle))
    g.cube(edge,(0,.31,0),(6,.03,4))
    for n in range(-3,4):
        xx=n*.67
        g.cube(wood,(xx-.33,-.03,0),(.08,.08,3))
        if n in (-2,1,2):continue
        g.cube(parchment,(xx,.02,0),(.615,.018,2.7))
        for j in range(-5,6):
            g.cube(wood,(xx+.055*j,0,0),(.012,.025,2.8))
        for j in range(-10,11):
            g.cube(wood,(xx,-.005,j*.12),(.644,.024,.016))
    g.parent=None

def grove(key,distance=1.7):
    """The edge of the orchard, at three depths behind the focus plane."""
    rng=Random(193+sum(map(ord,key)))
    U=rng.uniform
    sun=key in ('home','child','ears','plum')
    shift=1.4 if key=='ears' else 0
    light=(.244,.35,.401) if not sun else (.58,.577,.443)
    sky=material('Forest air',(.05,.068,.047),glow=light)
    g.cube(sky,(0,distance+6,0),(28,.03,15))
    # The lower half of a down-angle reverse looks through an opening
    # under the tree. Give it an uneven scatter of light on the ground.
    ground=material('Earth under the grove',(.123,.065,.032),.92)
    tree=ground.node_tree
    bs=tree.nodes['Principled BSDF']
    n=tree.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value=28
    n.inputs['Detail'].default_value=4
    ramp=tree.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position=.379
    ramp.color_ramp.elements[0].color=(.018,.012,.007,1)
    ramp.color_ramp.elements[1].position=.64
    ramp.color_ramp.elements[1].color=(.21,.141,.073,1) if sun else (.067,.076,.046,1)
    tree.links.new(n.outputs['Fac'],ramp.inputs[0])
    tree.links.new(ramp.outputs[0],bs.inputs['Emission Color'])
    bs.inputs['Emission Strength'].default_value=1.
    g.cube(ground,(0,distance+2.33,-1.315),(19,8.1,.029))
    bark=material('Backlit plum',(.036,.018,.009),.94,glow=(.012,.007,.004))
    leaves=[material('Summer leaves',(.033,.049,.016),.8,glow=(v*(.87 if sun else .53),v,v*(.41 if sun else .65)))
            for v in (.008,.014,.024,.039,.056,.083,.12,.185,.242,.398,.644,1.31,2.56)]
    # Clusters of translucent-looking pointed leaves. Batch the blades
    # together in branches with independent wind response.
    def thicket(index,x0,y,scale,bush):
        root=g.group('Understory' if bush else 'Plum branches',(x0,y,-1.309))
        g.parent=root
        groups=[([],[]) for i in leaves]
        trunk=Vector()
        shoulder=Vector((U(-.19,.19),U(-.11,.11),.73 if not bush else .15))*scale
        g.rod(bark,trunk,shoulder,.074*scale,.053*scale,n=8)
        for j in range(5 if bush else 7):
            angle=j*2.4+index
            r=U(.34,.84)*scale
            a=shoulder+Vector((r*cos(angle)*.61,r*sin(angle)*.58,U(.18,.64)*scale))
            b=a+Vector((r*cos(angle)*.73,r*sin(angle)*.64,U(.26,1.33 if not bush else .53)*scale))
            thickness=(.037 if not bush else .011)*scale
            g.rod(bark,shoulder,a,thickness,thickness*.65,n=7)
            g.rod(bark,a,b,thickness*.65,.004,n=6)
            for k in range(6):
                base=a.lerp(b,(k+1)/6)
                direction=angle+k*2.4
                c=base+Vector((.33*cos(direction),.28*sin(direction),U(.021,.401)))*scale
                g.rod(bark,base,c,.009*scale,.002,n=5)
                level=int(U(0,1)**1.8*5)+(1 if y-distance>2 else 0)
                for i in range(54 if not bush else 34):
                    d=i*2.4
                    q=c+Vector((U(.01,.286)*cos(d),U(.01,.267)*sin(d),U(-.11,.17)))*scale
                    length=U(.039,.118)*scale
                    side=Vector((-sin(d),cos(d),U(-.61,.61)))*(.261*length)
                    axis=Vector((cos(d),sin(d),U(-1,1)))*length
                    colour=level+int(U(0,1)**3*6)
                    if U(0,1)<.017:colour=int(U(10,13))
                    verts,faces=groups[colour]
                    v=len(verts)
                    verts.extend((q,q+axis*.39+side,q+axis,q+axis*.39-side))
                    faces.append((v,v+1,v+2,v+3))
        for m,(verts,faces) in zip(leaves,groups):
            if verts:g.form(m,verts,faces,name='Plum leaf spray')
        g.parent=None
        for i in range(13):
            w=sin(i*1.266+index)+.18*sin(i*1.91)
            pose(root,1+i*(end-1)/12,r=(.006*cos(i*1.1+index),.008*w,.015*w))

    for i in range(10):
        thicket(i,shift+(i-4.5)*.644+U(-.113,.113),
                distance+U(.68,2.9),U(.99,1.32),False)
    for i in range(9):
        thicket(i+10,shift+(i-4)*.652+U(-.157,.157),
                distance+U(.15,1.45),U(.51,.94),True)

def stage(key,set_light):
    s=bpy.context.scene
    s.world=bpy.data.worlds.new('Square')
    s.world.color=(.21,.27,.35)
    inside=key in ('marriage','home','son')
    evening=key=='marriage'
    side=1 if key in ('plum','council','home','monk','child') else -1
    fill=.64 if key in ('road','scholar','monk') else .78
    set_light('Sky',(side*.51,-.39,.46),(0,0,0),(1,.79,.59) if inside else (.88,.92,1),6,.73)
    set_light('Bounce',(-side*.46,-.34,.16),(0,0,0),(.74,.85,1) if inside else (1,.78,.61),1.9*fill,.74)
    set_light('Sun',(-side*.17,.33,.35),(0,0,0),(1,.66,.34),11 if not evening else 5,.24)
    set_light('Glint',(-.14,-.61,.1),(0,-.08,0),(1,.96,.91),.81,.088)
    if key=='monk':
        set_light('Sun on the road',(.12,-.61,-.11),(0,0,0),(1,.74,.55),1.65,.53)
    if key in ('marriage','home','scholar','council','son','road','monk'):
        x,y,a={'marriage':(.44,1.42,.23),'home':(-.43,1.18,-.29),'scholar':(.34,2.64,.11),
               'monk':(.51,3.3,.35),'council':(-.76,2.41,-.13),'son':(-.21,1.91,-.13),
               'road':(-.84,3,.51)}[key]
        shoji(x,y,.23,a,evening)
        if evening:
            s.world.color=(.052,.064,.1)
            for o in s.objects:
                if o.type=='LIGHT':
                    o.data.energy*=.51
                    if o.name=='Sky':o.data.color=(1,.59,.34)
        if key=='home':
            g.cube(material('Door jamb',(.021,.013,.01),texture=52),(-.299,.33,0),(.125,.13,1.72))
    else:
        grove(key,1.5)
