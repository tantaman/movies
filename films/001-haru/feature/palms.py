"""A continuous, articulated hand sculpt for the prop inserts.

The source landmarks use the 887 px dorsal reference. The wrist is the origin,
fingertips extend along -Y and the nails face +Z before posing. Dimensions in m.
"""
from pathlib import Path
import bpy
import numpy as np
from math import pi,tau
from mathutils import Vector
import world as g
from studio.geometry import material
from wardrobe import textile

unit=.000224
# World wrist transform on the match cut between the square and the lid.
reach_position=(.319,-.092,.308)
reach_rotation=(.092,.193,-1.284)
reach_curl=.32
# wrist to fingertips, centres in UV reference pixels
digits=[
    ([348,428,512,567,630,690,741,775,792,797],
     [361,368,364,358,356,357,358,359,360,360], [53,48,44,47,40,40,38,31,18,3]),
    ([352,439,532,594,658,733,803,841,857,862],
     [463,470,469,469,466,466,466,466,466,466],[53,48,43,46,39,39,37,31,18,3]),
    ([334,426,510,569,646,703,757,792,811,818],
     [554,553,557,562,564,569,570,570,570,570],[51,44,39,43,36,37,34,30,18,3]),
    ([305,369,443,503,556,599,643,668,683,688],
     [617,631,641,652,663,666,668,670,671,671],[53,43,38,39,33,33,31,26,15,3]),
]
def complexion(child=False):
    m=material('Fingers and palm',(.28,.105,.051),.55)
    nt=m.node_tree
    photo=bpy.data.images.load(str(Path(__file__).resolve().parents[1]/'art/face/hands.png'),check_existing=True)
    if not photo.packed_file:photo.pack()
    mix=nt.nodes.new('ShaderNodeMixRGB')
    mix.location=(-500,170)
    for i,label in enumerate(('Dorsal','Palm')):
        tex=nt.nodes.new('ShaderNodeTexImage')
        tex.image=photo
        tex.location=(-890,510-i*400)
        uv=nt.nodes.new('ShaderNodeUVMap')
        uv.location=(-1150,510-i*400)
        uv.uv_map=label
        nt.links.new(uv.outputs[0],tex.inputs[0])
        nt.links.new(tex.outputs[0],mix.inputs[i+1])
    attr=nt.nodes.new('ShaderNodeAttribute')
    attr.attribute_name='Underside'
    attr.location=(-760,-310)
    nt.links.new(attr.outputs['Fac'],mix.inputs[0])
    # The two frontal projections graze the edge of the palm. A third
    # wrap carries the fine grain around the sides instead of stretching
    # one line of pixels from a knuckle crease across the whole finger.
    edge=nt.nodes.new('ShaderNodeMixRGB')
    edge.location=(-235,170)
    nt.links.new(mix.outputs[0],edge.inputs[1])
    side=nt.nodes.new('ShaderNodeTexImage')
    side.image=photo
    side.location=(-890,-505)
    bend=nt.nodes.new('ShaderNodeUVMap')
    bend.location=(-1150,-505)
    bend.uv_map='Around'
    nt.links.new(bend.outputs[0],side.inputs[0])
    nt.links.new(side.outputs[0],edge.inputs[2])
    width=nt.nodes.new('ShaderNodeAttribute')
    width.attribute_name='Edge'
    width.location=(-492,-206)
    nt.links.new(width.outputs['Fac'],edge.inputs[0])
    # Desaturate the colour plate slightly under the warm edge light.
    tone=nt.nodes.new('ShaderNodeHueSaturation')
    tone.inputs['Saturation'].default_value=.85
    tone.inputs['Value'].default_value=.79 if child else .76
    tone.location=(-20,210)
    nt.links.new(edge.outputs[0],tone.inputs['Color'])
    bs=nt.nodes['Principled BSDF']
    bs.location=(224,167)
    nt.nodes['Material Output'].location=(587,167)
    bs.inputs['Subsurface Weight'].default_value=.39
    bs.inputs['Subsurface Scale'].default_value=.0021
    bs.inputs['Specular IOR Level'].default_value=.29
    nt.links.new(tone.outputs[0],bs.inputs['Base Color'])
    bump=nt.nodes.new('ShaderNodeBump')
    bump.location=(-237,-215)
    bump.inputs['Distance'].default_value=.00012 if child else .00032
    bump.inputs['Strength'].default_value=.43
    nt.links.new(edge.outputs[0],bump.inputs['Height'])
    pores=nt.nodes.new('ShaderNodeTexNoise')
    pores.location=(-480,-547)
    pores.inputs['Scale'].default_value=2080.
    pores.inputs['Detail'].default_value=2.
    space=nt.nodes.new('ShaderNodeTexCoord')
    space.location=(-770,-851)
    nt.links.new(space.outputs['Object'],pores.inputs[0])
    grain=nt.nodes.new('ShaderNodeBump')
    grain.location=(-11,-197)
    grain.inputs['Distance'].default_value=.000041
    grain.inputs['Strength'].default_value=.28
    nt.links.new(pores.outputs['Fac'],grain.inputs['Height'])
    nt.links.new(bump.outputs[0],grain.inputs['Normal'])
    nt.links.new(grain.outputs[0],bs.inputs['Normal'])
    return m

