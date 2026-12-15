"""Dusk insert. The veranda is a shallow background set, built for this angle."""
from random import Random
from math import sin, pi
from mathutils import Vector

import bpy
from library.props import lacquer_box
from studio.geometry import aim, block, material


def build(scene):
    lamps = lacquer_box.build()
    stone = material('Granite', (.22,.21,.185), .81, texture=95)
    block('Plinth', (0,0,-.18), (.98,.75,.36), stone,.046)
    wood = material('Cedar', (.063,.033,.015), .64, texture=14)
    glass = material('Paper screens', (.3,.16,.06), glow=(1.5,.58,.16))
    block('Veranda', (0,2,-.36), (7,1,.22), wood)
    block('Wall', (0,2.6,.6), (7,.1,3), wood)
    for x in (-2.4,-1.6,.8,1.6):
        block('Screen', (x,2.5,.65), (.78,.05,1.6), glass)
        for i in range(-2,3):
            block('Lattice', (x+i*.13,2.46,.65), (.015,.02,1.6), wood)
    for i in range(9):
        block('Rail', (0,2.45,i*.19), (6,.02,.018), wood)
    for i in range(-3,4):
        block('Post', (i*.8+.4,1.6,.8), (.1,.1,2.2), wood)
    rng = Random(12)
    leaves = [material('Canopy', (v*.57,v,v*.26), .58) for v in (.034,.09,.15)]
    # Drooping sprays of leaves attached to woody stems.
    for side in [-1, 1]:
        for j in range(8):
            stem = bpy.data.curves.new('Plum branch','CURVE')
            stem.dimensions = '3D'
            stem.bevel_depth = .005
            stem.materials.append(wood)
            twig = bpy.data.objects.new('Twig', stem)
            scene.collection.objects.link(twig)
            path = stem.splines.new('POLY')
            path.points.add(11)
            origin = Vector((-.31 + side*.69, rng.uniform(.72,1.18), rng.uniform(.35,.68)))
            reach = rng.uniform(.22,.51)
            for i, knot in enumerate(path.points):
                t = i/11
                pos = origin + Vector((-side*reach*t, .08*sin(4*t), -.19*t*t+.012*sin(8*t)))
                knot.co = (*pos,1)
                knot.radius = 1.4-t
                if i < 2:
                    continue
                mesh = bpy.data.meshes.new('Plum leaf')
                mesh.from_pydata([(0,0,0),(.04,-.023,-.008),(.09,0,-.035),
                                  (.04,.023,-.008),(.04,0,0)], [],
                                 [(0,1,4),(1,2,4),(2,3,4),(3,0,4)])
                mesh.materials.append(rng.choice(leaves))
                leaf = bpy.data.objects.new('Leaf',mesh)
                scene.collection.objects.link(leaf)
                leaf.location = pos
                leaf.rotation_euler = (rng.uniform(-1,1),rng.uniform(-.2,.9),
                                       (pi if side==1 else 0)+(-1)**i*rng.uniform(.5,1.8))

    scene.world = bpy.data.worlds.new('Evening sky')
    scene.world.color = (.11,.18,.32)
    for name, pos, color, size, power in [
        ('Sky', (-.65,-.5,1.2), (.66,.79,1), 1.15, 15),
        ('Late sun', (-.85,.55,.55), (1,.53,.25), .45, 23),
        ('Bounce', (.65,-.25,.4), (.53,.72,1), .68, 5)
    ]:
        bpy.ops.object.light_add(type='AREA', location=pos)
        light = bpy.context.object
        light.name = name
        light.data.color = color
        light.data.energy = power
        light.data.size = size
        aim(light, (0,0,.07))
    bpy.ops.object.camera_add(location=(.39,-1.06,.294))
    camera = scene.camera = bpy.context.object
    camera.data.lens = 68
    aim(camera, (0,0,.078))
    camera.data.dof.use_dof = True
    camera.data.dof.focus_distance = (camera.location - bpy.data.objects['Enamel'].location).length
    camera.data.dof.aperture_fstop = 6.3
    camera.data.dof.aperture_blades = 9
    return lamps
