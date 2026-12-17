"""Keep the lid margins attached at the corners as each eye closes."""
from studio.geometry import material
from mathutils import Vector

def margins(head,face,upper,lower):
    # The sculpt and each fine lash are in the same local portrait space.
    # Each lid curves about the corners. A rigid translation would pull the
    # lashes off the skin just when the eye fills the frame.
    ink=material('Lashes',(.011,.0053,.0034),.51)
    for o in head.children:
        if o.type!='CURVE' or not o.name.startswith('Thread'):
            continue
        wet=o.active_material.name=='Tear film'
        if not wet and not o.active_material.name.startswith('Root'):
            continue
        o.animation_data_clear()
        o.location=(0,0,0)
        if not wet:
            o.data.materials[0]=ink
        o.shape_key_add(name='Open',from_mix=False)
        shape=o.shape_key_add(name='Follow lid',from_mix=False)
        single=len(shape.data)==3
        for p in shape.data:
            root=shape.data[0] if single else p
            u=(abs(root.co.x)/.000196-154)/71
            arch=max(0,1-u*u)**.82
            dz=lower if wet or o.get('lower_lash') else -upper
            shift=Vector((0,-(.00046 if wet else .00078),dz*.000196))*arch
            p.co+=shift
            p.handle_left+=shift
            p.handle_right+=shift
        link=shape.driver_add('value').driver
        link.type='AVERAGE'
        var=link.variables.new()
        var.type='SINGLE_PROP'
        var.name='blink'
        var.targets[0].id_type='KEY'
        var.targets[0].id=face.data.shape_keys
        var.targets[0].data_path='key_blocks["Blink"].value'

def cornea(head,child,original=False):
    """Radial iris fibres, the pink of the canthus and a wet sclera."""
    import numpy as np
    for eye in head.children:
        if not eye.name.startswith('Gaze'):
            continue
        side=1 if eye.location.x>0 else -1
        for o in eye.children:
            if not o.name.startswith(('Sclera','Iris.','Pupil')) and o.name!='Iris':
                continue
            mat=o.active_material
            tree=mat.node_tree
            surface=tree.nodes['Principled BSDF']
            surface.inputs['Coat Weight'].default_value=.34
            surface.inputs['Coat Roughness'].default_value=.148
            if o.name.startswith('Pupil'):
                continue
            xyz=np.empty(len(o.data.vertices)*3,dtype='f')
            o.data.vertices.foreach_get('co',xyz)
            x,y,z=xyz.reshape(-1,3).T/.000196
            if o.name.startswith('Sclera'):
                # The globe disappears into the socket at each end. The
                # small warm patch on the nasal side carries through the turn.
                u=x*side
                k=np.clip((abs(u)-32)/40,0,1)
                red=np.clip((-u-42)/19,0,1)**2
                light=(1-.535*k**1.71)*(1-.44*np.clip((z+2)/25,0,1))
                rgb=np.array([.349,.318,.288])+(np.stack((-.007*red,-.139*red,-.162*red),axis=1))
                rgb*=light[:,None]*(.61 if original else 1)
                surface.inputs['Roughness'].default_value=.244
                surface.inputs['Subsurface Weight'].default_value=.24
            else:
                x=x-side*2+2
                if original:z+=5
                r=np.hypot(x,z)/(26*(1 if original else 1.211 if child else 1.14))
                a=np.arctan2(z,x)
                fibre=.33*np.sin(79*a+2*r)+.183*np.cos(29*a-r)+.24*np.cos(111*a+1.73*np.sin(3*r))
                ring=.45+.68*np.exp(-((r-.679-.033*np.sin(21*a))/.187)**2)
                warm=np.clip(.56-np.sin(a)*.42,0,1)
                rgb=(ring*(1+fibre)*(.68+.59*warm))[:,None]*np.array([.062,.021,.008])
                rgb[:,1]+=.004*warm
                surface.inputs['Roughness'].default_value=.173
            attr=o.data.color_attributes.new(name='Eye colour',type='FLOAT_COLOR',domain='POINT')
            attr.data.foreach_set('color',np.c_[rgb,np.ones(len(x))].astype('f').ravel())
            if not tree.nodes.get('Eye pigmentation'):
                color=tree.nodes.new('ShaderNodeVertexColor')
                color.name='Eye pigmentation'
                color.layer_name=attr.name
                color.location=(-339,276)
                tree.links.new(color.outputs['Color'],surface.inputs['Base Color'])