def sculpt(child=False):
    pts=[]; faces=[]
    def sweep(x,v,z,rx,rz,power=1,slant=0):
        start=len(pts)
        count=36
        a=np.linspace(0,tau,count,endpoint=False)
        col=lambda a:np.asarray(a).reshape(-1,1)
        wave=lambda a:np.sign(a)*np.abs(a)**power
        dx=col(rx)*wave(np.cos(a))
        x=col(x)+dx
        y=col(v)+dx*slant
        z=col(z)+col(rz)*wave(np.sin(a))
        pp=np.stack([x-485,40-y,z],axis=-1)*unit
        pts.extend(pp.reshape(-1,3).tolist())
        for i in range(len(v)-1):
            k=start+i*count
            for j in range(count):
                a=k+j;b=k+(j+1)%count
                faces.append((a,b,b+count,a+count))
        faces.append(tuple(reversed(range(start,start+count))))
        faces.append(tuple(range(len(pts)-count,len(pts))))
    sweep([489,489,482,481,483,481,489,494,493,487,477,465,450,451],
          [-590,-350,-155,-46,32,95,144,208,287,348,389,419,434,455],
          [119,108,94,84,78,77,76,73,67,61,59,55,53,51],
          [214,178,144,135,128,138,158,174,182,179,169,145,130,112],
          [137,115,91,77,71,73,80,78,68,61,58,48,40,23],.79)
    # Thenar pad and the opposable thumb, swept obliquely to the palm.
    sweep([390,370,344,324,303,276,248,209,166,134,117,107],
          [111,145,187,224,264,302,343,383,426,454,469,477],
          [61,63,63,65,66,65,63,59,53,48,47,46],
          [32,73,81,81,74,62,48,47,43,33,20,3],
          [39,72,73,77,72,64,57,54,50,42,26,5],.96,.73)
    for v,x,rad in digits:
        along=np.linspace(0,1,len(v))
        z=54-17*along+8*np.sin(along*2*pi)**2
        sweep(x,v,z,rad,np.array(rad)*1.02,.91)
    mesh=g.form(complexion(child),pts,faces,smooth=True,name='Hand')
    bpy.context.view_layer.objects.active=mesh
    mesh.select_set(True)
    mesh.data.remesh_voxel_size=.00081
    mesh.data.remesh_voxel_adaptivity=0
    bpy.ops.object.voxel_remesh()
    sm=mesh.modifiers.new('Join the webbing','SMOOTH')
    sm.factor=.69
    sm.iterations=10
    bpy.ops.object.modifier_apply(modifier=sm.name)
    mesh.data.polygons.foreach_set('use_smooth',np.ones(len(mesh.data.polygons),bool))
    mesh.select_set(False)
    return mesh

def ease(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)

