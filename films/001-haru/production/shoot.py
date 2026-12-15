import bpy,sys,math
from pathlib import Path
from mathutils import Vector
here=Path(__file__).resolve().parent
root=here.parents[2]
sys.path[:0]=[str(root),str(here)]
from studio.geometry import aim
bpy.ops.wm.read_factory_settings(use_empty=True)
import world as w
scene=w.scene
out=root/'renders/001-haru/film/plates'
out.mkdir(exist_ok=True, parents=True)
args=sys.argv[sys.argv.index('--')+1:]
mood=args[0]
selected=args[1:]
scene.render.engine='CYCLES'
scene.cycles.samples=7
scene.cycles.max_bounces=3
scene.cycles.use_denoising=True
scene.render.resolution_x=1536
scene.render.resolution_y=810
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
lamps=w.village(mood=='winter')
scene.world=bpy.data.worlds.new('Air')
scene.world.use_nodes=True
nodes=scene.world.node_tree.nodes
bg=nodes.get('Background')
colors={'gold':(.51,.66,.93),'winter':(.58,.7,.95),'dusk':(.16,.24,.48),'dawn':(.44,.58,.78)}
bg.inputs[0].default_value=(*colors[mood],1)
nodes.new('ShaderNodeLightPath')
mix=nodes.new('ShaderNodeMixRGB')
mix.inputs[1].default_value=(*colors[mood],1)
mix.inputs[2].default_value=(*{'gold':(3.5,2.65,1.9),'winter':(1.44,1.6,1.92),'dusk':(.81,.45,.38),'dawn':(3,2.12,1.35)}[mood],1)
scene.world.node_tree.links.new(nodes.get('Light Path').outputs[0],mix.inputs[0])
scene.world.node_tree.links.new(mix.outputs[0],bg.inputs[0])
bpy.ops.object.light_add(type='SUN',location=(-6,5,5))
sun=bpy.context.object
aim(sun,(0,0,0))
sun.data.energy={'gold':5.2,'winter':1.3,'dusk':.84,'dawn':3.3}[mood]
sun.data.color=(1,.85,.69) if mood=='winter' else (1,.62,.32)
sun.data.angle=.115
for p in [(-2,4,1.3),(2,4,1.3),(4,.3,1.6),(-4,1,1.4)]:
    bpy.ops.object.light_add(type='POINT',location=p)
    lamp=bpy.context.object
    lamp.data.energy=55 if mood=='dusk' else 15
    lamp.data.color=(1,.4,.095)
    lamp.data.shadow_soft_size=.67
bpy.ops.object.camera_add()
camera=scene.camera=bpy.context.object
camera.data.clip_end=120
camera.data.dof.use_dof=True
camera.data.dof.aperture_blades=9

def shot(name,pos,target,lens,cast=(),props=(),states=('off',),stop=3.5):
    if selected and name not in selected: return
    for item in w.device: item.hide_render = name=="arrival"
    old=set(scene.objects)
    if cast:
        bpy.ops.object.light_add(type='AREA',location=(target[0]-1.35,target[1]-1.58,1.85))
        fill=bpy.context.object
        aim(fill,target)
        fill.data.energy=36 if mood=='dusk' else 66
        fill.data.color=(1,.78,.55)
        fill.data.size=2
    camera.location=pos
    aim(camera,target)
    camera.data.lens=lens
    camera.data.dof.focus_distance=(Vector(pos)-Vector(target)).length
    camera.data.dof.aperture_fstop=stop
    for person in cast: w.actor(*person)
    for obj in props: w.prop(obj)
    for key in states:
        for col,lamp in lamps.items(): lamp.default_value=6 if col==key else 0
        scene.render.filepath=str(out/(name+('' if key=='off' else '-'+key)+'.png'))
        bpy.ops.render.render(write_still=True)
    for ob in set(scene.objects)-old: bpy.data.objects.remove(ob,do_unlink=True)

if mood=='gold':
    shot('square',(-3.8,-5,1.32),(.13,.1,.24),38)
    shot('voice',(.23,-.78,.206),(.025,-.079,.08),71,states=('off','green','red'))
if mood=='winter':
    shot('snow',(.4,-2.1,.31),(-.09,0,.125),67,states=('off','red'))
    shot('winter',(-3.8,-5,1.32),(.13,.1,.24),38)
