import sys,bpy
from mathutils import Vector
from edit import shots, RATE, OUT, RELEASE
args=sys.argv[sys.argv.index('--')+1:]
key=args[0]
if RELEASE:
    from plan import segments
    cfg=shots[segments[key]['beat']]
else:
    cfg=shots[key]
s=bpy.context.scene
if not s.camera:
    bpy.ops.object.camera_add()
    s.camera=bpy.context.object
cam=s.camera
if RELEASE:
    from edit import FPS
    end=s.frame_end=segments[key]['frames']*RATE//FPS
else:
    end=s.frame_end=int(cfg['d']*RATE)
s.render.fps=RATE
s.render.resolution_percentage=100
s.render.resolution_x=960
s.render.resolution_y=540
s.render.use_persistent_data=True
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.image_settings.compression=12
s.render.engine='CYCLES'
s.cycles.samples=4
s.cycles.max_bounces=3
s.cycles.use_animated_seed=False
s.cycles.use_denoising=True
s.cycles.sample_clamp_indirect=3
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'

def pose(o,f,p=None,r=None):
    if p is not None:
        o.location=p
        o.keyframe_insert('location',frame=f)
    if r is not None:
        o.rotation_euler=r
        o.keyframe_insert('rotation_euler',frame=f)

def dolly(p,q,target,lens,stop=5.6,focus=None,finish=None):
    cam.data.lens=lens
    cam.data.dof.use_dof=True
    cam.data.dof.aperture_fstop=stop
    for f,pt,tgt in [(1,p,target),(end,q,finish or target)]:
        pose(cam,f,pt,(Vector(tgt)-Vector(pt)).to_track_quat('-Z','Y').to_euler())
        cam.data.dof.focus_distance=(Vector(pt)-Vector(focus or tgt)).length
        cam.data.dof.keyframe_insert('focus_distance',frame=f)

def render():
    if RELEASE:
        from exposure import expose
        return expose(key,args)
    path=OUT/key
    path.mkdir(parents=True,exist_ok=True)
    s.render.filepath=str(path/'f')
    s.frame_set(1)
    if 'check' in args:
        s.frame_set(end//2)
        s.render.filepath=str(OUT/(key+'.png'))
        bpy.ops.render.render(write_still=True)
    else:
        bpy.ops.wm.save_as_mainfile(filepath=str(path/'scene.blend'),compress=True)
        if 'build' not in args:
            bpy.ops.render.render(animation=True)