def fingertips(mesh,shape,x,v,normals,nearest,thumb,child):
    """Separate the warm pads from the harder, slightly domed nail plates."""
    pad=np.zeros_like(x)
    nail=np.zeros_like(x)
    top=normals[2::3]
    for i,(b,a,r) in enumerate(digits):
        digit=(nearest==i)&(~thumb)
        lateral=(x-np.interp(v,b,a))/(r[6]*.66)
        along=(v-b[-1]+36)/30
        edge=(abs(lateral)**2.85+abs(along)**2.85)**(1/2.85)
        back=ease((top-.22)/.51)*digit
        plate=ease((1.16-edge)/.29)*back
        nail+=plate
        pad+=ease((v-b[5])/(b[-1]-b[5]-24))*digit
        # The cuticle, nail fold and raised free edge follow the same
        # vertices as the deforming finger, including the curl shape.
        shape[:,2]+=plate*(.00024+.00076*lateral.clip(-1,1)**2+
                            .00106*ease((along+.12)/1.12))
        shape[:,2]-=.00032*back*np.exp(-((edge-1.06)/.133)**2)
        # Shallow transverse creases at the proximal and distal joints.
        for joint in (b[3],b[5]):
            crease=(v-joint-2.1*lateral.clip(-1.3,1.3)**2)/4.9
            shape[:,2]-=(.00024 if child else .00041)*np.exp(-crease**2)*top*digit
    pad+=thumb*ease((v-367)/78)
    y=(x-129)*-.65+(v-458)*.76
    side=(x-129)*.76+(v-458)*.65
    edge=(abs(side/28)**2.8+abs(y/31)**2.8)**(1/2.8)
    nail+=ease((1.17-edge)/.31)*thumb*ease((top-.12)/.5)
    for label,values in [('Nail plate',nail),('Fingertip',pad*(1-nail*.83))]:
        field=mesh.attributes.new(label,'FLOAT','POINT')
        field.data.foreach_set('value',values.astype('f'))
    tree=mesh.materials[0].node_tree
    bs=tree.nodes['Principled BSDF']
    original=bs.inputs['Base Color'].links[0].from_socket
    def attribute(name,y):
        attr=tree.nodes.new('ShaderNodeAttribute')
        attr.attribute_name=name
        attr.location=(191,y)
        return attr.outputs['Fac']
    blush=tree.nodes.new('ShaderNodeMixRGB')
    blush.location=(407,101)
    blush.blend_type='MULTIPLY'
    tree.links.new(attribute('Fingertip',86),blush.inputs[0])
    tree.links.new(original,blush.inputs[1])
    blush.inputs[2].default_value=(1.024,.765,.727,1.)
    tree.links.new(blush.outputs[0],bs.inputs['Base Color'])
    rough=tree.nodes.new('ShaderNodeMapRange')
    rough.location=(409,-128)
    tree.links.new(attribute('Nail plate',-197),rough.inputs[0])
    rough.inputs[3].default_value=.55
    rough.inputs[4].default_value=.29
    tree.links.new(rough.outputs[0],bs.inputs['Roughness'])
    bs.location=(658,202)
    tree.nodes['Material Output'].location=(1020,202)

def gesture(shape,mode,x,v,nearest,thumb):
    """Cup the fruit, and let the child's middle finger lead the reach."""
    if mode=='offer':
        # Oppose the thumb and lift the two outer fingers. Leave the weight
        # of the fruit on the metacarpal pads in the centre of the palm.
        turn=(.06,-.482,.113)
        pivot=np.array([-.031,-.043,.013])
        shift=(.006,.006,.001)
        offsets=[(-2,1,-5),(-.4,.3,-2),(.4,1,-3),(1.5,2,-6)]
    elif mode=='reach':
        turn=(.41,-.21,.33)
        pivot=np.array([-.034,-.039,.013])
        shift=(.004,-.011,-.005)
        offsets=[(-2,-3,3),(0,0,0),(1,3,-7),(3,7,-12)]
    else:return
    from mathutils import Euler
    matrix=np.asarray(Euler(turn).to_matrix())
    opposition=ease((332-x)/161)*ease((v-127)/165)
    target=(shape-pivot)@matrix.T+pivot+shift
    shape+=(target-shape)*opposition[:,None]
    for i,(b,_,_) in enumerate(digits):
        weight=ease((v-b[1])/(b[-1]-b[1]))*(nearest==i)*(~thumb)
        shape+=weight[:,None]*np.array(offsets[i])*.001

