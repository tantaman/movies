"""Reuse the three approved cameras at native speed, with clean lid textures."""
import bpy, sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent/'production'),str(here.parents[2])]
from exposure import expose
from plan import crossing
from aging import clean_lids
args=sys.argv[sys.argv.index('--')+1:]
key=args[0]
s=bpy.context.scene
assert s.frame_end==crossing[key][1] and s.render.fps==24
def realization(face):
    # Haru has heard the word twice. His eyes finish searching the
    # panel, then the muscles around his mouth settle as the reply fails.
    from aging import portrait_detail
    import finishing
    from edit import ANSWER_DELAY,words,FPS,shots
    from plan import segments
    calls=[t for t,_,_ in words if t>=shots['crossing']['start']]
    reply=1+round((calls[1]+ANSWER_DELAY)*FPS)-segments['reaction']['start']
    assert reply==67
    finishing.expression()
    keys=face.data.shape_keys.key_blocks
    for name,poses in {
        'Brow lift':[(1,.13),(16,.42),(28,.53),(45,.17),(reply,.08),(93,.12),(108,.115)],
        'Brow pinch':[(1,.047),(27,.12),(46,.37),(reply,.41),(reply+9,.72),(108,.53)],
        'Lip press':[(1,.05),(18,.013),(51,.16),(reply,.13),(reply+13,.54),(108,.37)],
        'Mouth corners':[(1,-.018),(reply,-.08),(86,-.27),(108,-.18)]
    }.items():
        for n,v in poses:
            keys[name].value=v
            keys[name].keyframe_insert('value',frame=n)
    head=s.objects['Haru • head']
    portrait_detail(head,face,True)
    # Collect the drizzle in the existing beads along his hairline.
    # At this scale the drop is a thin layer of water over skin. Transmit
    # the skin colour directly and pick up the sky from the droplet normal.
    water=bpy.data.materials['Moisture'].node_tree
    glass=water.nodes['Principled BSDF']
    clear=water.nodes.new('ShaderNodeBsdfTransparent')
    clear.location=(185,185)
    layer=water.nodes.new('ShaderNodeMixShader')
    layer.location=(435,0)
    glass.inputs['Transmission Weight'].default_value=.25
    glass.inputs['Base Color'].default_value=(.62,.67,.74,1)
    glass.inputs['Metallic'].default_value=.83
    glass.inputs['Roughness'].default_value=.069
    layer.inputs[0].default_value=.285
    water.links.new(clear.outputs[0],layer.inputs[1])
    water.links.new(glass.outputs[0],layer.inputs[2])
    output=water.nodes['Material Output']
    output.location=(692,0)
    water.links.new(layer.outputs[0],output.inputs['Surface'])
    beads=sorted((o for o in head.children if o.name.startswith('Moisture')),key=lambda o:o.name)
    for i,bead in enumerate(beads):
        bead.visible_shadow=False
        if bead.location.z>.027:
            bead.scale*=3.1 if i%7==0 else 1.4
    nodes=face.active_material.node_tree
    skin=nodes.nodes['Principled BSDF']
    skin.inputs['Coat IOR'].default_value=1.333
    skin.inputs['Coat Roughness'].default_value=.235
    wet=nodes.nodes.new('ShaderNodeTexNoise')
    wet.inputs['Scale'].default_value=21
    wet.inputs['Detail'].default_value=5
    wet.location=(-645,-825)
    spread=nodes.nodes.new('ShaderNodeMapRange')
    for port,v in [('From Min',.31),('From Max',.73),('To Min',.013),('To Max',.22)]:
        spread.inputs[port].default_value=v
    spread.location=(-358,-746)
    nodes.links.new(wet.outputs['Fac'],spread.inputs['Value'])
    nodes.links.new(spread.outputs['Result'],skin.inputs['Coat Weight'])

if key in ('walk','reaction'):
    face=s.objects['Face • forehead to mandible']
    clean_lids(face)
    if key=='reaction':
        realization(face)
    else:
        from eyelids import margins
        margins(s.objects['Haru • head'],face,19,8)
    for eye in [o for o in s.objects if o.name.startswith('Gaze')]:
        s.frame_set(1)
        depth=eye.location.y
        for n in (48,51,52,57):
            eye.location.y=depth+(.005 if n in (51,52) else 0)
            eye.keyframe_insert('location',index=1,frame=n)
if key=='walk':
    from detail import plinth
    for o in list(s.objects):
        if o.active_material and o.active_material.name=='Plinth granite' and o.location.z<-.1 and abs(o.location.x+.053)<.001:
            o.hide_render=True
    plinth()
from breeze import precipitate,drip
if key=='walk':
    precipitate(wide=True,origin=(0,.77,0))
elif key=='approach':
    precipitate()
    drip(1.23)
else:
    precipitate(amount=.83)
s.cycles.use_denoising=True
expose(key,args)
