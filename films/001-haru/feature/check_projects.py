"""Load the saved 3D takes and check the camera, range and packed dependencies."""
from pathlib import Path
import sys
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import segments
from edit import FPS, OUT, SIZE, RELEASE
assert RELEASE

def check(key,update=False):
    p=OUT/key/'scene.blend'
    bpy.ops.wm.open_mainfile(filepath=str(p))
    s=bpy.context.scene
    item=segments[key]
    assert s.camera and s.render.engine=='CYCLES',key
    assert (s.render.resolution_x,s.render.resolution_y)==SIZE and s.render.resolution_percentage==100
    assert s.render.fps==FPS and s.render.fps_base==1
    assert s.frame_start==1 and s.frame_end==item['frames'] and s.frame_step==1,key
    assert not list(bpy.data.libraries),key
    assert not [i for i in bpy.data.images if i.source=='FILE' and not i.packed_file],key
    assert not [f for f in bpy.data.fonts if f.filepath!='<builtin>' and not f.packed_file],key
    if update:
        s['shot']=key
        s['edit_in']=item['start']+1
        s['edit_out']=item['start']+item['frames']
        s.render.filepath='//f'
        for area in bpy.context.screen.areas:
            if area.type=='VIEW_3D':
                area.spaces.active.region_3d.view_perspective='CAMERA'
                area.spaces.active.overlay.show_overlays=False
                area.spaces.active.clip_start=.001
        bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True,relative_remap=False)
    assert Path(bpy.path.abspath(s.render.filepath)).resolve()==p.with_name('f').resolve(),key
    assert s.render.filepath=='//f',key
    assert s.get('shot')==key and s.get('edit_in')==item['start']+1,key
    assert s.get('edit_out')==item['start']+item['frames']
    print('Scene OK',key,s.frame_end,len(s.objects),'objects',flush=True)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for key in [k for k in args if k!='--relative'] or segments:
        check(key,'--relative' in args)