def project(obj,child=False,pose=None):
    # Separate UV islands on the dorsal and palmar sides for the same manifold.
    mesh=obj.data
    xyz=np.empty(len(mesh.vertices)*3,dtype='f')
    mesh.vertices.foreach_get('co',xyz)
    x,y,z=xyz.reshape(-1,3).T/unit
    x+=485
    v=40-y
    u=x.copy()
    thumb=(x<308)&(v<506)
    # Stay within the photographed silhouette near each web and tip.
    u=np.clip(u,np.interp(v,[0,100,260,386,464],[368,351,314,324,329]),
                np.interp(v,[0,100,240,360,428],[609,612,644,659,655]))
    dv=np.array([np.abs(x-np.interp(v,b,a)) for b,a,_ in digits])
    nearest=dv.argmin(axis=0)
    for i,(b,a,r) in enumerate(digits):
        centre=np.interp(v,b,a)
        weight=np.clip((v-b[0])/(b[1]-b[0]),0,1)
        delta=np.clip((x-centre)*.8,-.78*np.interp(v,b,r),.78*np.interp(v,b,r))
        u=np.where(nearest==i,weight*(centre+delta)+(1-weight)*u,u)
    u=np.where(thumb,np.interp(v,[108,178,242,318,391,451,480],[362,342,314,265,201,144,119])*.43+x*.57,u)
    loops=np.empty(len(mesh.loops),dtype='i')
    mesh.loops.foreach_get('vertex_index',loops)
    normals=np.empty(len(mesh.vertices)*3,dtype='f')
    mesh.vertices.foreach_get('normal',normals)
    # Feather the two sides over a curved strip along every digit.
    blend=np.clip(.5-normals[2::3]*.81,0,1)
    attr=mesh.attributes.new('Underside','FLOAT','POINT')
    attr.data.foreach_set('value',(blend*blend*(3-2*blend)).astype('f'))
    # On curved side walls, parameterise by thickness and arc length.
    # Sample a clear patch of palm, mirroring before each edge of the map.
    rim=np.clip((.86-abs(normals[2::3]))/.57,0,1)
    # Roll the colour around *before* hitting the UV guard at the wrist.
    # Waiting until the normal is horizontal produces a thin band of
    # stretched skin under the raking light from the veranda.
    edge_x=np.interp(v,[0,120,260,370,427],[72,75,106,118,146])
    wide=np.clip((abs(x-485)-edge_x+15)/61,0,1)
    rim=np.maximum(rim,wide*np.clip((435-v)/85,0,1)*(~thumb))
    feather=rim*rim*(3-2*rim)
    feather=np.maximum(feather,np.clip((43-v)/55,0,1))
    if pose:
        # The inside of the thumb rolls into view as it closes around the
        # fruit. Transition to the side projection before the UV guard.
        roll=ease((372-x)/89)*ease((v-119)/80)
        if pose!='offer':
            roll*=1-ease((v-339)/99)
        junction=ease((351-x)/36)*ease((x-247)/54)*(1-ease((v-365)/51))
        feather=np.maximum(feather,np.maximum(roll*.95,junction))
    if child:
        # A child's hands lack the pronounced veins of the older models.
        feather=np.maximum(feather,.51*np.clip((445-v)/89,0,1))
    attr=mesh.attributes.new('Edge','FLOAT','POINT')
    attr.data.foreach_set('value',feather.astype('f'))
    side_u=1382+.72*(z-64)+.107*(x-485)
    side_v=334-abs((v+.21*x+67)%478-239)
    if pose:
        # Use a continuous patch over the thumb instead of streaking
        # a few edge pixels lengthways. Preserve the nail on the back.
        angle=(x-330)*.77+(v-248)*.64
        axis=(330-x)*.64+(v-248)*.77
        side_u=(1-roll)*side_u+roll*(1371+.67*(z-60)+.54*angle)
        side_v=(1-roll)*side_v+roll*(119+.69*axis)
        # Keep the long lines from the centre of the palm off the wrist.
        wrist=ease((182-v)/146)
        side_u=(1-wrist)*side_u+wrist*(1293+.61*(z-64)+.07*(x-485))
        side_v=(1-wrist)*side_v+wrist*np.maximum(102,155+.22*v+.10*(x-485))
    rolled=np.stack([side_u[loops]/1774,1-side_v[loops]/887],axis=-1)
    mesh.uv_layers.new(name='Around').data.foreach_set('uv',rolled.astype('f').ravel())
    # Protect the narrow thumb tip and the two hollows by the webbing.
    thumb_u=np.interp(v,[113,157,205,270,328,367,420,451,479],[377,354,324,278,225,197,146,125,121])
    thumb_max=np.interp(v,[124,300,351,387,411,435,460,490],[48,45,33,31,24,17,8,1])
    u=np.where(thumb,thumb_u+np.clip((x-thumb_u)*.51,-thumb_max,thumb_max),u)
    u=np.where(v<132,np.clip(u,397,594),u)
    u=np.where((v>=132)&(v<435)&~thumb,np.clip(u,330,644),u)
    # Vary the wrist sample under the cuff, even where the plate ends.
    # Mesh normals turn across the silhouettes. Bleed nearby colour into
    # the sides so deep creases and fingernails do not streak around them.
    across=normals[0::3]
    u-=across*np.clip(.39-abs(normals[2::3]),0,.39)*23
    v=np.where(v<0,2+np.abs(v)*.42,v)
    v=np.where(thumb,np.minimum(v,455),v)
    for i,(b,a,r) in enumerate(digits):
        v=np.where((nearest==i)&~thumb,np.minimum(v,b[-1]-7),v)
    for side,label in enumerate(('Dorsal','Palm')):
        shift=np.interp(u,[112,358,466,569,670],[878,880,880,881,884])
        coords=np.stack([u[loops]+side*shift[loops],887-v[loops]],axis=-1)
        coords/=np.array([1774,887])
        mesh.uv_layers.new(name=label).data.foreach_set('uv',coords.astype('f').ravel())
    # Smooth the line where the nail meets the fingertip. Add knuckle relief.
    shape=xyz.reshape(-1,3).copy()
    high=np.clip((z-57)/31,0,1)*(.35 if child else 1.)
    for i,(b,a,r) in enumerate(digits):
        w=np.exp(-((x-a[1])/33)**2)
        shape[:,2]+=.0024*high*w*np.exp(-((v-b[0])/51)**2)
        shape[:,2]+=.0012*high*w*np.exp(-((v-b[3])/27)**2)
        shape[:,2]+=.0012*high*np.exp(-((x-(480+(a[1]-480)*np.clip(v/300,0,1)))/15)**2-((v-206)/130)**2)
    # Relax the pads into a common contact plane. A little clearance between
    # joints keeps the full length of the finger from resting on the table.
    for i,(b,a,r) in enumerate(digits):
        digit=(nearest==i)&(~thumb)&(v>b[4])
        pad=digit&(v>b[6]-21)
        weight=np.clip((v-b[4])/(b[6]-b[4]),0,1)
        shape[:,2]-=digit*weight*(shape[pad,2].min()+.00034)
    if pose not in ('reach','offer'):
        shape[:,2]=np.maximum(-.00047,shape[:,2])
    original_v=40-y
    if pose:
        fingertips(mesh,shape,x,original_v,normals,nearest,thumb,child)
        gesture(shape,pose,x,original_v,nearest,thumb)
    mesh.vertices.foreach_set('co',shape.ravel())
    mesh.update()
    obj.shape_key_add(name='Relaxed')
    curled=obj.shape_key_add(name='Curl',from_mix=False)
    pos=shape.copy()
    # Hinge each joint in sequence from distal to proximal, with soft falloffs.
    for i,(b,a,r) in enumerate(digits):
        finger=(nearest==i)&(~thumb)
        for j,angle in [(5,.38),(3,.75),(0,.22+.062*i)]:
            hinge=(40-b[j])*unit
            amount=np.clip((v-b[j]+28)/56,0,1)*finger
            c=np.cos(angle*amount)
            sn=np.sin(angle*amount)
            yy=pos[:,1]-hinge
            zz=pos[:,2]-.011
            pos[:,1]=hinge+yy*c-zz*sn
            pos[:,2]=.011+yy*sn+zz*c
    th=np.clip((344-x)/206,0,1)**1.5
    pos[:,0]+=.027*th
    pos[:,2]-=.045*th
    curled.data.foreach_set('co',pos.ravel())
    return curled

