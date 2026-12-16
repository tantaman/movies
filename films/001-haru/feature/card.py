import bpy,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
bpy.ops.wm.read_factory_settings(use_empty=True)
from camera import *
s.cycles.samples=2
s.cycles.use_denoising=False
s.cycles.max_bounces=0
s.render.resolution_x=1152
s.render.resolution_y=648
cam.data.type='ORTHO'
cam.location=(0,0,8)
s.world=bpy.data.worlds.new('Dark')
s.world.color=(.003,.005,.007)
s.world.use_nodes=True
s.world.node_tree.nodes["Background"].inputs["Color"].default_value=(.002,.004,.006,1)
font=Path('/System/Library/Fonts/Supplemental/Baskerville.ttc')
def text(line,y,size,color=(1.54,1.32,.97),spacing=1.03):
    data=bpy.data.curves.new(line,'FONT')
    if font.exists():data.font=bpy.data.fonts.load(str(font),check_existing=True)
    data.body=line
    data.size=size
    data.space_character=spacing
    data.align_x='CENTER'
    data.align_y='CENTER'
    o=bpy.data.objects.new(line,data)
    s.collection.objects.link(o)
    o.location=(0,y,0)
    mat=bpy.data.materials.new('Letterpress')
    mat.use_nodes=True
    bs=mat.node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value=(*color,1)
    power=bs.inputs['Emission Strength']
    for f,val in [(1,0),(12,1),(end-13,1),(end,0)]:
        power.default_value=val
        power.keyframe_insert('default_value',frame=f)
    data.materials.append(mat)
if key=='title':
    text('The Keeping',0,.89,spacing=1.08)
elif key=='credits':
    text('The Keeping',.88,.61)
    text('H A R U     /     F I L M   0 0 1',.14,.168,(1.17,.67,.285))
    text('Narration and music  ·  ElevenLabs',-.53,.259)
    text('Animation  ·  Blender Cycles       Edit  ·  Blender and FFmpeg',-.97,.212)
for f,v in [(1,11.4),(end,10.8)]:
    cam.data.ortho_scale=v
    cam.data.keyframe_insert('ortho_scale',frame=f)
if font.exists(): bpy.ops.file.pack_all()
render()