if mood=='gold':
    shot('haru',(-.46,-1.18,.84),(.05,.79,.64),65,[('haru',0,.87,-7,'rest',-18)])
    shot('young',(-.72,-1.08,.33),(-.03,.59,.09),76,[('boy',0,.69,-5,'rest',-8)])
    shot('aged',(-.59,-1.26,.78),(.02,.64,.48),72,[('old',0,.8,-4,'rest',-18)])
    shot('family',(-.1,-5.4,.72),(0,-1.04,.047),38,
        [('boy',-.81,-1.1,28,'rest',6),('haru',0,-1.1,17,'rest',-2),('old',.81,-1.1,-8,'rest',-8)])
    shot('arrival',(-1.75,-4.5,1.01),(-.33,-.8,.26),45,
        [('monk',-1,-.91,47,'hold',2),('elder',.48,-.7,-61,'rest',-4)])
    shot('child',(-1.47,-1.04,.257),(-.42,-.018,.046),56,
        [('boy',-.821,.015,77,'point',-16)],['plum'],states=('green',))
    shot('scholar',(-1.51,-3.36,.88),(-.49,.45,.43),51,
        [('scholar',-.87,.28,40,'speak',-17),('haru',.47,1.77,-38),('father',1.24,.62,-63)])
    shot('roofs',(-4.8,-5.6,4.2),(0,1,.51),29)
    shot('veranda',(-.21,3.47,.59),(-.43,5.29,.216),46,
        [('mother',-.45,5.28,-14,'nurse',-5,.54)])
if mood=='dusk':
    shot('still',(1.65,-4.33,.56),(.31,.032,.28),59,
        [('sweep',1.09,-.035,-58,'carry',-8)],['sandals'])
    shot('lanterns',(-4,-5.2,1.76),(.05,.36,.45),35)
if mood=='dawn':
    shot('shizu',(-.01,3.61,.93),(-.39,5.22,.42),51,
        [('shizu',-.43,5.36,19,'sit',6,.54)])
    shot('tea',(-.52,2.06,.52),(.05,5.11,.156),49,
        [('wife',-.55,5.11,25,'sit',12,.54),('old',.53,5.16,-20,'tea',-16,.54)])

if mood=='dusk' and selected==['blocking']:
    import json
    edit=json.loads((here.parent/'edit/dusk.json').read_text())
    layout=root/'renders/001-haru/dusk'
    scene.render.fps=edit['fps']
    scene.frame_end=edit['frames']
    scene.render.resolution_x=1280
    scene.render.resolution_y=720
    w.actor('sweep',1.09,-.035,-53,'carry',0)
    previous=set(scene.objects)
    w.prop('sandals')
    for ob in set(scene.objects)-previous:
        ob.location.x-=.65
    body=bpy.data.objects['sweep']
    head=bpy.data.objects['Head']
    # Block the weight transfer as his last step lands, then let the eyes lead the second look.
    for frame,x,z,yaw in [(1,1.81,.012,-72),(26,1.34,.028,-65),(39,1.15,.012,-58),
                          (49,1.09,0,-53),(60,1.102,.005,-53),(117,1.102,.005,-53),
                          (166,1.083,0,-54),(288,1.083,0,-54)]:
        body.location.x=x
        body.location.z=w.ground+z
        body.rotation_euler.z=math.radians(yaw)
        for prop in ('location','rotation_euler'):
            body.keyframe_insert(prop,frame=frame)
    for frame,pitch,yaw in [(1,4,3),(39,5,3),(50,21,-20),(58,23,-21),(110,23,-21),
                            (134,16,-17),(155,16,-17),(166,25,-23),(220,25,-23),(277,22,-20)]:
        head.rotation_euler=(math.radians(pitch),0,math.radians(yaw))
        head.keyframe_insert('rotation_euler',frame=frame)
    for cue in edit['cues']:
        scene.timeline_markers.new('Word '+cue['word'],frame=cue['frame'])
        scene.timeline_markers.new('No reply',frame=cue['frame']+edit['delay'])
    cameras={}
    for cut in edit['cuts']:
        name=cut['name']
        if name not in cameras:
            cam=camera.copy()
            cam.data=camera.data.copy()
            scene.collection.objects.link(cam)
            cam.name=name
            cam.location=cut['position']
            aim(cam,cut['target'])
            cam.data.lens=cut['lens']
            cam.data.dof.aperture_fstop=cut['stop']
            cam.data.dof.focus_distance=(Vector(cut['position'])-Vector(cut['target'])).length
            cameras[name]=cam
        scene.timeline_markers.new(name,frame=cut['frame']).camera=cameras[name]
    track=scene.sequence_editor_create().strips.new_sound('Square',str(layout/'mix.wav'),1,1)
    track.sound.pack()
    scene.render.use_sequencer=False
    scene.camera=cameras['wide']
    scene.frame_set(1)
    scene.render.filepath=str(layout/'frames'/'dusk_')
    bpy.ops.wm.save_as_mainfile(filepath=str(layout/'blocking.blend'))
    for frame in (46,58,130):
        scene.frame_set(frame)
        scene.render.filepath=str(layout/f'check-{frame}.png')
        bpy.ops.render.render(write_still=True)