def hand(name,side=1,scale=1,coat=(.015,.033,.055),cuff=.027,short_wrist=False,pose=None):
    g.parent=None
    pivot=g.group(name,(0,0,0))
    child=scale<.7
    mesh=sculpt(child)
    if short_wrist:
        # In full-body shots the sleeve bends with the forearm. Stop the
        # hidden part of the wrist inside its cuff, clear of the elbow.
        xyz=np.empty(len(mesh.data.vertices)*3,dtype='f')
        mesh.data.vertices.foreach_get('co',xyz)
        x,y,z=xyz.reshape(-1,3).T
        fade=1-np.clip((y-.002)/.116,0,1)*.65
        x*=fade
        z[:]=.018+(z-.018)*fade
        y[:]=np.where(y>.009,.009+(y-.009)*.127,y)
        mesh.data.vertices.foreach_set('co',xyz)
        mesh.data.update()
    curve=project(mesh,child,pose)
    mesh.parent=pivot
    g.parent=pivot
    if coat:
        cloth=textile('Twill',coat,70)
        edge=textile('Fold',tuple(.006+x*1.3 for x in coat),51)
        for m,start,end,base in [(cloth,cuff,cuff+.39,.061),(edge,cuff-.001,cuff+.012,.063)]:
            g.lathe(m,(0,0,.021),[(start+.027,.042,.028),(start+.001,.042,.031),(start,.052,.049),(start+.002,base,.056),
                      (end,base+.14*(end-start),.061+.17*(end-start))],96,.041,(-pi/2,0,0))
        inside=material('Sleeve lining',(.013,.01,.009),.87)
        g.lathe(inside,(0,0,.021),[(cuff+.019,.041,.029),(cuff+.002,.041,.029),(cuff+.002,.043,.032),(cuff+.019,.043,.032)],96,.02,(-pi/2,0,0))
    pivot.scale=(side*scale,scale,scale)
    g.parent=None
    return pivot,curve
