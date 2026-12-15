import bpy
from math import pi
from mathutils import Vector


def material(name, color, rough=.45, metal=0, texture=0, coat=0, glow=None):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    link = mat.node_tree.links.new
    surface = nodes.get('Principled BSDF')
    inputs = surface.inputs
    inputs['Base Color'].default_value = (*color, 1)
    inputs['Roughness'].default_value = rough
    inputs['Metallic'].default_value = metal
    inputs['Coat Weight'].default_value = coat
    if glow:
        inputs['Emission Color'].default_value = (*glow, 1)
        inputs['Emission Strength'].default_value = 1
    if texture:
        tex = nodes.new('ShaderNodeTexNoise')
        tex.location = (-680, 0)
        tex.inputs['Scale'].default_value = texture
        tex.inputs['Detail'].default_value = 6
        tex.inputs['Roughness'].default_value = .68
        ramp = nodes.new('ShaderNodeValToRGB')
        ramp.location = (-430, 200)
        for stop, pos, gain in zip(ramp.color_ramp.elements, (.29,.7), (.32,1.65)):
            stop.position = pos
            stop.color = (*(c*gain for c in color), 1)
        link(tex.outputs['Fac'], ramp.inputs[0])
        link(ramp.outputs[0], inputs['Base Color'])
        bump = nodes.new('ShaderNodeBump')
        bump.location = (-400,-160)
        bump.inputs['Strength'].default_value = .45
        bump.inputs['Distance'].default_value = .004 if rough > .6 else .00009
        link(tex.outputs['Fac'], bump.inputs['Height'])
        link(bump.outputs[0], inputs['Normal'])
    return mat


def block(name, pos, size, mat, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    if bevel:
        edge = obj.modifiers.new('Worn edge','BEVEL')
        edge.width = bevel
        edge.segments = 5
        edge.harden_normals = True
        obj.modifiers.new('Face normals', 'WEIGHTED_NORMAL')
    return obj


def disc(name, pos, radius, depth, mat):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=radius, depth=depth,
                                      location=pos, rotation=(pi/2,0,0))
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    edge = obj.modifiers.new('Lip','BEVEL')
    edge.width = min(depth*.3, .0008)
    edge.segments = 4
    return obj


def aim(obj, point):
    obj.rotation_euler = (Vector(point)-obj.location).to_track_quat('-Z','Y').to_euler()
