"""Render native delivery frames. Source rigs are keyed at 12 or 24 Hz."""
import bpy
from edit import SIZE, FPS, OUT, shots

# Exposure as a fraction of a frame and Cycles sample count. Sample the
# real trajectory on both sides of the pose. The broom is moving almost a
# handspan per frame on the return stroke. Use a shorter shutter there.
shutters={
    'broom':(.33,12),'sweep':(.33,12),'dirt':(.32,9),
    'walk':(.395,11),'old':(.39,10),'together':(.39,10),
    'giving':(.39,10),'fruit':(.39,10),'memory':(.39,10),
    'hand':(.39,10),'hands':(.39,10),
}

def retime(scene,discrete_lamps=False):
    """Evaluate continuous motion between the poses, keeping discrete lamp changes."""
    ratio = FPS / scene.render.fps
    if ratio == 1:
        return
    for action in bpy.data.actions:
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for curve in bag.fcurves:
                        for pt in curve.keyframe_points:
                            x, a, b = pt.co.x, pt.handle_left.x, pt.handle_right.x
                            pt.co.x = 1 + (x-1)*ratio
                            pt.handle_left.x = 1 + (a-1)*ratio
                            pt.handle_right.x = 1 + (b-1)*ratio
                            if discrete_lamps and ('Principled BSDF' in curve.data_path or curve.data_path=='energy'):
                                pt.interpolation = 'CONSTANT'
                        curve.update()
    scene.frame_end = round(scene.frame_end*ratio)
    scene.render.fps = FPS

def expose(key, args):
    s = bpy.context.scene
    retime(s,shots.get(key,{}).get('kind')=='box')
    path = OUT/key
    path.mkdir(parents=True, exist_ok=True)
    s.frame_start = 1
    from plan import takes,segments
    assert s.frame_end == takes[key], (key,s.frame_end,takes[key])
    s.render.resolution_x, s.render.resolution_y = SIZE
    s.render.resolution_percentage = 100
    s.render.use_persistent_data = True
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGB'
    s.render.image_settings.compression = 12
    s.render.filepath = '//f'
    s['shot']=key
    s['edit_in']=1+segments[key]['start']
    s['edit_out']=segments[key]['start']+takes[key]
    s.cycles.samples = {'card':3,'family':8,'portrait':8}.get(segments[key]['kind'],6)
    if key in ('walk','reaction','hand','hands'):
        s.cycles.samples=8
    if key in shutters:
        s.render.use_motion_blur=True
        s.render.motion_blur_position='CENTER'
        s.render.motion_blur_shutter,s.cycles.samples=shutters[key]
    s.cycles.use_animated_seed = False
    s.frame_set(1)
    if 'check' in args or 'proof' in args:
        samples = [int(i) for i in args[1:] if i.isdigit()] or [s.frame_end//2]
        (OUT/'preview').mkdir(exist_ok=True)
        if 'check' in args:
            s.render.resolution_percentage = 50
            s.cycles.samples = 6
        for n in samples:
            s.frame_set(n)
            s.render.filepath = str(OUT/'preview'/f'{key}-{n:04d}.png')
            bpy.ops.render.render(write_still=True)
        return
    s.render.use_overwrite = True
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA'
            area.spaces.active.overlay.show_overlays=False
            area.spaces.active.clip_start=.001
    bpy.ops.wm.save_as_mainfile(filepath=str(path/'scene.blend'),compress=True,relative_remap=False)
    if 'build' not in args:
        if 'resume' in args:
            s.render.use_overwrite = False
        bpy.ops.render.render(animation=True)
